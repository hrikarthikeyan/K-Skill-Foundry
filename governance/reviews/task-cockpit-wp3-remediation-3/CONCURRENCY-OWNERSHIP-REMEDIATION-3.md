# WP3 remediation 3: local state-file ownership

## Scope

Independent external testing reproduced a cross-process lost-update condition:
two Task Cockpit server processes could mutate the same JSON state file because
`JsonStore` only used an in-process `threading.RLock`.

This remediation adds process ownership only. It does not change schema v3,
project identity, Work Intelligence, provenance, migration, Outlook, or the
existing in-process transaction lock.

## Design

- Before constructing `JsonStore` or serving requests, `app.py` acquires an
  exclusive ownership lease for `<state-file>.lock`.
- The lease uses only the Python standard library: non-blocking `fcntl.flock`
  on macOS/Linux and non-blocking `msvcrt.locking` on Windows.
- A second server targeting the same `--data` state file exits with code 3 and
  an actionable explanation. Different state files use different sidecars and
  may run concurrently.
- The server releases its ownership in `finally` during normal shutdown.
  The operating system also releases the advisory lock if the process ends
  unexpectedly. The sidecar file may remain after exit; it contains no state
  and must not be deleted while a server may be running. If no server is
  running, retry the launch rather than editing either state or sidecar.
- `JsonStore.transaction()` retains its existing `threading.RLock` unchanged,
  so request-thread read-modify-write serialization is preserved.

## Product files changed

- `skill-foundry-central/components/task-cockpit/app.py`
- `skill-foundry-central/components/task-cockpit/task_cockpit/ownership.py`
- `skill-foundry-central/components/task-cockpit/README.md`

## Tests added

- `skill-foundry-central/components/task-cockpit/tests/test_state_ownership.py`
  - first owner succeeds;
  - second owner for the same state file is rejected;
  - different state files can be independently owned;
  - normal release permits a new owner;
  - a real second Task Cockpit server process is rejected while the first is
    healthy, and ownership can be reacquired after normal server shutdown.

The existing threaded complete-transaction regression remains in
`test_wp3_remediation_cycle2.py::test_rr05_transaction_serializes_complete_read_modify_write`.

## Validation run

Run from the feature worktree on 2026-08-25:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 skill-foundry-central/components/task-cockpit/tests/run_tests.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_sf_context_manager.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_sf_work_intelligence.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_engineering_restraint.py
git diff --check
```

Results:

- Task Cockpit: `80/80 PASS`.
- Real two-process server regression: `PASS`.
- Context Manager integration: `11/11 PASS`.
- Work Intelligence integration: `29/29 PASS`.
- Engineering restraint: `PASS`.
- Diff whitespace check: `PASS`.
- Staged paths: `0`.

The first attempt to run the real subprocess test inside the restricted test
sandbox was blocked from binding a loopback port. The exact suite was rerun in
the permitted local-process environment, where the test passed.

## Next review bundle completeness

The next external review bundle must include these existing test dependencies
when present, without modifying them:

- `governance/TASK_REGISTER.json`
- `scripts/sf_obsidian_projection.py`
- `.cursor/skills/ai-native-lead-consultant/SKILL.md`
- `external-tests/wp3bc/fixtures/250826-0650-STATE-REFERENCE-ONLY.json`
- `external-tests/wp3bc/fixtures/250826-0650-STATE-PROJECT-CONTENT.json`
- `external-tests/wp3bc/fixtures/250826-0650-STATE-AMBIGUOUS-PROJECT.json`

Its Task Cockpit command must use the canonical runner:

```sh
python3 skill-foundry-central/components/task-cockpit/tests/run_tests.py
```

## Git safety

No staging, commit, push, merge, promotion, or design freeze was performed.
