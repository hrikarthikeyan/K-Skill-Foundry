# ArchiMate View Selection and Creation

**Governed baseline:** ArchiMate 3.2.

Before creating or reviewing an ArchiMate view, load:

1. `standards-lock.json`
2. `ARCHIMATE_STANDARD_BASELINE.md`
3. `ARCHITECTURE_VIEWPOINT_WORKFLOW.md`
4. `VIEWPOINT_CONTRACT_TEMPLATE.md`
5. `ARCHITECTURE_DIAGRAM_ASSURANCE_STANDARD.md`

Run `scripts/validate_architecture_standards.py` before relying on imported ArchiMate material.

## Viewpoint first - ArchiMate second

A view is selected for a stakeholder concern; ArchiMate is one possible representation. Do not begin by asking "which ArchiMate diagram should I draw?" Begin by establishing who will consume the view, what they need from it, and the level of detail they can use.

SkillFoundry records three viewpoint dimensions before visual modeling:

### Purpose

- **INFORM** - create understanding, alignment, or commitment. Simplify aggressively for broad audiences.
- **DECIDE** - compare options, expose consequences/gaps, or support an explicit choice.
- **DESIGN** - define/refine the architecture with subject-matter experts.

### Content/detail intent

- **Overview** - helicopter view, often multiple layers/domains, for decision-makers and broad architecture context.
- **Coherence** - focused topic through complementary relationships/angles; useful for cross-layer solution discussions.
- **Details** - zoom into one concern/aspect for specialists; switch to UML/BPMN/C4/domain-specific notation when it communicates the required detail better.

SkillFoundry's `LIGHT`, `MEDIUM`, and `DETAILED` text-candidate profiles are communication heuristics that usually map to Overview, Overview/Coherence, and Coherence/Details respectively. They are not official ArchiMate viewpoint names.

### Representation

Choose the representation only after audience, concern, purpose and detail are known. A diagram, catalog, matrix, table or another representation may be more effective than an ArchiMate diagram.

Follow `ARCHITECTURE_VIEWPOINT_WORKFLOW.md`: interview/recover context, confirm the Viewpoint Contract, compare text-first candidates, then create Draw.io.

## When to use ArchiMate

Use ArchiMate for coherent, architecture-level relationships across business, application, technology, strategy, motivation, and implementation/migration concerns. Use C4/UML/BPMN/data-flow/domain-specific models where they better match the stakeholder's question and detail level.

| View / focus | Best for |
|---|---|
| Application Cooperation | applications, services, interfaces, data exchange |
| Application Structure | decomposition of application components and internal behavior |
| Technology / Infrastructure | nodes, devices, system software, networks, artifacts |
| Business Layer | actors/roles, processes/functions, services, business information |
| Cross-layer / custom cooperation | end-to-end business/application/technology story |
| Implementation & Migration | work packages, deliverables, plateaus, gaps |

## Named vs custom viewpoint rule

If you use a named ArchiMate 3.2 viewpoint, follow its concept/concern conventions. If the view is tailored for a specific Autodesk/customer audience or combines concepts for communication, label it **Custom** and state whether notation is `ArchiMate 3.2 STRICT` or `ArchiMate 3.2-informed`.

A custom viewpoint is valid communication practice; a false claim of standard conformance is not.

## Creation rule

Use the smallest coherent view that answers the confirmed Viewpoint Contract. Split overcrowded concerns rather than adding every known architecture fact.

Every governed view must include the required title/scope/state, Diagram Control, relationship/notation legend, and color key.

Use ArchiMate shapes only when the semantic type is intentional. In particular:

- software/tool/product -> usually **Application Component**, not Application Interface;
- API/UI/access point -> **Application Interface**;
- internal application behavior -> **Application Function/Process**;
- exposed behavior -> **Application Service**;
- logical machine-processable information -> **Data Object**;
- collection/boundary for presentation -> **Grouping**, which does not execute behavior.

Use only relationship types whose meaning and direction are intentional. Prefer `Access` for behavior acting on passive information; do not use `Flow` from passive data merely because the picture needs an arrow.

## View journey and consistency

One stakeholder view rarely represents the whole architecture. Treat views as a coherent journey: executive overview -> solution coherence -> focused data/security/deployment/runtime details as needed.

Do not represent Light/Medium/Detailed audience variants as revisions of one artifact. They are distinct view variants over shared architecture facts; version numbers represent revisions of the same logical view.

Keep common systems, responsibilities, boundaries and terms consistent across related views. If one view intentionally abstracts or renames a concept for the audience, record that convention rather than creating a contradictory truth.

## Review

After deterministic validation, run `review/reviews/review-archimate-diagram.md`. A strict/metamodel review is separate from factual customer validation and release/governance approval.
