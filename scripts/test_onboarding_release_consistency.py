#!/usr/bin/env python3
"""Regression tests for release/onboarding source consistency semantics."""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SYNC_SCRIPT = ROOT / "scripts/onboarding_sync.py"


def load_sync_module():
    spec = importlib.util.spec_from_file_location("onboarding_sync_release_test", SYNC_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class ReleaseOnboardingConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.mod = load_sync_module()
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.manifest = self.root / "skillfoundry.manifest.json"
        self.slide_manifest = self.root / "capability-slide-manifest.yaml"
        self.catalogue = self.root / "capabilities.yaml"
        self.items = self.root / "capability-slide-items.json"
        self.deck = self.root / "deck-onboarding.json"
        self.ppt_md = self.root / "ONBOARDING_PPT.md"
        self.slide_manifest.write_text("slides: stable\n", encoding="utf-8")
        self.catalogue.write_text("capabilities: stable\n", encoding="utf-8")
        self.items.write_text(json.dumps({"items": [{"id": "a"}]}) + "\n", encoding="utf-8")
        self.deck.write_text(json.dumps({"runtime": ["cursor"]}) + "\n", encoding="utf-8")
        self.ppt_md.write_text("stable\n", encoding="utf-8")
        self.mod.PLATFORM_MANIFEST = self.manifest
        self.mod.CAPABILITY_SLIDE_MANIFEST = self.slide_manifest
        self.mod.CATALOGUE = self.catalogue
        self.mod.CAPABILITY_SLIDE_ITEMS = self.items
        self.mod.DECK_ONBOARDING = self.deck
        self.mod.ONBOARDING_PPT_MD = self.ppt_md

    def tearDown(self):
        self.temp.cleanup()

    def write_manifest(self, version: str, surfaces: list[str]) -> None:
        self.manifest.write_text(
            json.dumps(
                {
                    "platform_version": version,
                    "release_id": "release-" + version,
                    "documented_runtime_surfaces": surfaces,
                }
            )
            + "\n",
            encoding="utf-8",
        )

    def test_version_only_release_change_does_not_stale_onboarding_fingerprint(self):
        self.write_manifest("0.6.0", ["cursor"])
        before = self.mod.fingerprint_capability_sources()
        self.write_manifest("0.7.1", ["cursor"])
        after = self.mod.fingerprint_capability_sources()
        self.assertEqual(before, after)

    def test_runtime_surface_change_does_stale_onboarding_fingerprint(self):
        self.write_manifest("0.7.1", ["cursor"])
        before = self.mod.fingerprint_capability_sources()
        self.write_manifest("0.7.1", ["cursor", "github-copilot"])
        after = self.mod.fingerprint_capability_sources()
        self.assertNotEqual(before, after)

    def test_stale_sync_state_does_not_block_when_rendered_outputs_are_current(self):
        self.write_manifest("0.7.1", ["cursor"])
        items = [{"slide_key": "a"}]
        previous = {
            "capability_slide": {
                "items_hash": "old-hash",
                "slide_keys": ["a"],
                "sources_fingerprint": "legacy-full-manifest-hash",
            }
        }
        with mock.patch.object(self.mod, "resolve_capability_slide_items", return_value=items), \
             mock.patch.object(self.mod, "compare_capability_slide_state", return_value=("current", [])), \
             mock.patch.object(self.mod, "onboarding_generated_outputs_current", return_value=(True, [])), \
             mock.patch.object(self.mod, "hash_capability_slide_items", return_value="new-hash"):
            messages, changed, _hash, _items, refresh = self.mod.sync_capability_slide(
                [], previous, apply=False, skill_changes=[]
            )
        self.assertFalse(changed)
        self.assertTrue(refresh)
        self.assertTrue(any("rendered source artifacts are current" in msg for msg in messages))

    def test_check_only_ignores_metadata_refresh_but_not_output_drift(self):
        with mock.patch.object(self.mod, "scan_skills", return_value=[]), \
             mock.patch.object(self.mod, "parse_catalogue_implementation_ids", return_value={}), \
             mock.patch.object(self.mod, "validate_skills", return_value=[]), \
             mock.patch.object(self.mod, "ensure_start_here_is_canonical", return_value=None), \
             mock.patch.object(self.mod, "load_sync_state", return_value={}), \
             mock.patch.object(self.mod, "detect_skill_changes", return_value=[]), \
             mock.patch.object(self.mod, "sync_documents", return_value=([], False)), \
             mock.patch.object(self.mod, "sync_capability_slide", return_value=(["current"], False, "h", [], True)), \
             mock.patch.object(self.mod, "sync_backup_capability_slides", return_value=(["current"], False, "b", True)):
            self.assertEqual(self.mod.run_sync(apply=False, check_only=True), 0)
        with mock.patch.object(self.mod, "scan_skills", return_value=[]), \
             mock.patch.object(self.mod, "parse_catalogue_implementation_ids", return_value={}), \
             mock.patch.object(self.mod, "validate_skills", return_value=[]), \
             mock.patch.object(self.mod, "ensure_start_here_is_canonical", return_value=None), \
             mock.patch.object(self.mod, "load_sync_state", return_value={}), \
             mock.patch.object(self.mod, "detect_skill_changes", return_value=[]), \
             mock.patch.object(self.mod, "sync_documents", return_value=([], False)), \
             mock.patch.object(self.mod, "sync_capability_slide", return_value=(["update"], True, "h", [], True)), \
             mock.patch.object(self.mod, "sync_backup_capability_slides", return_value=(["current"], False, "b", False)):
            self.assertEqual(self.mod.run_sync(apply=False, check_only=True), 1)

    def test_generated_output_check_tracks_rendered_runtime_facts(self):
        self.write_manifest("0.7.1", ["cursor"])
        items = [{"id": "a"}]

        def apply_runtime(deck):
            deck["runtime"] = self.mod.load_platform_runtime_surfaces()

        with mock.patch.object(self.mod, "build_capability_slide_objects", return_value=[]), \
             mock.patch.object(self.mod, "upsert_capability_slides_in_deck", side_effect=lambda deck, slides: deck), \
             mock.patch.object(self.mod, "apply_deck_visual_standards", side_effect=apply_runtime), \
             mock.patch.object(self.mod, "update_deck_footers", return_value=None), \
             mock.patch.object(self.mod, "sync_onboarding_ppt_md", return_value=False):
            current, issues = self.mod.onboarding_generated_outputs_current(items)
            self.assertTrue(current, issues)
            self.write_manifest("0.7.1", ["cursor", "github-copilot"])
            current, issues = self.mod.onboarding_generated_outputs_current(items)
            self.assertFalse(current)
            self.assertTrue(any("deck-onboarding.json" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
