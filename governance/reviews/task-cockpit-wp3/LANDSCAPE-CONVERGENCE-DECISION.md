# Landscape convergence decision

## Classification

**B - architectural overlap, no material customer data migration required.**

## Evidence basis

- No `SKILLFOUNDRY_TASK_COCKPIT_DATA` or `SKILLFOUNDRY_WORK_ROOT` override was
  configured.
- No `state.json` existed at the prior repository-local path, the feature
  worktree sibling Work path, or the canonical OneDrive sibling Work path.
- Schema-v2 source allowed project-associated tasks/candidates to persist
  semantic title, summary, finish-line, and evidence fields globally.
- A project label could be stored without an immutable project ID.
- The default path contradicted `docs/WORK_AREA.md` by resolving inside the Git
  worktree.

Scenario C was not selected because there was no actual material runtime state.

## Before boundary

Task Cockpit JSON acted as a full task master for both personal and project work.
Project identity was validated when present, but stable project/work references
were not required and semantic duplication remained possible.

## After boundary

`project authority -> stable project/work reference -> Task Cockpit execution
state -> Outlook projection`

Personal/internal owner work remains a full Task Cockpit record. Project work is
reference/execution-only and fails closed on semantic content or identity
ambiguity. Cross-project Today/Board remains a derived execution view.

## Decision restraint

The change reuses the current model, JSON store, canonical project-identity
helper, service API, and UI. It adds no service, database, registry, event bus,
OAuth flow, authentication layer, Context Manager, Work Intelligence system, or
continuity mechanism.
