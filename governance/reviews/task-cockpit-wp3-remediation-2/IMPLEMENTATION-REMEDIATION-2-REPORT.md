# Task Cockpit WP3 Remediation Cycle 2

## Implementation conclusion

**READY FOR INDEPENDENT RE-REVIEW**

This is an implementation claim, not independent acceptance, design-freeze approval, promotion authority, or live-integration proof.

## Scope

Cycle 2 addresses all six HIGH and two MEDIUM findings in the independent re-review. It preserves the existing JSON Task Cockpit master, canonical SkillFoundry project identity, approved Work Intelligence authority, customer/project isolation, and reference-only project state. It introduces no new database, service, registry, OAuth flow, dependency, or semantic project store.

## Production files changed

- `skill-foundry-central/components/task-cockpit/task_cockpit/projects.py`
- `skill-foundry-central/components/task-cockpit/task_cockpit/models.py`
- `skill-foundry-central/components/task-cockpit/task_cockpit/store.py`
- `skill-foundry-central/components/task-cockpit/task_cockpit/service.py`

## Test files changed

- `skill-foundry-central/components/task-cockpit/tests/test_wp3_boundary.py`
- `skill-foundry-central/components/task-cockpit/tests/test_wp3_remediation.py`
- `skill-foundry-central/components/task-cockpit/tests/test_wp3_remediation_cycle2.py` (new)

## Finding dispositions

### RR-01 HIGH: duplicate immutable project identities

Independent evidence: copied sibling roots with one immutable ID were accepted and collapsed into one deduplication namespace.

Root cause: Task Cockpit validated the selected root but did not reuse canonical duplicate-ID detection or inspect the configured Work search boundary during state validation.

Change: project binding now invokes the existing `find_duplicate_project_id`; store normalization also discovers identity-bearing project roots and requires exactly one root for every project-linked record.

Before: ambiguous roots reached deduplication. After: binding fails before state persistence.

Regression: `test_rr01_duplicate_project_identity_fails_before_state_mutation`.

Result: PASS in focused and complete suites.

Remaining limitation: independent review must confirm behavior against representative real Work layouts.

### RR-02 HIGH: schema-v3 persisted-state authority bypass

Independent evidence: a formatted project ID plus arbitrary work reference loaded without canonical authority.

Root cause: JSON store validation delegated only to dataclass shape validation.

Change: every load and save reconnects each project-linked task/candidate to one discovered canonical root and validates its contained approved Work Intelligence record. Models require the derived `project_root_ref` authority locator.

Before: forged reference-only shapes loaded. After: unresolved, ambiguous, mismatched, or unapproved bindings fail closed.

Regression: `test_rr02_forged_schema_v3_project_reference_is_rejected`.

Result: PASS.

Remaining limitation: a moved project outside both the stored locator and configured/default Work search roots fails closed until the canonical Work root is configured.

### RR-03 HIGH: stale authority during later execution mutations

Independent evidence: task update and block creation succeeded after project identity deletion.

Root cause: canonical validation occurred only at selected creation/acceptance boundaries.

Change: all service operations load through canonicalizing store validation. Every project-linked mutation therefore revalidates the root identity and approved record before any mutation; save validates again.

Before: stale derived references remained actionable. After: update and scheduling reject before state changes.

Regression: `test_rr03_stale_project_authority_blocks_update_and_scheduling`.

Neighbouring coverage: moved valid projects are rediscovered and rebound without recreating state.

Result: PASS.

Remaining limitation: independent review should probe completion, reflow, notification, and Graph refresh paths adversarially; they share the same validated load boundary.

### RR-04 HIGH: project candidate owner-UI acceptance

Independent evidence: valid Inbox acceptance returned HTTP 400 because the browser could not supply `project_root`.

Root cause: canonical root was validated at ingestion but discarded from derived candidate state, forcing a caller-controlled override later.

Change: canonical binding persists `project_root_ref`; acceptance uses that server-side validated locator and rejects any mismatched legacy override.

