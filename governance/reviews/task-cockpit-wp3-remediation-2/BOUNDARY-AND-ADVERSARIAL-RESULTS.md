# Boundary and Adversarial Results

| Scenario | Required behavior | Observed implementation result |
|---|---|---|
| Copied sibling project with same immutable ID | Reject before state mutation | PASS: rejected; raw tasks remained empty |
| Different canonical project IDs, same source ID | Keep project namespaces separate | PASS: existing isolation test remains green |
| Forged schema-v3 work reference | Fail canonical resolution/approved-record validation | PASS: load rejected |
| Missing project identity after valid creation | Reject update and scheduling; preserve bytes | PASS: both rejected; task status and blocks unchanged |
| Moved valid project folder | Rediscover without replacing project/task state | PASS: status update succeeded and root locator canonicalized |
| Browser omits filesystem root during project acceptance | Use stored canonical locator | PASS: service and real localhost UI accepted |
| Browser supplies different root override | Reject caller-controlled authority | PASS: rejected |
| Two synchronized mutations | Serialize complete transaction and retain both | PASS: second load blocked until first completed; both tasks persisted |
| Remote event created, final event-ID save fails | Retain local intent and reconcile by stable metadata | PASS: one local block, one remote event, later recovered ID |
| Original source URL with blank provenance | Preserve URL before approved-record replacement | PASS |
| Duplicate block ID | Reject | PASS |
| Duplicate external event ID | Reject | PASS |
| Unmatched Outlook marker | Treat as external busy event, not local block | Production matching now requires local task/block pair; independent retest requested |
| Traversal/absolute/foreign/static symlink reference | Reject | PASS through existing remediation tests |

## Durability boundary

The transaction lock is intentionally process-local because the owner pilot runs one localhost process. No claim is made for multi-process writers. The JSON state remains the only Task Cockpit local master.
