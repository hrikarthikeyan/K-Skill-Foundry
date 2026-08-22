#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_guard():
    path = ROOT / "scripts/sf_docs_guard.py"
    spec = importlib.util.spec_from_file_location("sf_docs_guard_test", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DocsGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.guard = load_guard()

    def test_live_repository_snapshot_passes(self) -> None:
        result = self.guard.run_checks(ROOT)
        self.assertEqual(result["status"], "PASS", result["failures"])

    def test_completed_restraint_cannot_be_called_unimplemented(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "governance").mkdir()
            (root / "governance/ENGINEERING_RESTRAINT_REGISTER.md").write_text(
                "## REG-003: Thing\n\n- **Status:** completed\n", encoding="utf-8"
            )
            (root / "PROJECT_STATUS.md").write_text(
                "REG-003 remains unimplemented.\n", encoding="utf-8"
            )
            issues = self.guard.check_project_status_against_register(root)
            self.assertTrue(any("REG-003" in item for item in issues), issues)

    def _copy_runtime_fixture(self, root: Path) -> None:
        for rel in (
            "scripts",
            "docs",
            ".github",
            ".cursor/rules",
            "skill-foundry-central/releases",
            "skill-foundry-central/catalog",
        ):
            src = ROOT / rel
            dst = root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(src, dst)
        shutil.copy2(ROOT / "CLAUDE.md", root / "CLAUDE.md")
        shutil.copy2(ROOT / "START_HERE.md", root / "START_HERE.md")

    def test_github_copilot_parity_gap_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_runtime_fixture(root)
            p = root / ".github/copilot-instructions.md"
            text = p.read_text(encoding="utf-8")
            text = text.replace("project_state_digest", "project-state-digest")
            p.write_text(text, encoding="utf-8")
            issues = self.guard.check_runtime_surface_parity(root)
            self.assertTrue(any("copilot-instructions" in item for item in issues), issues)

    def test_manifest_declared_runtime_missing_from_start_here_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_runtime_fixture(root)
            p = root / "START_HERE.md"
            p.write_text(p.read_text(encoding="utf-8").replace("GitHub Copilot", "Git Hub Helper"), encoding="utf-8")
            issues = self.guard.check_runtime_surface_parity(root)
            self.assertTrue(any("START_HERE.md omits declared runtime surface GitHub Copilot" in item for item in issues), issues)

    def test_external_handoff_schema_drift_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._copy_runtime_fixture(root)
            p = root / "docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md"
            p.write_text(
                p.read_text(encoding="utf-8").replace("handoff_schema_version: 2", "handoff_schema_version: 1"),
                encoding="utf-8",
            )
            issues = self.guard.check_runtime_surface_parity(root)
            self.assertTrue(any("CHATGPT_PROJECT_INSTRUCTIONS" in item for item in issues), issues)


if __name__ == "__main__":
    unittest.main(verbosity=2)
