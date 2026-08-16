> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Value-Stream-Map.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Value Stream Map

## Purpose

- Use this diagram to show **end-to-end flow** from trigger to outcome: the sequence of stages that deliver value to a customer or stakeholder. It supports requirements and early-stage design by making value-adding steps, handoffs, and waste visible before handover to a Solution Architect.
- Typical uses: **value stream analysis**, **identifying bottlenecks and delays**, **scoping process improvement or automation**, **aligning capabilities and processes** to a customer-facing outcome, and **communication** with business and solution design (e.g. which stages are in scope for a solution).
- Keep the view at **business level** (and, when using ArchiMate Value Stream, **Strategy layer** for the value stream itself): value-adding stages and how they are realized by behaviour; do not mix in application or technology components. Use separate diagrams for system-level data or system flows.

## TOGAF & ArchiMate alignment

- **TOGAF**: Aligns with the **TOGAF Series Guide: Value Streams**, which describes value streams as a core Business Architecture construct—a sequence of stages that create value for a stakeholder. Value streams can be mapped to capabilities and organisation in TOGAF (e.g. Capability/Value Stream Mapping).
- **ArchiMate**: **Value Stream** is a **Strategy layer** element (ArchiMate 3.1): a sequence of activities that create an overall result for a customer or stakeholder. Value streams focus on *what* value is created; **Business Processes** (Business layer) *realize* value stream stages (the *how*). Use **flow** between value stream stages; use **realization** from Business Process (or Business Function) to Value Stream stage when showing implementation. **Business Event** (Business layer) can represent trigger or outcome events.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Flow direction**: Show the value stream in a **single, readable direction** (e.g. left-to-right or top-to-bottom). Label the **trigger** (e.g. Business Event or customer request) and the **outcome** (e.g. product or service delivered). Avoid backward or circular flows on the same diagram; use a separate diagram or callout for exceptions or rework.
- **Stages and activities**: Represent each value-adding stage with a **Business Process** (or a high-level activity shape if using a lightweight notation). Use **flow** or **triggering** between stages to show sequence. Optionally show **Business Actor** or **Business Role** responsible for each stage (e.g. via assignment or swimlanes).
- **Naming**: Use **consistent verb-based or outcome-based names** for stages (e.g. "Receive Request", "Validate and Quote", "Deliver"). Keep names short and stable so they can be traced to process or capability diagrams.
- **Optional metrics**: If showing lead time, cycle time, or wait times, use a **legend** and a consistent convention (e.g. annotation under each stage, or a separate timeline). Do not overload the diagram with numbers; consider a linked table or appendix.
- **Legend and metadata**: Include a **legend** (element and relationship meanings) and **title, version/date, owner** in an annotation or corner. Update the map when the value stream or scope changes until handover to the Solution Architect.

## Elements and relationships

- **When using ArchiMate Value Stream (Strategy layer)**
  - **Value Stream**: The end-to-end value creation sequence. Compose it of **value stream stages** (sub-elements) with **flow** between stages. Each stage creates incremental value from the stakeholder’s perspective.
  - **Realization**: **Business Process** (or **Business Function**) **realizes** a value stream stage—one process may realize one or more stages; one stage may be realized by different processes in different parts of the organisation.
  - **Business Event**: Use for **trigger** (start) and optionally **milestone** or **end** events; **triggering** links events to processes or stages. See ArchiMate Business Layer.
- **When using Business-layer-only view** (no Value Stream element)
  - **Business Process**: One process (or activity) per value-adding stage; **flow** between processes for sequence. **Business Event** for trigger and key outcomes.
- **Optional elements**
  - **Business Actor**, **Business Role**: Who performs or is responsible for a stage (use **assignment**). **Capability** (Strategy layer): can **serve** a value stream or stage.
  - **Business Object**: What **flows** between stages (e.g. order, request, document); **flow** or **access** (process **accesses** object) as appropriate.
- **Recommended relationships**
  - **Flow** (value stream stage **flows to** stage; or process **flows to** process; or object **flows to** object): main sequence.
  - **Realization** (process **realizes** value stream stage): implementation of a stage.
  - **Triggering** (event **triggers** process/stage, process **triggers** event): start and milestones.
  - **Assignment** (process **assigned to** actor/role): ownership of a stage.
  - **Access** (process **accesses** business object): data used or produced at a stage.
- Use only **valid ArchiMate relationships**; label flows or triggers where the direction or meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **Trigger** and **outcome** clearly labelled (e.g. Business Event or customer request; product or service delivered).
- **Single flow direction** (e.g. left-to-right or top-to-bottom).
- **Value-adding stages** with consistent verb-based or outcome-based names; **flow** or **triggering** between stages.
- **Optional**: Responsible **Business Actor** or **Business Role** per stage (e.g. assignment or swimlanes); lead time, cycle time, or wait times with legend.

## Out of scope

- Do not include application or technology components, detailed process decomposition (use Business Process/Capability Map), or system-level data flows (use Data Architecture diagrams).

## Links and references

- **ArchiMate Business Layer** (Process, Event, Actor, Role, Object): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate relationships and connectors** (Flow, Triggering, Assignment, Access): `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Draw.io**: Use ArchiMate 3 Business Layer shapes; keep style consistent with the business layer.
