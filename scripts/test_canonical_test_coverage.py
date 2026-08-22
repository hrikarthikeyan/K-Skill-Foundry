#!/usr/bin/env python3
"""Fail closed when a governed root regression test is outside central validation."""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "skill-foundry-central/tests/validation/run_validation.py"


def load_runner():
    spec = importlib.util.spec_from_file_location("skillfoundry_run_validation", RUNNER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def discovered_root_tests() -> set[str]:
    return {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "scripts").glob("test_*.py")
        if path.is_file()
    }


def configured_root_tests() -> set[str]:
    runner = load_runner()
    return {
        rel
        for rel, _args in runner.GLOBAL_CHECK_SPECS
        if rel.startswith("scripts/test_") and rel.endswith(".py")
    }


class CanonicalTestCoverageTests(unittest.TestCase):
    def test_every_governed_root_test_is_canonical(self):
        discovered = discovered_root_tests()
        configured = configured_root_tests()
        missing = sorted(discovered - configured)
        self.assertFalse(
            missing,
            "governed regression test(s) are outside canonical central validation: %s"
            % ", ".join(missing),
        )

    def test_canonical_test_entries_exist(self):
        configured = configured_root_tests()
        missing = sorted(rel for rel in configured if not (ROOT / rel).is_file())
        self.assertFalse(
            missing,
            "canonical regression test entry points are missing: %s" % ", ".join(missing),
        )


if __name__ == "__main__":
    unittest.main()
