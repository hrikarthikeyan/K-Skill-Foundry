#!/usr/bin/env python3
"""Universal Work Continuity v2 safety tests (stdlib only).

Run: python3 scripts/test_work_continuity.py
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL = ROOT / "docs/AI_WORK_CONTINUITY.md"
CLAUDE = ROOT / "CLAUDE.md"
CURSOR_RULE = ROOT / ".cursor/rules/work-continuity.mdc"
CHATGPT = ROOT / "docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md"
COPILOT = ROOT / "docs/external/COPILOT_M365_INSTRUCTIONS.md"

PROJECT_ID_A = "sfp-11111111-1111-4111-8111-111111111111"
PROJECT_ID_B = "sfp-22222222-2222-4222-8222-222222222222"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def sample_fields() -> dict[str, str]:
    return {
        "project": "Acme — Transformation",
        "current_objective": "Prepare discovery workshop.",
        "current_state": "Draft agenda in Working.",
        "important_work_completed": "Customer research summary drafted.",
        "decisions_made": "- **USER DECISION:** Focus on integration first.\n- **AI RECOMMENDATION:** Add a value workshop — not yet agreed.",
        "important_sources": "Sources/Transcripts/steering-committee.md",
        "open_questions": "Who owns data migration?",
        "important_constraints": "Customer budget review in September.",
        "recommended_next_actions": "Finalize workshop agenda.",
        "files_to_read": "Context/00-engagement-charter.md",
    }


def test_protocol_and_parity_docs_exist():
    for path in (PROTOCOL, CHATGPT, COPILOT):
        assert path.is_file(), "missing %s" % path
    protocol = PROTOCOL.read_text(encoding="utf-8")
    assert "Continue" in protocol and "Do handoff" in protocol and "I'm done" in protocol
    assert "USER DECISION" in protocol
    assert CLAUDE.read_text(encoding="utf-8").count("docs/AI_WORK_CONTINUITY.md") >= 1
    assert "docs/AI_WORK_CONTINUITY.md" in CURSOR_RULE.read_text(encoding="utf-8")
    chatgpt = CHATGPT.read_text(encoding="utf-8")
    copilot = COPILOT.read_text(encoding="utf-8")
    for text in (chatgpt, copilot):
        assert "Continue" in text and "Do handoff" in text and "I'm done" in text
        assert "handoff_schema_version: 2" in text
        assert "project_id:" in text
        assert "project_state_digest:" in text
        assert "Working/handoffs/" in text


def test_portable_handoff_roundtrip_and_provenance():
    wc = load_module("work_continuity", ROOT / "scripts/work_continuity.py")
    content = wc.render_handoff_markdown(
        project="acme--transformation",
        project_id=PROJECT_ID_A,
        project_slug="acme--transformation",
        created_by="cursor",
        handoff_kind="portable",
        fields=sample_fields(),
        created_at="2026-08-09T12:00:00+00:00",
    )
    assert not wc.validate_handoff_markdown(content)
    parsed = wc.parse_handoff_markdown(content)
    assert parsed["frontmatter"]["handoff_kind"] == "portable"
    assert parsed["frontmatter"]["project_id"] == PROJECT_ID_A
    assert parsed["frontmatter"]["project_state_digest"] == "unavailable"
    assert "USER DECISION" in parsed["sections"]["Decisions made"]
    assert "AI RECOMMENDATION" in parsed["sections"]["Decisions made"]


def test_handoff_does_not_sign_off():
    wc = load_module("work_continuity", ROOT / "scripts/work_continuity.py")

    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "acme--transformation"
        (project / "Working" / "handoffs").mkdir(parents=True)
        (project / "Context").mkdir(parents=True)
        (project / "Context" / "00-engagement-charter.md").write_text(
            "**Customer:** Acme\n**Initiative:** Transformation\n", encoding="utf-8"
        )
        state_path = Path(tmp) / "work-context.json"
        state_path.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "work_root": str(Path(tmp)),
                    "active_project": {
                        "id": project.name,
                        "path": str(project),
                        "customer": "Acme",
                        "initiative": "Transformation",
                        "layout": "work",
                        "activated_at": "2026-08-09T12:00:00+00:00",
                    },
                    "recent_projects": [],
                }
            ),
            encoding="utf-8",
        )
        pc = load_module("project_context_test", ROOT / "scripts/project_context.py")
        pc.STATE_PATH = state_path
        wc.load_project_context_module = lambda: pc  # type: ignore[method-assign]

        signoff_called = {"value": False}
        wc.find_repo_root = lambda: ROOT  # type: ignore[method-assign]
        wc.session_is_active = lambda repo_root: True  # type: ignore[method-assign]

        def fake_sign_off(*_args, **_kwargs):
            signoff_called["value"] = True
            return {}

        sm = load_module("session_manager", ROOT / "scripts/session_manager.py")
        wc.load_session_manager_module = lambda: sm  # type: ignore[method-assign]
        sm.core_sign_off = fake_sign_off  # type: ignore[method-assign]

        class Args:
            created_by = "cursor"
            project = None
            objective = "Test objective"
            state = "In progress"
            completed = "Did something"
            decisions = "- **USER DECISION:** Yes"
            sources = None
            questions = None
            constraints = None
            next = "Next step"
            files_to_read = None

        assert wc.cmd_handoff(Args()) == 0
        assert not signoff_called["value"], "handoff must not sign off"
        handoff_files = list((project / "Working" / "handoffs").glob("HANDOFF_*.md"))
        assert handoff_files
        text = handoff_files[0].read_text(encoding="utf-8")
        assert "handoff_schema_version: 2" in text
        assert "project_id: sfp-" in text
        assert "project_state_digest: sha256:" in text


def test_done_signs_off_and_creates_final_handoff():
    wc = load_module("work_continuity_done", ROOT / "scripts/work_continuity.py")

    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "acme--transformation"
        (project / "Working" / "handoffs").mkdir(parents=True)
        (project / "Context").mkdir(parents=True)
        (project / "Context" / "00-engagement-charter.md").write_text(
            "**Customer:** Acme\n**Initiative:** Transformation\n", encoding="utf-8"
        )
        state_path = Path(tmp) / "work-context.json"
        state_path.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "work_root": str(Path(tmp)),
                    "active_project": {
                        "id": project.name,
                        "path": str(project),
                        "customer": "Acme",
                        "initiative": "Transformation",
                        "layout": "work",
                        "activated_at": "2026-08-09T12:00:00+00:00",
                    },
                    "recent_projects": [],
                }
            ),
            encoding="utf-8",
        )
        pc = load_module("project_context_done", ROOT / "scripts/project_context.py")
        pc.STATE_PATH = state_path
        wc.load_project_context_module = lambda: pc  # type: ignore[method-assign]
        wc.find_repo_root = lambda: ROOT  # type: ignore[method-assign]
        wc.session_is_active = lambda repo_root: True  # type: ignore[method-assign]

        signoff_called = {"value": False}

        def fake_sign_off(repo_root, paths, fields):
            signoff_called["value"] = True
            return {"record": {"session_id": "test"}}

        sm = load_module("session_manager_done", ROOT / "scripts/session_manager.py")
        sm.core_sign_off = fake_sign_off  # type: ignore[method-assign]
        wc.load_session_manager_module = lambda: sm  # type: ignore[method-assign]

        class Args:
            created_by = "cursor"
            project = None
            objective = "Done objective"
            state = "Wrapping up"
            completed = "Finished task"
            decisions = "- **USER DECISION:** Stop for today"
            sources = None
            questions = None
            constraints = None
            next = "Resume tomorrow"
            files_to_read = None
            tests = "python3 scripts/test_work_continuity.py — pass"
            risks = None

        assert wc.cmd_done(Args()) == 0
        assert signoff_called["value"], "done must sign off via existing mechanism"
        final_files = list((project / "Working" / "handoffs").glob("HANDOFF_*.md"))
        assert final_files
        text = final_files[0].read_text(encoding="utf-8")
        assert "handoff_kind: final" in text
        assert "handoff_schema_version: 2" in text
        assert "project_id: sfp-" in text
        assert "project_state_digest: sha256:" in text
        assert "USER DECISION" in text


def test_external_handoff_consumed_by_parser():
    wc = load_module("work_continuity_consume", ROOT / "scripts/work_continuity.py")
    external = wc.render_handoff_markdown(
        project="external-project",
        project_id=PROJECT_ID_A,
        project_slug="external-project",
        created_by="chatgpt",
        handoff_kind="portable",
        fields=sample_fields(),
    )
    parsed = wc.parse_handoff_markdown(external)
    assert parsed["frontmatter"]["created_by"] == "chatgpt"
    assert parsed["sections"]["Current objective"] == sample_fields()["current_objective"]


def test_continue_reads_latest_handoff():
    wc = load_module("work_continuity_continue", ROOT / "scripts/work_continuity.py")
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "acme--transformation"
        handoffs = project / "Working" / "handoffs"
        handoffs.mkdir(parents=True)
        older = handoffs / "HANDOFF_acme--transformation_2026-08-08_1000.md"
        newer = handoffs / "HANDOFF_acme--transformation_2026-08-09_1200.md"
        fields = sample_fields()
        older.write_text(
            wc.render_handoff_markdown(
                project="acme--transformation",
                project_id=PROJECT_ID_A,
                project_slug="acme--transformation",
                created_by="cursor",
                handoff_kind="portable",
                fields={**fields, "current_objective": "Old objective"},
            ),
            encoding="utf-8",
        )
        newer.write_text(
            wc.render_handoff_markdown(
                project="acme--transformation",
                project_id=PROJECT_ID_A,
                project_slug="acme--transformation",
                created_by="claude-code",
                handoff_kind="portable",
                fields=fields,
            ),
            encoding="utf-8",
        )
        os.utime(older, (1_000_000, 1_000_000))
        os.utime(newer, (2_000_000, 2_000_000))
        latest = wc.latest_handoff(project)
        assert latest is not None and latest.name == newer.name
        parsed = wc.parse_handoff_markdown(latest.read_text(encoding="utf-8"))
        assert parsed["sections"]["Current objective"] == fields["current_objective"]



def _write_project_identity(project: Path, project_id: str) -> None:
    metadata = project / ".skillfoundry"
    metadata.mkdir(parents=True, exist_ok=True)
    (metadata / "project.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "project_id": project_id,
                "created_at": "2026-08-22T12:00:00+00:00",
                "project_slug_at_creation": project.name,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def _make_work_project(root: Path, name: str, project_id: str) -> Path:
    project = root / name
    for area in ("Inbox", "Sources", "Context", "Working", "Deliverables"):
        (project / area).mkdir(parents=True, exist_ok=True)
    (project / "Working" / "handoffs").mkdir(parents=True, exist_ok=True)
    (project / "Context" / "00-engagement-charter.md").write_text(
        "**Customer:** %s\n**Initiative:** Transformation\n" % name,
        encoding="utf-8",
    )
    _write_project_identity(project, project_id)
    return project


def test_project_state_snapshot_excludes_handoffs_and_identity_but_detects_real_change():
    wc = load_module("work_continuity_snapshot", ROOT / "scripts/work_continuity.py")
    with tempfile.TemporaryDirectory() as tmp:
        project = _make_work_project(Path(tmp), "acme--transformation", PROJECT_ID_A)
        source = project / "Sources" / "source.txt"
        source.write_text("alpha\n", encoding="utf-8")
        first = wc.project_state_snapshot(project)

        # Handoff, identity, and VCS metadata writes are deliberately outside the freshness digest.
        (project / "Working" / "handoffs" / "HANDOFF_test.md").write_text("x", encoding="utf-8")
        identity = project / ".skillfoundry" / "project.json"
        identity.write_text(identity.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        (project / ".git").mkdir()
        (project / ".git" / "index").write_text("transient-git-state", encoding="utf-8")
        second = wc.project_state_snapshot(project)
        assert first["digest"] == second["digest"]

        (project / ".git" / "index").write_text("different-git-state", encoding="utf-8")
        assert wc.project_state_snapshot(project)["digest"] == first["digest"]

        source.write_text("beta\n", encoding="utf-8")
        third = wc.project_state_snapshot(project)
        assert third["digest"] != first["digest"]


def test_cross_project_handoff_is_blocked_by_immutable_project_id():
    wc = load_module("work_continuity_cross_project", ROOT / "scripts/work_continuity.py")
    content = wc.render_handoff_markdown(
        project="Project A",
        project_id=PROJECT_ID_A,
        project_slug="project-a",
        created_by="cursor",
        handoff_kind="portable",
        fields=sample_fields(),
    )
    errors = wc.validate_handoff_markdown(content, expected_project_id=PROJECT_ID_B)
    assert any("Cross-project handoff blocked" in error for error in errors)


def test_handoff_freshness_current_then_stale():
    wc = load_module("work_continuity_freshness", ROOT / "scripts/work_continuity.py")
    with tempfile.TemporaryDirectory() as tmp:
        project = _make_work_project(Path(tmp), "acme--transformation", PROJECT_ID_A)
        source = project / "Context" / "decision.md"
        source.write_text("Decision A\n", encoding="utf-8")
        snap = wc.project_state_snapshot(project)
        content = wc.render_handoff_markdown(
            project="Acme Transformation",
            project_id=PROJECT_ID_A,
            project_slug=project.name,
            created_by="cursor",
            handoff_kind="portable",
            fields=sample_fields(),
            project_state_digest=str(snap["digest"]),
            project_state_files=int(snap["file_count"]),
            project_state_scope=str(snap["scope"]),
        )
        parsed = wc.parse_handoff_markdown(content)
        assert wc.handoff_freshness(parsed, project)["status"] == "CURRENT"
        source.write_text("Decision B\n", encoding="utf-8")
        assert wc.handoff_freshness(parsed, project)["status"] == "STALE"


def test_external_v2_handoff_without_digest_is_unverified_not_silently_current():
    wc = load_module("work_continuity_unverified", ROOT / "scripts/work_continuity.py")
    with tempfile.TemporaryDirectory() as tmp:
        project = _make_work_project(Path(tmp), "acme--transformation", PROJECT_ID_A)
        content = wc.render_handoff_markdown(
            project="Acme Transformation",
            project_id=PROJECT_ID_A,
            project_slug=project.name,
            created_by="chatgpt",
            handoff_kind="portable",
            fields=sample_fields(),
            project_state_digest="unavailable",
        )
        parsed = wc.parse_handoff_markdown(content)
        assert not wc.validate_handoff_markdown(content, expected_project_id=PROJECT_ID_A)
        assert wc.handoff_freshness(parsed, project)["status"] == "UNVERIFIED"


def test_legacy_v1_handoff_requires_regeneration_for_safe_continue():
    wc = load_module("work_continuity_legacy", ROOT / "scripts/work_continuity.py")
    content = wc.render_handoff_markdown(
        project="Acme Transformation",
        project_id=PROJECT_ID_A,
        project_slug="acme--transformation",
        created_by="cursor",
        handoff_kind="portable",
        fields=sample_fields(),
    ).replace("handoff_schema_version: 2", "handoff_schema_version: 1")
    errors = wc.validate_handoff_markdown(content, expected_project_id=PROJECT_ID_A)
    assert any("Legacy handoff schema v1" in error for error in errors)


def test_invalid_project_identity_is_blocked_without_regeneration():
    pi = load_module("project_identity_invalid", ROOT / "scripts/project_identity.py")
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "customer-a--initiative"
        project.mkdir()
        identity_path = project / ".skillfoundry" / "project.json"
        identity_path.parent.mkdir()
        original = '{"schema_version": 1, "project_id": "not-valid"}\n'
        identity_path.write_text(original, encoding="utf-8")
        try:
            pi.ensure_project_identity(project)
        except pi.ProjectIdentityError:
            pass
        else:
            raise AssertionError("invalid existing identity should block rather than regenerate")
        assert identity_path.read_text(encoding="utf-8") == original


def test_duplicate_project_identity_is_blocked_on_activation():
    pc = load_module("project_context_isolation", ROOT / "scripts/project_context.py")
    with tempfile.TemporaryDirectory() as tmp:
        work_root = Path(tmp)
        project_a = _make_work_project(work_root, "customer-a--initiative", PROJECT_ID_A)
        project_b = _make_work_project(work_root, "customer-b--initiative", PROJECT_ID_A)
        state_path = work_root / "state.json"
        pc.STATE_PATH = state_path
        state = {"schema_version": 1, "work_root": str(work_root), "active_project": None, "recent_projects": []}
        try:
            pc.activate_project(state, project_a)
        except pc.ProjectContextError as exc:
            assert "Duplicate immutable project identity" in str(exc)
        else:
            raise AssertionError("duplicate project identity should block activation")
        assert project_b.is_dir()


def test_continue_command_blocks_misplaced_cross_project_handoff():
    wc = load_module("work_continuity_continue_isolation", ROOT / "scripts/work_continuity.py")
    pc = load_module("project_context_continue_isolation", ROOT / "scripts/project_context.py")
    with tempfile.TemporaryDirectory() as tmp:
        work_root = Path(tmp)
        project = _make_work_project(work_root, "customer-b--initiative", PROJECT_ID_B)
        fields = sample_fields()
        misplaced = wc.render_handoff_markdown(
            project="Customer A",
            project_id=PROJECT_ID_A,
            project_slug="customer-a--initiative",
            created_by="chatgpt",
            handoff_kind="portable",
            fields=fields,
        )
        handoff = project / "Working" / "handoffs" / "HANDOFF_customer-a_2026-08-22_1200.md"
        handoff.write_text(misplaced, encoding="utf-8")
        state_path = work_root / "state.json"
        state_path.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "work_root": str(work_root),
                    "active_project": {
                        "id": project.name,
                        "project_id": PROJECT_ID_B,
                        "path": str(project),
                        "customer": "customer-b",
                        "initiative": "initiative",
                        "layout": "work",
                        "activated_at": "2026-08-22T12:00:00+00:00",
                    },
                    "recent_projects": [],
                }
            ),
            encoding="utf-8",
        )
        pc.STATE_PATH = state_path
        wc.load_project_context_module = lambda: pc  # type: ignore[method-assign]
        wc.find_repo_root = lambda: ROOT  # type: ignore[method-assign]
        wc.session_is_active = lambda repo_root: False  # type: ignore[method-assign]

        class Args:
            pass

        assert wc.cmd_continue(Args()) == 2



def test_handoff_v2_requires_complete_safety_metadata():
    wc = load_module("work_continuity_complete_metadata", ROOT / "scripts/work_continuity.py")
    content = wc.render_handoff_markdown(
        project="Acme Transformation",
        project_id=PROJECT_ID_A,
        project_slug="acme--transformation",
        created_by="cursor",
        handoff_kind="portable",
        fields=sample_fields(),
    )
    broken = content.replace("created_by: cursor\n", "created_by: \n").replace(
        "project_state_scope: %s\n" % wc.STATE_SCOPE_LABEL,
        "project_state_scope: wrong-scope\n",
    )
    errors = wc.validate_handoff_markdown(broken, expected_project_id=PROJECT_ID_A)
    assert any("created_by is required" in error for error in errors)
    assert any("project_state_scope must be" in error for error in errors)


def test_recent_state_identity_mismatch_is_blocked():
    pc = load_module("project_context_recent_mismatch", ROOT / "scripts/project_context.py")
    with tempfile.TemporaryDirectory() as tmp:
        work_root = Path(tmp)
        project = _make_work_project(work_root, "customer-a--initiative", PROJECT_ID_A)
        state_path = work_root / "state.json"
        state_path.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "work_root": str(work_root),
                    "active_project": None,
                    "recent_projects": [
                        {
                            "id": project.name,
                            "project_id": PROJECT_ID_B,
                            "path": str(project),
                            "activated_at": "2026-08-22T12:00:00+00:00",
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        pc.STATE_PATH = state_path
        try:
            pc.cmd_continue(str(work_root))
        except pc.ProjectContextError as exc:
            assert "identity changed" in str(exc)
        else:
            raise AssertionError("recent state/project identity mismatch should block")


def test_active_state_identity_mismatch_is_blocked():
    pc = load_module("project_context_state_mismatch", ROOT / "scripts/project_context.py")
    with tempfile.TemporaryDirectory() as tmp:
        work_root = Path(tmp)
        project = _make_work_project(work_root, "customer-a--initiative", PROJECT_ID_A)
        state = {
            "schema_version": 1,
            "work_root": str(work_root),
            "active_project": {
                "id": project.name,
                "project_id": PROJECT_ID_B,
                "path": str(project),
                "customer": "customer-a",
                "initiative": "initiative",
                "layout": "work",
                "activated_at": "2026-08-22T12:00:00+00:00",
            },
            "recent_projects": [],
        }
        try:
            pc.active_record_from_state(state)
        except pc.ProjectContextError as exc:
            assert "identity changed" in str(exc)
        else:
            raise AssertionError("state/project identity mismatch should block")

def main() -> int:
    tests = [
        test_protocol_and_parity_docs_exist,
        test_portable_handoff_roundtrip_and_provenance,
        test_handoff_does_not_sign_off,
        test_done_signs_off_and_creates_final_handoff,
        test_external_handoff_consumed_by_parser,
        test_continue_reads_latest_handoff,
        test_project_state_snapshot_excludes_handoffs_and_identity_but_detects_real_change,
        test_cross_project_handoff_is_blocked_by_immutable_project_id,
        test_handoff_freshness_current_then_stale,
        test_external_v2_handoff_without_digest_is_unverified_not_silently_current,
        test_legacy_v1_handoff_requires_regeneration_for_safe_continue,
        test_invalid_project_identity_is_blocked_without_regeneration,
        test_duplicate_project_identity_is_blocked_on_activation,
        test_continue_command_blocks_misplaced_cross_project_handoff,
        test_handoff_v2_requires_complete_safety_metadata,
        test_recent_state_identity_mismatch_is_blocked,
        test_active_state_identity_mismatch_is_blocked,
    ]
    failed = 0
    for test in tests:
        name = test.__name__
        try:
            test()
            print("PASS %s" % name)
        except Exception as exc:
            failed += 1
            print("FAIL %s: %s" % (name, exc))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
