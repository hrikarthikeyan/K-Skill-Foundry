#!/usr/bin/env python3
"""Clone-only managed-checkout bootstrap for BrandPresentationAgent_01
(Phase 5B-3, Connection Slice 02).

Standard-library only. Reuses this directory's preflight.py for
source-lock loading, path validation, and the remote-reference check,
rather than duplicating that logic (see the engineering review record).

Refuses to clone anything unless --approve-clone is explicitly passed.
That flag authorizes exactly one clone-only operation: it does not
authorize dependency installation, virtual-environment creation,
submodule initialization, Git LFS content download, upstream script or
test execution, or launcher creation -- none of those are implemented
here at all.

Never clones directly into the final managed-checkout path. Always clones
into a uniquely named temporary sibling directory first, verifies it
completely, and only then renames it to the final path. On any failure,
removes only that temporary directory and leaves everything else,
including any pre-existing final checkout, untouched.
"""

import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import preflight  # noqa: E402 -- sibling module, reused deliberately

TEMP_PREFIX = ".bootstrap-tmp-"

EXIT_READY = 0
EXIT_REFUSED = 1


class BootstrapError(Exception):
    """A pre-clone check, clone, or post-clone verification failed."""


def resolve_checkout_path(checkout_path_arg):
    return Path(checkout_path_arg or preflight.DEFAULT_CHECKOUT_PATH).expanduser().resolve()


def pre_clone_checks(lock_dir, repo_root, final_path):
    """Returns (ok, lock, results). Creates nothing, clones nothing.

    Reuses preflight.run_checks() directly against the real final_path --
    since the caller has already confirmed final_path does not exist, this
    single call gives lock validation, Git/Python availability, and the
    outside-repository check all against the actual candidate path, with
    no placeholder-path workaround needed."""
    results, lock, _ = preflight.run_checks(repo_root, lock_dir, final_path)
    ok = lock is not None and all(ok is not False for _, ok, _ in results)
    if not ok:
        return False, lock, results

    remote_results = preflight.remote_reference_check(lock)
    results = results + remote_results
    remote_ok = all(ok is not False for _, ok, _ in remote_results)
    return remote_ok, lock, results


def _assert_safe_temp_path(path, final_path, repo_root):
    """Explicit safety checks before any recursive removal. Refuses to
    remove anything that doesn't look exactly like a temp dir this
    bootstrap would have created for this exact final path."""
    resolved = path.resolve()
    home = Path.home().resolve()

    if resolved == home:
        raise BootstrapError("refusing to remove the user's home directory")
    if resolved == repo_root.resolve():
        raise BootstrapError("refusing to remove the AI_Native_LC repository")
    if resolved == final_path.parent.resolve():
        raise BootstrapError("refusing to remove the managed-sources parent directory")
    if resolved == final_path.resolve():
        raise BootstrapError("refusing to remove the final managed-checkout path")
    if len(resolved.parts) < 4:
        raise BootstrapError("refusing to remove a near-root path: %s" % resolved)
    if not resolved.name.startswith(TEMP_PREFIX):
        raise BootstrapError(
            "refusing to remove a path not created by this bootstrap run: %s" % resolved
        )
    if resolved.parent.resolve() != final_path.parent.resolve():
        raise BootstrapError("refusing to remove a path outside the expected parent")


def _safe_remove_temp(tmp_path, final_path, repo_root):
    _assert_safe_temp_path(tmp_path, final_path, repo_root)
    if tmp_path.exists():
        shutil.rmtree(tmp_path)


