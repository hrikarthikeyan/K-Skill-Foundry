# Engineering Restraint Register

Findings from `SYSTEM_WIDE_ENGINEERING_AUDIT.md` that warrant a tracked
decision. Not every audit observation becomes a work item — only findings
with clear current evidence are marked for targeted change; everything
else is explicitly deferred or requires no action.

Statuses: no change required; proposed; awaiting evidence; approved for
targeted change; deferred under YAGNI; completed.

---

## REG-001: CLAUDE.md / AGENTS.md content drift risk

- **Component:** Root governance documentation
- **Finding:** `CLAUDE.md` and `AGENTS.md` cover overlapping ground as two
  independently maintained free-text documents rather than one shared
  source.
- **Evidence:** Structural comparison only; no actual drift has occurred —
  both files have stayed in sync across every phase to date.
- **Risk:** Low today; would grow if the two files were edited
  independently over many future phases without cross-checking.
- **Verified current need:** None yet — no drift has actually happened.
- **Recommendation:** Watch only. Revisit if an actual inconsistency is
  ever found between the two files.
- **Priority:** Low
- **Dependency on other work:** None
- **Status:** no change required

---

## REG-002: session_manager.py self-test assertions too shallow

- **Component:** Session-management system (`scripts/session_manager.py`)
- **Finding:** `self-test`'s assertions check that fields are populated,
  not their exact content.
- **Evidence:** Three real defects — a git-status parsing bug that
  truncated the first changed filename, a doubled archive path in
  `SESSION_LOG.md`, and mislabeled "unfinished work" text — were found
  only by running real sign-offs in Phase 5A/5B-1. `self-test` passed
  13/13 both before and after those bugs existed, because it never
  checked the exact string content of `changed_files` or the archive path.
- **Risk:** Medium — future regressions in these same code paths could
  again go undetected by `self-test`.
- **Verified current need:** Yes — directly demonstrated by three real
  bugs that escaped the existing test.
- **Recommendation:** Strengthen `self-test` to assert exact expected
  values (e.g. the literal filename list, the literal archive path
  string) for the fields where the three known bugs occurred, rather than
  only checking presence/type.
- **Priority:** Medium
- **Dependency on other work:** None
- **Status:** completed
- **Implemented on branch:** `fix/reg-002-session-self-test-content`
- **Implementation scope:** Focused self-test content and semantic
  assertions only (6 new checks: exact archive-path content, exact
  "Unfinished work" section content plus two mislabeling checks, and an
  exact-filename changed-file-parsing regression against an isolated,
  throwaway git repository). No production command, file format, or
  interface was changed — `core_sign_in`, `core_sign_off`,
  `render_handoff_md`, and `_append_session_log_row` are untouched.
- **No dependency added:** Confirmed — Python standard library only
  (`subprocess`, `tempfile`, `shutil`, `pathlib`, all already imported).
- **No production workflow redesign:** Confirmed — only `cmd_self_test`
  gained checks, plus two small private test-only helper functions
  (`_extract_markdown_section`, `_build_fake_git_repo_with_known_changes`).
- **Tests actually executed:** `python3 -m py_compile
  scripts/session_manager.py` (pass); `python3 scripts/session_manager.py
  --help` (unchanged); `python3 scripts/session_manager.py validate`
  (31/31 pass); `python3 scripts/session_manager.py self-test` (19/19
  pass, up from 13/13); each of the 3 new regression checks was also
  verified to independently FAIL when the corresponding original bug was
  temporarily, manually reintroduced (uncommitted) and re-tested, then
  fully reverted before committing — confirming the new checks actually
  detect what they claim to.
- **Commit ID:** `bdc3c3e337eada5c28ffd51e078e4723caaef8eb` (verified via
  Git as a valid 40-character hexadecimal ID, matching both local and
  remote `fix/reg-002-session-self-test-content`).
- **Review outcome:** Approved. See
  `governance/reviews/REG-002-session-manager-self-test.md` for the full
  review record.

---

## REG-003: Shared templates for common intake report types

- **Component:** Candidate manifests and reports
  (`skill-foundry-intake/candidates/*`)
- **Finding:** Roughly 9 report types (`SOURCE_PROVENANCE.md`,
  `REPOSITORY_INVENTORY.md`, `DEPENDENCY_REVIEW.md`,
  `SECURITY_STATIC_REVIEW.md`, `PORTABILITY_REVIEW.md`,
  `DECOMPOSITION_PLAN.md`, `INTAKE_DECISION.md`, `CAPABILITY_MAP.md`,
  `git-tree.tsv`) have no reusable template, unlike
  `candidate-manifest.yaml`.
