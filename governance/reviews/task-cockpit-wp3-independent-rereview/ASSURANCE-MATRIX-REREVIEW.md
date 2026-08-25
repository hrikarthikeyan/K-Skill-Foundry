# Assurance Matrix — Independent Re-review

## Determinative matrix

| Area | Independent evidence | Result |
|---|---|---|
| Project state is reference/execution-only on governed create | Model and service tests reject title, finish line, evidence, and summary for project-linked records | PASS |
| Canonical project identity | Duplicate-root adversarial probe accepted two roots sharing one immutable ID | FAIL |
| Approved Work Intelligence reference at ingress | Missing, foreign, traversal, absolute, malformed, and static symlink references rejected | PASS |
| Canonical authority on persisted state | Forged schema-v3 reference loaded without root or approved record | FAIL |
| Canonical authority on later mutations | Update and scheduling succeeded after project identity removal | FAIL |
| Cross-project deduplication | Different valid IDs remain separate; copied roots with one ID collapse silently | FAIL |
| Candidate association atomicity | Invalid association retained original candidate; valid association saved atomically | PASS |
| Provenance retention | Association lost original source URL when `provenance_ref` was blank | FAIL |
| Migration empty evidence | Default `none` evidence migrated to v3; semantic evidence remained blocked and byte-preserved | PASS |
| Candidate Inbox as review-only | Signals created candidates rather than tasks; project semantic content rejected | PASS |
| Owner project-candidate flow | Valid project candidate Accept returned HTTP 400 because UI cannot provide canonical root | FAIL |
| Personal WP1/WP2 behavior | Complete suite and local personal-task creation passed | PASS |
| Progress Watcher owner gate | Automated owner/non-owner tests passed | PASS |
| Persistence atomic file replacement | Single-process store round-trip and candidate save-failure recovery passed | PASS |
| Persistence transaction isolation | Synchronized concurrent adds lost one successful update | FAIL |
| Outlook create/retry integrity | Remote create succeeded and local save failed, leaving orphan event | FAIL |
| Block identity | Duplicate block IDs loaded and persisted | FAIL |
| Security/path boundary | Credential/path scan clean; request limit and static signal symlink controls present | PASS WITH RESIDUAL RACE RISK |
| Engineering restraint | 42 objective checks passed; fixes can reuse existing authority/store boundaries | PASS |
| Governed validation | Disposable byte-mirror run passed with `failure_count=0` | PASS |
| Live Outlook connection | No approved live connection exercised | NOT TESTED |
| Responsive owner workflow | 390×844 layout had no page overflow; personal pointer flow passed | PARTIAL PASS |
| Contrast | Representative computed ratios exceeded 4.5:1 | PASS |
| Keyboard/focus | Automated activation inconclusive; no owner sign-off | NOT VERIFIED |
| Screen reader | No screen-reader session available | NOT TESTED |

## Overall

The broad regression baseline is healthy, but nine determinative assurance rows are FAIL and three human/live rows remain unverified. Freeze criteria are not met.
