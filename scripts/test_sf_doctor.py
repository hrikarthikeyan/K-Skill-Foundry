#!/usr/bin/env python3
"""Stdlib tests for scripts/sf_doctor.py."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import sf_doctor as doctor

ROOT = Path(__file__).resolve().parent.parent


def test_project_start_deliverable_blocker_becomes_limited():
    rows = [
        ("repository", "manifest", "PASS", "", ""),
        ("local_assets", "PowerPoint template", "BLOCKED", "missing", "install template"),
    ]
    project, environment, deliverables = doctor.summarize_project_start(rows)
    assert project.status == "PASS", project
    assert environment.status == "INFO", environment
    assert deliverables.status == "LIMITED", deliverables


def test_project_start_required_tool_remains_blocked():
    rows = [("tools", "Python", "BLOCKED", "missing", "install")]
    _project, environment, _deliverables = doctor.summarize_project_start(rows)
    assert environment.status == "BLOCKED", environment


def test_project_start_repository_blocker_remains_blocked():
    rows = [("repository", "manifest", "BLOCKED", "missing", "create")]
    project, _environment, _deliverables = doctor.summarize_project_start(rows)
    assert project.status == "BLOCKED", project


def test_secret_path_detection_ignores_examples_and_flags_likely_secrets():
    paths = [
        "config/.env.example",
        "examples/demo.key",
        "src/.env",
        "private/id_rsa",
        "certs/prod.pem",
        "docs/key.template",
    ]
    assert doctor.suspicious_tracked_secret_paths(paths) == ["certs/prod.pem", "private/id_rsa", "src/.env"]


def test_catalogue_summary_parser():
    text = """Canonical capability records: 49
User-facing/onboarding capability count: 42 (note)
Governed/versioned capabilities: 49/49
Governed/versioned skill packages: 7/7
"""
    values = doctor.parse_catalogue_validation_output(text)
    assert values == {
        "canonical": 49,
        "user_facing": 42,
        "governed_capabilities": 49,
        "governed_capabilities_total": 49,
        "governed_skills": 7,
        "governed_skills_total": 7,
    }, values


def test_overall_limited_is_safe_with_limitations():
    items = [
        doctor.Health("Platform", "PASS", "ok", []),
        doctor.Health("Deliverables", "LIMITED", "ppt unavailable", []),
    ]
    status, verdict = doctor.overall_health(items)
    assert status == "LIMITED"
    assert verdict == "SAFE TO USE WITH LIMITATIONS"


def test_overall_blocked_is_not_safe():
    items = [
        doctor.Health("Platform", "PASS", "ok", []),
        doctor.Health("Environment", "BLOCKED", "python missing", []),
    ]
    status, verdict = doctor.overall_health(items)
    assert status == "BLOCKED"
    assert verdict == "NOT SAFE TO USE UNTIL BLOCKERS ARE RESOLVED"


def test_platform_manifest_check_accepts_valid_manifest():
    with tempfile.TemporaryDirectory() as tmp_str:
        root = Path(tmp_str)
        path = root / "skill-foundry-central" / "releases" / "skillfoundry.manifest.json"
        path.parent.mkdir(parents=True)
        path.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "product": "SkillFoundry",
                    "version_scheme": "independent-semver",
                    "platform_version": "0.2.0",
                    "release_id": "test-doctor",
                    "release_date": "2026-08-22",
                    "status": "pilot",
                    "authority": {
                        "managed_by": "Autodesk AI Native Consulting",
                        "canonical_path": "skill-foundry-central/releases/skillfoundry.manifest.json",
                    },
                    "compatibility_contracts": {"component_release_schema": 1, "component_state_schema": 1},
                    "documented_runtime_surfaces": ["cursor"],
                    "notes": ["test"],
                }
            ),
            encoding="utf-8",
        )
        result = doctor.check_platform(root)
    assert result.status == "PASS", result
    assert result.summary.startswith("0.2.0 | pilot"), result


def test_current_repo_no_environment_is_not_blocked():
    """Integration smoke test: authoritative platform/catalogue/security checks
    on the current checkout, without workstation-specific prerequisites."""
    report = doctor.run_doctor(ROOT, no_environment=True)
    assert report["overall_status"] != "BLOCKED", report
    by_section = {item["section"]: item for item in report["checks"]}
    assert by_section["Platform"]["status"] == "PASS", report
    assert by_section["Capabilities"]["status"] == "PASS", report
    assert by_section["Skills"]["status"] == "PASS", report


def main() -> int:
    tests = [
        test_project_start_deliverable_blocker_becomes_limited,
        test_project_start_required_tool_remains_blocked,
        test_project_start_repository_blocker_remains_blocked,
        test_secret_path_detection_ignores_examples_and_flags_likely_secrets,
        test_catalogue_summary_parser,
        test_overall_limited_is_safe_with_limitations,
        test_overall_blocked_is_not_safe,
        test_platform_manifest_check_accepts_valid_manifest,
        test_current_repo_no_environment_is_not_blocked,
    ]
    failed = 0
    for test in tests:
        try:
            test()
            print("PASS %s" % test.__name__)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL %s: %s" % (test.__name__, exc))
    print("%d/%d passed" % (len(tests) - failed, len(tests)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
