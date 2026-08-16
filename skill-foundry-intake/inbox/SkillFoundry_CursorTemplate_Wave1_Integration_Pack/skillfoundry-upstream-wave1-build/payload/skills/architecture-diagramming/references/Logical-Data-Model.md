> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Data Architecture/Logical-Data-Model.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Logical Data Model (Entity-Relationship)

## Purpose

- Use this diagram to describe **logical data structure**: entities (or data objects), their attributes, and relationships independent of physical storage or implementation. It supports requirements and early-stage design by defining the information that the business and applications need before handover to a Solution Architect.
- Typical uses: **entity-relationship modelling**, **data entity/component catalog** (TOGAF), **scope of data** (what is in scope for a solution), **alignment** with business objects and application data, and **input to physical data design** and Data Storage views.
- Keep the view at **logical level**: concepts and relationships, not tables or files. Use Data Storage / Physical View for deployment and physical structures.

## TOGAF & ArchiMate alignment

- **TOGAF**: Aligns with **Phase C (Information Systems Architectures – Data Architecture)**. Supports the **Data Entity/Data Component** view: logical data entities grouped into logical data components, forming the Target Data Architecture. Feeds **Entity Catalog** and gap analysis between baseline and target. Ensures data architecture enables the Business Architecture and supports data creation, storage, transport, and reporting.
- **ArchiMate**: **Application Layer** passive structure. **Data Object** = data structured for automated processing; use for each logical entity or data component. Optionally show **Business Object** (Business Layer) with **realization** (Data Object realizes Business Object) for traceability to business concepts. Use **composition** (data object composed of sub–data objects), **aggregation**, **association**, and **specialization** between data objects. ArchiMate does not prescribe ER notation (cardinality, attributes); use a legend to document conventions (e.g. crow’s foot, optionality) if needed.

## Rules for this diagram

- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Naming**: Use **noun or noun phrase** for entities/data objects (e.g. "Order", "Customer", "Contract"). Match business and application terminology; avoid physical names (tables, columns) unless they are the agreed logical name.
- **Scope**: Limit to **in-scope entities** for the solution or domain. Use decomposition or multiple diagrams by domain if the model is large. Document cardinality and optionality in the legend or on relationships if your notation supports it.
- **Legend and metadata**: Include a **legend** (element and relationship meanings, any ER conventions) and **title, version/date, owner**. Update when entities or scope change until handover to the Solution Architect.

## Elements and relationships

- **Primary elements**
  - **Data Object** (ArchiMate Application Layer): Data structured for automated processing. Use one per logical entity or key data component. See `references/Archimate-Application-Layer-Elements.md`.
- **Optional elements**
  - **Business Object** (Business Layer): When showing that a data object **realizes** a business concept; use **realization** (Data Object realizes Business Object).
- **Recommended relationships**
  - **Composition** (data object **composed of** sub–data objects): for entity decomposition or composite attributes.
  - **Aggregation** (data object **aggregates** data objects): grouping without strict whole–part.
  - **Association** (data object **associated with** data object): logical relationship between entities (document cardinality in legend if needed).
  - **Specialization** (data object **specialization of** data object): subtype/supertype.
  - **Realization** (Data Object **realizes** Business Object): when linking to business concepts.
- Use only **valid ArchiMate relationships**; label where meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings; any ER conventions such as cardinality or optionality).
- **In-scope entities** (Data Objects) with noun or noun-phrase names; **composition**, **association**, or **specialization** as appropriate.
- **Optional**: **Business Object** with **realization** from Data Object for traceability; cardinality/optionality on relationships (document in legend if used).

## Out of scope

- Do not include physical storage, tables, files, or deployment (use Data Storage / Physical View); or business-only concepts without logical data structure (use Business Object / Contract View).

## Example diagram

- **Data Platform Implementation (example):** [Data-Platform-Logical-Data-Model.drawio](Example%20Drawings/Data-Platform-Logical-Data-Model.drawio) — Data Objects (Data Source, Raw Dataset, Curated Dataset, Data Product, Data Contract, Lineage Record) with association/composition; use as a template and copy to `Deliverables/Diagrams/` for a specific solution. All Data Architecture examples (Data Platform topic): [Example Drawings](Example%20Drawings/README.md).

## Links and references

- **ArchiMate Application Layer** (Data Object): `references/Archimate-Application-Layer-Elements.md`
- **ArchiMate Business Layer** (Business Object, for traceability): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate relationships and connectors**: `references/Archimate-Relationships-and-Connectors.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Data Storage / Physical View** (for physical structures): `references/Data-Storage-Physical.md`
- **Draw.io**: Use ArchiMate 3 Application Layer shapes for Data Object; ER-style notation (cardinality) can be added via labels or a custom stencil if documented in the legend.
