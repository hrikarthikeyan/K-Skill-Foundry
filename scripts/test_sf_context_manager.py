#!/usr/bin/env python3
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import sf_context_manager as scm

PROJECT_ID = "sfp-11111111-1111-4111-8111-111111111111"
OTHER_PROJECT_ID = "sfp-22222222-2222-4222-8222-222222222222"


def make_project(root: Path, project_id: str = PROJECT_ID) -> Path:
    project = root / "customer-project"
    (project / "Inbox").mkdir(parents=True)
    (project / "Context").mkdir()
    (project / "Working").mkdir()
    (project / "Deliverables").mkdir()
    (project / "Sources").mkdir()
    metadata = project / ".skillfoundry"
    metadata.mkdir()
    (metadata / "project.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "project_id": project_id,
                "created_at": "2026-08-23T06:00:00Z",
                "project_slug_at_creation": project.name,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return project


def valid_envelope(project_id: str = PROJECT_ID, source_id: str = "msg-001") -> dict:
    return {
        "schema_version": 1,
        "project_id": project_id,
        "source_type": "teams",
        "source_system": "Microsoft Teams",
        "source_id": source_id,
        "occurred_at": "2026-08-23T06:00:00Z",
        "captured_at": "2026-08-23T06:01:00Z",
        "captured_by": "Power Automate pilot",
        "title": "Project decision",
        "summary": "A project decision was captured for review.",
        "content": "Decision detail retained in the customer project only.",
        "source_locator": "teams://example/thread/msg-001",
        "participants": ["Project team"],
        "tags": ["decision"],
    }


class ContextManagerTests(unittest.TestCase):
    def test_governed_artifacts_check(self) -> None:
        scm.validate_governance(scm.repo_root_from_script())

    def test_validate_normalizes_envelope(self) -> None:
        env = valid_envelope()
        env["source_type"] = "TEAMS"
        normalized = scm.validate_envelope(env)
        self.assertEqual(normalized["source_type"], "teams")
        self.assertEqual(normalized["project_id"], PROJECT_ID)
        self.assertEqual(len(scm.envelope_sha256(normalized)), 64)

    def test_rejects_unknown_field_and_naive_timestamp(self) -> None:
        env = valid_envelope()
        env["unexpected"] = "no"
        with self.assertRaises(scm.ContextManagerError):
            scm.validate_envelope(env)
        env = valid_envelope()
        env["captured_at"] = "2026-08-23T06:01:00"
        with self.assertRaises(scm.ContextManagerError):
            scm.validate_envelope(env)

    def test_cross_project_ingest_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = make_project(Path(td))
            record = scm.resolve_project(project)
            env = scm.validate_envelope(valid_envelope(OTHER_PROJECT_ID))
            with self.assertRaises(scm.ContextManagerError):
                scm.ingest_envelope(env, record)

    def test_ingest_is_idempotent_and_stays_pending(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = make_project(Path(td))
            record = scm.resolve_project(project)
            env = scm.validate_envelope(valid_envelope())
            state1, path1 = scm.ingest_envelope(env, record)
            state2, path2 = scm.ingest_envelope(env, record)
            self.assertEqual(state1, "pending")
            self.assertEqual(state2, "already-pending")
            self.assertEqual(path1, path2)
            wrapper = json.loads(path1.read_text(encoding="utf-8"))
            self.assertEqual(wrapper["state"], "PENDING_HUMAN_REVIEW")
            self.assertFalse((project / "Context" / "context-intake" / "approved").exists())

    def test_conflicting_duplicate_source_identity_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = make_project(Path(td))
            record = scm.resolve_project(project)
            env1 = scm.validate_envelope(valid_envelope())
            scm.ingest_envelope(env1, record)
            env2_raw = valid_envelope()
            env2_raw["summary"] = "Different content using the same source identity."
            env2 = scm.validate_envelope(env2_raw)
            with self.assertRaises(scm.ContextManagerError):
                scm.ingest_envelope(env2, record)

    def test_approval_writes_project_context_with_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = make_project(Path(td))
            record = scm.resolve_project(project)
            env = scm.validate_envelope(valid_envelope())
            _, pending = scm.ingest_envelope(env, record)
            state, approved_json, approved_md = scm.approve_pending(
                pending, record, "Project lead", "Reviewed against source and approved for project context"
            )
            self.assertEqual(state, "approved")
            self.assertTrue(pending.is_file(), "pending source evidence must be retained")
            approved = json.loads(approved_json.read_text(encoding="utf-8"))
            self.assertEqual(approved["state"], "APPROVED_PROJECT_CONTEXT")
            self.assertEqual(approved["project_id"], PROJECT_ID)
            text = approved_md.read_text(encoding="utf-8")
            self.assertIn("explicit human approval gate", text)
            state2, json2, md2 = scm.approve_pending(
                pending, record, "Project lead", "Repeated approval should be idempotent"
            )
            self.assertEqual(state2, "already-approved")
            self.assertEqual(approved_json, json2)
            self.assertEqual(approved_md, md2)

    def test_tampered_approved_record_is_not_treated_as_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = make_project(Path(td))
            record = scm.resolve_project(project)
            env = scm.validate_envelope(valid_envelope())
            _, pending = scm.ingest_envelope(env, record)
            _, approved_json, _ = scm.approve_pending(pending, record, "Project lead", "Approved")
            approved = json.loads(approved_json.read_text(encoding="utf-8"))
            approved["envelope"]["summary"] = "tampered after approval"
            approved_json.write_text(json.dumps(approved, indent=2) + "\n", encoding="utf-8")
            with self.assertRaises(scm.ContextManagerError):
                scm.ingest_envelope(env, record)

    def test_tampered_pending_record_cannot_be_approved(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            project = make_project(Path(td))
            record = scm.resolve_project(project)
            env = scm.validate_envelope(valid_envelope())
            _, pending = scm.ingest_envelope(env, record)
            wrapper = json.loads(pending.read_text(encoding="utf-8"))
            wrapper["envelope"]["summary"] = "tampered"
            pending.write_text(json.dumps(wrapper, indent=2) + "\n", encoding="utf-8")
            with self.assertRaises(scm.ContextManagerError):
                scm.approve_pending(pending, record, "Project lead", "Should fail")

    def test_active_project_integration_uses_existing_project_context(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            project = make_project(root)
            original_state_path = scm.project_context.STATE_PATH
            try:
                scm.project_context.STATE_PATH = root / "home" / ".ai-native-lc" / "work-context.json"
                scm.project_context.STATE_PATH.parent.mkdir(parents=True)
                scm.project_context.STATE_PATH.write_text(
                    json.dumps(
                        {
                            "schema_version": 1,
                            "work_root": str(root),
                            "active_project": {
                                "id": project.name,
                                "project_id": PROJECT_ID,
                                "path": str(project),
                                "customer": None,
                                "initiative": None,
                                "layout": "work",
                                "activated_at": "2026-08-23T06:00:00Z",
                            },
                            "recent_projects": [],
                        }
                    )
                    + "\n",
                    encoding="utf-8",
                )
                record = scm.resolve_project(None)
                self.assertEqual(record["project_id"], PROJECT_ID)
                self.assertEqual(Path(record["path"]), project.resolve())
            finally:
                scm.project_context.STATE_PATH = original_state_path

    def test_task_001_is_governed_and_linked_to_context_items(self) -> None:
        data = scm.load_task_register(scm.repo_root_from_script())
        task = next(item for item in data["tasks"] if item["task_id"] == "TASK-001")
        self.assertEqual(task["mode"], "research")
        self.assertEqual(task["status"], "IN_PROGRESS")
        self.assertTrue({"CTX-01", "CTX-02", "CTX-03"}.issubset(set(task["related_open_items"])))


if __name__ == "__main__":
    unittest.main(verbosity=2)
