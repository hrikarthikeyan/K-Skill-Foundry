# Independent Test Evidence

Executed 2026-08-25 in `codex/task-cockpit-owner-pilot-wp1` at HEAD `342060fe97a4aecbe78fea6d96d08b5df1947344`.

| Check | Result | Count / evidence |
|---|---|---|
| Complete Task Cockpit unittest discovery | PASS | 67 passed, 0 failed, 0 skipped |
| WP3 landscape tools | PASS | 7 passed, 0 failed |
| WP3B+C convergence tools | PASS | 12 passed, 0 failed |
| Combined WP3 tools | PASS | 19 passed, 0 failed |
| Engineering restraint checker | PASS | 42 PASS, 0 FAIL |
| Capability catalogue validator | PASS | 47 canonical capabilities; 6 governed skill packages |
| Onboarding sync | PASS | current |
| Remediation evidence structure | PASS | explicitly not freeze approval |
| Governed validation, disposable byte mirror | PASS | 413 governed files; `failure_count=0` |
| `git diff --check` | PASS | no output |
| `git diff --cached --check` | PASS | no output |
| Staged path count | PASS | 0 |
| Credential/private-key/personal-path scan | PASS | no matches in runtime/launchers |
| Independent adversarial scenarios | FAIL | 9 failures reproduced |
| Local responsive/pointer/contrast probes | PARTIAL PASS | 3 positive probes; project UI acceptance failed |

## Adversarial failures reproduced

1. Duplicate immutable project roots accepted and deduplicated together.
2. Project task update succeeded after canonical identity deletion.
3. Project block creation succeeded after canonical identity deletion.
4. Original source locator lost during association with blank provenance.
5. Forged schema-v3 project reference loaded.
6. Two successful concurrent adds persisted only one task.
7. Outlook create plus local save failure left one remote event and zero local blocks.
8. Two blocks with the same ID persisted.
9. Valid project candidate acceptance failed through the owner UI.

## Read-only control

`PYTHONDONTWRITEBYTECODE=1` prevented bytecode artifacts. Governed validation used a temporary mirror because its onboarding checks may transiently rewrite and restore generated files. Source `git status` was identical before and after all test execution. Only this independent-review directory was created afterward.
