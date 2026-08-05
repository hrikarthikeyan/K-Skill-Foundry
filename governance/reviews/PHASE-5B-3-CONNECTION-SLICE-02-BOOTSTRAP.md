# Engineering Change Review — Phase 5B-3 Connection Slice 02: Managed-Checkout Bootstrap

Based on `governance/templates/ENGINEERING_CHANGE_REVIEW.md`. Scope
authorized by `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
(Approved for governed implementation) and
`governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md` (Approved),
building on the approved Connection Slice 01
(`governance/reviews/PHASE-5B-3-CONNECTION-SLICE-01-PREFLIGHT.md`).

## Review outcome

**Approved.**

- **Slice status:** Completed and approved for integration into `main`.
- **Real implementation commit** (verified via Git, confirmed as a valid
  40-character hexadecimal ID, matching both local and remote
  `integrate/phase-5b-3-connection-slice-02-bootstrap`):
  `03828a09ee530f452d432b52901ef6148848044c`.
- Bootstrap explicit-approval behavior: verified — refuses to clone and
  creates nothing without `--approve-clone`.
- Bootstrap self-test: passed **17/17** (independently recounted during
  this review; the earlier report's "16/16" was a miscount, not a
  truncation — corrected here).
- Preflight self-test: passed 13/13 (unaffected).
- Managed checkout: **READY** per preflight. Origin matches the source
  lock exactly. HEAD matches the pinned commit
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87` exactly. Checkout is detached
  and clean. Remote-reference check: MATCH (no upstream drift).
- No dependency was added or installed. No virtual environment was
  created. No upstream code or test was executed. No source was copied
  into `AI_Native_LC`. No launcher or PowerPoint exists.
- The two self-test corrections were reviewed. One nuance worth recording
  precisely: the placeholder-path correction fixed `pre_clone_checks()`,
  which is *shared* production/self-test validation logic (not a
  test-only fixture) — but it was found and fixed during this same
  implementation session, **before** the one authorized real clone ran,
  so the actual managed checkout was built using the corrected code. The
  second correction (the `ast`-based subprocess-executable check) is
  genuinely self-test-only. Neither correction weakens bootstrap safety,
  changes the already-observed successful clone behavior, or introduces
  a dependency or broader refactor.
- Connection-first remains intact. Restructuring remains unapproved.
- Candidate status: inventoried. Promotion status: not-approved. REG-003
  and REG-007 remain unimplemented. Intake branch untouched.
- **Next governed task:** inspect and prepare the upstream runtime
  environment and dependencies — without creating the launcher or running
  the presentation workflow. That task must separately review
  `requirements.txt`, the required Python version, system tools, package
  licenses, installation location, virtual-environment strategy, exact
  installation commands, risks, and an estimated Sonnet High effort and
  session count. Nothing may be installed during that review step itself.

- **Component / files changed:**
  `skill-foundry-central/integrations/brand-presentation-agent/bootstrap_managed_checkout.py`
  (with embedded `--self-test`, matching the Slice 01 convention).

- **Integration approach:** Connection-first whole-engine reuse.

- **Project-owner decision:** Approved and active (see decision record
  above). Not re-asked in this task.

- **Explicit operation authorization:** One clone-only operation into the
  governed default location
  (`~/.ai-native-lc/managed-sources/brand-presentation-agent`) is
  authorized in this task, after all implementation tests and
  remote-reference checks pass.

- **Verified current requirement:** Create the exact approved managed
  checkout safely and repeatably without installing or executing the
  presentation engine.

- **Existing implementation reused:** Imports
  `skill-foundry-central/integrations/brand-presentation-agent/preflight.py`
  directly (sibling module, same directory) and reuses, unmodified:
  `run_checks()` (source-lock loading/validation, git/python availability,
  outside-repository path check), `remote_reference_check()`,
  `print_results()`, `is_inside()`, `_normalize_repo_url()`,
  `find_repo_root()`, and the constants `SOURCE_LOCK_FILE`,
  `DEFAULT_CHECKOUT_PATH`. `preflight.py` itself was not modified.

- **Smallest justified change:** One explicit-approval bootstrap command
  with focused local self-tests, reusing Slice 01's validation logic
  rather than duplicating it.

- **Alternative requiring no code:** Manual `git clone` and `git
  checkout` by a person. Rejected: the project owner is not a developer;
  a manual process cannot reliably enforce the exact pinned commit, safe
  cleanup on partial failure, or repeatable verification every time, and
  provides no automatic protection against overwriting an existing
  checkout.

- **New abstractions:** None.

- **New dependencies:** None. Python standard library only.

- **Current-slice estimate:** ~30,000–70,000 Sonnet High-effort tokens,
  ~1 focused session. Rough planning range, not a billing or usage
  guarantee.

- **Behavior deliberately deferred:** dependency installation; virtual
  environment creation; upstream test execution; upstream script
  execution; launcher; presentation-request handling; PowerPoint
  generation; QA execution; cross-tool adapters; promotion.

