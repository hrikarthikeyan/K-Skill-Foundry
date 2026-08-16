> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Data Architecture/Data-Flow-Diagram.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Data Flow Diagram

## Purpose

- Use this diagram to show **how data moves** between sources, processes, and destinations: where data is created, stored, transported, and consumed. It supports requirements and early-stage design by making data flows and transformations visible before handover to a Solution Architect.
- Typical uses: **data flow analysis**, **understanding data exchange** between applications or business processes, **scoping integrations** and interfaces, **identifying systems of record**, and **data transformation** requirements. Complements the Logical Data Model by showing movement and usage of data.
- Keep the view at **logical or application level** (data objects, behaviour that creates/reads/updates data); use Data Storage / Physical View for file or database-level flows if needed.

## TOGAF & ArchiMate alignment

- **TOGAF**: Supports **Phase C (Data Architecture)**. Addresses how and where enterprise data is **created, stored, transported, and reported** and the **level of data transformations** required for information exchange between applications. Feeds gap analysis and data migration planning.
- **ArchiMate**: **Application Layer**. **Data Object** = data structured for automated processing. **Application Function**, **Application Process**, or **Application Service** = behaviour that creates, reads, updates, or communicates data. Use **flow** (data **flows to** data, or behaviour **flows to** behaviour with data implied; or use **access** and **flow** together) to show data movement. **Access** (function/process/service **accesses** data object) shows create/read/update; **assignment** (interface **assigned to** service) when showing access points. For cross-layer views, **Business Process** or **Business Object** can appear with **realization** to Application Layer elements.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Flow direction**: Show **data flows** in a clear direction (e.g. left-to-right or by process sequence). Label flows where the data object or flow name is not obvious (e.g. "Order", "Customer Update").
- **Sources and sinks**: Identify **external actors or systems** that produce or consume data (e.g. Business Actor, Application Component, or external interface). Use consistent notation for external vs internal.
- **Naming**: Use **noun or noun phrase** for data objects; use **verb-based** names for application functions/processes. Keep names consistent with the Logical Data Model and Data Glossary.
- **Legend and metadata**: Include a **legend** (element and relationship meanings) and **title, version/date, owner**. Update when flows or scope change until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Data Object** (Application Layer): Data structured for automated processing; use for data in motion or at rest in the flow. See ArchiMate Application Layer.
  - **Application Function**, **Application Process**, or **Application Service**: Behaviour that creates, reads, updates, or communicates data. Prefer one type consistently (e.g. Application Process for flow steps).
- **Optional elements**
  - **Application Interface**: Point of access for data exchange; **assignment** to service or component.
  - **Business Actor**, **Business Object**, **Application Component**: To show external sources/sinks or logical grouping; use **flow** or **access** as appropriate.
- **Recommended relationships**
  - **Flow** (data object **flows to** data object; or process **flows to** process with data implied; or behaviour **flows to** behaviour): movement of data between steps or systems.
  - **Access** (application function/process/service **accesses** data object): create, read, update, or delete (document CRUD in legend if needed).
  - **Realization** (Data Object **realizes** Business Object): when linking to business concepts.
- Use only **valid ArchiMate relationships**; label flows where direction or meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Clear flow direction**; **data flows** labelled where the data object or flow name is not obvious.
- **Sources and sinks** (external actors or systems that produce or consume data); **Data Objects** and application behaviour (Function/Process/Service) with **flow** and **access**.
- **Optional**: **Application Interface** for access points; CRUD convention in legend.

## Out of scope

- Do not include file- or database-level physical flows (use Data Storage / Physical View); or lifecycle stages and retention (use Data Lifecycle); or entity structure without movement (use Logical Data Model).

## Example diagram

- **Data Platform Implementation (example):** [Data-Platform-Data-Flow.drawio](Example%20Drawings/Data-Platform-Data-Flow.drawio) — Source Systems → Ingest/Transform/Publish → Data Objects → Consumers; flow and access; use as a template and copy to `Deliverables/Diagrams/` for a specific solution. All Data Architecture examples (Data Platform topic): [Example Drawings](Example%20Drawings/README.md).

## Links and references

- **ArchiMate Application Layer** (Data Object, Application Function, Process, Service, Interface): `references/Archimate-Application-Layer-Elements.md`
- **ArchiMate relationships and connectors** (Flow, Access, Realization): `references/Archimate-Relationships-and-Connectors.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Logical Data Model** (entity context): `references/Logical-Data-Model.md`
- **Data Lifecycle** (create–retire view): `references/Data-Lifecycle.md`
- **Draw.io**: Use ArchiMate 3 Application Layer shapes; keep style consistent.
