# Finding to Root Cause to Change to Test

| Finding | Severity | Invariant | Root cause | Production change | Primary regression | Neighbouring evidence | Implementation result |
|---|---|---|---|---|---|---|---|
| RR-01 | HIGH | One immutable ID resolves to one project authority | Duplicate-ID guard omitted | Existing duplicate guard plus unique discovered-root resolution | `test_rr01_duplicate_project_identity_fails_before_state_mutation` | Different valid IDs remain isolated | PASS |
| RR-02 | HIGH | Persisted project references are canonical and approved | Store validated shape only | Canonicalize and validate each project record on load/save | `test_rr02_forged_schema_v3_project_reference_is_rejected` | Missing, foreign, traversal, symlink references remain rejected | PASS |
| RR-03 | HIGH | Stale authority blocks every project mutation | Validation limited to ingress | All mutations transact through validated store load/save | `test_rr03_stale_project_authority_blocks_update_and_scheduling` | Moved valid root rediscovered | PASS |
| RR-04 | HIGH | Owner UI uses server-side canonical authority | Canonical root discarded after ingestion | Persist derived root locator; acceptance uses it and rejects mismatch | `test_rr04_project_candidate_accepts_without_browser_filesystem_override` | Real localhost Accept returned 200; legacy mismatch rejected | PASS |
| RR-05 | HIGH | Successful concurrent mutations are durable | Lock scope excluded read-modify-write transaction | Store transaction plus mutation decorator | `test_rr05_transaction_serializes_complete_read_modify_write` | Complete suite under threaded-compatible service paths | PASS |
| RR-06 | HIGH | Remote partial failure retains recoverable local intent | Remote event created before local durability | Local-first block save and metadata-based recovery | `test_rr06_remote_create_is_recoverable_when_final_save_fails` | Spoofed marker no longer hides unmatched busy event | PASS, LIVE NOT TESTED |
| RR-07 | MEDIUM | Derived association preserves source evidence | Optional provenance assumed present | Copy original source locator before replacement | `test_rr07_association_preserves_original_source_locator` | Existing explicit-provenance case still passes | PASS |
| RR-08 | MEDIUM | Record IDs uniquely identify operations | Uniqueness omitted for blocks/events | Service and store uniqueness enforcement | `test_rr08_duplicate_block_and_external_event_ids_are_rejected` | Exact task/time replay is idempotent | PASS |

## Separate observations

The independent review noted a potential path-check/read TOCTOU race and marked-event spoofing as residual observations rather than the eight material findings. Cycle 2 narrows the marker case by treating metadata as a Task Cockpit block only when task/block IDs match local state. The path race remains an independent-review observation and is not represented as a silently cleared release blocker.
