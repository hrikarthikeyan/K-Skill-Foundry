"""Regression tests for the canonical SkillFoundry central validator.

All filesystem and Git scenarios use throwaway temporary directories.  The
suite verifies provenance reporting plus the fail-closed / bounded-execution
contracts added for SkillFoundry 0.5.0.
"""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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


def _write_global_check_stubs(root: Path, *, omit: str | None = None) -> None:
    for rel, _args in mod.GLOBAL_CHECK_SPECS:
        if rel == omit:
            continue
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("raise SystemExit(0)\n", encoding="utf-8")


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


class RunCommandAssuranceTests(unittest.TestCase):
    def test_success_records_timeout_metadata(self):
        with tempfile.TemporaryDirectory() as td:
            result = mod.run_cmd([sys.executable, "-c", "print('ok')"], Path(td), timeout_seconds=3)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["returncode"], 0)
        self.assertEqual(result["timeout_seconds"], 3)
        self.assertIs(result["timed_out"], False)
        self.assertIsNone(result["reason"])

    def test_timeout_becomes_structured_failure(self):
        exc = subprocess.TimeoutExpired(
            cmd=[sys.executable, "hung.py"],
            timeout=2,
            output="partial stdout",
            stderr="partial stderr",
        )
        with mock.patch.object(mod.subprocess, "run", side_effect=exc):
            result = mod.run_cmd([sys.executable, "hung.py"], Path("."), timeout_seconds=2)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "command-timeout")
        self.assertIs(result["timed_out"], True)
        self.assertIsNone(result["returncode"])
        self.assertIn("partial stdout", result["stdout"])
        self.assertIn("timed out after 2 seconds", result["stderr"])

    def test_launch_error_becomes_structured_failure(self):
        with mock.patch.object(mod.subprocess, "run", side_effect=OSError("cannot launch")):
            result = mod.run_cmd(["missing-runtime"], Path("."), timeout_seconds=2)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "command-launch-error")
        self.assertIs(result["timed_out"], False)
        self.assertIn("cannot launch", result["stderr"])


