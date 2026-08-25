# Original Freeze-gate Reconciliation

This report reconciles every non-passing item from the original final review: 12 FAIL gates, one BLOCKED gate, and four manual UAT gates.

## Original FAIL gates

| Gate | Re-review result | Evidence |
|---|---|---|
| A-06 | FAIL | Canonical identity is still ambiguous when a project root is copied; Task Cockpit omits the repository's existing duplicate-ID guard. |
| B-02 | PASS | Governed project task creation persists reference/execution fields only. |
| B-03 | PASS | Governed project candidate creation persists reference fields only. |
| B-04 | PASS | Project task semantic content is rejected by model and service. |
| B-05 | PASS | Project candidate title/summary semantic content is rejected. |
| D-01 | FAIL | Project-aware dedup works for different IDs but silently collapses copied roots sharing one ID. |
| G-08 | PASS | Governed ingress validates contained approved JSON records and matching project/work IDs. |
| G-09 | FAIL | Persisted schema-v3 state and later execution mutations bypass canonical reference revalidation. |
| S-04 | FAIL | Association can discard the original source locator when `provenance_ref` is blank. |
| W-01 | PASS | Association validates the target before clearing semantic fields and failed association preserves the candidate. |
| W-05 | PASS | Empty/default evidence no longer falsely blocks v2 migration; semantic evidence still fails closed. |
| W-08 | FAIL | Canonical authority is not checked at every project-linked mutation boundary. |

Result: 7 remediated to PASS; 5 remain FAIL.

## Original BLOCKED gate

| Gate | Re-review result | Evidence |
|---|---|---|
| A-01 | PASS | Full governed validation ran in a disposable byte mirror to preserve read-only source constraints: `overall_status=PASS`, `failure_count=0`, 413 governed files. |

## Original manual UAT gates

| Gate | Re-review result | Evidence / remaining action |
|---|---|---|
| U-01 Responsive owner workflow | FAIL | Responsive layout and personal pointer flow passed, but valid project-candidate acceptance failed in the owner UI with HTTP 400. |
| U-02 Contrast | INDEPENDENT PASS; OWNER SIGN-OFF OPEN | Representative computed ratios were 5.90:1 or higher. Owner visual confirmation remains. |
| U-03 Keyboard/focus | NOT VERIFIED | Automated Enter/Space activation was inconclusive; real keyboard-only owner UAT remains required. |
| U-04 Screen reader | NOT TESTED | Accessibility tree was inspectable, but no screen reader was exercised. |

## Reconciliation conclusion

The original freeze gate is not cleared. Five original engineering gates remain failed, U-01 now has a concrete product failure, and U-03/U-04 remain unverified.
