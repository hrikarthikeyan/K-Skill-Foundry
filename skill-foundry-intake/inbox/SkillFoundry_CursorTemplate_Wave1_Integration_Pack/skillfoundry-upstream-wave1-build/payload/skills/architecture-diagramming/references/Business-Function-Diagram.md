> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Business-Function-Diagram.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Business Function Diagram

## Purpose

- Use this diagram to show **what the business does** in terms of **stable, capability-oriented units** (functions) rather than how work flows step-by-step. It supports requirements and early-stage design by clarifying scope, ownership, and coverage before handover to a Solution Architect.
- Typical uses: **capability mapping**, **functional decomposition** of an organisation or domain, **gap analysis** (as-is vs to-be functions), **ownership and accountability** (which actor or role performs a function), and **alignment** with processes or services (functions realize or are realized by processes; functions serve or are served by business services).
- Keep the view at **business level only**; do not mix in application or technology elements. Use separate diagrams or views for realization by applications/systems if needed.

## TOGAF & ArchiMate alignment

- **TOGAF**: Aligns with the **Business Capability Map**: TOGAF defines business capabilities as the ability to perform a cohesive group of activities; they are described by roles, processes, information, and resources. A Business Function diagram provides the **functional/capability view** that can be cross-mapped to Organisation Map and Value Streams (Capability/Organization Mapping, Capability/Value Stream Mapping).
- **ArchiMate**: **Business Function** is a **Business Layer** behaviour element—a collection of business behaviour (e.g. by required resources/competencies) managed as a whole. Use **composition** (function composed of sub-functions) for decomposition; **assignment** (function assigned to actor/role) for ownership; **realization** (process realizes function) and **serving** (function serves / served by business service) to align with process and service views.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Primary element**: **Business Function** is the main building block. Each function is a coherent set of behaviour (e.g. "Customer Management", "Order Fulfilment", "Financial Reporting") managed or performed as a whole. Use one shape per function; avoid overloading a single shape with multiple function names.
- **Naming**: Use **consistent phrasing**—either verb-based ("Manage Orders", "Report Finances") or noun-based ("Order Management", "Financial Reporting") across the diagram. Prefer short, stable names that match how the business talks about capabilities. Avoid project- or system-specific jargon unless it is the agreed business term.
- **Hierarchy and decomposition**: Use **composition** to show that a function is composed of sub-functions. Limit depth (e.g. 2–3 levels) so the diagram stays readable; split into multiple diagrams by domain or level if necessary. Do not mix process flows (sequence) into the same diagram—use a Business Process or Value Stream diagram for that.
- **Actors and assignment**: Optionally show **Business Actor** or **Business Role** and use **assignment** to indicate who performs or is responsible for a function. If the diagram becomes crowded, consider a separate "function–actor matrix" or a focused assignment view.
- **Layout and clarity**: Group related functions (e.g. by domain or value stream). Prefer **orthogonal routing** and spacing to reduce line crossings. Include a **legend** (element and relationship meanings) and **title, version/date, owner** in an annotation or corner.
- **Maintenance**: Update the function map when scope or organisational capabilities change; keep it current until handover to the Solution Architect.

## Elements and relationships

- **Primary element**
  - **Business Function**: A collection of business behaviour based on criteria such as required resources and/or competencies, managed or performed as a whole. Use the ArchiMate Business Function shape (rounded, business layer fill). See `references/Archimate-Business-Layer-Elements.md`.
- **Optional structure and behaviour elements**
  - **Business Actor**, **Business Role**, **Business Collaboration**: To show who performs or is responsible for functions (use **assignment** from function to actor/role).
  - **Business Process**: To show that a process **realizes** a function (or that a function is **realized by** processes). Use sparingly on the same diagram to avoid mixing flow and capability views.
  - **Business Service**: To show that a function **serves** or is **served by** a business service (external capability boundary).
  - **Business Object**: To show that a function **accesses** (creates, reads, updates) specific business objects, if that is in scope.
- **Recommended relationships** (see ArchiMate Relationships for full definitions and Draw.io styles):
  - **Composition** (function **composed of** sub-functions): for decomposition only.
  - **Aggregation** (function **aggregates** other functions): for grouping without strict whole–part.
  - **Assignment** (function **assigned to** actor/role): who performs or owns the function.
  - **Realization** (process **realizes** function): link to process view when needed.
  - **Serving** (function **serves** / **served by** business service): link to service boundary.
  - **Access** (function **accesses** business object): when showing data/capability alignment.
- Use only **valid ArchiMate relationships** between these elements; avoid ad hoc connectors. Label relationships where the direction or meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Business Functions** with consistent verb-based or noun-based names; **composition** for decomposition.
- **Optional**: **Assignment** to Business Actor or Business Role; **realization** from Business Process; **serving** to/from Business Service; **access** to Business Object.

## Out of scope

- Do not include application or technology elements, process flows and sequence (use Business Process or Value Stream Map), or application realisation (use a separate diagram).

## Links and references

- **ArchiMate Business Layer** (Business Function, Actor, Role, Process, Service, Object): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate relationships and connectors**: `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Draw.io**: Use ArchiMate 3 Business Layer shapes (e.g. `appType=func` for Business Function); keep fill colour and style consistent with the business layer.
