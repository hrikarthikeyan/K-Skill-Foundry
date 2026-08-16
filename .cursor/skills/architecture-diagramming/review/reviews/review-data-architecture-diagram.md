# Review Data Architecture Diagram

Use after `review-architecture-diagram.md` Step 1 routes here.

## Load before reviewing

1. `references/drawio-governance.md`
2. The matching type reference used when this diagram type is created — `references/Logical-Data-Model.md`, `references/Data-Flow-Diagram.md`, `references/Data-Lifecycle.md`, `references/Data-Storage-Physical.md`, or `references/Data-Glossary-Dictionary.md`.

## Domain-specific check dimensions

| Dimension | Key checks |
|-----------|------------|
| **Type fit** | Logical model has no physical nodes; a flow diagram has stores and flows, not entity relationships |
| **Entities / flows** | Correct notation per type (ER, DFD, lifecycle stages, storage nodes) |
| **Data governance** | Glossary/dictionary entries have definitions and ownership where required |
| **Out of scope** | No business stakeholder mapping on a logical data model; no deployment detail on a logical model |

## Cross-reference

Verify every quality point in the matching type reference from "Load before reviewing."

## Common findings

| Finding | Severity | Recommendation |
|---------|----------|-----------------|
| Physical storage detail on a logical data model | High | Move to a Data Storage / Physical view |
| Unlabelled data flows | High | Label flow direction and content type |
| Missing domain scope label | Medium | Add scope name to title/legend |
