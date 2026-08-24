"""Executable compatibility proof against the immutable v0.7.5 context contract."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
CONTEXT_MANAGER = REPO / "scripts" / "sf_context_manager.py"
PID = "sfp-12345678-1234-1234-1234-1234567890ab"


class V075CompatibilityTests(unittest.TestCase):
    def test_candidate_project_identity_is_accepted_by_live_v075_context_manager(self):
        envelope = {
            "schema_version": 1,
            "project_id": PID,
            "source_type": "meeting",
            "source_system": "Microsoft Teams",
            "source_id": "assurance-fixture-001",
            "occurred_at": "2026-08-23T09:00:00+02:00",
            "captured_at": "2026-08-23T09:01:00+02:00",
            "captured_by": "wp-a-candidate-compatibility-test",
            "title": "Candidate compatibility fixture",
            "summary": "No customer content.",
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "envelope.json"
            path.write_text(json.dumps(envelope), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(CONTEXT_MANAGER), "validate", str(path)],
                cwd=REPO, text=True, capture_output=True, check=False,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(PID, result.stdout)


if __name__ == "__main__":
    unittest.main()
