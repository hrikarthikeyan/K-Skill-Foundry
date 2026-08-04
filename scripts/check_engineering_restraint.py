#!/usr/bin/env python3
"""Minimal governance checker for the Engineering Restraint policy.

Standard-library only. Read-only: never writes, deletes, or modifies any
repository file, and never makes a network call. Verifies objective facts
only (files exist, required headings are present, adapters reference the
canonical policy) -- it does not judge subjective code quality.
"""

import argparse
import sys
import tempfile
from pathlib import Path

POLICY_FILE = "ENGINEERING_RESTRAINT.md"

REQUIRED_POLICY_HEADINGS = [
    "## Core principle",
    "## Decision ladder",
    "## Connection-first versus restructuring decision gate",
    "## Refactoring rules",
    "## Dependency rules",
    "## Mandatory safety exceptions",
    "## Promotion gate",
]

CLAUDE_MD_FILE = "CLAUDE.md"
CONNECTION_FIRST_MARKER = "connection-first"
SONNET_HIGH_MARKER = "Sonnet High"
REVIEW_TEMPLATE_FILE = "governance/templates/ENGINEERING_CHANGE_REVIEW.md"
REVIEW_TEMPLATE_INTEGRATION_MARKER = "Connection-first Sonnet High token estimate"

# Files that must reference the canonical policy (by filename or relative path).
REQUIRED_REFERENCING_FILES = [
    "CLAUDE.md",
    "AGENTS.md",
    "WORKSPACE.md",
    "START_HERE.md",
    "SESSION_PROTOCOL.md",
    ".github/copilot-instructions.md",
    ".cursor/rules/session-continuity.mdc",
    ".cursor/rules/engineering-restraint.mdc",
]

REQUIRED_GOVERNANCE_FILES = [
    "governance/templates/ENGINEERING_CHANGE_REVIEW.md",
    "governance/templates/REFACTOR_DECISION.md",
    "governance/PROMOTION_GATE.md",
    "governance/SYSTEM_WIDE_ENGINEERING_AUDIT.md",
    "governance/ENGINEERING_RESTRAINT_REGISTER.md",
]

PROMOTION_GATE_FILE = "governance/PROMOTION_GATE.md"

ADR_0006_FILE = "skill-foundry-central/decisions/ADR-0006-system-wide-yagni-ponytail-governance.md"

# Files that must reference (not duplicate) the canonical policy. A "full
# copy" is detected heuristically: if a referencing file contains more than
# this many of the canonical policy's own heading lines verbatim, it is
# likely a pasted duplicate rather than a short reference.
DUPLICATE_HEADING_THRESHOLD = 3


def find_repo_root():
    script_path = Path(__file__).resolve()
    return script_path.parent.parent


def read_text_or_none(path):
    if path.is_file():
        try:
            return path.read_text(encoding="utf-8")
        except OSError:
            return None
    return None


def extract_headings(text):
    return [line.strip() for line in text.splitlines() if line.strip().startswith("#")]


def run_checks(repo_root):
    results = []

    def check(description, ok, detail=""):
        results.append((description, ok, detail))

    policy_path = repo_root / POLICY_FILE
    policy_text = read_text_or_none(policy_path)
    check("Canonical policy exists: %s" % POLICY_FILE, policy_text is not None)

    if policy_text is not None:
        for heading in REQUIRED_POLICY_HEADINGS:
            check(
                "Policy contains heading: %s" % heading,
                heading in policy_text,
            )
        policy_headings = set(extract_headings(policy_text))
    else:
        policy_headings = set()

    for rel in REQUIRED_REFERENCING_FILES:
        path = repo_root / rel
        text = read_text_or_none(path)
        exists = text is not None
        check("Required file exists: %s" % rel, exists)
        if exists:
            references_policy = POLICY_FILE in text
            check("References canonical policy: %s" % rel, references_policy)

            if policy_headings:
                file_headings = set(extract_headings(text))
                overlap = policy_headings & file_headings
                is_duplicate = len(overlap) > DUPLICATE_HEADING_THRESHOLD
                check(
                    "Not a duplicated copy of the policy: %s" % rel,
                    not is_duplicate,
                    "found %d shared headings: %s" % (len(overlap), sorted(overlap))
                    if is_duplicate
                    else "",
                )

    for rel in REQUIRED_GOVERNANCE_FILES:
        path = repo_root / rel
        check("Required governance file exists: %s" % rel, path.is_file())

    gate_text = read_text_or_none(repo_root / PROMOTION_GATE_FILE)
    check(
        "%s references the canonical policy" % PROMOTION_GATE_FILE,
        gate_text is not None and POLICY_FILE in gate_text,
    )

    check("ADR-0006 exists: %s" % ADR_0006_FILE, (repo_root / ADR_0006_FILE).is_file())

    claude_text = read_text_or_none(repo_root / CLAUDE_MD_FILE)
    check(
        "%s references the mandatory connection-first decision" % CLAUDE_MD_FILE,
        claude_text is not None and CONNECTION_FIRST_MARKER in claude_text.lower(),
    )
    check(
        "%s requires Sonnet High token and focused-session estimates" % CLAUDE_MD_FILE,
        claude_text is not None and SONNET_HIGH_MARKER in claude_text,
    )

    review_template_text = read_text_or_none(repo_root / REVIEW_TEMPLATE_FILE)
    check(
        "%s contains the integration-approach fields" % REVIEW_TEMPLATE_FILE,
        review_template_text is not None
        and REVIEW_TEMPLATE_INTEGRATION_MARKER in review_template_text,
    )

    return results


