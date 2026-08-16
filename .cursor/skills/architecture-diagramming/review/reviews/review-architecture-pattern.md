# Review Architecture Pattern Diagram

Use after `review-architecture-diagram.md` Step 1 routes here.

## Load before reviewing

1. `references/drawio-governance.md`
2. `references/patterns.md`
3. The specific pattern's example under `assets/patterns/` (same pattern referenced in the diagram's legend)

## Domain-specific check dimensions

| Dimension | Key checks |
|-----------|------------|
| **Pattern fidelity** | Core pattern structure preserved where applicable |
| **Adaptations documented** | Deviations from the reference pattern noted in the legend or handover |
| **Pattern source cited** | Legend references the pattern name/source |
| **Scope mapping** | Engagement-specific labels replace example labels appropriately |
| **Relationship labelling** | All connectors labelled per universal rules in `drawio-governance.md` |

## Cross-reference

Verify the diagram against the cited pattern's example in `assets/patterns/` and `references/patterns.md`.

## Common findings

| Finding | Severity | Recommendation |
|---------|----------|-----------------|
| Pattern applied without loading the reference | High | Validate against `references/patterns.md` and the pattern example |
| Undocumented structural change | Medium | Document the adaptation in the legend |
| Wrong reference pattern used | Critical | Re-apply with the correct pattern |
