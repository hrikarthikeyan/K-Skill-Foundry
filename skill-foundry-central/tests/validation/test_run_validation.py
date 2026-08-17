"""Unit tests for run_validation.py's working-tree provenance reporting.

Uses a throwaway git repository under tempfile.TemporaryDirectory -- never
the real SkillFoundry checkout -- so a dirty real working tree during
development never affects these results.
"""
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "run_validation.py"
spec = importlib.util.spec_from_file_location("run_validation", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def _run_git(args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def _init_clean_repo(root: Path) -> None:
    _run_git(["init"], root)
    _run_git(["config", "user.email", "test@example.com"], root)
    _run_git(["config", "user.name", "Test"], root)
    (root / "committed.txt").write_text("hello\n", encoding="utf-8")
    _run_git(["add", "committed.txt"], root)
    _run_git(["commit", "-m", "initial"], root)


class GitWorkingTreeDirtyTests(unittest.TestCase):
    def test_clean_repo_reports_false(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_clean_repo(root)
            self.assertIs(mod.git_working_tree_dirty(root), False)

    def test_untracked_file_reports_true(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_clean_repo(root)
            (root / "new_untracked.txt").write_text("x\n", encoding="utf-8")
            self.assertIs(mod.git_working_tree_dirty(root), True)

    def test_modified_tracked_file_reports_true(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_clean_repo(root)
            (root / "committed.txt").write_text("changed\n", encoding="utf-8")
            self.assertIs(mod.git_working_tree_dirty(root), True)

    def test_non_git_directory_reports_none(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertIsNone(mod.git_working_tree_dirty(Path(td)))


class RepositoryStateLabelTests(unittest.TestCase):
    def test_clean_label(self):
        self.assertEqual(mod._repository_state_label(False), "CLEAN")

    def test_dirty_label_mentions_dirty(self):
        self.assertIn("DIRTY", mod._repository_state_label(True))

    def test_unknown_label_for_none(self):
        self.assertIn("UNKNOWN", mod._repository_state_label(None))


if __name__ == "__main__":
    unittest.main()
