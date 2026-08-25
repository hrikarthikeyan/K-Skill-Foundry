# Task Cockpit WP3 remediation implementation report

## Implementation verdict

`READY_FOR_INDEPENDENT_REREVIEW`

This is implementation evidence only. It does not approve design freeze,
promotion, merge, or release.

## Scope and design

Task Cockpit remains the owner's execution layer. Project content and project
authority remain in the project workspace and approved Work Intelligence
records. The remediation adds a Task Cockpit-local adapter that:

- resolves the submitted project root through the canonical immutable identity;
- accepts only a contained, existing, approved Work Intelligence JSON record;
- verifies the record project ID and work-item ID before any Task Cockpit state
  mutation;
- persists only canonical identity, relative approved-record reference, and
  execution fields;
- makes a bound task's project identity and reference fields immutable;
- namespaces candidate and signal deduplication by the verified project ID;
- preserves a pending candidate until its authoritative reference validates; and
- treats empty default evidence as empty during legacy migration assessment.

No database, service, OAuth flow, central project store, Work Intelligence
runtime activation, UI redesign, or shared policy/contract change was added.

## Material finding disposition

### TC-RM-001: project-identity bypass - RESOLVED

`task_cockpit.projects.validate_project_binding` reuses canonical project
identity and approved Work Intelligence validation. Task creation, candidate
creation, signal intake, candidate association, and project-candidate acceptance
all require a canonical root at their mutation boundary. The stored project ID,
project label, work item, and approved-record reference are canonicalized.

Regression evidence: missing, malformed, mismatched, foreign, and symlink-escape
fixtures fail before mutation; valid same-project bindings succeed.

### TC-RM-002: cross-project deduplication - RESOLVED

Candidate and signal identities now use an explicit `personal` namespace or a
`project:<canonical-id>` namespace. Identical source identifiers in two valid
projects remain independent, while a replay in one project is idempotent.

### TC-RM-003: unvalidated references - RESOLVED

Project references must be relative, traversal-free JSON files below
`Context/work-intelligence/approved`. They are resolved under the submitted
project root, validated as approved Work Intelligence records, and checked for
matching project and work-item identity. Missing, absolute, traversal, foreign,
wrong-state, and symlink-escape references fail closed.

### TC-RM-004: candidate data loss - RESOLVED

Candidate association validates the authoritative reference before clearing the
personal candidate title and summary. A failed association leaves the original
candidate intact. Task conversion revalidates the canonical binding and uses the
existing atomic state save; injected save failure preserves the pending candidate
and retry succeeds.

### TC-RM-005: legacy migration false-blocking - RESOLVED

The legacy predicate now interprets evidence semantically. The normal empty
`none` evidence object no longer blocks a supported reference-only v2 record,
while evidence with a real kind or content remains fail-closed and the source
file remains unchanged.

## Changed files in this implementation

- `skill-foundry-central/components/task-cockpit/task_cockpit/projects.py`
- `skill-foundry-central/components/task-cockpit/task_cockpit/models.py`
- `skill-foundry-central/components/task-cockpit/task_cockpit/service.py`
- `skill-foundry-central/components/task-cockpit/task_cockpit/signals.py`
- `skill-foundry-central/components/task-cockpit/task_cockpit/store.py`
- `skill-foundry-central/components/task-cockpit/tests/project_fixture.py`
- `skill-foundry-central/components/task-cockpit/tests/test_wp2_candidates.py`
- `skill-foundry-central/components/task-cockpit/tests/test_wp2_signals.py`
- `skill-foundry-central/components/task-cockpit/tests/test_wp3_boundary.py`
- `skill-foundry-central/components/task-cockpit/tests/test_wp3_remediation.py`

## Validation summary

- Preserved Phase C baseline: 75/75 PASS.
- New remediation regressions: 11/11 PASS.
- Complete Task Cockpit suite after remediation: 67/67 PASS.
- Full governed validation: PASS, failure count 0.
- Engineering restraint, capability catalogue, Context Manager, Work
  Intelligence, reference-only boundary, and package-tool checks: PASS.

The original in-place governed validation limitation was reproduced as a sandbox
permission issue in an onboarding test that intentionally writes and restores a
manifest. The same governed command was then executed with the required local
test permission and passed with zero failures. No persistent manifest change was
made by this implementation.

## Limitations and re-review focus

- U-01 through U-04 remain `NOT_RUN`; they require a human browser/accessibility
  session and must not be inferred from automated tests.
- Live Outlook and Teams connectivity were not exercised. Deterministic adapters
  are not evidence of live Autodesk connectivity.
- The implementation does not self-approve a design freeze. The next action is
  a fresh independent review using this directory and the original Phase C
  evidence.
