# Task Cockpit WP3 Phase B test report

## Entry and baseline

- Phase B evidence gate: PASS with verdict
  `PROCEED_PHASE_B_WITH_KNOWN_BLOCKERS`.
- Landscape contract before change: PASS.
- Pre-change integrated Task Cockpit suite: 46/46 PASS.
- Branch/HEAD: `codex/task-cockpit-owner-pilot-wp1` at
  `342060fe97a4aecbe78fea6d96d08b5df1947344`.
- Staged paths: 0.
- Baseline tracked diff SHA-256:
  `b570edb77cc0677f87b4619c4a58f8bbf8e1ea9468a698fe3245a3fbf7291a68`.

## Focused tests

Command: Python unittest for WP3 boundary, WP2 candidate, signal, and UI security
modules.

Final result: 26/26 PASS. One first-run failure was a stale assertion expecting
the old `Unassigned` UI label; the product correctly used `Personal`. Only that
assertion was updated before the passing rerun.

## Integrated and package tests

- Task Cockpit integrated component suite: 56/56 PASS.
- Original WP3 landscape tools: 7/7 PASS.
- WP3B+C package tools: 12/12 PASS.
- JavaScript syntax (`node --check`): PASS.
- Python compile for component and tests: PASS.

One first integrated run had 55 passing checks and one stale schema-version
assertion expecting v2. The assertion and test name were updated to v3; the full
rerun passed 56/56.

## Governance and integration checks

- Engineering restraint: 42 PASS, 0 FAIL.
- Capability catalogue: PASS; 47 canonical records.
- Onboarding sync check: PASS.
- In-place governed validation: PASS.
- Governed validation `failure_count`: 0.
- Governed validation file count: 411.
- Post-change landscape contract: PASS.
- Git tracked and cached diff checks: PASS.
- Static scan of Phase B files for personal absolute paths, private keys, bearer
  values, common access-key pattern, and trailing whitespace: no findings.

## Boundary fixtures

- No-state/source review: `A_OR_REVIEW`, correctly requiring fixture review.
- Reference-only state: Scenario A.
- Project semantic-content state: Scenario C.
- Ambiguous project-label state: Scenario C.

The package probe prints record shapes only and did not print synthetic semantic
values.

## Phase A blocker disposition

- `G-01`: PASS with available evidence. Process inspection found no process whose
  command line referenced the feature worktree, and status/tracked-diff hashes
  remained stable over two observation windows. This is local process assurance,
  not a distributed lock.
- `A-01`: PASS. In-place governed validation completed with `failure_count=0`.
- `B-04`: PASS through source/schema plus positive and negative fixtures.
- `B-05`: PASS through reference-only enforcement and immutable-ID negative.

## Not live-tested

- Live Outlook calendar/mail: BLOCKED, no approved connection in this run.
- Live Teams: BLOCKED, no approved connection in this run.
- Browser/OS notification delivery: NOT TESTED.
- Miro: NOT TESTED and out of scope.
- Keyboard-only, screen-reader, and final contrast UAT: MANUAL UAT REQUIRED.