- **Evidence:** Both real intakes to date (CursorTemplateDevelopment,
  BrandPresentationAgent_01) produced very similar section structures for
  these report types, written freehand each time — two independent,
  demonstrated occurrences of the same shape.
- **Risk:** Low-to-medium — inconsistency between future intakes' report
  structure, and repeated effort re-deriving the same shape each time.
- **Verified current need:** Yes — two real intakes have already shown
  the repeated pattern.
- **Recommendation:** Create template files for these report types under
  `skill-foundry-intake/templates/`, mirroring the existing
  `candidate-manifest.yaml` template, based on the structure already
  proven across both completed intakes.
- **Priority:** Medium
- **Dependency on other work:** None — can be done independently of any
  specific future intake.
- **Status:** completed
- **Implementation scope:** Nine template files added under
  `skill-foundry-intake/templates/` (`SOURCE_PROVENANCE.md`,
  `REPOSITORY_INVENTORY.md`, `DEPENDENCY_REVIEW.md`,
  `SECURITY_STATIC_REVIEW.md`, `PORTABILITY_REVIEW.md`,
  `DECOMPOSITION_PLAN.md`, `INTAKE_DECISION.md`, `CAPABILITY_MAP.md`,
  `git-tree.tsv`), matching `candidate-manifest.yaml`'s existing
  copy-and-fill-in convention. Each mirrors the section structure actually
  proven across both completed intakes (CursorTemplateDevelopment,
  BrandPresentationAgent_01), whose real reports were re-read directly
  from `skill-foundry-intake/candidates/` to derive the shared shape — not
  invented speculatively. No existing candidate report was modified.
- **No dependency added:** Confirmed — plain Markdown/TSV template files
  only.

---

## REG-004: Automated YAML validation for tracked-repos files

- **Component:** Repository tracking (`tracked-repos/*.yaml`)
- **Finding:** No automated check validates
  `tracked-repos/repositories.yaml` / `current-state.yaml` syntax; this
  has been done manually every phase via Ruby's bundled YAML parser.
- **Evidence:** No parse failure has ever occurred in practice.
- **Risk:** Low.
- **Verified current need:** None yet.
- **Recommendation:** Do not build this now. Revisit only if a real YAML
  syntax error in these files actually causes a problem.
- **Priority:** Low
- **Dependency on other work:** None
- **Status:** deferred under YAGNI

---

## REG-005: skill-foundry-central components/tests subcategory scheme unproven

- **Component:** Central project structure
  (`skill-foundry-central/components/*`, `skill-foundry-central/tests/*`)
- **Finding:** Five component categories and four test categories exist
  as empty folders; no promoted component has yet validated whether these
  are the right categories.
- **Evidence:** None yet — no component has been promoted.
- **Risk:** Low (empty folders cost nothing to maintain).
- **Verified current need:** None yet.
- **Recommendation:** Leave the folders as-is; revisit the categorization
  only once real components are promoted and reveal what's actually
  needed.
- **Priority:** Low
- **Dependency on other work:** Depends on the first real component
  promotion (not yet scheduled).
- **Status:** deferred under YAGNI

---

## REG-006: Do not integrate check_engineering_restraint.py into session_manager.py validate

- **Component:** Session validation (`scripts/session_manager.py`
  `validate` command) and the new governance checker
  (`scripts/check_engineering_restraint.py`)
- **Finding:** Considered calling the new governance checker from inside
  `session_manager.py`'s existing `validate` command.
- **Evidence:** `scripts/` is not a Python package; importing one script
  from the other would require `sys.path` manipulation, coupling two
  currently independent, independently-testable scripts. It would also
  change `validate`'s existing, already-documented output (referenced as
  "31/31 checks" across prior phase reports) in a way that is not a small,
  direct change.
- **Risk:** Low either way; the risk of integrating now is unnecessary
  coupling and a behavior change to an established command, for no
  demonstrated current problem with running two separate commands.
- **Verified current need:** None — no one has hit a real problem from
  running `python3 scripts/session_manager.py validate` and
  `python3 scripts/check_engineering_restraint.py` as two separate
  commands.
- **Recommendation:** Keep the two checkers separate. Document
  `check_engineering_restraint.py` as a required, separate validation
  command alongside `session_manager.py validate`, run independently.
  Revisit only if running two commands actually becomes a demonstrated
  problem.
- **Priority:** Low
- **Dependency on other work:** None
- **Status:** deferred under YAGNI

---

## REG-007: session_manager.py core_sign_off reuses stale sign-in-time branch value

- **Component:** Session-management system (`scripts/session_manager.py`,
  `core_sign_off`)
