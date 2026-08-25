# Critical open task: owner UAT for Task Cockpit WP3

**Owner:** SkillFoundry owner

**Status:** OPEN - required before the Task Cockpit owner pilot can move beyond
conditional engineering readiness.

## Why this remains open

Engineering acceptance is complete for the local, loopback-only owner pilot,
but it cannot substitute for owner validation against the real working rhythm,
actual browser workflow, and approved live connections. The current status is
**CONDITIONALLY READY - OWNER UAT REQUIRED**. It is not a design freeze or
release approval.

## Complete when the owner has verified

1. Launch the pilot locally using the approved launcher and confirm the normal
   personal-task workflow: add, schedule, reflow, partially complete, release,
   and carry work forward.
2. Start a second local server against the same state file and confirm it fails
   with the documented actionable ownership message. Confirm a different state
   file may be used for a separate local pilot.
3. Confirm the operational constraint: one device at a time owns a synchronized
   state file. Do not use hard-linked state aliases or substitute lock sidecars.
4. Exercise project-linked task and Candidate Inbox flows using an approved
   project. Confirm project/customer semantics remain in the canonical project
   and Work Intelligence authority, while Task Cockpit retains only references
   and execution state.
5. Verify owner-only Progress Watcher gating and notification behavior with the
   intended owner identity configuration.
6. If an existing approved Microsoft connection is available, perform live
   Outlook reconciliation and record the result. If it is unavailable, record
   **NOT TESTED** rather than treating deterministic adapters as live proof.
7. Perform the required accessibility/screen-reader workflow check and record
   the result. It remains **NOT TESTED** until an actual assistive-technology
   session is completed.

## Existing engineering evidence

- `FINAL-ENGINEERING-ACCEPTANCE.md`: canonical suite 80/80, integration and
  governed validation PASS, process-ownership verification, residual-risk
  disposition, and the no-distributed-locking boundary.
- `CONCURRENCY-OWNERSHIP-REMEDIATION-3.md`: implementation and focused
  concurrency regression evidence.

## Explicitly not authorized by this task

- Design freeze, promotion, release, commit, push, merge, or any broad
  remediation.
- Treating live Outlook or screen-reader validation as passed without running
  it.