Before: actual UI flow failed. After: localhost UI POST returned 200, showed `Candidate accepted as a task.`, produced one task, and reduced Inbox to zero.

Regression: `test_rr04_project_candidate_accepts_without_browser_filesystem_override`; existing acceptance test updated to prove canonical revalidation.

Result: PASS in automated and localhost implementation checks.

Remaining limitation: owner UAT and independent acceptance remain required.

### RR-05 HIGH: concurrent lost updates

Independent evidence: two successful synchronized task additions left one task.

Root cause: the store lock protected separate load/save calls, not the complete service transaction used by `ThreadingHTTPServer`.

Change: the existing re-entrant store lock now exposes a transaction context; every mutating service path holds it across load, mutation, validation, and save.

Before: read-modify-write operations interleaved. After: the second synchronized mutation cannot enter load until the first completes; both tasks persist.

Regression: `test_rr05_transaction_serializes_complete_read_modify_write`.

Result: PASS.

Remaining limitation: the owner pilot remains a single-process localhost service; this change does not claim multi-process locking.

### RR-06 HIGH: orphan Outlook event after save failure

Independent evidence: remote creation succeeded before local save, leaving one event and zero local blocks when save failed.

Root cause: external side effect preceded durable local intent.

Change: block creation persists local intent first, then publishes. If final event-ID persistence fails, the local block remains and Graph refresh recovers the event by stable Task Cockpit metadata. Failed create/update/delete operations retain local state and explanatory evidence.

Before: no local recovery anchor. After: simulated final-save failure left one local block and one remote event; refresh recovered `outlook_event_id` without duplication.

Regression: `test_rr06_remote_create_is_recoverable_when_final_save_fails`.

Result: PASS with deterministic adapter.

Remaining limitation: live Autodesk Outlook remains NOT TESTED.

### RR-07 MEDIUM: source provenance loss

Independent evidence: association replaced the only source URL while `provenance_ref` remained blank.

Root cause: association assumed upstream had duplicated the source locator into optional provenance.

Change: before replacing `source_ref` with the approved record, association copies a non-empty original source locator into blank `provenance_ref`.

Before: URL disappeared. After: approved record becomes `source_ref` and the original URL remains in `provenance_ref`.

Regression: `test_rr07_association_preserves_original_source_locator`.

Result: PASS.

Remaining limitation: upstream sources that provide no locator and no provenance remain traceable only by source type/ID.

### RR-08 MEDIUM: duplicate block/external-event IDs

Independent evidence: duplicate block IDs loaded; ID operations selected the first record.

Root cause: service creation and store validation omitted uniqueness checks for blocks and external events.

Change: creation rejects duplicate IDs; store validation enforces unique task, block, external-event, and candidate identities. Exact planned block retries are idempotent by task/time tuple.

Before: ambiguous IDs persisted. After: duplicate block and external-event IDs fail before save.

Regression: `test_rr08_duplicate_block_and_external_event_ids_are_rejected`.

Result: PASS.

Remaining limitation: none identified within the single-process owner-pilot scope.

## Validation summary

- Focused WP3/cycle-2 suite: 27/27 PASS.
- New cycle-2 tests: 9/9 PASS.
- Complete Task Cockpit suite: 76/76 PASS; original 67 remain passing.
- WP3 tools: 19/19 PASS.
- Context Manager: 11/11 PASS.
- Work Intelligence core/state/assurance/real-context: 46/46 PASS.
- Wave-1 integration: PASS.
- Engineering restraint: 42 PASS, 0 FAIL.
- Capability catalogue: PASS.
- Onboarding sync: PASS.
- Governed validation: PASS, 414 files, `failure_count=0`.
- Diff checks and security scan: PASS.

## Truthful open gates

Live Outlook: **NOT TESTED**.
Screen reader: **NOT TESTED**.
Owner UAT: **REQUIRED**.
Independent re-review: **REQUIRED**.