- **Finding:** `core_sign_off` sets the recorded `"branch"` field to
  `current.get("branch")` — the value captured once at sign-in — instead of
  re-querying the actual current branch via `git_branch_show_current(repo_root)`
  at sign-off time. `end_commit`, on the very next line, is computed
  correctly by calling `git_rev_parse_head(repo_root)` fresh at sign-off.
  Only `branch` has this defect; `end_commit` does not.
- **Evidence:** Demonstrated directly during the Phase 5B-3 planning task
  and confirmed during its independent review: a session was signed in on
  `main`, the tool then created and checked out
  `plan/phase-5b-3-decomposition-prep`, did all its work and its only
  commit there, and signed off from that branch. The resulting handoff and
  archive both recorded `Branch: main` — the sign-in-time branch — even
  though the actual branch at sign-off, and the branch the commit was made
  on, was `plan/phase-5b-3-decomposition-prep`.
- **Affected handoff and session metadata:** `LATEST_HANDOFF.md` (until
  overwritten by the next sign-off) and the permanent archived pair
  `sessions/archive/2026/2026-08-04/20260804-215805-claude-code.md` and
  `.json` (session ID `20260804-215805-claude-code`) each show
  `Branch: main` where the true branch was
  `plan/phase-5b-3-decomposition-prep`. `sessions/SESSION_LOG.md`'s row for
  that session has no branch column and is unaffected. No other archived
  session is known to be affected — this is the first demonstrated
  occurrence of a sign-in-on-`main`-then-branch-then-sign-off sequence, not
  a broader retroactive claim about earlier sessions.
- **Nature of defect — metadata only, not production behavior:** This is a
  recording/reporting defect in the human- and machine-readable session
  record. It does not affect whether sign-in or sign-off succeed, the
  active/inactive session state machine, which files are written,
  credential scanning, archive-path construction, or any Git operation
  actually performed. No commit, push, or file change made during an
  affected session was itself incorrect — only the `Branch:` field of the
  record describing that session is wrong.
- **Risk:** Medium — this project's own established convention (sign in on
  `main`, then branch for the actual work, as used for both REG-002 and
  Phase 5B-3) triggers this defect every time, silently, with no error or
  warning. It undermines trust in the session-continuity system's own
  records, which this project relies on for cross-tool handoff.
- **Verified current need:** Yes — directly demonstrated, not hypothetical
  (see Evidence).
- **Recommendation:** In `core_sign_off`, replace
  `"branch": current.get("branch")` with a fresh call to
  `git_branch_show_current(repo_root)` at sign-off time, mirroring how
  `end_commit` is already computed fresh on the adjacent line. Keep
  `current.get("branch")` available only as a separately-named "starting
  branch" value if a future need for that distinction is demonstrated —
  not speculatively added now.
- **Required regression coverage:** `self-test` must add a case that signs
  in (recording branch A), checks out a different branch B, signs off, and
  asserts the resulting record's `branch` field equals B, not A —
  reproducing this exact scenario, in the same spirit as the exact-content
  regression checks REG-002 added for the three defects found in Phase
  5A/5B-1.
- **Scope restriction:** Any future fix must be limited to this one field
  in `core_sign_off` and its regression test. No unrelated refactoring of
  `session_manager.py`, no change to `core_sign_in`, `render_handoff_md`,
  `_append_session_log_row`, or any other function, and no change to the
  already-correct `start_commit`/`end_commit` handling.
- **Priority:** Medium
- **Dependency on other work:** None
- **Status:** completed
- **Implemented on:** `main`, commit `5e7e43c2d918074981762eae632dff3c73d0a7bc`
  ("fix(session-manager): capture current branch on sign-off").
- **Implementation scope:** Matches the recommendation exactly —
  `core_sign_off` now sets `"branch"` to a fresh
  `git_branch_show_current(repo_root)` call, falling back to
  `current.get("branch")` only if that call returns nothing. No other
  field or function was touched.
- **Regression coverage added:** The exact scenario this entry required —
  sign in on one branch, check out a different branch, sign off, assert
  the recorded `branch` equals the post-sign-in branch — is now a
  self-test case ("Branch refresh regression: sign-off records
  post-sign-in branch").
- **Tests actually executed:** `python3 scripts/session_manager.py
  self-test` — 19/19 checks PASS, including the new branch-refresh
  regression case.
- **Implementation status:** Not implemented. This entry documents and
  scopes the defect only. Implementation requires separate governance
  authorization, following the same propose-then-approve-then-implement-
  then-review pattern already established for REG-002.
- **Historical record treatment:** The archived files identified above are
  not modified. `sessions/README.md` documents `sessions/archive/` as "the
  permanent record of every completed session"; per that convention, the
  defect and the specific affected session ID are documented here instead
  of altering the historical record.
