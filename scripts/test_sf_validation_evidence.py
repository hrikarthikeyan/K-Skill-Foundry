#!/usr/bin/env python3
"""Regression tests for fingerprint-bound SkillFoundry validation evidence."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "sf_validation_evidence.py"
spec = importlib.util.spec_from_file_location("sf_validation_evidence", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class EvaluateRecordTests(unittest.TestCase):
    def _record(self, **overrides):
        record = {
            "schema_version": 2,
            "validated_at_utc": "2026-08-22T15:30:00Z",
            "validation_run_id": "run-1",
            "overall_status": "PASS",
            "fingerprint_schema_version": 1,
            "repository_fingerprint_sha256": "a" * 64,
            "governed_file_count": 7,
        }
        record.update(overrides)
        return record

    def test_matching_pass_record_is_accepted(self):
        verdict = mod.evaluate_record(
            self._record(),
            current_fingerprint="a" * 64,
            current_file_count=7,
            current_fingerprint_errors=[],
            expected_fingerprint_schema=1,
        )
        self.assertEqual(verdict["status"], "PASS")
        self.assertEqual(verdict["reason"], "ok")
        self.assertIs(verdict["human_approval_required"], True)

    def test_changed_fingerprint_is_stale(self):
        verdict = mod.evaluate_record(
            self._record(),
            current_fingerprint="b" * 64,
            current_file_count=7,
            current_fingerprint_errors=[],
            expected_fingerprint_schema=1,
        )
        self.assertEqual(verdict["status"], "FAIL")
        self.assertEqual(verdict["reason"], "stale-validation-record")

    def test_legacy_record_without_binding_is_rejected(self):
        verdict = mod.evaluate_record(
            {"schema_version": 1, "overall_status": "PASS"},
            current_fingerprint="a" * 64,
            current_file_count=7,
            current_fingerprint_errors=[],
            expected_fingerprint_schema=1,
        )
        self.assertEqual(verdict["status"], "FAIL")
        self.assertEqual(verdict["reason"], "legacy-or-unbound-validation-record")

    def test_failed_validation_record_is_rejected(self):
        verdict = mod.evaluate_record(
            self._record(overall_status="FAIL"),
            current_fingerprint="a" * 64,
            current_file_count=7,
            current_fingerprint_errors=[],
            expected_fingerprint_schema=1,
        )
        self.assertEqual(verdict["status"], "FAIL")
        self.assertEqual(verdict["reason"], "validation-record-not-pass")


class CliFreshnessTests(unittest.TestCase):
    def _seed_repo(self, root: Path) -> None:
        source_runner = Path(__file__).resolve().parents[1] / "skill-foundry-central/tests/validation/run_validation.py"
        target_runner = root / mod.RUNNER_REL
        target_runner.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_runner, target_runner)
        (root / "scripts").mkdir(parents=True, exist_ok=True)
        (root / "scripts" / "sample.py").write_text("VALUE = 1\n", encoding="utf-8")

    def _write_matching_record(self, root: Path) -> Path:
        runner = mod.load_runner_module(root)
        fingerprint, count, errors = runner.compute_repository_fingerprint(root)
        self.assertFalse(errors)
        record = {
            "schema_version": 2,
            "validated_at_utc": "2026-08-22T15:30:00Z",
            "validation_run_id": "cli-test-run",
            "overall_status": "PASS",
            "fingerprint_schema_version": runner.FINGERPRINT_SCHEMA_VERSION,
            "repository_fingerprint_sha256": fingerprint,
            "governed_file_count": count,
        }
        record_path = root / mod.DEFAULT_RECORD_REL
        record_path.parent.mkdir(parents=True, exist_ok=True)
        record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        return record_path

    def test_cli_passes_then_fails_after_governed_edit(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._seed_repo(root)
            self._write_matching_record(root)
            first = subprocess.run(
                [sys.executable, str(SCRIPT), "check", "--repo-root", str(root)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            self.assertEqual(json.loads(first.stdout)["status"], "PASS")

            (root / "scripts" / "sample.py").write_text("VALUE = 2\n", encoding="utf-8")
            second = subprocess.run(
                [sys.executable, str(SCRIPT), "check", "--repo-root", str(root)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(second.returncode, 1, second.stdout + second.stderr)
            payload = json.loads(second.stdout)
            self.assertEqual(payload["status"], "FAIL")
            self.assertEqual(payload["reason"], "stale-validation-record")


if __name__ == "__main__":
    unittest.main()
