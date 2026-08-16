> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Data Architecture/Data-Lifecycle.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Data Lifecycle Diagram

## Purpose

- Use this diagram to show **stages of data from creation to retirement**: how data is created, used, retained, archived, and disposed of. It supports requirements and early-stage design by making data governance, retention, and lifecycle policy visible before handover to a Solution Architect.
- Typical uses: **retention and disposal planning**, **governance and compliance** (e.g. GDPR, retention rules), **understanding data states** (draft, active, archived, deleted), **ownership** of data at each stage, and **alignment** with business processes and applications that create or consume data.
- Keep the view at **logical or application level** (data objects and the behaviour that operates on them); link to policy or retention rules in supporting documentation.

## TOGAF & ArchiMate alignment

- **TOGAF**: Supports **Phase C (Data Architecture)** and **data management**. TOGAF emphasises understanding how and where enterprise data is **created, stored, transported, and reported** and how data entities are utilised by business functions and processes. Lifecycle view supports **data governance**, **systems of record**, and **data migration** planning.
- **ArchiMate**: **Application Layer** (and optionally Business Layer). **Data Object** = data structured for automated processing; use for the logical data entity through its lifecycle. **Application Process** or **Application Function** = behaviour that creates, updates, archives, or deletes data at each stage. Use **flow** between processes or stages to show lifecycle progression; **access** (process **accesses** data object) for create/read/update/delete. Optionally use **Business Process** with **realization** to Application Process when showing business-owned lifecycle stages. Lifecycle **states** (e.g. Draft, Active, Archived) can be shown as labelled stages or annotations if not using a dedicated state notation.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Stages**: Define a **clear sequence** of lifecycle stages (e.g. Create → Active Use → Archive → Dispose). Use one process or stage shape per phase; label with the data object(s) and optional retention or policy reference.
- **Ownership and behaviour**: Show which **application process/function** or **business process** is responsible for each stage (e.g. **assignment** to application component or **access** to data object). Optionally reference **Data Glossary** or policy documents for retention rules.
- **Naming**: Use **consistent verb-based or state-based names** for stages (e.g. "Create Record", "Active", "Archive", "Delete"). Keep data object names aligned with the Logical Data Model and Data Glossary.
- **Legend and metadata**: Include a **legend** (element and relationship meanings, any state conventions) and **title, version/date, owner**. Update when lifecycle or policy changes until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Data Object** (Application Layer): The data entity through its lifecycle. Use one or more data objects; optionally show the same object in different stages with labels or annotations. See ArchiMate Application Layer.
  - **Application Process** or **Application Function**: Behaviour that performs a lifecycle stage (create, update, archive, delete). Use one per stage or group related stages.
- **Optional elements**
  - **Business Process**: When lifecycle is owned or triggered by business; use **realization** (Application Process realizes or supports Business Process) if needed.
  - **Business Object**: When linking lifecycle to business concepts; **realization** (Data Object realizes Business Object).
- **Recommended relationships**
  - **Flow** (process **flows to** process): sequence of lifecycle stages.
  - **Access** (process **accesses** data object): create, read, update, delete at each stage (document CRUD in legend if needed).
  - **Realization** (Data Object **realizes** Business Object): when showing business-level data concept.
- Use only **valid ArchiMate relationships**; label stages and flows where meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings; any state conventions).
- **Clear sequence of lifecycle stages** (e.g. Create → Active Use → Archive → Dispose) with consistent verb-based or state-based names.
- **Data Object(s)** and **Application Process** or **Application Function** per stage; **flow** between stages; **access** (process accesses data object) at each stage.
- **Optional**: **Business Process** or **Business Object** for ownership/traceability; retention or policy reference (or link to Data Glossary).

## Out of scope

- Do not include physical storage or deployment (use Data Storage / Physical View); or data movement between systems (use Data Flow Diagram); or full entity-relationship structure (use Logical Data Model).

## Example diagram

- **Data Platform Implementation (example):** [Data-Platform-Data-Lifecycle.drawio](Example%20Drawings/Data-Platform-Data-Lifecycle.drawio) — Create → Active Use → Archive → Dispose with Data Object and access; use as a template and copy to `Deliverables/Diagrams/` for a specific solution. All Data Architecture examples (Data Platform topic): [Example Drawings](Example%20Drawings/README.md).

## Links and references

- **ArchiMate Application Layer** (Data Object, Application Process, Application Function): `references/Archimate-Application-Layer-Elements.md`
- **ArchiMate relationships and connectors** (Flow, Access, Realization): `references/Archimate-Relationships-and-Connectors.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Logical Data Model** (entity definitions): `references/Logical-Data-Model.md`
- **Data Glossary / Data Dictionary** (definitions and retention): `references/Data-Glossary-Dictionary.md`
- **Draw.io**: Use ArchiMate 3 Application Layer shapes; lifecycle stages can be annotated or shown in swimlanes.