def _run_git(args, cwd=None, env=None, timeout=30):
    return subprocess.run(
        ["git"] + args,
        cwd=str(cwd) if cwd else None,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _clone_and_checkout(lock, tmp_path):
    env = dict(os.environ, GIT_LFS_SKIP_SMUDGE="1")
    repository = lock["source_repository"]
    branch = lock["source_branch"]
    commit = lock["source_commit"]

    proc = _run_git(
        [
            "clone",
            "--depth",
            "1",
            "--single-branch",
            "--branch",
            branch,
            "--no-tags",
            repository,
            str(tmp_path),
        ],
        env=env,
        timeout=600,
    )
    if proc.returncode != 0:
        raise BootstrapError("git clone failed: %s" % proc.stderr.strip())

    proc = _run_git(["checkout", "--detach", commit], cwd=tmp_path)
    if proc.returncode != 0:
        raise BootstrapError("git checkout --detach failed: %s" % proc.stderr.strip())


def _verify_temp_checkout(lock, tmp_path):
    proc = _run_git(["remote", "get-url", "origin"], cwd=tmp_path)
    origin_url = proc.stdout.strip() if proc.returncode == 0 else ""
    if preflight._normalize_repo_url(origin_url) != preflight._normalize_repo_url(
        lock["source_repository"]
    ):
        raise BootstrapError("origin mismatch after clone: %r" % origin_url)

    proc = _run_git(["rev-parse", "--is-inside-work-tree"], cwd=tmp_path)
    if proc.returncode != 0 or proc.stdout.strip() != "true":
        raise BootstrapError("clone is not a valid Git working tree")

    proc = _run_git(["rev-parse", "HEAD"], cwd=tmp_path)
    head = proc.stdout.strip() if proc.returncode == 0 else ""
    if head != lock["source_commit"]:
        raise BootstrapError("HEAD mismatch after checkout: got %r" % head)

    proc = _run_git(["status", "--porcelain"], cwd=tmp_path)
    if proc.returncode != 0 or proc.stdout.strip() != "":
        raise BootstrapError("working tree is not clean after clone")


def run_bootstrap(lock_dir, repo_root, final_path, approve_clone, sabotage_verify=False):
    """Core bootstrap logic, parameterized by lock_dir/repo_root so it can
    run against either the real integration directory or an isolated
    self-test sandbox, with no shared mutable state. Returns an exit code.
    `sabotage_verify` exists only so the self-test can exercise the
    failure-cleanup path deterministically, without relying on a real
    upstream failure."""
    if not approve_clone:
        return EXIT_REFUSED, ["Explicit clone approval is required (--approve-clone)."]

    if final_path.exists():
        return EXIT_REFUSED, [
            "A managed checkout already exists at: %s" % final_path,
            "This must be assessed with preflight.py, not overwritten, updated, or removed.",
        ]

    ok, lock, results = pre_clone_checks(lock_dir, repo_root, final_path)
    messages = [preflight_line for preflight_line in _format_results(results)]
    if not ok:
        messages.append("Pre-clone checks failed. Nothing was created. No clone was attempted.")
        return EXIT_REFUSED, messages

    parent = final_path.parent
    parent.mkdir(parents=True, exist_ok=True)

    tmp_path = Path(
        tempfile.mkdtemp(prefix="%s%s-" % (TEMP_PREFIX, final_path.name), dir=str(parent))
    )
    # tempfile.mkdtemp already created the directory; git clone needs to
    # create the target itself, so remove the empty placeholder first.
    tmp_path.rmdir()

    try:
        _clone_and_checkout(lock, tmp_path)
        if sabotage_verify:
            raise BootstrapError("simulated verification failure (self-test only)")
        _verify_temp_checkout(lock, tmp_path)
    except BootstrapError as exc:
        messages.append("[FAIL] %s" % exc)
        _safe_remove_temp(tmp_path, final_path, repo_root)
        messages.append("Temporary checkout removed. No final checkout was created.")
        return EXIT_REFUSED, messages

    tmp_path.rename(final_path)

    messages.append("Checkout created.")
    messages.append("Destination: %s" % final_path)
    messages.append("Repository: %s" % lock["source_repository"])
    messages.append("Pinned commit: %s" % lock["source_commit"])
    messages.append("HEAD is detached at the pinned commit.")
    messages.append("Working tree is clean.")
    messages.append("Dependencies were not installed. The upstream engine was not executed.")

    pf_results, _, pf_ready = preflight.run_checks(repo_root, lock_dir, final_path)
    messages.extend(_format_results(pf_results))
    if pf_ready:
        messages.append("Preflight: READY")
        messages.append(
            "Next governed action: review this Connection Slice before authorizing "
            "dependency and runtime preparation."
        )
        return EXIT_READY, messages

    messages.append("Preflight: NOT READY (unexpected after a fresh clone -- review before proceeding)")
    return EXIT_REFUSED, messages


def _format_results(results):
    lines = []
    for description, ok, detail in results:
        mark = "INFO" if ok is None else ("PASS" if ok else "FAIL")
        line = "[%s] %s" % (mark, description)
        if detail:
            line += " -- %s" % detail
        lines.append(line)
    return lines


def cmd_bootstrap(approve_clone, checkout_path_arg):
    repo_root = preflight.find_repo_root()
    final_path = resolve_checkout_path(checkout_path_arg)
    exit_code, messages = run_bootstrap(HERE, repo_root, final_path, approve_clone)
    for line in messages:
        print(line)
    return exit_code


def cmd_self_test():
    all_ok = True

    def record(name, ok):
        nonlocal all_ok
        if not ok:
            all_ok = False
        print("[%s] %s" % ("PASS" if ok else "FAIL", name))

    with tempfile.TemporaryDirectory() as tmp:
        sandbox = Path(tmp)
        fake_repo_root = sandbox / "AI_Native_LC"
        lock_dir = fake_repo_root / "skill-foundry-central" / "integrations" / "brand-presentation-agent"
        lock_dir.mkdir(parents=True)
        managed_parent = sandbox / "managed-sources"
        managed_parent.mkdir(parents=True)

        local_remote, remote_commit = _build_local_remote(sandbox / "fake-remote.git")

        good_lock = {
            "schema_version": 1,
            "integration_id": "brand-presentation-agent",
            "source_name": "BrandPresentationAgent_01",
            "source_repository": str(local_remote),
            "source_owner": "Autodesk Consulting",
            "source_branch": "main",
            "source_commit": remote_commit,
            "use_classification": "controlled-autodesk-internal",
            "connection_strategy": "whole-engine-connection-first",
            "upgrade_policy": "test",
            "managed_checkout_must_be_outside_repository": True,
            "public_distribution_approved": False,
            "production_promotion_status": "not-approved",
            "approved_plan_path": "test",
            "approved_decision_path": "test",
        }

        def write_lock(lock):
            (lock_dir / preflight.SOURCE_LOCK_FILE).write_text(json.dumps(lock), encoding="utf-8")

        write_lock(good_lock)

        # --- Case 1: missing --approve-clone refuses and creates nothing ---
        final_1 = managed_parent / "case1"
        exit_1, _ = run_bootstrap(lock_dir, fake_repo_root, final_1, approve_clone=False)
        record(
            "Self-test: missing --approve-clone refuses and creates nothing",
            exit_1 == EXIT_REFUSED and not final_1.exists(),
        )

        # --- Case 2: invalid source lock refuses and creates nothing ---
        bad_lock = dict(good_lock)
        del bad_lock["source_commit"]
        write_lock(bad_lock)
        final_2 = managed_parent / "case2"
        exit_2, _ = run_bootstrap(lock_dir, fake_repo_root, final_2, approve_clone=True)
        record("Self-test: invalid source lock refuses and creates nothing", exit_2 == EXIT_REFUSED and not final_2.exists())
        write_lock(good_lock)

        # --- Case 3: checkout path inside the repository is rejected ---
        inside_path = fake_repo_root / "skill-foundry-central" / "not-allowed"
        exit_3, _ = run_bootstrap(lock_dir, fake_repo_root, inside_path, approve_clone=True)
        record(
            "Self-test: checkout path inside the repository is rejected and creates nothing",
            exit_3 == EXIT_REFUSED and not inside_path.exists(),
        )

        # --- Case 9: wrong remote-branch commit is rejected before cloning ---
        wrong_commit_lock = dict(good_lock)
        wrong_commit_lock["source_commit"] = "0" * 40
        write_lock(wrong_commit_lock)
        final_9 = managed_parent / "case9"
        exit_9, _ = run_bootstrap(lock_dir, fake_repo_root, final_9, approve_clone=True)
        record(
            "Self-test: wrong remote-branch commit is rejected before cloning, creates nothing",
            exit_9 == EXIT_REFUSED and not final_9.exists(),
        )
        write_lock(good_lock)

        # --- Case 5/6/7/8: a real (local, offline) clone succeeds and is verified ---
        final_5 = managed_parent / "brand-presentation-agent"
        exit_5, _ = run_bootstrap(lock_dir, fake_repo_root, final_5, approve_clone=True)
        record("Self-test: correct local remote and pinned commit produce a managed checkout", exit_5 == EXIT_READY and final_5.is_dir())

        proc = _run_git(["remote", "get-url", "origin"], cwd=final_5)
        record(
            "Self-test: resulting checkout uses the expected origin",
            proc.returncode == 0
            and preflight._normalize_repo_url(proc.stdout.strip())
            == preflight._normalize_repo_url(str(local_remote)),
        )
        proc = _run_git(["rev-parse", "HEAD"], cwd=final_5)
        record(
            "Self-test: resulting checkout is at the exact pinned commit",
            proc.returncode == 0 and proc.stdout.strip() == remote_commit,
        )
        proc = _run_git(["symbolic-ref", "-q", "HEAD"], cwd=final_5)
        record(
            "Self-test: resulting checkout is detached (no symbolic HEAD)",
            proc.returncode != 0,
        )
        proc = _run_git(["status", "--porcelain"], cwd=final_5)
        record(
            "Self-test: resulting checkout is clean",
            proc.returncode == 0 and proc.stdout.strip() == "",
        )

        pf_results, _, pf_ready = preflight.run_checks(fake_repo_root, lock_dir, final_5)
        record("Self-test: a successful run passes the existing preflight", pf_ready)

        # --- Case 15: a second run against the existing final checkout refuses ---
        before_head = _run_git(["rev-parse", "HEAD"], cwd=final_5).stdout.strip()
        exit_second, _ = run_bootstrap(lock_dir, fake_repo_root, final_5, approve_clone=True)
        after_head = _run_git(["rev-parse", "HEAD"], cwd=final_5).stdout.strip()
        record(
            "Self-test: a second run against an existing final checkout refuses without modifying it",
            exit_second == EXIT_REFUSED and before_head == after_head,
        )

        # --- Case 4/12: pre-existing unrelated files in the parent remain untouched ---
        unrelated = managed_parent / "unrelated-file.txt"
        unrelated.write_text("do not touch\n", encoding="utf-8")
        run_bootstrap(lock_dir, fake_repo_root, final_5, approve_clone=True)
        record(
            "Self-test: pre-existing unrelated files in the managed parent remain untouched",
            unrelated.is_file() and unrelated.read_text(encoding="utf-8") == "do not touch\n",
        )

        # --- Case 10/11: a verification failure removes only the temp checkout ---
        final_broken = managed_parent / "broken-case"
        exit_broken, _ = run_bootstrap(
            lock_dir, fake_repo_root, final_broken, approve_clone=True, sabotage_verify=True
        )
        leftover_temp = [p for p in managed_parent.iterdir() if p.name.startswith(TEMP_PREFIX)]
        record("Self-test: a simulated verification failure leaves no final checkout", not final_broken.exists())
        record("Self-test: a simulated verification failure leaves no leftover temp directory", leftover_temp == [])
        record("Self-test: a failed run reports a nonzero exit code", exit_broken == EXIT_REFUSED)

        # --- Case 13: no package-manager or upstream execution command is
        # ever invoked. Checked structurally (via ast, not substring
        # matching) so this check cannot trigger on its own source code
        # describing what it looks for. ---
        source_text = (HERE / "bootstrap_managed_checkout.py").read_text(encoding="utf-8")
        executables = _subprocess_executables_in_source(source_text)
        allowed_executables = {"git", "sys.executable"}
        record(
            "Self-test: every subprocess call in the bootstrap source runs only git or this interpreter",
            len(executables) >= 1 and all(name in allowed_executables for name in executables),
        )

    record("Self-test: help output is available", "usage" in _capture_help().lower())

    print("\nOverall: %s" % ("PASS" if all_ok else "FAIL"))
    return EXIT_READY if all_ok else EXIT_REFUSED


def _subprocess_executables_in_source(source_text):
    """Statically extract the program name of every subprocess.run/Popen/
    call/check_output/check_call invocation in the given source, using the
    standard library's ast module (parsing, not execution). Returns a list
    of strings; an entry is None when the first argument isn't a simple
    string-literal-first list (so it cannot be verified as safe)."""
    tree = ast.parse(source_text)
    names = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        is_subprocess_call = (
            isinstance(func, ast.Attribute)
            and func.attr in ("run", "Popen", "call", "check_output", "check_call")
            and isinstance(func.value, ast.Name)
            and func.value.id == "subprocess"
        )
        if not is_subprocess_call or not node.args:
            continue
        first_arg = node.args[0]
        if (
            isinstance(first_arg, ast.BinOp)
            and isinstance(first_arg.op, ast.Add)
            and isinstance(first_arg.left, ast.List)
            and first_arg.left.elts
        ):
            # e.g. ["git"] + args -- the resulting list always starts
            # with the literal left-hand list's first element.
            first_arg = first_arg.left
        if isinstance(first_arg, ast.List) and first_arg.elts:
            first_elt = first_arg.elts[0]
            if isinstance(first_elt, ast.Constant) and isinstance(first_elt.value, str):
                names.append(first_elt.value)
            elif isinstance(first_elt, ast.Attribute) and first_elt.attr == "executable":
                names.append("sys.executable")
            else:
                names.append(None)
        else:
            names.append(None)
    return names


def _build_local_remote(bare_path):
    """Build an isolated local bare Git repository to act as a fake
    'remote' for self-testing, entirely offline. Returns (path, commit)."""
    bare_path.parent.mkdir(parents=True, exist_ok=True)
    _run_git(["init", "--bare", "-b", "main", str(bare_path)])

    work = bare_path.parent / (bare_path.name + ".work")
    _run_git(["init", "-b", "main", str(work)])
    _run_git(["config", "user.email", "bootstrap-self-test@example.invalid"], cwd=work)
    _run_git(["config", "user.name", "bootstrap-self-test"], cwd=work)
    (work / "README.md").write_text("fake upstream for self-test\n", encoding="utf-8")
    _run_git(["add", "README.md"], cwd=work)
    _run_git(["commit", "-m", "initial"], cwd=work)
    _run_git(["remote", "add", "origin", str(bare_path)], cwd=work)
    _run_git(["push", "origin", "main"], cwd=work)
    commit = _run_git(["rev-parse", "HEAD"], cwd=work).stdout.strip()
    shutil.rmtree(work)
    return bare_path, commit


def _capture_help():
    proc = subprocess.run(
        [sys.executable, str(HERE / "bootstrap_managed_checkout.py"), "--help"],
        capture_output=True,
        text=True,
    )
    return proc.stdout + proc.stderr


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Clone-only managed-checkout bootstrap for BrandPresentationAgent_01. "
        "Refuses to clone anything unless --approve-clone is passed. Never installs "
        "dependencies or executes upstream code."
    )
    parser.add_argument(
        "--approve-clone",
        action="store_true",
        help="Required to authorize the one clone-only operation. Without this flag, "
        "nothing is created and no network operation is performed.",
    )
    parser.add_argument(
        "--checkout-path",
        help="Explicit managed-checkout destination (default: %s)" % preflight.DEFAULT_CHECKOUT_PATH,
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run this bootstrap's own self-test using isolated local temporary Git "
        "repositories. Makes no network call.",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return cmd_self_test()
    return cmd_bootstrap(args.approve_clone, args.checkout_path)


if __name__ == "__main__":
    sys.exit(main())
