#!/usr/bin/env python3
"""Read-only environment preflight for the BrandPresentationAgent_01
connection-first integration (Phase 5B-3, Connection Slice 01).

Standard-library only. Never clones, fetches, pulls, checks out, resets,
cleans, installs, creates a virtual environment, modifies the managed
checkout, modifies this repository, or executes the presentation engine.

This script only answers "is the environment ready to connect to the
approved engine?" -- it does not connect to it. Creating the managed
checkout and the launcher are separate, later, governed tasks.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SOURCE_LOCK_FILE = "source-lock.json"
DEFAULT_CHECKOUT_PATH = "~/.ai-native-lc/managed-sources/brand-presentation-agent"
MIN_PYTHON_VERSION = (3, 8)
COMMIT_PATTERN = re.compile(r"^[0-9a-f]{40}$")

REQUIRED_LOCK_FIELDS = [
    "schema_version",
    "integration_id",
    "source_name",
    "source_repository",
    "source_owner",
    "source_branch",
    "source_commit",
    "use_classification",
    "connection_strategy",
    "upgrade_policy",
    "managed_checkout_must_be_outside_repository",
    "public_distribution_approved",
    "production_promotion_status",
    "approved_plan_path",
    "approved_decision_path",
]

EXPECTED_CONNECTION_STRATEGY = "whole-engine-connection-first"

# Exit codes
EXIT_READY = 0
EXIT_NOT_INSTALLED = 2
EXIT_NOT_READY = 1


def here():
    return Path(__file__).resolve().parent


def find_repo_root():
    # skill-foundry-central/integrations/<name>/preflight.py -> repo root
    return here().parents[2]


def is_inside(path, base):
    try:
        path.relative_to(base)
        return True
    except ValueError:
        return False


def run_checks(repo_root, lock_dir, checkout_path):
    """Run all local, read-only checks. Returns (results, lock, checkout_ready)."""
    results = []

    def check(description, ok, detail=""):
        results.append((description, ok, detail))

    lock_path = lock_dir / SOURCE_LOCK_FILE
    lock = None

    lock_exists = lock_path.is_file()
    check("Source-lock file exists: %s" % lock_path, lock_exists)

    if lock_exists:
        try:
            lock = json.loads(lock_path.read_text(encoding="utf-8"))
            check("Source-lock file is valid JSON", True)
        except (OSError, json.JSONDecodeError) as exc:
            check("Source-lock file is valid JSON", False, str(exc))
            lock = None

    if lock is not None:
        for field in REQUIRED_LOCK_FIELDS:
            check("Source-lock has required field: %s" % field, field in lock)

        commit = lock.get("source_commit", "")
        check(
            "Pinned commit is a valid 40-character hexadecimal ID",
            isinstance(commit, str) and bool(COMMIT_PATTERN.match(commit)),
        )

        check(
            "Integration strategy is connection-first",
            lock.get("connection_strategy") == EXPECTED_CONNECTION_STRATEGY,
        )

        check(
            "Source lock requires the managed checkout to be outside this repository",
            lock.get("managed_checkout_must_be_outside_repository") is True,
        )

    git_version = None
    try:
        proc = subprocess.run(
            ["git", "--version"], capture_output=True, text=True, timeout=10
        )
        git_available = proc.returncode == 0
        git_version = proc.stdout.strip() if git_available else None
    except (OSError, subprocess.SubprocessError):
        git_available = False
    check("Git is available", git_available, "" if git_available else "git not found on PATH")
    check("Git version can be read", bool(git_version), git_version or "")

    check(
        "Python meets the minimum version required by this preflight (%s)"
        % ".".join(str(p) for p in MIN_PYTHON_VERSION),
        sys.version_info >= MIN_PYTHON_VERSION,
        "running %s" % sys.version.split()[0],
    )

    resolved_checkout = checkout_path.expanduser().resolve()
    resolved_repo_root = repo_root.resolve()
    outside_repo = not is_inside(resolved_checkout, resolved_repo_root)
    check(
        "Managed-checkout path resolves outside this repository: %s" % resolved_checkout,
        outside_repo,
        "" if outside_repo else "path is inside %s" % resolved_repo_root,
    )

    checkout_ready = False
    if outside_repo and lock is not None:
        if not resolved_checkout.exists():
            check(
                "Managed checkout status",
                None,  # informational, not pass/fail -- see print_results
                "not installed yet -- this is expected before bootstrap; "
                "no directory was created by this check",
            )
        else:
            checkout_ready = _check_existing_checkout(check, resolved_checkout, lock)

    return results, lock, checkout_ready


def _check_existing_checkout(check, checkout_path, lock):
    is_dir = checkout_path.is_dir()
    check("Managed checkout is a directory", is_dir)
    if not is_dir:
        return False

    def git(args):
        try:
            return subprocess.run(
                ["git", "-C", str(checkout_path)] + args,
                capture_output=True,
                text=True,
                timeout=15,
            )
        except (OSError, subprocess.SubprocessError):
            return None

    proc = git(["rev-parse", "--is-inside-work-tree"])
    is_work_tree = bool(proc) and proc.returncode == 0 and proc.stdout.strip() == "true"
    check("Managed checkout is a Git working tree", is_work_tree)
    if not is_work_tree:
        return False

    proc = git(["remote", "get-url", "origin"])
    origin_url = proc.stdout.strip() if proc and proc.returncode == 0 else ""
    origin_matches = _normalize_repo_url(origin_url) == _normalize_repo_url(
        lock.get("source_repository", "")
    )
    check(
        "Managed checkout's origin matches the source lock",
        origin_matches,
        "origin is %r" % origin_url,
    )

    proc = git(["rev-parse", "HEAD"])
    head_commit = proc.stdout.strip() if proc and proc.returncode == 0 else ""
    commit_matches = head_commit == lock.get("source_commit", "")
    check(
        "Managed checkout HEAD matches the pinned commit",
        commit_matches,
        "HEAD is %r" % head_commit,
    )

    proc = git(["status", "--porcelain"])
    is_clean = bool(proc) and proc.returncode == 0 and proc.stdout.strip() == ""
    check("Managed checkout working tree is clean", is_clean)

    return origin_matches and commit_matches and is_clean


def _normalize_repo_url(url):
    normalized = url.strip().rstrip("/")
    if normalized.endswith(".git"):
        normalized = normalized[: -len(".git")]
    return normalized.lower()


def remote_reference_check(lock):
    """Read-only: confirm the approved branch still points to the pinned
    commit. Never clones or fetches a working tree."""
    results = []

    def check(description, ok, detail=""):
        results.append((description, ok, detail))

    repository = lock.get("source_repository", "")
    branch = lock.get("source_branch", "")
    expected_commit = lock.get("source_commit", "")

    try:
        proc = subprocess.run(
            ["git", "ls-remote", repository, "refs/heads/%s" % branch],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        check("Reached upstream repository", False, str(exc))
        return results

    reachable = proc.returncode == 0
    check("Reached upstream repository", reachable, proc.stderr.strip() if not reachable else "")
    if not reachable:
        return results

    line = proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else ""
    observed_commit = line.split("\t")[0] if line else ""
    check(
        "Upstream %s still points to the approved commit" % branch,
        observed_commit == expected_commit,
        "observed %r, expected %r" % (observed_commit, expected_commit),
    )
    return results


def print_results(results):
    all_ok = True
    for description, ok, detail in results:
        if ok is None:
            mark = "INFO"
        elif ok:
            mark = "PASS"
        else:
            mark = "FAIL"
            all_ok = False
        line = "[%s] %s" % (mark, description)
        if detail:
            line += " -- %s" % detail
        print(line)
    return all_ok


def cmd_local(checkout_path_arg):
    repo_root = find_repo_root()
    lock_dir = here()
    checkout_path = Path(checkout_path_arg or DEFAULT_CHECKOUT_PATH)

    results, lock, checkout_ready = run_checks(repo_root, lock_dir, checkout_path)
    all_local_ok = print_results(results)

    checkout_missing = any(
        d == "Managed checkout status" and ok is None for d, ok, _ in results
    )

    print("")
    if checkout_missing:
        print(
            "Managed checkout not installed yet. This is expected -- no "
            "presentation engine has been connected yet."
        )
        print(
            "Next governed action: review this Connection Slice, then "
            "authorize a separate, governed managed-checkout bootstrap task."
        )
        return EXIT_NOT_INSTALLED if all_local_ok else EXIT_NOT_READY

    if all_local_ok and checkout_ready:
        print("Overall: READY")
        return EXIT_READY

    print("Overall: NOT READY")
    return EXIT_NOT_READY


def cmd_remote_check():
    repo_root = find_repo_root()
    lock_path = here() / SOURCE_LOCK_FILE
    if not lock_path.is_file():
        print("[FAIL] Source-lock file exists: %s" % lock_path)
        return EXIT_NOT_READY
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    del repo_root  # not needed for the remote check itself

    results = remote_reference_check(lock)
    all_ok = print_results(results)
    print("")
    print("Overall: %s" % ("MATCH" if all_ok else "MISMATCH"))
    return EXIT_READY if all_ok else EXIT_NOT_READY


def cmd_self_test():
    import tempfile

    all_ok = True

    def record(name, ok):
        nonlocal all_ok
        if not ok:
            all_ok = False
        print("[%s] %s" % ("PASS" if ok else "FAIL", name))

    good_lock = {
        "schema_version": 1,
        "integration_id": "brand-presentation-agent",
        "source_name": "BrandPresentationAgent_01",
        "source_repository": "https://git.autodesk.com/consulting/BrandPresentationAgent_01.git",
        "source_owner": "Autodesk Consulting",
        "source_branch": "main",
        "source_commit": "5ed17a3bde60dab4700aa1051f7724cd14abfb87",
        "use_classification": "controlled-autodesk-internal",
        "connection_strategy": "whole-engine-connection-first",
        "upgrade_policy": "test",
        "managed_checkout_must_be_outside_repository": True,
        "public_distribution_approved": False,
        "production_promotion_status": "not-approved",
        "approved_plan_path": "test",
        "approved_decision_path": "test",
    }

    with tempfile.TemporaryDirectory() as tmp:
        sandbox = Path(tmp)
        fake_repo_root = sandbox / "AI_Native_LC"
        lock_dir = fake_repo_root / "skill-foundry-central" / "integrations" / "brand-presentation-agent"
        lock_dir.mkdir(parents=True)

        # --- Case 1: valid lock, missing checkout outside repo -> INFO, not FAIL
        (lock_dir / SOURCE_LOCK_FILE).write_text(json.dumps(good_lock), encoding="utf-8")
        outside_missing = sandbox / "managed-sources" / "brand-presentation-agent"
        results, lock, ready = run_checks(fake_repo_root, lock_dir, outside_missing)
        record(
            "Self-test: valid lock produces no FAIL results",
            all(ok is not False for _, ok, _ in results),
        )
        record(
            "Self-test: missing checkout is reported as INFO, not FAIL",
            any(d == "Managed checkout status" and ok is None for d, ok, _ in results),
        )
        record(
            "Self-test: missing checkout creates no directory",
            not outside_missing.exists(),
        )
        record("Self-test: missing checkout is not reported ready", not ready)

        # --- Case 2: missing required field ---
        bad_lock = dict(good_lock)
        del bad_lock["source_commit"]
        (lock_dir / SOURCE_LOCK_FILE).write_text(json.dumps(bad_lock), encoding="utf-8")
        results, lock, ready = run_checks(fake_repo_root, lock_dir, outside_missing)
        record(
            "Self-test: missing required field is detected",
            any(
                d == "Source-lock has required field: source_commit" and ok is False
                for d, ok, _ in results
            ),
        )

        # --- Case 3: invalid commit format ---
        bad_lock = dict(good_lock)
        bad_lock["source_commit"] = "not-a-commit"
        (lock_dir / SOURCE_LOCK_FILE).write_text(json.dumps(bad_lock), encoding="utf-8")
        results, lock, ready = run_checks(fake_repo_root, lock_dir, outside_missing)
        record(
            "Self-test: invalid commit format is detected",
            any(
                d == "Pinned commit is a valid 40-character hexadecimal ID" and ok is False
                for d, ok, _ in results
            ),
        )

        # --- Case 4: managed path inside the repository is rejected ---
        (lock_dir / SOURCE_LOCK_FILE).write_text(json.dumps(good_lock), encoding="utf-8")
        inside_path = fake_repo_root / "skill-foundry-central" / "not-allowed"
        results, lock, ready = run_checks(fake_repo_root, lock_dir, inside_path)
        record(
            "Self-test: managed path inside the repository is rejected",
            any(
                "resolves outside this repository" in d and ok is False
                for d, ok, _ in results
            ),
        )

        # --- Case 5: a valid local git checkout at the pinned commit is accepted ---
        # A local git commit can never reproduce the real upstream hash (it
        # depends on tree content), so the test-only lock's source_commit is
        # set to whatever commit this fake checkout actually produced.
        good_checkout = sandbox / "good-checkout"
        good_head = _build_fake_checkout(good_checkout, good_lock["source_repository"])
        checkout_lock = dict(good_lock)
        checkout_lock["source_commit"] = good_head
        (lock_dir / SOURCE_LOCK_FILE).write_text(json.dumps(checkout_lock), encoding="utf-8")
        results, lock, ready = run_checks(fake_repo_root, lock_dir, good_checkout)
        record("Self-test: valid checkout at pinned commit is accepted", ready)
        record(
            "Self-test: preflight makes no modification to the checkout",
            subprocess.run(
                ["git", "-C", str(good_checkout), "status", "--porcelain"],
                capture_output=True,
                text=True,
            ).stdout.strip()
            == "",
        )

        # --- Case 6: wrong commit is rejected ---
        wrong_commit_checkout = sandbox / "wrong-commit-checkout"
        wrong_commit_head = _build_fake_checkout(
            wrong_commit_checkout, good_lock["source_repository"]
        )
        # Lock still expects good_head (Case 5's commit), which this fresh
        # checkout does not have.
        del wrong_commit_head
        results, lock, ready = run_checks(fake_repo_root, lock_dir, wrong_commit_checkout)
        record("Self-test: wrong commit is rejected", not ready)

        # --- Case 7: wrong origin is rejected ---
        wrong_origin_checkout = sandbox / "wrong-origin-checkout"
        wrong_origin_head = _build_fake_checkout(wrong_origin_checkout, "https://example.invalid/other.git")
        checkout_lock = dict(good_lock)
        checkout_lock["source_commit"] = wrong_origin_head
        (lock_dir / SOURCE_LOCK_FILE).write_text(json.dumps(checkout_lock), encoding="utf-8")
        results, lock, ready = run_checks(fake_repo_root, lock_dir, wrong_origin_checkout)
        record("Self-test: wrong origin is rejected", not ready)

        # --- Case 8: dirty working tree is rejected ---
        dirty_checkout = sandbox / "dirty-checkout"
        dirty_head = _build_fake_checkout(dirty_checkout, good_lock["source_repository"])
        checkout_lock = dict(good_lock)
        checkout_lock["source_commit"] = dirty_head
        (lock_dir / SOURCE_LOCK_FILE).write_text(json.dumps(checkout_lock), encoding="utf-8")
        (dirty_checkout / "untracked.txt").write_text("dirty\n", encoding="utf-8")
        results, lock, ready = run_checks(fake_repo_root, lock_dir, dirty_checkout)
        record("Self-test: dirty working tree is rejected", not ready)

    record(
        "Self-test: help output is available",
        "usage" in _capture_help().lower(),
    )

    print("\nOverall: %s" % ("PASS" if all_ok else "FAIL"))
    return EXIT_READY if all_ok else EXIT_NOT_READY


def _build_fake_checkout(path, origin_url):
    """Build an isolated, throwaway local git repository and return its
    real HEAD commit hash. Never touches the real upstream repository.

    The placeholder file's content includes the checkout's own path, so
    that two checkouts built in quick succession (possibly within the
    same commit-timestamp second) never produce identical trees --
    otherwise git would give them the identical commit hash, since
    author, committer, message, and parent (none) would also match,
    silently defeating "wrong commit" test cases.
    """
    path.mkdir(parents=True, exist_ok=True)

    def run(args):
        subprocess.run(
            ["git"] + args, cwd=str(path), capture_output=True, text=True, timeout=10, check=True
        )

    run(["init", "-b", "main"])
    run(["config", "user.email", "preflight-self-test@example.invalid"])
    run(["config", "user.name", "preflight-self-test"])
    run(["remote", "add", "origin", origin_url])
    (path / "placeholder.txt").write_text("placeholder: %s\n" % path, encoding="utf-8")
    run(["add", "placeholder.txt"])
    run(["commit", "-m", "placeholder"])
    return subprocess.run(
        ["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()


def _capture_help():
    proc = subprocess.run(
        [sys.executable, str(here() / "preflight.py"), "--help"],
        capture_output=True,
        text=True,
    )
    return proc.stdout + proc.stderr


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Read-only environment preflight for the BrandPresentationAgent_01 "
        "connection-first integration. Never clones, installs, or executes anything."
    )
    parser.add_argument(
        "--checkout-path",
        help="Explicit managed-checkout path to check (default: %s)" % DEFAULT_CHECKOUT_PATH,
    )
    parser.add_argument(
        "--remote-check",
        action="store_true",
        help="Read-only check: confirm the approved upstream branch still points to the "
        "pinned commit (uses git ls-remote; never clones or fetches).",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run this preflight's own self-test using isolated local temporary Git "
        "repositories. Makes no network call.",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return cmd_self_test()
    if args.remote_check:
        return cmd_remote_check()
    return cmd_local(args.checkout_path)


if __name__ == "__main__":
    sys.exit(main())
