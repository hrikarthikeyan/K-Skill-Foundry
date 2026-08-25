#!/usr/bin/env python3
"""Regression for the v0.8.0 installed-but-inactive A+C+B configuration."""
from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "skill-foundry-central/registry/experimental-runtime-activation.json"


class ExperimentalActivationTests(unittest.TestCase):
    def test_all_promoted_components_are_experimental_and_off(self) -> None:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        self.assertEqual(data["platform_version"], "0.8.0")
        expected = {
            "assurance-fabric",
            "work-intelligence",
            "obsidian-trusted-workbench",
            "task-cockpit-owner-pilot",
        }
        self.assertEqual(set(data["components"]), expected)
        for component in data["components"].values():
            self.assertEqual(component["governance_status"], "experimental")
            self.assertFalse(component["recommended"])
            self.assertFalse(component["default"])
            self.assertFalse(component["operational_activation"])

    def test_no_operational_connector_or_trust_is_configured(self) -> None:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))["components"]
        self.assertEqual(data["assurance-fabric"]["evaluator_registry"], "not-configured")
        self.assertFalse(data["work-intelligence"]["m365_ingestion"])
        self.assertFalse(data["work-intelligence"]["automatic_project_creation"])
        self.assertFalse(data["work-intelligence"]["automatic_work_intake_routing"])
        self.assertFalse(data["obsidian-trusted-workbench"]["community_plugins"])
        self.assertFalse(data["task-cockpit-owner-pilot"]["outlook_graph"])
        self.assertFalse(data["task-cockpit-owner-pilot"]["owner_progress_watcher"])
        self.assertEqual(data["task-cockpit-owner-pilot"]["live_connection"], "not-configured")


if __name__ == "__main__":
    unittest.main()