class GlobalChecksFailClosedTests(unittest.TestCase):
    def test_all_required_checks_present_are_executed(self):
        pass_result = {
            "command": [],
            "returncode": 0,
            "stdout": "",
            "stderr": "",
            "status": "PASS",
            "reason": None,
            "timed_out": False,
            "timeout_seconds": 10,
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_global_check_stubs(root)
            with mock.patch.object(mod, "run_cmd", side_effect=lambda cmd, cwd, timeout, **kwargs: {**pass_result, "command": cmd} ) as runner:
                results = mod.run_global_checks(root, timeout_seconds=10)
        self.assertEqual(len(results), len(mod.GLOBAL_CHECK_SPECS))
        self.assertEqual(runner.call_count, len(mod.GLOBAL_CHECK_SPECS))
        self.assertTrue(all(item["status"] == "PASS" for item in results))

    def test_missing_required_check_is_explicit_failure(self):
        missing = "scripts/sf_version.py"
        pass_result = {
            "command": [],
            "returncode": 0,
            "stdout": "",
            "stderr": "",
            "status": "PASS",
            "reason": None,
            "timed_out": False,
            "timeout_seconds": 10,
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_global_check_stubs(root, omit=missing)
            with mock.patch.object(mod, "run_cmd", side_effect=lambda cmd, cwd, timeout, **kwargs: {**pass_result, "command": cmd} ) as runner:
                results = mod.run_global_checks(root, timeout_seconds=10)
        self.assertEqual(len(results), len(mod.GLOBAL_CHECK_SPECS))
        self.assertEqual(runner.call_count, len(mod.GLOBAL_CHECK_SPECS) - 1)
        matching = [item for item in results if item["command"][1] == missing]
        self.assertEqual(len(matching), 1)
        self.assertEqual(matching[0]["status"], "FAIL")
        self.assertEqual(matching[0]["reason"], "missing-required-check")
        self.assertIn(missing, matching[0]["stderr"])

    def test_failure_render_includes_reason_and_timeout(self):
        record = {
            "validated_at_utc": "2026-08-22T00:00:00Z",
            "overall_status": "FAIL",
            "git_commit": "abc",
            "git_branch": "main",
            "working_tree_dirty": False,
            "command_timeout_seconds": 17,
            "skills": [],
            "five_features": [],
            "unit_suites": [],
            "global_checks": [
                {
                    "command": [sys.executable, "scripts/sf_version.py", "check"],
                    "status": "FAIL",
                    "reason": "missing-required-check",
                    "stderr": "required central validation check is missing: scripts/sf_version.py",
                }
            ],
            "failures": ["global check failed"],
        }
        rendered = mod.render_md(record)
        self.assertIn("Per-command timeout:** 17 seconds", rendered)
        self.assertIn("reason: missing-required-check", rendered)
        self.assertIn("required central validation check is missing", rendered)


class RepositoryFingerprintEvidenceTests(unittest.TestCase):
    def _seed(self, root: Path) -> None:
        (root / "scripts").mkdir(parents=True, exist_ok=True)
        (root / "scripts" / "a.py").write_text("print('a')\n", encoding="utf-8")
        (root / "docs").mkdir(parents=True, exist_ok=True)
        (root / "docs" / "guide.md").write_text("guide\n", encoding="utf-8")
        validation = root / "skill-foundry-central/tests/validation"
        validation.mkdir(parents=True, exist_ok=True)
        (validation / "run_validation.py").write_text("runner\n", encoding="utf-8")

    def test_fingerprint_changes_when_governed_file_changes(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._seed(root)
            before, count_before, errors_before = mod.compute_repository_fingerprint(root)
            (root / "scripts" / "a.py").write_text("print('changed')\n", encoding="utf-8")
            after, count_after, errors_after = mod.compute_repository_fingerprint(root)
        self.assertFalse(errors_before)
        self.assertFalse(errors_after)
        self.assertEqual(count_before, count_after)
        self.assertNotEqual(before, after)

    def test_fingerprint_ignores_validation_records_history_and_intake(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._seed(root)
            before, count_before, errors_before = mod.compute_repository_fingerprint(root)
            validation = root / "skill-foundry-central/tests/validation"
            (validation / "LAST_VALIDATION.json").write_text("{}\n", encoding="utf-8")
            (validation / "LAST_VALIDATION.md").write_text("last\n", encoding="utf-8")
            (validation / "history").mkdir(parents=True, exist_ok=True)
            (validation / "history" / "one.json").write_text("{}\n", encoding="utf-8")
            inbox = root / "skill-foundry-intake/inbox"
            inbox.mkdir(parents=True, exist_ok=True)
            (inbox / "patch.pyz").write_bytes(b"patch")
            after, count_after, errors_after = mod.compute_repository_fingerprint(root)
        self.assertFalse(errors_before)
        self.assertFalse(errors_after)
        self.assertEqual(count_before, count_after)
        self.assertEqual(before, after)

    def test_governance_review_evidence_does_not_stale_platform_fingerprint(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._seed(root)
            reviews = root / "governance/reviews"
            reviews.mkdir(parents=True, exist_ok=True)
            (reviews / "review-a.md").write_text("review A\n", encoding="utf-8")
            before, count_before, _ = mod.compute_repository_fingerprint(root)
            (reviews / "review-b.md").write_text("review B\n", encoding="utf-8")
            after, count_after, _ = mod.compute_repository_fingerprint(root)
        self.assertEqual(count_before, count_after)
        self.assertEqual(before, after)

    def test_run_ids_are_unique_even_for_immediate_calls(self):
        first = mod.new_validation_run_id()
        second = mod.new_validation_run_id()
        self.assertNotEqual(first, second)
        self.assertRegex(first, r"^[0-9]{8}T[0-9]{12}Z-[0-9a-f]{12}$")

    def _record(self, run_id: str, fingerprint: str = "a" * 64) -> dict:
        return {
            "schema_version": 2,
            "validated_at_utc": "2026-08-22T15:30:00Z",
            "validation_run_id": run_id,
            "overall_status": "PASS",
            "fingerprint_schema_version": mod.FINGERPRINT_SCHEMA_VERSION,
            "repository_fingerprint_sha256": fingerprint,
            "governed_file_count": 3,
            "fingerprint_errors": [],
            "git_commit": "abc",
            "git_branch": "main",
            "working_tree_dirty": True,
            "command_timeout_seconds": 300,
            "skills": [],
            "five_features": [],
            "unit_suites": [],
            "global_checks": [],
            "failures": [],
        }

    def test_same_second_runs_create_distinct_immutable_history_records(self):
        with tempfile.TemporaryDirectory() as td:
            evidence = Path(td)
            one = self._record("20260822T153000000001Z-aaaaaaaaaaaa")
            two = self._record("20260822T153000000002Z-bbbbbbbbbbbb", "b" * 64)
            first_path = mod.write_validation_records(one, evidence)
            second_path = mod.write_validation_records(two, evidence)
            history = sorted((evidence / "history").glob("*.json"))
            last = (evidence / "LAST_VALIDATION.json").read_text(encoding="utf-8")
        self.assertNotEqual(first_path.name, second_path.name)
        self.assertEqual(len(history), 2)
        self.assertIn(two["validation_run_id"], last)

    def test_history_refuses_overwrite_of_existing_run_id(self):
        with tempfile.TemporaryDirectory() as td:
            evidence = Path(td)
            record = self._record("20260822T153000000001Z-aaaaaaaaaaaa")
            history_path = mod.write_validation_records(record, evidence)
            original = history_path.read_text(encoding="utf-8")
            with self.assertRaises(FileExistsError):
                mod.write_validation_records(record, evidence)
            unchanged = history_path.read_text(encoding="utf-8")
        self.assertEqual(original, unchanged)

    def test_render_includes_validation_fingerprint_identity(self):
        record = self._record("20260822T153000000001Z-aaaaaaaaaaaa")
        rendered = mod.render_md(record)
        self.assertIn("Validation run ID:", rendered)
        self.assertIn(record["validation_run_id"], rendered)
        self.assertIn("Repository fingerprint:", rendered)
        self.assertIn(record["repository_fingerprint_sha256"], rendered)
        self.assertIn("Governed files fingerprinted:** 3", rendered)


class ReleaseReadinessCoverageTests(unittest.TestCase):
    def test_new_release_readiness_checks_are_mandatory(self):
        paths = [rel for rel, _args in mod.GLOBAL_CHECK_SPECS]
        for rel in (
            "scripts/test_cci_trigger_boundaries.py",
            "scripts/test_onboarding_sync.py",
            "scripts/test_onboarding_release_consistency.py",
            "scripts/test_upstream_wave1_integration.py",
            "scripts/test_canonical_test_coverage.py",
            "scripts/test_pcc_baseline_detachment.py",
            "scripts/onboarding_sync.py",
        ):
            self.assertIn(rel, paths)
        self.assertIn("scripts/test_onboarding_sync.py", mod.ISOLATED_GLOBAL_CHECKS)

    def test_isolated_mirror_does_not_use_live_checkout_as_cwd(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "source"
            root.mkdir()
            # Minimal governed inputs plus the required isolated command.
            script = root / "scripts/test_onboarding_sync.py"
            script.parent.mkdir(parents=True)
            script.write_text("raise SystemExit(0)\n", encoding="utf-8")
            manifest = root / "skill-foundry-central/releases/skillfoundry.manifest.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text("{}\n", encoding="utf-8")
            observed = {}

            def fake_run(cmd, cwd, timeout_seconds, *, env=None):
                observed["cwd"] = Path(cwd)
                observed["home"] = Path(env["HOME"]) if env else None
                return {
                    "command": cmd,
                    "returncode": 0,
                    "stdout": "",
                    "stderr": "",
                    "status": "PASS",
                    "reason": None,
                    "timed_out": False,
                    "timeout_seconds": timeout_seconds,
                }

            with mock.patch.object(mod, "run_cmd", side_effect=fake_run):
                result = mod.run_isolated_global_check(
                    root, "scripts/test_onboarding_sync.py", (), 10
                )
            self.assertEqual(result["status"], "PASS")
            self.assertIs(result["isolated_repository_mirror"], True)
            self.assertNotEqual(observed["cwd"].resolve(), root.resolve())
            self.assertNotEqual(observed["home"].resolve(), Path.home().resolve())

    def test_isolated_mirror_copies_governed_files_and_release_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "source"
            mirror = Path(td) / "mirror"
            (root / "scripts").mkdir(parents=True)
            (root / "scripts/example.py").write_text("x=1\n", encoding="utf-8")
            manifest = root / "skill-foundry-central/releases/skillfoundry.manifest.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text('{"platform_version":"0.7.2"}\n', encoding="utf-8")
            mod.build_isolated_validation_mirror(root, mirror)
            self.assertEqual(
                (mirror / "scripts/example.py").read_text(encoding="utf-8"), "x=1\n"
            )
            self.assertTrue(
                (mirror / "skill-foundry-central/releases/skillfoundry.manifest.json").is_file()
            )



if __name__ == "__main__":
    unittest.main()
