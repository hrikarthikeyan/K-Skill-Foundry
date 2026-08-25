# Task Cockpit boundary validation

## Runtime-state inspection

No Task Cockpit state file was present at the known configured/canonical paths.
No operational file was created, opened for write, migrated, or removed.

## Positive proof

Schema-v3 project records containing immutable `project_id`, stable
`work_item_id`/source reference, status, remaining effort, and block references
load successfully. The persisted project record contains no semantic title,
summary, finish-line, or evidence content. The API derives a display label from
the work-item/reference ID without persisting it as project authority.

Evidence:

- `BOUNDARY-POSITIVE-REFERENCE.json`: Scenario A.
- `test_project_task_persists_reference_and_execution_fields_only`: PASS.
- `test_reference_only_project_fixture_loads`: PASS.
- `test_project_signal_accepts_reference_only_shape`: PASS.

## Negative proof

Project-linked tasks/candidates/signals with semantic title, summary,
finish-line, or evidence content fail closed. A project label without immutable
project ID also fails closed. A legacy schema-v2 project semantic state raises a
governed-migration error before any write, and its SHA-256 remains unchanged.

Evidence:

- `BOUNDARY-NEGATIVE-CONTENT.json`: Scenario C detected.
- `BOUNDARY-NEGATIVE-AMBIGUOUS.json`: Scenario C detected.
- `test_project_task_rejects_semantic_content`: PASS.
- `test_project_candidate_rejects_semantic_content`: PASS.
- `test_project_signal_rejects_semantic_content`: PASS.
- `test_project_label_without_immutable_id_fails_closed`: PASS.
- `test_legacy_project_semantic_state_is_preserved_and_blocked`: PASS.

## Authority composition

- Context Manager: unchanged and project-local.
- Governed Work Intelligence: unchanged, experimental, and non-default.
- RAID/actions/decisions: unchanged in existing authority.
- Universal continuity: unchanged; EOD remains an execution-planning proposal.
- Outlook: remains an optional projection/reconciliation surface.
- Task Cockpit: owns owner execution metadata only for project-linked work.

## Phase A blocker disposition

- `B-04`: PASS through source/schema plus positive and negative synthetic state.
- `B-05`: PASS through fail-closed project semantics, immutable-ID ambiguity,
  and exact legacy-file preservation tests.
