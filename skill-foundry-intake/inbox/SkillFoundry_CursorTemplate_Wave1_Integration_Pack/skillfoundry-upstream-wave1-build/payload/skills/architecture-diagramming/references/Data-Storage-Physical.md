> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Data Architecture/Data-Storage-Physical.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Data Storage / Physical View

## Purpose

- Use this diagram to show **where data is physically stored and deployed**: files, databases, artifacts deployed on nodes, and the technology that hosts them. It supports requirements and early-stage design by making physical data storage and deployment visible before handover to a Solution Architect.
- Typical uses: **physical data architecture**, **deployment of data** (databases, file stores), **system of record** location, **data migration** (source and target storage), and **infrastructure** planning. Complements the Logical Data Model and Data Flow by showing concrete storage and technology.
- This view crosses **Application** (data objects) and **Technology** (artifacts, nodes) layers; keep scope to storage and hosting relevant to the solution.

## TOGAF & ArchiMate alignment

- **TOGAF**: Supports **Phase C (Data Architecture)** and **Phase D (Technology Architecture)**. Addresses where enterprise data is **stored** and how logical data entities are implemented in physical systems. Feeds **data migration**, **infrastructure** decisions, and gap analysis between baseline and target. Can align with TOGAF technology artifacts (e.g. platform decomposition).
- **ArchiMate**: **Application Layer** + **Technology Layer**. **Data Object** (Application) = data structured for automated processing. **Artifact** (Technology Layer) = physical piece of information (e.g. file, database schema artifact) used or produced by software; **Data Object** is **realized by** **Artifact**. **Node** (e.g. device, system software) = hosting environment; **Artifact** is **assigned to** or **deployed on** Node. Use **Realization** (Artifact realizes Data Object), **Assignment** (Artifact assigned to Node), and **Association** where relevant. **Storage** (Technology Layer passive structure) can represent a storage resource that stores artifacts if your ArchiMate version supports it.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Layering**: Show **Data Object** (logical) and **Artifact** (physical) with **realization** between them. Show **Node** (or Device, System Software) as the hosting environment for artifacts. Avoid mixing too many Technology layer subtypes on one diagram; use a legend.
- **Naming**: Use **noun or noun phrase** for data objects (aligned with Logical Data Model); use **physical names** for artifacts (e.g. "Orders DB", "Export CSV") and nodes (e.g. "DB Server", "File Share"). Keep naming consistent with operations and infrastructure documentation.
- **Scope**: Limit to **in-scope storage** for the solution. Use separate diagrams by domain or environment (e.g. baseline vs target) if needed.
- **Legend and metadata**: Include a **legend** (element and relationship meanings) and **title, version/date, owner**. Update when storage or deployment changes until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Data Object** (Application Layer): Data structured for automated processing; logical entity. See ArchiMate Application Layer.
  - **Artifact** (Technology Layer): Physical piece of information (e.g. database, file) used or produced by software. Use **realization** (Artifact **realizes** Data Object). See ArchiMate Technology Layer.
  - **Node** (Technology Layer): Computational or physical resource that hosts artifacts (e.g. device, system software). Use **assignment** (Artifact **assigned to** Node) or deployment relationship. See ArchiMate Technology Layer.
- **Optional elements**
  - **Device**, **System Software**: More specific technology elements when detailing infrastructure; **composition** or **assignment** to Node as appropriate.
  - **Business Object**: Optional **realization** (Data Object realizes Business Object) for traceability.
- **Recommended relationships**
  - **Realization** (Artifact **realizes** Data Object): physical implementation of logical data.
  - **Assignment** (Artifact **assigned to** Node): deployment of artifact on a node.
  - **Association** (between nodes or artifacts): when needed for connectivity or grouping.
- Use only **valid ArchiMate relationships**; label where meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Data Object** (logical) and **Artifact** (physical) with **realization** between them; **Node** as hosting environment with **assignment** (Artifact assigned to Node).
- **In-scope storage only**; naming aligned with Logical Data Model for data objects and with operations/infrastructure for artifacts and nodes.
- **Optional**: **Device** or **System Software** for infrastructure detail; **Business Object** realization for traceability.

## Out of scope

- Do not include logical entity relationships without physical implementation (use Logical Data Model); or data movement and transformations (use Data Flow Diagram); or non-storage technology (use separate technology architecture diagrams).

## Example diagram

- **Data Platform Implementation (example):** [Data-Platform-Data-Storage-Physical.drawio](Example%20Drawings/Data-Platform-Data-Storage-Physical.drawio) — Data Object → Artifact → Node (realization, assignment); use as a template and copy to `Deliverables/Diagrams/` for a specific solution. All Data Architecture examples (Data Platform topic): [Example Drawings](Example%20Drawings/README.md).

## Links and references

- **ArchiMate Application Layer** (Data Object): `references/Archimate-Application-Layer-Elements.md`
- **ArchiMate Technology Layer** (Artifact, Node, Device, System Software): `references/Archimate-Technology-Layer-Elements.md`
- **ArchiMate relationships and connectors** (Realization, Assignment): `references/Archimate-Relationships-and-Connectors.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Logical Data Model** (logical entities): `references/Logical-Data-Model.md`
- **Data Flow Diagram** (data movement): `references/Data-Flow-Diagram.md`
- **Draw.io**: Use ArchiMate 3 Application and Technology Layer shapes; keep style consistent.
