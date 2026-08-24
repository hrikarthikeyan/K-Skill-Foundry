#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts/sf_retention_audit.py"


def load_module():
    spec = importlib.util.spec_from_file_location("sf_retention_audit_tested", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RetentionAuditTests(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "skill-foundry-central/policies").mkdir(parents=True)
        (self.root / "governance").mkdir(parents=True)
        (self.root / "skill-foundry-central/tests/validation/history").mkdir(parents=True)
        (self.root / self.mod.POLICY_REL).write_text("policy\n", encoding="utf-8")
        (self.root / self.mod.OPEN_ITEMS_REL).write_text("open items\n", encoding="utf-8")
        (self.root / ".gitignore").write_text(self.mod.managed_ignore_block() + "\n", encoding="utf-8")
        run_id = "20260823T000000000000Z-test"
        record = {"validation_run_id": run_id, "overall_status": "PASS"}
        (self.root / self.mod.LAST_VALIDATION_REL).write_text(json.dumps(record), encoding="utf-8")
        (self.root / self.mod.HISTORY_DIR_REL / f"{run_id}.json").write_text(json.dumps(record), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_expected_classifications(self):
        cases = {
            "skill-foundry-central/tests/validation/history/x.json": "VALIDATION_HISTORY",
            "skill-foundry-intake/inbox/x.pyz": "PACKAGE_ARCHIVE",
            "sessions/archive/2026/x.md": "SESSION_ARCHIVE",
            "governance/reviews/x.md": "GOVERNANCE_EVIDENCE",
            "skill-foundry-intake/candidates/x/a.md": "CANDIDATE_OR_QUARANTINE",
            "LATEST_HANDOFF.md": "PROJECT_CONTINUITY",
            "skill-foundry-central/tests/validation/LAST_VALIDATION.json": "CURRENT_VALIDATION_POINTER",
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(self.mod.classify_path(path).retention_class, expected)

    def test_check_passes_for_consistent_fixture(self):
        errors, _warnings = self.mod.run_check(self.root)
        self.assertEqual(errors, [])

    def test_check_fails_when_managed_ignore_block_missing(self):
        (self.root / ".gitignore").write_text("*.tmp\n", encoding="utf-8")
        errors, _warnings = self.mod.run_check(self.root)
        self.assertTrue(any("ignore block" in item for item in errors))

    def test_check_fails_when_last_validation_history_is_missing(self):
        for path in (self.root / self.mod.HISTORY_DIR_REL).glob("*.json"):
            path.unlink()
        errors, _warnings = self.mod.run_check(self.root)
        self.assertTrue(any("history record missing" in item for item in _warnings))

    def test_ignore_block_is_stable(self):
        block = self.mod.managed_ignore_block()
        self.assertIn(self.mod.MANAGED_IGNORE_MARKER, block)
        self.assertIn(self.mod.MANAGED_IGNORE_END, block)
        for pattern in self.mod.MANAGED_IGNORE_PATTERNS:
            self.assertIn(pattern, block)


if __name__ == "__main__":
    unittest.main()
