# Migration and Compatibility Results

## Schema decision

No schema-version bump was introduced. Schema v3 remains reference/execution-only. A `project_root_ref` authority locator is derived during governed load and persisted on the next legitimate save; it is not customer/project semantic content and does not become a second project registry.

## Results

| Case | Result |
|---|---|
| Personal schema-v1 state | PASS: existing migration and backup test |
| Project schema-v2 with default empty evidence | PASS: migrates to v3 and resolves canonical root |
| Project schema-v2 with semantic evidence | PASS: fails closed and preserves original bytes |
| Existing valid schema-v3 state without root locator | PASS: unique canonical root discovered and validated |
| Existing valid project moved within configured/default Work search root | PASS: rediscovered and rebound |
| Forged/unapproved schema-v3 reference | PASS: rejected |
| Duplicate immutable identities | PASS: rejected as ambiguous |
| Personal WP1/WP2 behavior | PASS: complete 76-test suite |

## Compatibility limitation

If a project has moved outside the stored locator and outside the default or `SKILLFOUNDRY_WORK_ROOT` search boundary, Task Cockpit fails closed. Recovery is to reconnect the canonical Work root, not recreate the project or copy task/customer state.
