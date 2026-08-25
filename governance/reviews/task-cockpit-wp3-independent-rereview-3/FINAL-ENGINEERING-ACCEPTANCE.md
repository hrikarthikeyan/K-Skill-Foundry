# Task Cockpit WP3 final engineering acceptance

Date: 2026-08-25

## Engineering verdict

**CONDITIONALLY READY — OWNER UAT REQUIRED**

The implementation is engineering-acceptable for the experimental,
owner-controlled local pilot. This is not a design-freeze, release, or
distributed-deployment decision. Live Outlook and screen-reader verification
remain outstanding.

## Independently executed tests

All commands used the real feature worktree as repository root.

| Check | Result |
| --- | --- |
| Canonical Task Cockpit suite | PASS, 80/80 |
| Context Manager | PASS, 11/11 |
| Work Intelligence | PASS, 29/29 |
| Work Intelligence assurance | PASS, 3/3 |
| Work Intelligence real-context chain | PASS, 3/3 |
| Work Intelligence state | PASS, 11/11 |
| WP3 landscape tools | PASS, 7/7 |
| Validation-engine tests | PASS, 23/23 |
| Upstream Wave-1 integration | PASS |
| Capability catalogue integrity | PASS, 47 canonical / 42 user-facing |
| Onboarding synchronization check | PASS, current |
| Git diff whitespace check | PASS |

The Task Cockpit suite includes the pre-existing threaded read-modify-write
transaction regression and the remediation-3 real second-server rejection
test.

## Governed validation

The first restricted-sandbox invocation reported two environmental failures:
the sandbox denied the onboarding validation test's temporary write-and-restore
probe and denied the Task Cockpit loopback socket. The exact full governed
validator was then rerun from the real worktree with those local permissions.

- `overall_status`: `PASS`
- `failure_count`: `0`
- governed files: `416`
- repository fingerprint:
  `c108be3726d3fe8ac3b4e982354417d693f00292e0831955ee408d3f679179e8`
- validation run:
  `20260825T130548071035Z-6af8c98d11cb`

The release manifest SHA-256 was
`376e15c4f3021ff0beae13d2c56ae1ea0c66bc2bd77faea0cce6c9dda763754a`
both before and after the validator's temporary probe.

## Concurrency ownership verdict

**PASS for the supported local owner-pilot deployment.**

- `app.py` constructs `StateFileOwnership` and successfully acquires it before
  mutable `JsonStore` construction.
- The supported POSIX launcher and Windows PowerShell launcher both delegate to
  that guarded `app.py`. No other supported production HTTP/server entry point
  was found. Direct `JsonStore` construction occurs in tests and library use,
  not as a separate supported production server.
- Canonical tests proved first ownership, same-state rejection, different-state
  ownership, normal release, and real second-server rejection.
- A separate temporary subprocess probe independently proved same-state
  rejection, different-state ownership, symlink-parent path convergence, and
  reacquisition after forced process termination.
- The existing in-process `threading.RLock` transaction boundary remains in
  place.

The ownership mechanism is an OS-local file lock. Deployment remains one device
at a time for a given synchronized state. No distributed-locking claim is made.

## SkillFoundry integration verdict

**PASS.** Canonical SkillFoundry project identity and approved Work Intelligence
records remain authoritative for project/customer semantics. Task Cockpit stores
only validated project references plus local execution state, and presents the
owner's task/calendar execution view. Candidate intake remains review-first.
Outlook is a calendar projection and reconciliation path; the local Task Cockpit
JSON remains the personal task master, and Outlook deletion does not delete a
task.

## Residual-risk disposition

Two external hardening observations were reproduced in temporary storage:

1. A deliberately symlinked `.lock` sidecar is followed rather than rejected.
2. Two hard-linked names for the same state inode receive different sidecars and
   can be independently locked.

Neither is release-blocking for this owner-controlled, loopback-only,
single-device pilot. Both require deliberate local filesystem manipulation and
are outside the supported launch/configuration path. The pilot conditions are:
do not create or replace lock sidecars, do not hard-link the state file, and do
not run the same synchronized state from multiple devices. These observations
would require reassessment before any shared-host, untrusted-local-user, or
distributed deployment.

## Missing-fixture disposition

The following historical WP3BC files remain unavailable and were not recreated:

- `external-tests/wp3bc/fixtures/250826-0650-STATE-REFERENCE-ONLY.json`
- `external-tests/wp3bc/fixtures/250826-0650-STATE-PROJECT-CONTENT.json`
- `external-tests/wp3bc/fixtures/250826-0650-STATE-AMBIGUOUS-PROJECT.json`

This is a historical package-reproducibility gap, but not an engineering blocker
for the owner pilot. Current canonical tests independently construct and verify
equivalent cases: valid reference-only schema-v3 state, project semantic-content
rejection, label/identity ambiguity rejection, malformed/missing identities,
duplicate immutable identity, forged/unapproved references, stale references,
and preservation of blocked legacy state. Preserved Phase B, remediation, and
remediation-2 evidence also records the original fixture outcomes.

## Remaining owner/live UAT

- Owner workflow UAT in the actual browser, including task/candidate flows,
  scheduling/reflow, progress watcher behavior, and clear second-launch recovery
  messaging.
- Live approved Outlook connection and reconciliation: **NOT TESTED**.
- Screen-reader workflow and announcements: **NOT TESTED**.
- Operational confirmation that one device owns a synchronized state at a time
  and that no hard-linked state aliases or substituted lock sidecars are used.

## Git/worktree status

- Branch: `codex/task-cockpit-owner-pilot-wp1`
- HEAD: `342060fe97a4aecbe78fea6d96d08b5df1947344`
- Staged paths: `0`
- The pre-existing dirty tracked and untracked worktree was preserved.
- This review added only this evidence directory.
- Product code changed by this review: NO
- Tests changed by this review: NO
- Committed: NO
- Pushed: NO
- Merged: NO
- Promoted: NO
- Design frozen: NO

## Independent review tooling note

A secondary read-only Bugbot review was requested. It first paused for a review
mode selection and, after receiving the engineering selection, did not return
findings within repeated bounded waits. It was stopped without modifying files.
The verdict above does not treat that incomplete tool run as evidence; it is
based on the directly observed checks documented here.
