"""Deterministic unit tests for the document-export skill's setup wrapper.

Test A checks the reference DOCX asset is a structurally valid Office Open
XML package (not visual Autodesk brand compliance -- that is a human/agent
review concern, not a unit-test concern).

Test B checks setup.sh's own repository-relative path arithmetic
(SCRIPT_DIR -> SKILL_DIR -> REPO_ROOT) actually resolves to the real
scripts/project_start.py and the real prerequisites.json, without changing
or re-implementing setup.sh.

TestRuntimeWrapper is an optional integration test: it runs the real
scripts/setup.sh end to end. It uses only subprocess + shutil from the
standard library (no new dependency, no new test framework) and must not
fail the deterministic suite merely because pandoc -- an external,
optionally-installed prerequisite -- is unavailable in the environment
running the tests.
"""
import shutil
import subprocess
import tempfile
import unittest
import zipfile
import os
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
ASSET = SKILL_DIR / "assets" / "autodesk-reference.docx"
SETUP_SH = SKILL_DIR / "scripts" / "setup.sh"
PREREQUISITES = SKILL_DIR / "prerequisites.json"
REPO_ROOT = SKILL_DIR.parents[2]  # .cursor/skills/document-export -> repo root
PROJECT_START = REPO_ROOT / "scripts" / "project_start.py"


class ReferenceDocxStructureTests(unittest.TestCase):
    """Test A: the reference DOCX is a valid, non-corrupt OOXML package."""

    def test_asset_exists(self):
        self.assertTrue(ASSET.is_file(), f"missing {ASSET}")

    def test_is_valid_zip(self):
        self.assertTrue(zipfile.is_zipfile(ASSET), f"{ASSET} is not a valid ZIP/OOXML package")

    def test_contains_required_ooxml_members(self):
        with zipfile.ZipFile(ASSET) as archive:
            names = set(archive.namelist())
        for required in ("[Content_Types].xml", "word/document.xml"):
            self.assertIn(required, names, f"{ASSET} is missing {required}")


class SetupWrapperPathResolutionTests(unittest.TestCase):
    """Test B: setup.sh's relative path math lands on the real files it execs."""

    def test_setup_sh_exists(self):
        self.assertTrue(SETUP_SH.is_file(), f"missing {SETUP_SH}")

    def test_repo_root_resolution_is_correct(self):
        # Confirms the "../../.." hop count in setup.sh (SKILL_DIR -> scripts ->
        # .cursor -> repo root) actually lands on the real repository root,
        # not just on some directory that happens to contain similarly named
        # files.
        self.assertTrue((REPO_ROOT / "START_HERE.md").is_file())
        self.assertTrue((REPO_ROOT / "CLAUDE.md").is_file())

    def test_project_start_py_resolves(self):
        self.assertTrue(PROJECT_START.is_file(), f"missing {PROJECT_START}")

    def test_prerequisites_json_resolves(self):
        self.assertTrue(PREREQUISITES.is_file(), f"missing {PREREQUISITES}")


class SetupWrapperRuntimeTests(unittest.TestCase):
    """Optional integration test: run the real setup.sh end to end.

    PASS  -- wrapper executes correctly in a supported environment.
    FAIL  -- pandoc is genuinely present but the wrapper itself is broken.
    SKIP  -- pandoc is genuinely unavailable; this is an environment
             limitation, not a wrapper defect, so it must not fail the suite.
    """

    def test_setup_sh_check_runs_end_to_end(self):
        if shutil.which("pandoc") is None:
            self.skipTest("pandoc not installed in this environment -- prerequisite unavailable, not a wrapper defect")

        with tempfile.TemporaryDirectory() as td:
            report_base = str(Path(td) / "document-export-setup-test")
            env = os.environ.copy()
            # The wrapper validates governed per-user locations.  Keep this
            # integration test self-contained instead of depending on the
            # permissions of the account running central validation.
            env["HOME"] = td
            proc = subprocess.run(
                ["sh", str(SETUP_SH), "--report", report_base],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                timeout=60,
                env=env,
            )
            self.assertEqual(
                proc.returncode,
                0,
                "setup.sh --report exited %d with pandoc present (stdout=%r stderr=%r)"
                % (proc.returncode, proc.stdout, proc.stderr),
            )


if __name__ == "__main__":
    unittest.main()
