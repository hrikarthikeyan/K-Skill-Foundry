#!/usr/bin/env python3
"""CCI trigger-boundary regression checks from integration pack TRIGGER_TESTS.md.

Run: python3 scripts/test_cci_trigger_boundaries.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".cursor/skills/customer-context-intelligence/SKILL.md"
CATALOGUE = ROOT / "skill-foundry-central/catalog/capabilities.yaml"
TRIGGER_DOC = (
    ROOT
    / ".cursor/skills/customer-context-intelligence/references/trigger-boundary-contract.md"
)

def load_sync_module():
    script = ROOT / "scripts/onboarding_sync.py"
    spec = importlib.util.spec_from_file_location("onboarding_sync", script)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_skill_package_present():
    assert SKILL.is_file(), "promoted skill missing: %s" % SKILL
    text = SKILL.read_text(encoding="utf-8")
    assert "customer-context-intelligence" in text
    assert "evidence" in text.lower()
    assert "init_project.py" not in text

    skill_roots = {
        "cursor": ROOT / ".cursor/skills/customer-context-intelligence",
        "agents": ROOT / ".agents/skills/customer-context-intelligence",
    }
    expected_scripts = {"source_verifier.py", "test_source_verifier.py"}
    forbidden_script_patterns = (
        "import requests",
        "import httpx",
        "import socket",
        "urllib.request",
        "import openai",
        "from openai",
        "import anthropic",
        "from anthropic",
        "verify=false",
        "api_key",
    )

    for surface, skill_root in skill_roots.items():
        assert skill_root.is_dir(), "%s CCI skill missing: %s" % (surface, skill_root)
        assert (skill_root / "references/skill-boundaries.md").is_file()
        assert (skill_root / "references/source-verification-gate.md").is_file()

        scripts = skill_root / "scripts"
        assert scripts.is_dir(), "%s CCI scripts directory missing" % surface
        script_files = {path.name for path in scripts.iterdir() if path.is_file()}
        assert script_files == expected_scripts, (
            "%s CCI scripts differ from the approved allowlist: %s"
            % (surface, sorted(script_files))
        )
        production_script = scripts / "source_verifier.py"
        script_text = production_script.read_text(encoding="utf-8").lower()
        for pattern in forbidden_script_patterns:
            assert pattern not in script_text, (
                "%s CCI source_verifier.py contains forbidden pattern %r"
                % (surface, pattern)
            )

    cursor_root = skill_roots["cursor"]
    agents_root = skill_roots["agents"]
    for relative_path in (
        "references/source-verification-gate.md",
        "scripts/source_verifier.py",
        "scripts/test_source_verifier.py",
    ):
        assert (cursor_root / relative_path).read_bytes() == (
            agents_root / relative_path
        ).read_bytes(), "CCI surfaces differ: %s" % relative_path

    agents_skill = (agents_root / "SKILL.md").read_text(encoding="utf-8")
    assert "Codex / SkillFoundry" in agents_skill
    assert "Cursor / SkillFoundry" not in agents_skill


def test_cci_registered_in_catalogue():
    text = CATALOGUE.read_text(encoding="utf-8")
    assert "id: cci-skill" in text
    for cap_id in (
        "evidence-governance",
        "progressive-research",
        "opportunity-reframing",
        "current-state-assessment",
    ):
        assert "  - id: %s" % cap_id in text
    for cap_id in (
        "customer-research",
        "discovery-preparation",
        "transcript-analysis",
        "evidence-synthesis",
        "stakeholder-analysis",
        "requirements-analysis",
        "root-cause-analysis",
        "opportunity-shaping",
        "decision-support",
        "engagement-context-management",
    ):
        start = text.find("  - id: %s\n" % cap_id)
        assert start >= 0, "missing linked capability %s" % cap_id
        block_end = text.find("\n  - id: ", start + 10)
        block = text[start:block_end if block_end >= 0 else len(text)]
        assert "cci-skill" in block, "%s missing cci-skill implementation" % cap_id
        assert "default: true" in block
        assert block.count("id: cci-skill") >= 1
        # cci must not be default on linked existing capabilities
        lines = block.splitlines()
        for index, line in enumerate(lines):
            if line.strip() == "- id: cci-skill":
                tail = "\n".join(lines[index : index + 12])
                assert "default: false" in tail, "%s cci-skill must stay non-default" % cap_id


def test_cci_onboarding_metadata():
    mod = load_sync_module()
    records = mod.scan_skills()
    cci = next(r for r in records if r.skill_id == "customer-context-intelligence")
    assert cci.visibility == "user-facing"
    assert "cci-skill" in cci.catalogue_implementation_ids


def test_trigger_doc_present():
    assert TRIGGER_DOC.is_file(), "governed CCI trigger contract missing"
    text = TRIGGER_DOC.read_text(encoding="utf-8")
    for heading in (
        "Should route to Customer Context Intelligence",
        "Should normally remain with AI-Native Lead Consultant",
        "Should route to Brand Presentation",
        "Should route to SkillFoundry core continuity",
        "Ambiguous / composition cases",
    ):
        assert heading in text, "trigger contract missing section: %s" % heading


def main() -> int:
    tests = [
        test_skill_package_present,
        test_cci_registered_in_catalogue,
        test_cci_onboarding_metadata,
        test_trigger_doc_present,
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
