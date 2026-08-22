#!/usr/bin/env python3
"""Tests for scripts/validate_capability_catalogue.py (stdlib only).

Run: python3 scripts/test_validate_capability_catalogue.py

Each test builds a small synthetic capabilities.yaml fixture (not the live
catalogue) so these tests stay independent of the live catalogue's current
content and cover one specific structural rule at a time.
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYNC_SCRIPT = ROOT / "scripts/onboarding_sync.py"
VALIDATOR_SCRIPT = ROOT / "scripts/validate_capability_catalogue.py"


def load_modules():
    """Load onboarding_sync.py and validate_capability_catalogue.py fresh,
    isolated from other test runs (matches the pattern in
    test_onboarding_sync.py's load_sync_module())."""
    sync_spec = importlib.util.spec_from_file_location("onboarding_sync", SYNC_SCRIPT)
    sync_mod = importlib.util.module_from_spec(sync_spec)
    assert sync_spec.loader is not None
    sys.modules["onboarding_sync"] = sync_mod
    sync_spec.loader.exec_module(sync_mod)

    validator_spec = importlib.util.spec_from_file_location("validate_capability_catalogue", VALIDATOR_SCRIPT)
    validator_mod = importlib.util.module_from_spec(validator_spec)
    assert validator_spec.loader is not None
    sys.modules["validate_capability_catalogue"] = validator_mod
    validator_spec.loader.exec_module(validator_mod)
    return validator_mod, sync_mod


def _implementation_block(impl: dict, *, omit: frozenset = frozenset()) -> str:
    """Build one implementation entry. `omit` drops named fields (other than
    id, which the parser needs to even recognize the entry) to test missing-
    field detection."""
    fields = [
        ("type", "        type: %s" % impl.get("type", "skill")),
        ("name", "        name: Sample implementation"),
        ("source", "        source: %s" % impl.get("source", ".cursor/skills/sample-skill/")),
        ("owner", "        owner: AI_Native_LC"),
        ("governance_status", "        governance_status: %s" % impl.get("governance_status", "approved")),
        ("recommended", "        recommended: %s" % ("false" if impl.get("recommended") is False else "true")),
        ("default", "        default: %s" % ("true" if impl.get("default") else "false")),
    ]
    lines = ["      - id: %s" % impl["id"]]
    lines.extend(line for field, line in fields if field not in omit)
    return "\n".join(lines)


def _capability_block(
    *,
    cap_id: str = "sample-capability",
    default_implementation: str = "sample-impl",
    availability: str = "available",
    implementations: list[dict] | None = None,
    omit: frozenset = frozenset(),
) -> str:
    """Build one capability entry. `omit` drops named fields (other than id)
    to test missing-field detection."""
    if implementations is None:
        implementations = [{"id": "sample-impl", "default": True}]
    fields = [
        ("display_name", "    display_name: Sample capability"),
        ("category", "    category: Deliverable Creation"),
        ("description", "    description: >\n      A sample capability for validator testing."),
        ("example_requests", '    example_requests:\n      - "Do the sample thing."'),
        ("availability", "    availability: %s" % availability),
        ("version", '    version: "0.1.0"'),
        ("owner", "    owner: AI_Native_LC"),
        ("last_modified", '    last_modified: "2026-08-22"'),
        ("modified_by", "    modified_by: SkillFoundry-maintainers"),
        ("minimum_platform_version", '    minimum_platform_version: "0.1.0"'),
        ("default_implementation", "    default_implementation: %s" % default_implementation),
        ("project_context", "    project_context: optional"),
        ("input_types", "    input_types:\n      - text"),
        ("output_types", "    output_types:\n      - text"),
    ]
    lines = ["  - id: %s" % cap_id]
    lines.extend(block for field, block in fields if field not in omit)
    lines.append("    implementations:")
    for impl in implementations:
        lines.append(_implementation_block(impl))
    return "\n".join(lines) + "\n"


def _catalogue(capability_blocks: list[str], *, schema_version: str | None = "2") -> str:
    header = ("schema_version: %s\n\n" % schema_version) if schema_version is not None else ""
    return header + "capabilities:\n\n" + "\n".join(capability_blocks)


def _write_catalogue(tmp: Path, text: str) -> Path:
    catalogue_path = tmp / "capabilities.yaml"
    catalogue_path.write_text(text, encoding="utf-8")
    return catalogue_path


def _empty_skills_dir(tmp: Path) -> Path:
    skills_dir = tmp / "skills"
    skills_dir.mkdir()
    return skills_dir


def _run(catalogue_text: str, *, skills_dir: Path | None = None):
    """Point both modules at a synthetic fixture and return (findings, stats)."""
    validator_mod, sync_mod = load_modules()
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        sync_mod.CATALOGUE = _write_catalogue(tmp, catalogue_text)
        sync_mod.SKILLS_DIR = skills_dir if skills_dir is not None else _empty_skills_dir(tmp)
        findings, stats = validator_mod.validate_catalogue_structure()
        findings = list(findings) + validator_mod.validate_skill_linkage()
        return findings, stats


def _rules(findings) -> set[str]:
    return {f.rule for f in findings}


# --- A: valid current-style catalogue ---------------------------------------


def test_valid_catalogue_has_no_findings():
    catalogue = _catalogue([_capability_block()])
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        skills_dir = tmp / "skills"
        skill_dir = skills_dir / "sample-skill"
        skill_dir.mkdir(parents=True)
        (skill_dir / "onboarding.yaml").write_text(
            "\n".join(
                [
                    "schema_version: 1",
                    'component_version: "0.1.0"',
                    "owner: AI_Native_LC",
                    "component_status: approved",
                    'last_modified: "2026-08-22"',
                    "modified_by: SkillFoundry-maintainers",
                    'minimum_platform_version: "0.1.0"',
                    "visibility: internal",
                    "friendly_name: Sample skill",
                    "outcome: Do the sample thing.",
                    "include_in_onboarding: false",
                    "include_in_capability_discovery: false",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        (skill_dir / "SKILL.md").write_text("# Sample skill\n", encoding="utf-8")
        findings, stats = _run(catalogue, skills_dir=skills_dir)
    assert not findings, "unexpected findings on a valid catalogue: %s" % [str(f) for f in findings]
    assert stats["canonical_capability_records"] == 1
    assert stats["unique_canonical_capability_ids"] == 1
    assert stats["onboarding_capability_count"] == 1


def test_shared_implementation_id_across_capabilities_is_allowed():
    """A skill legitimately providing many capabilities reuses one
    implementation id across them -- this must NOT be flagged (guards
    against the false-positive this validator's design deliberately avoids;
    see R2's docstring in validate_capability_catalogue.py)."""
    shared = [{"id": "shared-impl", "source": ".cursor/skills/shared-skill/", "default": True}]
    catalogue = _catalogue(
        [
            _capability_block(cap_id="cap-one", default_implementation="shared-impl", implementations=shared),
            _capability_block(cap_id="cap-two", default_implementation="shared-impl", implementations=shared),
        ]
    )
    findings, _ = _run(catalogue)
    assert "R2-duplicate-implementation-id" not in _rules(findings), [str(f) for f in findings]


# --- B: duplicate capability ID ----------------------------------------------


def test_duplicate_capability_id_is_detected():
    catalogue = _catalogue([_capability_block(cap_id="dup-cap"), _capability_block(cap_id="dup-cap")])
    findings, stats = _run(catalogue)
    assert "R1-duplicate-capability-id" in _rules(findings), [str(f) for f in findings]
    assert stats["canonical_capability_records"] == 2
    assert stats["unique_canonical_capability_ids"] == 1


# --- C: duplicate implementation ID where prohibited -------------------------


def test_duplicate_implementation_id_with_different_source_is_detected():
    catalogue = _catalogue(
        [
            _capability_block(
                cap_id="cap-one",
                default_implementation="clashing-impl",
                implementations=[{"id": "clashing-impl", "source": ".cursor/skills/skill-a/", "default": True}],
            ),
            _capability_block(
                cap_id="cap-two",
                default_implementation="clashing-impl",
                implementations=[{"id": "clashing-impl", "source": ".cursor/skills/skill-b/", "default": True}],
            ),
        ]
    )
    findings, _ = _run(catalogue)
    assert "R2-duplicate-implementation-id" in _rules(findings), [str(f) for f in findings]


# --- D: missing default implementation ---------------------------------------


def test_missing_default_implementation_is_detected():
    catalogue = _catalogue(
        [
            _capability_block(
                default_implementation="",
                implementations=[{"id": "sample-impl", "default": False}],
            )
        ]
    )
    findings, _ = _run(catalogue)
    rules = _rules(findings)
    assert "R9-missing-field" in rules, [str(f) for f in findings]
    assert "R7-default-count" in rules, [str(f) for f in findings]


def test_planned_capability_without_default_implementation_is_allowed():
    catalogue = _catalogue(
        [
            _capability_block(
                availability="planned",
                omit=frozenset({"default_implementation"}),
                implementations=[{"id": "sample-impl", "default": False}],
            )
        ]
    )
    findings, _ = _run(catalogue)
    rules = _rules(findings)
    assert "R9-missing-field" not in rules, [str(f) for f in findings]
    assert "R5-default-not-found" not in rules, [str(f) for f in findings]
    assert "R8-default-contradiction" not in rules, [str(f) for f in findings]
    assert "R7-default-count" not in rules, [str(f) for f in findings]


# --- E: default implementation points to a nonexistent implementation -------


def test_default_implementation_pointing_nowhere_is_detected():
    catalogue = _catalogue([_capability_block(default_implementation="ghost-impl")])
    findings, _ = _run(catalogue)
    assert "R5-default-not-found" in _rules(findings), [str(f) for f in findings]


def test_default_implementation_belonging_to_another_capability_is_detected():
    catalogue = _catalogue(
        [
            _capability_block(
                cap_id="cap-one",
                default_implementation="only-in-cap-two",
                implementations=[{"id": "cap-one-impl", "default": True}],
            ),
            _capability_block(
                cap_id="cap-two",
                default_implementation="cap-two-impl",
                implementations=[{"id": "only-in-cap-two", "default": False}, {"id": "cap-two-impl", "default": True}],
            ),
        ]
    )
    findings, _ = _run(catalogue)
    assert "R6-default-wrong-capability" in _rules(findings), [str(f) for f in findings]


# --- F: default_implementation disagrees with default: true -----------------


def test_default_implementation_contradiction_is_detected():
    catalogue = _catalogue(
        [
            _capability_block(
                default_implementation="impl-a",
                implementations=[{"id": "impl-a", "default": False}, {"id": "impl-b", "default": True}],
            )
        ]
    )
    findings, _ = _run(catalogue)
    assert "R8-default-contradiction" in _rules(findings), [str(f) for f in findings]


# --- G: unsupported schema version -------------------------------------------


def test_unsupported_schema_version_is_detected():
    catalogue = _catalogue([_capability_block()], schema_version="99")
    findings, _ = _run(catalogue)
    assert "R10-schema-version" in _rules(findings), [str(f) for f in findings]


# --- H: operational skill implementation points to a missing skill package --


def test_missing_skill_package_for_approved_implementation_is_detected():
    catalogue = _catalogue(
        [
            _capability_block(
                default_implementation="orphan-impl",
                implementations=[
                    {
                        "id": "orphan-impl",
                        "source": ".cursor/skills/does-not-exist/",
                        "governance_status": "approved",
                        "default": True,
                    }
                ],
            )
        ]
    )
    findings, _ = _run(catalogue)  # empty skills dir -> "does-not-exist" is missing
    assert "R12-missing-skill-package" in _rules(findings), [str(f) for f in findings]


# --- I: onboarding metadata references unknown implementation ID ------------


def test_onboarding_reference_to_unknown_implementation_id_is_detected():
    catalogue = _catalogue([_capability_block()])
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        skills_dir = tmp / "skills"
        skill_dir = skills_dir / "sample-skill"
        skill_dir.mkdir(parents=True)
        (skill_dir / "onboarding.yaml").write_text(
            "\n".join(
                [
                    "schema_version: 1",
                    'component_version: "0.1.0"',
                    "owner: AI_Native_LC",
                    "component_status: approved",
                    'last_modified: "2026-08-22"',
                    "modified_by: SkillFoundry-maintainers",
                    'minimum_platform_version: "0.1.0"',
                    "visibility: user-facing",
                    "friendly_name: Sample skill",
                    "outcome: Do the sample thing.",
                    "include_in_onboarding: true",
                    "include_in_capability_discovery: true",
                    "catalogue_implementation_ids:",
                    "  - totally-unknown-implementation-id",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        (skill_dir / "SKILL.md").write_text("# Sample skill\n", encoding="utf-8")
        findings, _ = _run(catalogue, skills_dir=skills_dir)
    assert "R13-unknown-implementation-id" in _rules(findings), [str(f) for f in findings]


# --- Rule 14: duplicate catalogue_implementation_ids in one skill manifest --


def test_duplicate_onboarding_implementation_ids_in_one_manifest_is_detected():
    catalogue = _catalogue([_capability_block()])
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        skills_dir = tmp / "skills"
        skill_dir = skills_dir / "sample-skill"
        skill_dir.mkdir(parents=True)
        (skill_dir / "onboarding.yaml").write_text(
            "\n".join(
                [
                    "schema_version: 1",
                    'component_version: "0.1.0"',
                    "owner: AI_Native_LC",
                    "component_status: approved",
                    'last_modified: "2026-08-22"',
                    "modified_by: SkillFoundry-maintainers",
                    'minimum_platform_version: "0.1.0"',
                    "visibility: user-facing",
                    "friendly_name: Sample skill",
                    "outcome: Do the sample thing.",
                    "include_in_onboarding: true",
                    "include_in_capability_discovery: true",
                    "catalogue_implementation_ids:",
                    "  - sample-impl",
                    "  - sample-impl",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        (skill_dir / "SKILL.md").write_text("# Sample skill\n", encoding="utf-8")
        findings, _ = _run(catalogue, skills_dir=skills_dir)
    assert "R14-duplicate-onboarding-implementation-id" in _rules(findings), [str(f) for f in findings]


# --- Part B: full required-field validation ----------------------------------


def test_missing_required_capability_field_is_detected():
    catalogue = _catalogue([_capability_block(omit=frozenset({"project_context"}))])
    findings, _ = _run(catalogue)
    matches = [f for f in findings if f.rule == "R9-missing-field" and "'project_context'" in f.message]
    assert matches, [str(f) for f in findings]


def test_missing_required_implementation_field_is_detected():
    # _capability_block() has no per-implementation omit passthrough, so
    # construct the one capability block directly to drop "owner" from its
    # single implementation.
    catalogue = _catalogue(
        [
            "  - id: sample-capability\n"
            "    display_name: Sample capability\n"
            "    category: Deliverable Creation\n"
            "    description: >\n"
            "      A sample capability for validator testing.\n"
            '    example_requests:\n      - "Do the sample thing."\n'
            "    availability: available\n"
            '    version: "0.1.0"\n'
            "    owner: AI_Native_LC\n"
            '    last_modified: "2026-08-22"\n'
            "    modified_by: SkillFoundry-maintainers\n"
            '    minimum_platform_version: "0.1.0"\n'
            "    default_implementation: sample-impl\n"
            "    project_context: optional\n"
            "    input_types:\n      - text\n"
            "    output_types:\n      - text\n"
            "    implementations:\n"
            + _implementation_block({"id": "sample-impl", "default": True}, omit=frozenset({"owner"}))
            + "\n"
        ]
    )
    findings, _ = _run(catalogue)
    matches = [f for f in findings if f.rule == "R9-missing-field" and "'owner'" in f.message]
    assert matches, [str(f) for f in findings]


def test_recommended_false_is_accepted_as_present():
    catalogue = _catalogue(
        [_capability_block(implementations=[{"id": "sample-impl", "default": True, "recommended": False}])]
    )
    findings, _ = _run(catalogue)
    matches = [f for f in findings if f.rule == "R9-missing-field" and "'recommended'" in f.message]
    assert not matches, [str(f) for f in findings]


def test_default_false_is_accepted_as_present():
    catalogue = _catalogue(
        [
            _capability_block(
                default_implementation="impl-a",
                implementations=[{"id": "impl-a", "default": True}, {"id": "impl-b", "default": False}],
            )
        ]
    )
    findings, _ = _run(catalogue)
    matches = [f for f in findings if f.rule == "R9-missing-field" and "'default'" in f.message]
    assert not matches, [str(f) for f in findings]



# --- Governance metadata -----------------------------------------------------

def test_missing_capability_version_is_detected():
    catalogue = _catalogue([_capability_block(omit=frozenset({"version"}))])
    findings, _ = _run(catalogue)
    assert "R15-capability-governance" in _rules(findings), [str(f) for f in findings]


def test_invalid_capability_version_is_detected():
    catalogue = _catalogue([_capability_block()]).replace('version: "0.1.0"', 'version: "not-semver"', 1)
    findings, _ = _run(catalogue)
    matches = [f for f in findings if f.rule == "R15-capability-governance" and "invalid SemVer version" in f.message]
    assert matches, [str(f) for f in findings]


def _governed_skill_fixture(tmp: Path, *, component_status: str = "approved", component_version: str | None = "0.1.0") -> Path:
    skills_dir = tmp / "skills"
    skill_dir = skills_dir / "sample-skill"
    skill_dir.mkdir(parents=True)
    lines = ["schema_version: 1"]
    if component_version is not None:
        lines.append('component_version: "%s"' % component_version)
    lines.extend(
        [
            "owner: AI_Native_LC",
            "component_status: %s" % component_status,
            'last_modified: "2026-08-22"',
            "modified_by: SkillFoundry-maintainers",
            'minimum_platform_version: "0.1.0"',
            "visibility: user-facing",
            "friendly_name: Sample skill",
            "outcome: Do the sample thing.",
            "include_in_onboarding: true",
            "include_in_capability_discovery: true",
            "catalogue_implementation_ids:",
            "  - sample-impl",
            "",
        ]
    )
    (skill_dir / "onboarding.yaml").write_text("\n".join(lines), encoding="utf-8")
    (skill_dir / "SKILL.md").write_text("# Sample skill\n", encoding="utf-8")
    return skills_dir


def test_missing_skill_component_version_is_detected():
    catalogue = _catalogue([_capability_block()])
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        findings, _ = _run(catalogue, skills_dir=_governed_skill_fixture(tmp, component_version=None))
    matches = [f for f in findings if f.rule == "R16-skill-governance" and "component_version" in f.message]
    assert matches, [str(f) for f in findings]


def test_skill_component_status_conflict_is_detected():
    catalogue = _catalogue([_capability_block()])
    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        findings, _ = _run(catalogue, skills_dir=_governed_skill_fixture(tmp, component_status="planned"))
    matches = [f for f in findings if f.rule == "R16-skill-governance" and "conflicts" in f.message]
    assert matches, [str(f) for f in findings]

def main() -> int:
    tests = [
        test_valid_catalogue_has_no_findings,
        test_shared_implementation_id_across_capabilities_is_allowed,
        test_duplicate_capability_id_is_detected,
        test_duplicate_implementation_id_with_different_source_is_detected,
        test_missing_default_implementation_is_detected,
        test_planned_capability_without_default_implementation_is_allowed,
        test_default_implementation_pointing_nowhere_is_detected,
        test_default_implementation_belonging_to_another_capability_is_detected,
        test_default_implementation_contradiction_is_detected,
        test_unsupported_schema_version_is_detected,
        test_missing_skill_package_for_approved_implementation_is_detected,
        test_onboarding_reference_to_unknown_implementation_id_is_detected,
        test_duplicate_onboarding_implementation_ids_in_one_manifest_is_detected,
        test_missing_required_capability_field_is_detected,
        test_missing_required_implementation_field_is_detected,
        test_recommended_false_is_accepted_as_present,
        test_default_false_is_accepted_as_present,
        test_missing_capability_version_is_detected,
        test_invalid_capability_version_is_detected,
        test_missing_skill_component_version_is_detected,
        test_skill_component_status_conflict_is_detected,
    ]
    failed = 0
    for test in tests:
        name = test.__name__
        try:
            test()
            print("PASS %s" % name)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL %s: %s" % (name, exc))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
