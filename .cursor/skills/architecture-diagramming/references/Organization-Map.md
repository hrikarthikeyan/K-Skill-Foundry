> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Organization-Map.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Organization Map

## Purpose

- Use this diagram to show **organisational structure and roles**: who the business actors are, how they are grouped (e.g. departments, teams), and how roles and collaborations relate to actors. It supports requirements and early-stage design by making accountability and boundaries clear before handover to a Solution Architect.
- Typical uses: **organisation structure**, **reporting lines**, **role–actor assignment**, **governance and accountability**, **stakeholder context** for processes or projects, and **scope boundaries** (which part of the organisation is in scope).
- Keep the view at **business level** (actors, roles, collaborations); do not show application or technology elements. Use separate diagrams for IT ownership or system–org alignment if needed.

## TOGAF & ArchiMate alignment

- **TOGAF**: Corresponds to the **Organization Map** (Organization Decomposition Diagram) in Business Architecture. The TOGAF Series Guide: Organization Mapping describes how enterprise structure (organisation units, reporting lines) relates to capabilities, value streams, and other business architecture components.
- **ArchiMate**: Uses **Business Layer** structure elements. **Business Actor** = organisational entity capable of performing behaviour (department, team, external organisation). **Business Role** = responsibility assignable to an actor. **Business Collaboration** = aggregate of two or more actors working together. Use **composition** (actor composed of sub-actors), **aggregation** (actor aggregates actors), and **assignment** (role assigned to actor).

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Primary elements**: Use **Business Actor** for organisational units, teams, or named entities that perform behaviour (e.g. "Sales", "Finance", "Project Alpha Team"). Use **Business Role** for responsibilities or positions that can be assigned to actors (e.g. "Process Owner", "Sponsor"). Use **Business Collaboration** when two or more actors work together as a named group.
- **Naming**: Use **consistent, stable names** that match how the organisation is referred to (e.g. official department names or agreed role titles). Prefer role/group names over personal names unless the map is explicitly for named individuals. Keep singular/plural consistent.
- **Structure**: Use **composition** (actor **composed of** sub-actors) or **aggregation** (actor **aggregates** actors) to show hierarchy or grouping. Use **assignment** (role **assigned to** actor) to show who holds which role. Avoid mixing deep hierarchy and many role assignments on one diagram; split by level or domain if needed.
- **Layout**: Arrange top-down (e.g. executive to teams) or by domain. Use **orthogonal routing** and spacing to reduce line crossings. Optionally use swimlanes or containers to show domains or boundaries.
- **Legend and metadata**: Include a **legend** (element and relationship meanings) and **title, version/date, owner**. Update when the organisation or scope changes until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Business Actor**: A business entity capable of performing behaviour (e.g. department, team, external organisation). Use for organisational units. See ArchiMate Business Layer.
  - **Business Role**: Responsibility or "hat" that an actor can hold (e.g. "Sponsor", "Process Owner"). Use for roles assigned to actors. See ArchiMate Business Layer.
  - **Business Collaboration**: An aggregate of two or more actors working together. Use for committees, joint teams, or named collaborations. See ArchiMate Business Layer.
- **Recommended relationships**
  - **Composition** (actor **composed of** sub-actors): reporting or structural hierarchy.
  - **Aggregation** (actor **aggregates** actors): grouping without strict whole–part.
  - **Assignment** (role **assigned to** actor): who holds which role.
  - **Association** (actor **associated with** actor): informal or matrix relationship when not composition/aggregation.
- Use only **valid ArchiMate relationships**; label assignment or structure where meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Business Actors** (organisational units, teams) with consistent, stable names.
- **Business Roles** where relevant; **composition** or **aggregation** for structure; **assignment** (role to actor) where roles are shown.
- **Optional**: **Business Collaboration** for named groups of actors working together.

## Out of scope

- Do not include application or technology elements, IT ownership or system–organisation alignment (use a separate diagram), or individual named persons unless the map is an explicit named-actor view.

## Links and references

- **ArchiMate Business Layer** (Business Actor, Business Role, Business Collaboration): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate relationships and connectors** (Composition, Aggregation, Assignment, Association): `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Draw.io**: Use ArchiMate 3 Business Layer shapes; keep style consistent with the business layer.