def print_results(results):
    all_ok = True
    for description, ok, detail in results:
        mark = "PASS" if ok else "FAIL"
        if not ok:
            all_ok = False
        line = "[%s] %s" % (mark, description)
        if detail and not ok:
            line += " -- %s" % detail
        print(line)
    print("\nOverall: %s" % ("PASS" if all_ok else "FAIL"))
    return all_ok


def cmd_check(repo_root):
    results = run_checks(repo_root)
    all_ok = print_results(results)
    return 0 if all_ok else 1


def cmd_self_test():
    """Build isolated pass/fail fixtures in a temp dir and confirm the
    checker's own logic correctly distinguishes them. Never touches the
    real repository."""
    all_ok = True

    def record(name, ok, detail=""):
        nonlocal all_ok
        mark = "PASS" if ok else "FAIL"
        if not ok:
            all_ok = False
        line = "[%s] %s" % (mark, name)
        if detail and not ok:
            line += " -- %s" % detail
        print(line)

    with tempfile.TemporaryDirectory() as tmp:
        sandbox = Path(tmp)

        # --- Case 1: a fully compliant fixture should pass every check ---
        good_root = sandbox / "good"
        _build_fixture(good_root, complete=True)
        good_results = run_checks(good_root)
        record(
            "Self-test: compliant fixture passes all checks",
            all(ok for _, ok, _ in good_results),
            str([d for d, ok, _ in good_results if not ok]),
        )

        # --- Case 2: a missing policy file should fail ---
        bad_root = sandbox / "bad"
        _build_fixture(bad_root, complete=True)
        (bad_root / POLICY_FILE).unlink()
        bad_results = run_checks(bad_root)
        policy_check = next(
            (ok for d, ok, _ in bad_results if d == "Canonical policy exists: %s" % POLICY_FILE),
            None,
        )
        record(
            "Self-test: missing policy file is detected",
            policy_check is False,
        )

        # --- Case 3: a file that pastes a full copy of the policy should be
        #     flagged as a duplicate, not treated as a valid reference ---
        dup_root = sandbox / "dup"
        _build_fixture(dup_root, complete=True)
        policy_text = (dup_root / POLICY_FILE).read_text(encoding="utf-8")
        claude_path = dup_root / "CLAUDE.md"
        claude_path.write_text(
            claude_path.read_text(encoding="utf-8") + "\n\n" + policy_text,
            encoding="utf-8",
        )
        dup_results = run_checks(dup_root)
        dup_check = next(
            (
                ok
                for d, ok, _ in dup_results
                if d == "Not a duplicated copy of the policy: CLAUDE.md"
            ),
            None,
        )
        record(
            "Self-test: pasted full copy of the policy is detected",
            dup_check is False,
        )

        # --- Case 4: CLAUDE.md missing the connection-first marker should
        #     fail that specific check, not silently pass ---
        missing_marker_root = sandbox / "missing-marker"
        _build_fixture(missing_marker_root, complete=True)
        (missing_marker_root / CLAUDE_MD_FILE).write_text(
            "See %s.\n" % POLICY_FILE, encoding="utf-8"
        )
        missing_marker_results = run_checks(missing_marker_root)
        marker_check = next(
            (
                ok
                for d, ok, _ in missing_marker_results
                if d
                == "%s references the mandatory connection-first decision"
                % CLAUDE_MD_FILE
            ),
            None,
        )
        record(
            "Self-test: CLAUDE.md missing the connection-first marker is detected",
            marker_check is False,
        )

    print("\nOverall: %s" % ("PASS" if all_ok else "FAIL"))
    return 0 if all_ok else 1


def _build_fixture(root, complete):
    root.mkdir(parents=True, exist_ok=True)
    (root / ".github").mkdir(parents=True, exist_ok=True)
    (root / ".cursor" / "rules").mkdir(parents=True, exist_ok=True)
    (root / "governance" / "templates").mkdir(parents=True, exist_ok=True)
    (root / "skill-foundry-central" / "decisions").mkdir(parents=True, exist_ok=True)

    policy_body = "\n\n".join(["# Engineering Restraint Policy"] + REQUIRED_POLICY_HEADINGS)
    (root / POLICY_FILE).write_text(policy_body + "\n", encoding="utf-8")

    reference_line = "See %s.\n" % POLICY_FILE
    for rel in REQUIRED_REFERENCING_FILES:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        content = reference_line
        if complete and rel == CLAUDE_MD_FILE:
            content += "Follow connection-first. Claude Code Sonnet High estimate required.\n"
        path.write_text(content, encoding="utf-8")

    for rel in REQUIRED_GOVERNANCE_FILES:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        content = "placeholder\n"
        if complete and rel == REVIEW_TEMPLATE_FILE:
            content += REVIEW_TEMPLATE_INTEGRATION_MARKER + "\n"
        path.write_text(content, encoding="utf-8")

    (root / PROMOTION_GATE_FILE).write_text(reference_line, encoding="utf-8")

    adr_path = root / ADR_0006_FILE
    adr_path.parent.mkdir(parents=True, exist_ok=True)
    adr_path.write_text("# ADR-0006\n\nStatus: Proposed\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Read-only governance checker for ENGINEERING_RESTRAINT.md."
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run the checker's own self-test using isolated temporary fixtures.",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return cmd_self_test()

    repo_root = find_repo_root()
    return cmd_check(repo_root)


if __name__ == "__main__":
    sys.exit(main())
