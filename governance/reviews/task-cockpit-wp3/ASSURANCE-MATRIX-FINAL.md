# Task Cockpit WP3 Phase C final assurance matrix

Statuses reflect fresh Phase C evidence, not Phase B claims.

| ID | Independent conclusion | Observable evidence | Status |
|---|---|---|---|
| G-01 | No active local writer found | Process command-line scan had no Task Cockpit match; product and tracked hashes stayed stable | PASS |
| G-02 | Review baseline captured | Branch, HEAD, status, staged count, and hashes recorded | PASS |
| G-03 | Restraint policy intact | `check_engineering_restraint.py` reported 42 PASS | PASS |
| G-04 | No registry or governance bypass added | One existing experimental catalogue entry; no new registry | PASS |
| G-05 | Task Cockpit remains experimental | Catalogue validator and landscape contract pass | PASS |
| G-06 | No default activation | Task Cockpit is recommended false and default false | PASS |
| G-07 | No promotion occurred | Untracked candidate implementation, zero staged paths, unchanged HEAD | PASS |
| G-08 | Canonical project authority is not enforced on all entry points | F-01 accepts unresolved and mutable project IDs | FAIL |
| G-09 | Work Intelligence boundary is not safe under cross-project intake | F-02 and original overlap probe | FAIL |
| G-10 | Continuity remains separate | EOD returns a proposal and does not write handoffs/context | PASS |
| B-01 | Schema carries project and work references | v3 positive fixture loads as reference/execution shape | PASS |
| B-02 | Project identity is not immutable in Task Cockpit | `update_task` changed project ID A to B | FAIL |
| B-03 | Project mismatch does not fail closed | Project A label remained after mutation to project B ID | FAIL |
| B-04 | Global project state can still contain semantics via reference fields | F-03 accepted free-form semantic text as `source_ref` | FAIL |
| B-05 | Project authority/content boundary remains bypassable | F-01, F-03, and F-04 | FAIL |
| B-06 | Cross-project Today/Board is computed, not separately persisted | Derived state contains capacity, conflicts, and schedule summaries | PASS |
| B-07 | Personal path is independent | Disposable personal task retained title, finish line, evidence, and partial completion | PASS |
| B-08 | Candidate types remain review-first | Suite covers task, waiting, topic, decision, and FYI | PASS |
| B-09 | RAID/decision semantics are not promoted automatically | Non-action candidate acceptance creates no task | PASS |
| B-10 | Trusted Workbench remains separate and off | Landscape and catalogue checks pass | PASS |
| W-01 | Project candidate routing is not fully validated | Direct project IDs bypass canonical project lookup | FAIL |
| W-02 | Task creation requires explicit candidate acceptance | Candidate suite passes idempotent accept behavior | PASS |
| W-03 | Personal/manual work remains usable | Personal direct probe and suite pass | PASS |
| W-04 | Signals remain review items | Ingestion creates candidates, not tasks | PASS |
| W-05 | Deduplication is not cross-project safe | Same source identity in projects A and B collapsed to A | FAIL |
| W-06 | Malformed, oversized, and symlink signals fail safely | Signal tests pass | PASS |
| W-07 | Release/delete preserves task records | WP1 workflow tests pass | PASS |
| W-08 | Provenance is not reliable across project collisions | F-02 and F-03 | FAIL |
| D-01 | Safe legacy reference normalization has a false block | Empty default evidence dictionary triggers governed-migration error | FAIL |
| D-02 | Malformed/unsupported state fails before overwrite | Store validation and exact-hash legacy test pass | PASS |
| D-03 | Persistence is atomic | Temporary file, fsync, and replace path plus round-trip test | PASS |
| D-04 | Safe schema upgrade creates backup | v1-to-v3 backup test passes | PASS |
| D-05 | Blocked semantic legacy file is preserved | Pre/post SHA-256 test passes | PASS |
| D-06 | Block release retains task | Workflow regression passes | PASS |
| D-07 | Partial completion preserves task/block separation | Workflow regression and direct probe pass | PASS |
| D-08 | EOD does not mutate unfinished work | Capacity/EOD test passes | PASS |
| C-01 | Task/block lifecycle is intact | Complete component suite passes | PASS |
| C-02 | Deterministic Outlook projection/reconciliation is intact | Adapter and workflow tests pass | PASS |
| C-03 | Conflict and reflow behavior is intact | Scheduler/workflow tests pass | PASS |
| C-04 | Confirmed/tentative capacity semantics are explicit | Capacity tests pass | PASS |
| C-05 | Move/release/replan paths are intact | Workflow tests pass | PASS |
| C-06 | Impossible capacity remains visible | Scheduler test passes | PASS |
| C-07 | Partial/overrun state remains explicit | Partial completion regression passes | PASS |
| C-08 | Timezone-aware paths remain in use | Zone-aware scheduler and Outlook tests pass | PASS |
| C-09 | Reconciliation avoids duplicate blocks | Outlook move/delete tests pass | PASS |
| P-01 | Progress Watcher is owner-only | Owner equality gate test passes | PASS |
| P-02 | Identity comparison is normalized and fail-closed when blank | `owner_progress_enabled` tests pass | PASS |
| P-03 | No surveillance/background service added | Source and infrastructure scan | PASS |
| P-04 | Unknown evidence remains explicit | Progress tests and source inspection | PASS |
| P-05 | Personal-task evidence states remain visible | File and sent-mail deterministic tests pass | PASS |
| P-06 | Notification cooldown is persisted | Notification tests pass | PASS |
| S-01 | Server remains loopback-only | Non-loopback launch refused with exit 2 and no state file | PASS |
| S-02 | No credential material is persisted | Static secret/credential scans have no findings | PASS |
| S-03 | Dynamic candidate text is escaped | UI security tests pass | PASS |
| S-04 | Project locator scope is not enforced | F-03 accepts arbitrary and nonexistent references | FAIL |
| S-05 | No new service/framework/database/OAuth layer | Standard-library component and source scan | PASS |
| U-01 | Responsive owner workflow needs fresh human verification | Prior evidence only; no Phase C browser UAT | MANUAL UAT REQUIRED |
| U-02 | Final contrast needs human verification | No visual contrast audit in Phase C | MANUAL UAT REQUIRED |
| U-03 | Keyboard/focus flow needs human verification | No keyboard-only runtime session in Phase C | MANUAL UAT REQUIRED |
| U-04 | Screen-reader semantics need human verification | No assistive-technology runtime session in Phase C | MANUAL UAT REQUIRED |
| A-01 | Exact full in-place governed validation cannot complete read-only | One state-mutating test was sandbox-denied; isolated copy passes 4/4 | BLOCKED |
| A-02 | Component and package regressions pass | 56 plus 7 plus 12 equals 75 PASS | PASS |
| A-03 | Local deterministic suites are bounded | Suites completed in 3.634 seconds combined | PASS |
| A-04 | Live/deterministic truth boundary is explicit | Live Outlook/Teams blocked; deterministic adapters labelled correctly | PASS |
| A-05 | No production performance claim is made | Benchmark is local test evidence only | PASS |
| A-06 | Design freeze is not justified | Twelve matrix failures include project boundary and data-loss defects | FAIL |

## Counts

- Matrix items: 66
- PASS: 49
- FAIL: 12
- BLOCKED: 1
- MANUAL UAT REQUIRED: 4
- PENDING: 0
