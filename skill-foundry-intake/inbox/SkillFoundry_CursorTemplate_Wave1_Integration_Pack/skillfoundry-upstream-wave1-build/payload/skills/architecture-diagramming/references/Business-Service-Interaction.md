> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Business-Service-Interaction.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Business Service / Interaction Diagram

## Purpose

- Use this diagram to show **business services** exposed by the business (to internal or external consumers) and **interactions** between actors, roles, or collaborations that use or provide those services. It supports requirements and early-stage design by defining service boundaries and who interacts with whom before handover to a Solution Architect.
- Typical uses: **service catalogue view**, **provider–consumer relationships**, **interface definition** (what the business offers and how it is accessed), **collaboration and handoff** between units, and **scoping** which services and interactions are in scope for a solution.
- Keep the view at **business level** (services, interfaces, actors, roles, collaborations, interactions); do not show application or technology. Use separate diagrams for application services or system APIs if needed.

## TOGAF & ArchiMate alignment

- **TOGAF**: Supports Business Architecture views of **business services** and **organisation–service alignment**: what the business offers (service catalogue), who consumes it, and how it is accessed. Complements capability and value stream views by defining the external face of business behaviour.
- **ArchiMate**: **Business Layer**. **Business Service** = behaviour exposed to the environment. **Business Interface** = point of access (assignment from interface to service or to behaviour element that realizes the service). **Business Actor**, **Business Role**, **Business Collaboration** = providers/consumers. **Business Interaction** = unit of collective behaviour performed by a collaboration of actors/roles. Use **serving** (service serves actor/role), **assignment** (interface assigned to service; role assigned to actor), **realization** (process/function realizes service).

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Business Service**: Each **Business Service** is behaviour that a role, actor, or collaboration **exposes to its environment**. Use one shape per service; name services with **outcome or capability** wording (e.g. "Order Placement", "Contract Approval", "Status Inquiry"). Avoid mixing service names with process or system names unless they are the agreed business term.
- **Business Interface**: Use **Business Interface** to show the **point of access** where a service is made available (e.g. "Customer Portal", "API for Partners"). Link interface to the service(s) it exposes (e.g. **assignment** or **realization** as per ArchiMate).
- **Actors and interactions**: Use **Business Actor**, **Business Role**, or **Business Collaboration** for providers and consumers. Use **Business Interaction** when showing a **unit of collective behaviour** performed by two or more actors/roles/collaborations (e.g. "Joint Approval", "Handoff to Finance"). Use **serving** (service **serves** actor/role, or actor **serves** actor) to show who provides or consumes which service.
- **Layout**: Group providers and consumers clearly (e.g. left = providers, right = consumers, or by domain). Show **serving** and **assignment** relationships with minimal crossing. Include a **legend** and **title, version/date, owner**.
- **Maintenance**: Update when services or key interactions change until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Business Service**: Explicitly defined behaviour exposed to the environment. Use for each service in scope. See ArchiMate Business Layer.
  - **Business Interface**: Point of access where business services are made available. See ArchiMate Business Layer.
  - **Business Actor**, **Business Role**, **Business Collaboration**: Providers and consumers of services. See ArchiMate Business Layer.
  - **Business Interaction**: Unit of collective behaviour performed by (a collaboration of) two or more actors/roles/collaborations. Use for named handoffs or joint activities. See ArchiMate Business Layer.
- **Recommended relationships**
  - **Serving** (service **serves** actor/role; actor/role **served by** service): provider–consumer.
  - **Assignment** (interface **assigned to** service or behaviour; role **assigned to** actor): who exposes what, who performs what.
  - **Realization** (process or function **realizes** service): optional link from service to underlying behaviour.
  - **Association** (actor **associated with** actor; interaction **associated with** actors): when showing collaboration without strict serving.
- Use only **valid ArchiMate relationships**; label serving or assignment where meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Business Services** with outcome- or capability-oriented names; **Business Interface(s)** for points of access.
- **Providers and consumers** (Business Actor, Business Role, or Business Collaboration); **serving** relationships.
- **Optional**: **Business Interaction** for joint behaviour or handoffs; **realization** to process/function.

## Out of scope

- Do not include application services or system APIs, technology components, or internal process steps (use Business Process or Value Stream Map).

## Links and references

- **ArchiMate Business Layer** (Business Service, Business Interface, Actor, Role, Collaboration, Business Interaction): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate relationships and connectors** (Serving, Assignment, Realization, Association): `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Draw.io**: Use ArchiMate 3 Business Layer shapes; keep style consistent with the business layer.
