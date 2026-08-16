# Review ArchiMate Diagram

Use after `review-architecture-diagram.md` Step 1 routes here.

## Load before reviewing

1. `references/archimate-guide.md`
2. The relevant `references/Archimate-*-Layer-Elements.md` file(s) for layers present in the diagram
3. `references/Archimate-Relationships-and-Connectors.md`
4. `references/Archimate-4.0-Update-Summary.md` (for deprecated/renamed 3.2 primitives)

## Domain-specific check dimensions

| Dimension | Key checks |
|-----------|------------|
| **Viewpoint fit** | Layers and elements match the declared viewpoint |
| **Valid relationships** | Only permitted ArchiMate relationship types used |
| **Layer separation** | Cross-layer links are intentional and labelled |
| **Removed elements** | No deprecated 3.2 primitives used without their current specialization |
| **Notation** | ArchiMate library shapes used with current ArchiMate rules applied |

## Cross-reference

Verify every quality point in `references/archimate-guide.md` and the relevant layer-elements references.

## Common findings

| Finding | Severity | Recommendation |
|---------|----------|-----------------|
| Invalid serves/realizes direction | Critical | Correct per `Archimate-Relationships-and-Connectors.md` |
| All layers on one view | Medium | Split into separate cooperation/structure views |
| Unlabelled cross-layer link | High | Add relationship type on the connector |
