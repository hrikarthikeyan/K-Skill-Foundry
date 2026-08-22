#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import sf_version as sv


def valid_manifest() -> dict:
    return {
        "schema_version": 1,
        "product": "SkillFoundry",
        "version_scheme": "independent-semver",
        "platform_version": "0.1.0",
        "release_id": "foundation-2026-08-22",
        "release_date": "2026-08-22",
        "status": "pilot",
        "authority": {
            "managed_by": "Autodesk AI Native Consulting",
            "canonical_path": sv.MANIFEST_REL.as_posix(),
        },
        "compatibility_contracts": {
            "component_release_schema": 1,
            "component_state_schema": 1,
        },
        "documented_runtime_surfaces": ["cursor", "claude-code", "chatgpt"],
        "notes": ["test"],
    }


class VersionManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.path = self.root / sv.MANIFEST_REL
        self.path.parent.mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, data) -> None:
        self.path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def test_valid_manifest_loads_and_summarises(self) -> None:
        self.write(valid_manifest())
        data = sv.load_manifest(self.root)
        self.assertEqual(data["platform_version"], "0.1.0")
        self.assertIn("SkillFoundry platform 0.1.0", sv.summary(data))

    def test_missing_manifest_fails(self) -> None:
        with self.assertRaises(sv.VersionManifestError):
            sv.load_manifest(self.root)

    def test_malformed_json_fails(self) -> None:
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(sv.VersionManifestError):
            sv.load_manifest(self.root)

    def test_invalid_semver_fails(self) -> None:
        data = valid_manifest()
        data["platform_version"] = "v1.2"
        self.write(data)
        with self.assertRaises(sv.VersionManifestError):
            sv.load_manifest(self.root)

    def test_invalid_status_fails(self) -> None:
        data = valid_manifest()
        data["status"] = "production-ish"
        self.write(data)
        with self.assertRaises(sv.VersionManifestError):
            sv.load_manifest(self.root)

    def test_wrong_canonical_path_fails(self) -> None:
        data = valid_manifest()
        data["authority"]["canonical_path"] = "VERSION.json"
        self.write(data)
        with self.assertRaises(sv.VersionManifestError):
            sv.load_manifest(self.root)

    def test_contract_schema_must_be_positive_integer(self) -> None:
        data = valid_manifest()
        data["compatibility_contracts"]["component_state_schema"] = 0
        self.write(data)
        with self.assertRaises(sv.VersionManifestError):
            sv.load_manifest(self.root)

    def test_duplicate_runtime_surface_fails(self) -> None:
        data = valid_manifest()
        data["documented_runtime_surfaces"] = ["cursor", "cursor"]
        self.write(data)
        with self.assertRaises(sv.VersionManifestError):
            sv.load_manifest(self.root)

    def test_cli_check_and_json(self) -> None:
        self.write(valid_manifest())
        script = Path(sv.__file__).resolve()
        check = subprocess.run(
            [sys.executable, str(script), "check", "--repo-root", str(self.root)],
            text=True,
            capture_output=True,
        )
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("PASS:", check.stdout)
        raw = subprocess.run(
            [sys.executable, str(script), "show", "--repo-root", str(self.root), "--json"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(raw.returncode, 0, raw.stderr)
        parsed = json.loads(raw.stdout)
        self.assertEqual(parsed["status"], "PASS")
        self.assertEqual(parsed["manifest"]["platform_version"], "0.1.0")


if __name__ == "__main__":
    unittest.main(verbosity=2)
