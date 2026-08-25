# WP3 LIVE-CONNECTION MATRIX

| Surface | Deterministic / offline evidence | Live dependence evidence | Status |
|---|---|---|---|
| Candidate/task persistence | PASS (`store.py`, pytest suite) | NOT REQUIRED for offline proof | PASS |
| Graph calendar sync | PASS in API contract and adapter code + tests | BLOCKED (`SKILLFOUNDRY_GRAPH_ACCESS_TOKEN` required) | BLOCKED |
| Mail import (`import_outlook_message`, flagged intake) | PASS path and guards | BLOCKED (no active approved token/session) | BLOCKED |
| Signal reprocessing/idempotence | PASS deterministic ingest logic | PARTIALLY TESTED deterministically only | MANUAL UAT REQUIRED |
| Progress watcher notifications | PASS and cooldown logic in service/notifications | BLOCKED (requires live execution context) | BLOCKED |
| Concurrent writer/process observation | NOT TESTED | BLOCKED (`sysmon` unavailable; `pgrep` blocked) | BLOCKED |

## Final matrix position
Deterministic mechanisms are intact; live integration checks remain operationally blocked in this environment and should be deferred to a fully connected operator session.
