> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Business-Process-Capability-Map.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Business Process / Capability Map

## Purpose

- Use this diagram to show **processes and their link to capabilities** in one view: either a **process map** (decomposition and sequence of business processes) or a **combined process–capability view** (which processes realise which capabilities or business functions, or how processes group into capability areas). It supports requirements and early-stage design by clarifying scope and coverage before handover to a Solution Architect.
- Typical uses: **process inventory**, **process decomposition** (process composed of sub-processes), **alignment of processes to capabilities** (process realizes capability and/or function), **scoping** which processes are in scope for a solution, and **gap or overlap analysis** across domains.
- Keep the view at **business level**; do not mix in application or technology elements. Use separate diagrams for process-to-application realisation if needed.

## TOGAF & ArchiMate alignment

- **TOGAF**: Supports **Business Capability Map** and **process–capability alignment**: TOGAF defines business capabilities as the ability to perform cohesive activities; capabilities are described by roles, processes, information, and resources. This diagram addresses **Capability/Process** and **Capability/Value Stream** mapping (which processes realise which capabilities; how processes group into capability areas).
- **ArchiMate**: Uses **Business Layer** behaviour elements and, for capability alignment, the **Strategy** element **Capability**. **Business Process** = sequence of behaviours achieving a result; **Capability** = ability the organisation possesses (“what we can do”), **realized by** internal behaviour such as processes (and **Business Function** can also **realize** a capability per the Business Layer spec). Use **realization** (process **realizes** capability, or process **realizes** function) for process–capability alignment. **Composition** for process or function decomposition; **flow** for sequence between processes where needed.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Choose focus**: Decide whether the diagram is **process-centric** (processes and their decomposition/flow) or **process–capability** (processes and the capabilities or functions they realise). Do not overload a single diagram with both deep process flows and full capability mapping; split by level or domain if necessary.
- **Process naming**: Use **consistent verb-based names** for processes (e.g. "Validate Order", "Schedule Delivery", "Close Contract"). One process per shape; avoid listing multiple process names in one box. Match names to any existing process taxonomy or glossary.
- **Hierarchy**: Use **composition** to show that a process is **composed of** sub-processes. Limit depth (e.g. 2–3 levels) for readability. Use **flow** only where you need to show sequence between processes on the same diagram; for detailed sequences use a Value Stream or BPMN process diagram.
- **Capability link**: Where showing process–capability alignment, use **realization** from **Business Process** to **Capability** (Strategy layer), or to **Business Function** (Business layer) when you stay on the business behaviour view. **Business Function** may in turn **realize** a **Capability** if you need both levels. Optionally group or label capability areas visually; avoid drawing both full function decomposition and full process decomposition on the same diagram.
- **Legend and metadata**: Include a **legend** (element and relationship meanings) and **title, version/date, owner**. Update when processes or scope change until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Business Process**: A sequence of business behaviours that achieves a specific result (e.g. a set of products or business services). Use for each process or sub-process. See ArchiMate Business Layer.
  - **Capability** (optional; use for process–capability views): ArchiMate **Strategy** element representing an ability the organisation possesses—this is the direct ArchiMate counterpart to **business capability** in TOGAF-style maps. Link with **realization** (process **realizes** capability). Develop pure capability models using Levels 1 to level 3 as a nested diagram.  
  See `references/Archimate-Strategy-Elements.md`.
  - **Business Function** (optional): A collection of business behaviour managed as a whole. Use when grouping processes by stable behaviour areas or when modeling **realization** (process **realizes** function; function may **realize** capability). See ArchiMate Business Layer.
- **Optional elements**
  - **Business Actor**, **Business Role**: To show who performs or is responsible for a process (use **assignment**).
  - **Business Event**: To show triggers or outcomes of processes (use **triggering**).
  - **Business Service**: To show the external result of a process (process **realizes** service).
- **Recommended relationships**
  - **Composition** (process **composed of** sub-processes): for process decomposition only.
  - **Flow** (process **flows to** process): for sequence between processes when needed.
  - **Realization** (process **realizes** capability or process **realizes** function; optionally function **realizes** capability): link process (and optionally function) to business capability.
  - **Assignment** (process **assigned to** actor/role): ownership of a process.
  - **Triggering** (event **triggers** process): when events are in scope.
- Use only **valid ArchiMate relationships**; label where direction or meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Clear focus**: process-centric (decomposition/flow) or process–capability (processes realising capabilities and/or functions).
- **Business Processes** with consistent verb-based names; **composition** for decomposition and/or **realization** to **Capability** and/or **Business Function** where applicable.
- **Optional**: **Business Actor** or **Business Role** assigned to processes; **Business Event** triggers or outcomes.

## Example

- An **example diagram** (process–capability view) is in **Example Drawings**: [Data-Platform-Process-Capability-Map.drawio](Example%20Drawings/Data-Platform-Process-Capability-Map.drawio).
- The example shows **business capability** as the umbrella concept (left-hand column). In ArchiMate terms that maps to **Capability** (Strategy) and/or **Business Function** (Business) shapes; the example expresses the umbrella using two **subsets**: **Business Function** (e.g. Data Ingestion, Data Curation, Data Governance) and **Business Service** (e.g. Provide datasets, Govern data). **Business Processes** (right-hand column) are linked by **realization** (process realizes function in the example). Use it as a template; copy to `Deliverables/Diagrams/` and adapt.

## Out of scope

- Do not include application or technology elements; detailed step-by-step flows (use Value Stream Map or BPMN); or process-to-application realisation (use a separate diagram).

## Links and references

- **ArchiMate Business Layer** (Process, Function, Actor, Role, Event, Service): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate Strategy elements** (Capability, Value Stream, Resource): `references/Archimate-Strategy-Elements.md`
- **ArchiMate relationships and connectors** (Composition, Flow, Realization, Assignment, Triggering): `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Draw.io**: Use ArchiMate 3 Business Layer shapes for processes and functions; use Strategy layer shapes for **Capability** when included. Keep style consistent per layer (business vs strategy fill).

