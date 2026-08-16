# Review Business Architecture Diagram

Use after `review-architecture-diagram.md` Step 1 routes here.

## Load before reviewing

1. `references/drawio-governance.md`
2. The matching type reference used when this diagram type is created — e.g. `references/Business-Context-Stakeholder-Map.md`, `references/Business-Motivation-Diagram.md`, `references/Value-Stream-Map.md`, `references/Business-Process-Capability-Map.md`, `references/Organization-Map.md`, `references/Business-Function-Diagram.md`, `references/Business-Service-Interaction.md`, `references/Business-Use-Case.md`, `references/Business-Object-Contract-View.md`.
3. `references/Archimate-Business-Layer-Elements.md` (only when ArchiMate business-layer shapes are used).

## Domain-specific check dimensions

| Dimension | Key checks |
|-----------|------------|
| **Type fit** | Stakeholder content not on a value stream; capabilities not mixed into an org map incorrectly |
| **Stakeholders / actors** | Roles, not personal names, unless a named-actor view was explicitly requested |
| **Scope** | Centre scope or initiative label present per the type's reference |
| **Out of scope** | No process-flow detail on a stakeholder map; no org chart on a capability map |
| **ArchiMate business shapes** | Valid Business Layer elements if ArchiMate notation is used |

## Cross-reference

Verify every quality point in the matching type reference from "Load before reviewing." Fail any item not satisfied.

## Common findings

| Finding | Severity | Recommendation |
|---------|----------|-----------------|
| Unlabelled connector | High | Add relationship type per `drawio-governance.md` |
| Wrong diagram type for content | Critical | Recreate with correct type or split views |
| Missing legend metadata | Medium | Add title, version/date, owner |
