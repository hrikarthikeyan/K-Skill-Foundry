> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Business-Context-Stakeholder-Map.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Business Context / Stakeholder Map

## Purpose

- Use this diagram to **identify and position stakeholders** around an initiative, product, system, or scope so that requirements and communication can be planned.
- It supports **early-stage design and requirements capture** by making explicit who is affected, who influences outcomes, and who must be engaged before handover to a Solution Architect.
- Typical uses: project or product context, change impact, communication and engagement planning, and input to business case or scope documents.

## TOGAF & ArchiMate alignment

- **TOGAF**: Corresponds to the **Stakeholder Map Matrix** (and related stakeholder management views) used in Business Architecture and architecture development to identify stakeholders, their influence, and key concerns. Supports Phase A (Architecture Vision) and engagement planning.
- **ArchiMate**: Uses **Business Layer** elements—**Business Actor** (organisational entities that perform behaviour), **Business Role** (responsibilities assignable to actors), and **Business Collaboration** (aggregates of actors working together). Relationships (influence, accountability) are represented using ArchiMate association or custom labelled links; for strict metamodel alignment, use **assignment** (role assigned to actor) and **association** where applicable.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Keep a copy of reference/stencil work under `references/` if it is reusable across solutions.
- **Centre of the map**: Place the **scope in the centre** (e.g. initiative name, product, process, or system). Label it clearly so the map is unambiguous (e.g. “Project Alpha”, “Order-to-Cash process”, “Asset Management solution”).
- **Stakeholder naming**: Use **consistent, role- or group-oriented names** (e.g. “Project Sponsor”, “End Users – Field”, “Compliance Officer”) rather than personal names, unless the map is explicitly for a named-actor view. Prefer singular/plural consistently (e.g. all “Role” or all “Roles”).
- **Layering and zones**: Optionally group stakeholders by **internal vs external**, or by **dimension** (e.g. interest vs influence, or by organisational unit). If using zones, add a short legend so readers know what each zone means.
- **Relationships**: Use **directed links** only where the relationship type is clear (e.g. “reports to”, “influences”, “approves”, “uses”). Avoid crossing lines where possible; reorder or use a different layout (e.g. concentric rings, quadrants) to reduce clutter.
- **Legend and metadata**: Include a **legend** (symbols and relationship meanings) and **title, version/date, owner** in an annotation or corner so the diagram can be maintained and traced at each development interval.
- **Maintenance**: Update the stakeholder map when scope or key stakeholders change; treat it as a living artefact until handover to the Solution Architect.

## Elements and relationships

- **Recommended elements** (align with ArchiMate where useful):
  - **Business Actor**: A business entity that can perform behaviour (e.g. department, team, external organisation). Use for groups or organisations rather than individuals unless the map is role-only.
  - **Business Role**: Responsibility or “hat” that an actor can hold (e.g. “Sponsor”, “Process Owner”, “Regulator”). Use for roles that may be assigned to multiple people.
  - **Stakeholder group / persona**: Informal grouping (e.g. “End Users”, “Affected Business Units”). Can be represented as a labelled shape or container if not using full ArchiMate.
- **Relationships** (keep a small, consistent set):
  - **Influences** / **Impacted by**: Stakeholder has influence over, or is impacted by, the scope.
  - **Accountable for** / **Responsible for**: Accountability or responsibility for the scope or outcomes.
  - **Provides requirements to** / **Consumes outcomes from**: Flows of requirements or outcomes between stakeholder and scope.
- **Optional dimensions** (for power/interest or similar): If the map uses axes (e.g. influence vs interest), define them in the legend and use position or colour consistently (e.g. high influence = one colour, high interest = another, with legend explaining both).

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (symbols and relationship meanings).
- **Scope** in the centre, clearly labelled (e.g. initiative name, product, process, or system).
- **Stakeholders** with consistent role- or group-oriented names.
- **Relationship types** (e.g. Influences, Accountable for, Impacted by) where links are shown.
- **Optional**: Zones or dimensions (e.g. internal vs external, power/interest) with a short legend explaining each zone.

## Out of scope

- Do not include application or technology components, system-level interfaces, or detailed process flows. Use Value Stream Map or Business Process/Capability Map for process flows.

## Links and references

- **ArchiMate Business Layer** (Business Actor, Business Role, Business Collaboration): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate relationships and connectors**: `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Draw.io**: Use ArchiMate 3 / Business Layer shapes where applicable; for simple power/interest or context maps, standard shapes (rectangles, ovals) with a consistent style are acceptable if documented in the legend.
