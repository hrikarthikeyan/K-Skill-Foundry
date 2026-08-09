#!/usr/bin/env python3
"""Universal Work Continuity v1 tests (stdlib only).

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
        assert "handoff_schema_version: 1" in text
        assert "Working/handoffs/" in text


def test_portable_handoff_roundtrip_and_provenance():
    wc = load_module("work_continuity", ROOT / "scripts/work_continuity.py")
    content = wc.render_handoff_markdown(
        project="acme--transformation",
        created_by="cursor",
        handoff_kind="portable",
        fields=sample_fields(),
        created_at="2026-08-09T12:00:00+00:00",
    )
    assert not wc.validate_handoff_markdown(content)
    parsed = wc.parse_handoff_markdown(content)
    assert parsed["frontmatter"]["handoff_kind"] == "portable"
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
        assert list((project / "Working" / "handoffs").glob("HANDOFF_*.md"))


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
        assert "USER DECISION" in text


def test_external_handoff_consumed_by_parser():
    wc = load_module("work_continuity_consume", ROOT / "scripts/work_continuity.py")
    external = wc.render_handoff_markdown(
        project="external-project",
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
                created_by="cursor",
                handoff_kind="portable",
                fields={**fields, "current_objective": "Old objective"},
            ),
            encoding="utf-8",
        )
        newer.write_text(
            wc.render_handoff_markdown(
                project="acme--transformation",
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


def main() -> int:
    tests = [
        test_protocol_and_parity_docs_exist,
        test_portable_handoff_roundtrip_and_provenance,
        test_handoff_does_not_sign_off,
        test_done_signs_off_and_creates_final_handoff,
        test_external_handoff_consumed_by_parser,
        test_continue_reads_latest_handoff,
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
