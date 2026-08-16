# Review UML Diagram

Use after `review-architecture-diagram.md` Step 1 routes here.

## Load before reviewing

1. `references/uml-guide.md`
2. `references/UML-Rules-for-Solution-Diagrams.md`
3. `references/UML-Diagram-Types-and-Viewpoints.md`
4. The relevant type reference — `references/UML-Structural-Elements.md`, `references/UML-Behavioral-Elements.md`, or `references/UML-Interaction-Diagrams.md`
5. `references/UML-Relationships-and-Connectors.md`

## Domain-specific check dimensions

| Dimension | Key checks |
|-----------|------------|
| **Type fit** | Sequence diagrams have lifelines; class diagrams have valid associations |
| **UML notation** | Correct symbols from the UML shape library |
| **Naming** | Consistent naming per `UML-Rules-for-Solution-Diagrams.md` |
| **System boundary** | Use case diagrams show actors and a system boundary where required |

## Cross-reference

Verify every quality point in `references/uml-guide.md` and the relevant type reference.

## Common findings

| Finding | Severity | Recommendation |
|---------|----------|-----------------|
| Wrong diagram type for content | Critical | Use the correct UML type or split into separate diagrams |
| Invalid association notation | High | Fix per `UML-Relationships-and-Connectors.md` |
| Missing message labels on a sequence diagram | Medium | Label synchronous/asynchronous messages |
