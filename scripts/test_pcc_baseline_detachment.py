#!/usr/bin/env python3
"""Fail closed if the blocked PCC candidate contaminates canonical SkillFoundry surfaces."""
from __future__ import annotations

import hashlib
import json
import subprocess
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATE = ROOT / "skill-foundry-intake/candidates/personalized-consulting-companion-v0.1.1"
QUARANTINE = CANDIDATE / "quarantine/runtime-detached-v0.7.3"
DETACH_MANIFEST = QUARANTINE / "DETACHMENT_MANIFEST.json"

CAPABILITY_IDS = {
    "consultant-profile-personalization",
    "personalized-workspace",
    "next-best-action-recommendations",
    "learning-and-continuous-growth",
    "engagement-knowledge-navigation",
    "reusable-knowledge-extraction",
}
SHARED_FILES = (
    ".cursor/skills/README.md",
    ".github/copilot-instructions.md",
    "AGENTS.md",
    "CLAUDE.md",
    "docs/AI_WORK_CONTINUITY.md",
    "docs/PLATFORM_CONTEXT.md",
    "docs/SKILLFOUNDRY_ARCHITECTURE.md",
    "docs/WORK_AREA.md",
)
CANONICAL_PCC_PATHS = (
    ".cursor/skills/personalized-consulting-companion",
    ".github/instructions/personalized-companion.instructions.md",
    ".github/workflows/personalized-companion.yml",
    "docs/PERSONALIZED_COMPANION.md",
    "scripts/activate-personalized-companion",
    "scripts/activate-personalized-companion.ps1",
    "scripts/activate_personalized_companion.py",
    "scripts/sf-companion",
    "scripts/sf-companion.ps1",
    "skill-foundry-central/components/knowledge/personalized-companion",
    "skill-foundry-central/policies/PERSONALIZATION_KNOWLEDGE_POLICY.md",
)
REQUIRED_CANDIDATE_EVIDENCE = (
    "candidate-manifest.yaml",
    "OWNER_AUTHORIZATION.md",
    "SOURCE_INVENTORY.md",
    "UPGRADE_OPEN_TOPICS.md",
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


class PersonalizedCompanionBaselineDetachmentTests(unittest.TestCase):
    def test_candidate_governance_evidence_is_retained(self):
        if not CANDIDATE.is_dir():
            proc = subprocess.run(
                ["git", "ls-files", "--error-unmatch", str(CANDIDATE / "candidate-manifest.yaml")],
                cwd=ROOT,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            if proc.returncode != 0:
                self.skipTest("PCC candidate evidence is not tracked in this repository snapshot")
        for rel in REQUIRED_CANDIDATE_EVIDENCE:
            self.assertTrue((CANDIDATE / rel).is_file(), f"missing candidate evidence: {rel}")
        review = ROOT / "governance/reviews/2026-08-19-personalized-consulting-companion-v0.1.1-review.md"
        self.assertTrue(review.is_file(), "missing blocked PCC governance review")
        text = review.read_text(encoding="utf-8", errors="replace")
        self.assertRegex(text, re.compile(r"\bBLOCK(?:ED)?\b", re.I))

    def test_canonical_pcc_paths_are_absent(self):
        present = [rel for rel in CANONICAL_PCC_PATHS if (ROOT / rel).exists() or (ROOT / rel).is_symlink()]
        self.assertFalse(present, "blocked PCC path(s) remain canonical: " + ", ".join(present))

    def test_shared_runtime_marker_blocks_are_absent(self):
        contaminated = []
        for rel in SHARED_FILES:
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"missing shared platform file: {rel}")
            text = path.read_text(encoding="utf-8", errors="replace")
            if "sf-patch:personalized-companion:" in text:
                contaminated.append(rel)
        self.assertFalse(contaminated, "PCC marker block remains in: " + ", ".join(contaminated))

    def test_companion_capabilities_are_not_registered(self):
        text = (ROOT / "skill-foundry-central/catalog/capabilities.yaml").read_text(encoding="utf-8")
        remaining = sorted(cid for cid in CAPABILITY_IDS if re.search(rf"(?m)^\s*- id:\s*{re.escape(cid)}\s*$", text))
        self.assertFalse(remaining, "blocked PCC capabilities remain registered: " + ", ".join(remaining))
        self.assertNotIn("sf-patch:personalized-companion-capabilities", text)

    def test_companion_skill_is_not_registered_for_validation(self):
        path = ROOT / "skill-foundry-central/tests/validation/validation_catalogue.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        known = data.get("known_skills", {})
        self.assertNotIn("personalized-consulting-companion", known)
        self.assertNotIn("personalized-consulting-companion", json.dumps(data, sort_keys=True))

    def test_quarantine_snapshot_integrity(self):
        if not CANDIDATE.is_dir():
            proc = subprocess.run(
                ["git", "ls-files", "--error-unmatch", str(DETACH_MANIFEST)],
                cwd=ROOT,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            if proc.returncode != 0:
                self.skipTest("PCC quarantine detachment manifest is not tracked in this repository snapshot")
        self.assertTrue(DETACH_MANIFEST.is_file(), "missing PCC quarantine detachment manifest")
        data = json.loads(DETACH_MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(data.get("status"), "blocked-pending-provenance-rights")
        self.assertEqual(data.get("source_platform_version"), "0.7.2")
        self.assertEqual(data.get("target_platform_version"), "0.7.3")
        entries = data.get("snapshot_files")
        self.assertIsInstance(entries, list)
        self.assertGreater(len(entries), 0)
        integration_entries = data.get("integration_sections")
        self.assertIsInstance(integration_entries, list)
        self.assertGreater(len(integration_entries), 0)
        for entry in [*entries, *integration_entries]:
            snapshot_rel = entry["snapshot_path"]
            path = QUARANTINE / snapshot_rel
            self.assertTrue(path.is_file(), f"missing quarantined evidence file: {snapshot_rel}")
            self.assertEqual(sha256(path), entry["sha256"], f"quarantine hash mismatch: {snapshot_rel}")
            if "source_sha256" in entry:
                self.assertEqual(entry["source_sha256"], entry["sha256"], f"source/copy hash mismatch recorded: {snapshot_rel}")

    def test_managed_agent_codex_mirrors_have_no_companion_path(self):
        contaminated = []
        for rel_root in (".agents", ".codex"):
            base = ROOT / rel_root
            if not base.is_dir():
                continue
            for path in base.rglob("*"):
                name = path.name.lower()
                if "personalized-consulting-companion" in name or "personalized-companion" in name:
                    contaminated.append(path.relative_to(ROOT).as_posix())
        self.assertFalse(contaminated, "PCC material unexpectedly present in managed mirror(s): " + ", ".join(contaminated))


if __name__ == "__main__":
    unittest.main()