- **Tests executed:** `python3 -m py_compile` on `bootstrap_managed_checkout.py`
  and `preflight.py`; `bootstrap_managed_checkout.py --help`;
  `bootstrap_managed_checkout.py --self-test` (17/17 PASS, confirmed
  stable across 10 consecutive runs); `preflight.py --self-test` (13/13
  PASS, unaffected); the real, authorized clone
  (`--approve-clone` against the governed default path) — succeeded,
  exit code 0, preflight reported READY; independent read-only Git
  verification of the resulting checkout (work tree, origin, HEAD,
  detached state, cleanliness, no submodules); `preflight.py
  --remote-check` (MATCH); `session_manager.py validate`; `session_manager.py
  self-test`; `check_engineering_restraint.py`; `git diff --check`.

- **Defect found and fixed while writing this slice's self-test:** the
  first version of `pre_clone_checks()` validated the source lock by
  calling `preflight.run_checks()` against an artificial placeholder path
  inside the integration directory, purely to isolate "lock validation"
  from "checkout validation." That placeholder path is itself inside
  `AI_Native_LC`, so `run_checks()`'s own outside-repository check
  correctly flagged it as failing — causing every lock validation to fail
  incorrectly, even for a valid lock. Fixed by calling `run_checks()`
  once, directly against the real candidate `final_path` (which the
  caller has already confirmed does not exist), eliminating the
  placeholder entirely. A second, unrelated bug was found in the
  self-test's own "no package-manager command" check: it scanned the file
  for literal strings like `"pip"`, which matched the check's own list of
  forbidden strings inside the source file. Replaced with a structural
  check (via the standard library's `ast` module) that verifies every
  `subprocess.*` call's actual program argument is `"git"` or
  `sys.executable`, which cannot self-match.

- **Static checkout facts observed** (filename-level only; no file
  content read, no manifest executed, no DAM value inspected): no
  `.gitmodules` file. One dependency manifest present:
  `requirements.txt`. Runtime/setup documents present: `README.md`,
  `AGENTS.md`, `CLAUDE.md`. This matches the original Phase 5B-2 intake
  inventory exactly (no drift observed).

- **YAGNI and Ponytail review:**
  1. Verified requirement: create the exact approved managed checkout
     safely and repeatably without installing or executing the
     presentation engine.
  2. Automated bootstrap was needed (not a manual clone) because the
     project owner is not a developer and a manual process cannot
     reliably enforce exact-commit pinning, safe cleanup on partial
     failure, protection against overwriting an existing checkout, or
     repeatable verification every time.
  3. Existing Slice 01 behavior reused: `preflight.py`'s `run_checks()`,
     `remote_reference_check()`, `print_results()`, `is_inside()`,
     `_normalize_repo_url()`, `find_repo_root()`, and its constants —
     imported directly, not duplicated; `preflight.py` itself unmodified.
  4. Deliberately not implemented: dependency installation, virtual
     environment, upstream script/test execution, launcher, request
     handling, PowerPoint generation, QA execution, cross-tool adapters,
     promotion, and any update/upgrade/repair/force/reset/clean/install/
     run/launch/background-update/multi-engine/JSON-output/plugin CLI
     option.
  5. No dependency was added.
  6. No upstream behavior was duplicated — only Git plumbing is used.
  7. Automatic updating was avoided — no update/upgrade command exists.
  8. Installation was deferred.
  9. Launcher development was deferred.
  10. PowerPoint execution was deferred.
  11. The command protects existing user data: explicit safety checks
      (home directory, repository root, managed-sources parent, existing
      final checkout, near-root paths, and temp-directory name-prefix
      guards) run before any recursive removal; self-tests confirm
      pre-existing unrelated files in the managed parent are never
      touched and an existing final checkout is never modified.
  12. This is the smallest coherent managed-checkout bootstrap: one file,
      reusing Slice 01 logic via direct import, a four-flag CLI.

  **Conclusion supported by the diff:** connection-first remains
  preserved; the upstream engine remains intact; no restructuring
  occurred; no dependency was added; no installation or execution
  occurred; the launcher remains deferred.

- **Security and rights controls preserved:** No credential is written
  to any file or log. `GIT_LFS_SKIP_SMUDGE=1` prevents automatic DAM/font
  content download. No submodule is initialized. No DAM reference, asset,
  or font is copied into `AI_Native_LC`.

- **Accessibility preserved:** Not applicable (command-line tool; plain
  text output for a nontechnical reader).

- **Provenance preserved:** The managed checkout's own `.git` history is
  its provenance; `source-lock.json` (Slice 01, unmodified) remains the
  governance-side provenance record.

- **Unrelated changes excluded:** No renderer, DAM, brand, launcher, or
  presentation-generation code was created or touched. `preflight.py` was
  not modified. No unrelated cleanup or refactoring was bundled into this
  change.
