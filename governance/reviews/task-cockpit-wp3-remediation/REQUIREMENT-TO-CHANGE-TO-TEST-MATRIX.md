# WP3 remediation requirement to change to test matrix

## Material requirements

- `TC-RM-001` canonical identity: `projects.py` resolves canonical identity and
  validates approved records; `service.py` uses it at every project mutation.
  Covered by `test_missing_and_malformed_project_identities_fail_before_mutation`,
  `test_project_binding_rejects_forged_identity_and_unresolved_references`, and
  `test_project_candidate_acceptance_revalidates_canonical_binding`.
- `TC-RM-002` project-scoped deduplication: `models.py` and `signals.py`
  namespace identities. Covered by
  `test_project_deduplication_isolated_by_canonical_project` and
  `test_project_signals_bind_and_deduplicate_per_project`.
- `TC-RM-003` reference integrity: `projects.py` enforces contained approved
  Work Intelligence JSON references. Covered by missing, foreign, invalid-state,
  traversal, absolute-path, symlink, and valid-reference cases in
  `test_wp3_remediation.py`.
- `TC-RM-004` candidate durability: `service.py` validates before cleanup and
  relies on the existing atomic state save. Covered by
  `test_project_candidate_association_is_atomic_until_reference_is_valid` and
  `test_project_candidate_acceptance_save_failure_preserves_recoverable_candidate`.
- `TC-RM-005` legacy migration correctness: `store.py` tests evidence content,
  not dictionary truthiness. Covered by
  `test_legacy_default_evidence_is_not_semantic_content` and
  `test_legacy_semantic_evidence_remains_fail_closed_and_recoverable`.
- `TC-RM-006` preserved behavior: the original 56 Task Cockpit, 7 WP3, and 12
  WP3B+C tests all pass after remediation.

## Original freeze-gate traceability

- `A-01` exact full governed validation: RESOLVED. The sanctioned local test
  permission run reports `overall_status=PASS` and `failure_count=0`.
- `A-06` design freeze not justified: RESOLVED as an implementation finding;
  final freeze decision remains for an independent reviewer.
- `B-02` mutable project identity: RESOLVED by immutable bound-task fields and
  `test_project_task_binding_is_immutable_after_creation`.
- `B-03` mismatched project identity: RESOLVED by canonical root/ID/label
  comparison and forged-identity regression coverage.
- `B-04` semantic project content in references: RESOLVED by approved-record
  locator validation.
- `B-05` project authority/content bypass: RESOLVED by the canonical binding
  boundary for tasks, candidates, signals, association, and acceptance.
- `D-01` empty evidence migration false block: RESOLVED by semantic evidence
  detection and both migration regression cases.
- `G-08` canonical project authority: RESOLVED by `validate_project_binding`
  and entry-point coverage.
- `G-09` cross-project Work Intelligence boundary: RESOLVED by project-scoped
  candidate/signal identity and the two-project integration regression.
- `S-04` project locator scope: RESOLVED by containment, existence, state, and
  identity checks in `projects.py`.
- `W-01` project candidate routing validation: RESOLVED by canonical binding at
  candidate creation, signal ingestion, association, and acceptance.
- `W-05` cross-project deduplication: RESOLVED by explicit project namespaces.
- `W-08` provenance across project collisions: RESOLVED by scoped identities and
  immutable approved-record references.

## Original manual-UAT traceability

- `U-01` responsive owner workflow needs fresh human verification: `NOT_RUN`.
- `U-02` final contrast needs human verification: `NOT_RUN`.
- `U-03` keyboard/focus flow needs human verification: `NOT_RUN`.
- `U-04` screen-reader semantics need human verification: `NOT_RUN`.

Automated checks are not substituted for these four owner/UAT items.
