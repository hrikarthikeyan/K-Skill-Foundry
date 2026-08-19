# SkillFoundry Professional Architecture Communication Practices

**Status:** Proposed governed reference
**Purpose:** Prevent technically correct diagrams from becoming weak, misleading, audience-inappropriate, stale, or unmaintainable architecture artifacts.

## P0 - Must have for governed/customer-facing architecture

1. **Stakeholder/viewpoint discovery before drawing** - identify primary viewer, visible view name, `Prepared for` audience/customer/company, concern, purpose, audience depth, notation familiarity and available time.
2. **One primary question/decision per view** - create linked views for materially different concerns.
3. **Architecture state and artifact status are separate** - e.g. `TARGET` architecture in a `DRAFT` artifact.
4. **Explicit scope/context** - define in-scope/out-of-scope systems, organizations, environments and external interfaces.
5. **Evidence and assumptions** - source current/customer facts; label assumptions, hypotheses and unknowns.
6. **Evidence freshness** - when time-sensitive, record `evidence as of` separately from diagram creation/review dates.
7. **Progressive disclosure** - prototype the communication at Light/Medium/Detailed depth before visual refinement.
8. **Representation fit** - choose ArchiMate/C4/UML/BPMN/data-flow/business/custom based on the question and audience; do not force a notation.
9. **Readable self-decoding visual language** - title, scope, legend, color key, acronym clarity, line/arrow meaning and no color-only semantics.
10. **Artifact/view/audience identity and version lineage** - stable artifact identity, explicit `View` and `Prepared for` labels, creator/reviewer provenance and controlled content revisions.
11. **Review separation** - architecture/notation review, factual/domain validation, and governance/release approval are distinct evidence types.
12. **Audience acceptance** - the intended viewer can understand the main answer and next action within the stated time.
13. **Publication/disclosure classification** - internal vs customer-facing, confidentiality and sensitive implementation details are explicit.
14. **Supersession** - replaced views are marked superseded and link to replacements rather than disappearing silently.

## P1 - Strong professional practice when relevant

15. **Quality attributes and constraints** - capture the few qualities/constraints that actually drive the architecture decision, not a generic checklist.
16. **Decision/rationale traceability** - important, expensive, risky, long-lived or surprising decisions link to ADR/decision evidence and consequences.
17. **Cross-view consistency** - shared systems, boundaries, owners and names retain consistent meaning across executive, solution, security and engineering views.
18. **Separation of abstraction levels** - avoid mixing conceptual, logical, runtime and deployment detail unless the viewpoint explicitly needs the connection.
19. **Security/data/trust views when material** - identity, trust boundaries, sensitive data, residency, control ownership and crossing flows are visible when they affect the decision.
20. **Operational architecture when material** - availability, observability, recovery, failure paths and environment differences belong in operations/design views, not hidden behind a happy-path picture.
21. **Customer language and glossary** - use customer-understandable terms; define acronyms and map internal product/component names where needed.
22. **Change summary with version** - version number alone says that something changed; review notes should say what and why when the change matters.
23. **Peer critique before high-impact release** - use an independent reviewer or representative reader early enough that feedback can still change the view.
24. **Render/print/accessibility QA** - check exported PNG/PDF/print sizes, grayscale, font size, contrast and legibility without editor zoom.

## P2 - Maturity capabilities for SkillFoundry

25. **Canonical architecture knowledge/model** - maintain shared architecture facts independently of individual Draw.io views so multiple views are generated from one coherent source where practical.
26. **Model ID vs View ID vs Artifact Version** - distinguish architecture model lineage, audience-specific view identity and revisions of a particular artifact.
27. **Viewpoint catalog** - reusable viewpoint patterns for executive, business/process, solution, data, security, platform, operations and migration concerns with configurable defaults rather than rigid templates.
28. **Related-view navigation** - executive overview links to coherence/detail views and each detailed view links back to context.
29. **Staleness detection** - flag views whose evidence, architecture state or linked decisions are older than the project policy or have been superseded by material change.
30. **Automated consistency checks** - where a canonical model exists, detect inconsistent names, ownership, boundary semantics or relationships across related views.
31. **Decision-impact analysis** - changed architecture facts identify affected views, tests, diagrams and stakeholder communications.
32. **Audience feedback loop** - capture whether a view achieved its purpose (understood/decision made/design agreed), not just whether it passed syntax review.

## Lean rule

Do not turn these practices into ceremony for its own sake. Apply them proportionally to audience, risk, decision impact, customer exposure, architectural complexity and expected lifetime. A five-minute internal sketch and a customer target architecture should not require identical process, but neither should skip truth, audience fit or explicit assumptions.

## Visual production discipline

- Treat collision-free geometry as part of architecture quality: no text-on-text, text-on-shape, or connector-through-text defects.
- Use intentional orthogonal routing corridors and perpendicular arrow attachment for solution-architecture views.
- For numbered stories, provide a beginner-readable `HOW TO READ` instruction so the view works without the architect narrating every convention.
- Validate twice: deterministic XML/geometry checks first, then rendered visual inspection at intended consumption size.
