> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Data Architecture/Data-Glossary-Dictionary.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Data Glossary / Data Dictionary

## Purpose

- Use this artefact to **define and govern data concepts**: consistent names, definitions, ownership, and optional metadata (e.g. retention, sensitivity, source system) for entities and key attributes used in the business and in solution design. It supports requirements and early-stage design by establishing a single vocabulary before handover to a Solution Architect.
- Typical uses: **data dictionary** or **glossary**, **canonical definitions** of entities and attributes, **data ownership and stewardship**, **compliance and retention** (e.g. retention period, classification), **alignment** with Logical Data Model and Business Objects, and **traceability** from business terms to data objects and artifacts.
- This is primarily a **catalog or table** (names and definitions); it can be supplemented by a lightweight diagram (e.g. entity list or taxonomy) in Draw.io if needed. TOGAF treats catalogs as a core artifact class.

## TOGAF & ArchiMate alignment

- **TOGAF**: Aligns with **Phase C (Data Architecture)** and **data management**. TOGAF uses **catalogs** (e.g. Data Entity/Data Component catalog) to list building blocks; a Data Glossary or Data Dictionary provides the **definitions and metadata** that underpin those catalogs. Ensures clear understanding of data entities used by business functions, processes, and services and supports **systems of record**, **data governance**, and **data migration**.
- **ArchiMate**: Definitions in the glossary typically reference **Business Object** (business-level concept) and **Data Object** (application-level data). **Representation** (Business Layer) = perceptible form of information (e.g. document type) and can be linked to Business Object. The glossary itself is not an ArchiMate diagram element but **names and describes** elements used in Logical Data Model, Data Flow, Data Lifecycle, and Data Storage diagrams. When drawing a supporting diagram (e.g. entity taxonomy), use **Data Object** and **Business Object** with **realization** and consistent naming as in the glossary.

## Rules for this artefact

- **Format and location**: Maintain as a **structured document or table** (e.g. Markdown table, spreadsheet, or wiki) under `Deliverables/Diagrams/` or the relevant solution folder. Optionally create a **Draw.io diagram** that lists key entities (Data Object / Business Object shapes) with short definitions in annotations; store under `Deliverables/Diagrams/` with a relative path.
- **Minimum content per term**: **Name** (preferred term), **Definition** (clear, concise), **Owner/Steward** (optional), **Aliases** (optional). Optionally add: **Retention**, **Classification/Sensitivity**, **Source system or system of record**, **Related entities**, **ArchiMate element type** (Business Object, Data Object).
- **Naming**: Use **consistent business and application terminology**; match names used in Logical Data Model, Data Flow, Data Lifecycle, and Data Storage diagrams. Avoid synonyms without documenting them as aliases.
- **Maintenance**: Update when new entities are in scope or definitions change; keep current until handover to the Solution Architect. Version or date the glossary.

## Elements and relationships (when using a diagram)

- When the glossary is **supplemented by a diagram** (e.g. entity list or taxonomy):
  - **Data Object** (Application Layer): For each logical data entity; label with the canonical name and optionally short definition or reference to the glossary entry. See ArchiMate Application Layer.
  - **Business Object** (Business Layer): For business-level terms; use **realization** (Data Object realizes Business Object) when the same concept exists at both levels.
  - **Representation** (Business Layer): Optional, for document or report types that carry the data (realizes Business Object).
- **Relationships**: **Realization** (Data Object realizes Business Object); **Association** or **Specialization** between data objects if showing a small taxonomy. Keep the diagram simple; detailed definitions belong in the catalog/table.

## Should include

- **Catalog/table**: **Name** (preferred term), **Definition** (clear, concise); **optional**: Owner/Steward, Aliases, Retention, Classification/Sensitivity, Source system or system of record, Related entities.
- **Version or date** on the glossary; naming consistent with Logical Data Model, Data Flow, Data Lifecycle, and Data Storage diagrams.
- **If using a diagram**: **Title, version/date, owner**; **legend**; **Data Object** (and optionally **Business Object**) with canonical names; **realization** where business and application terms align.

## Out of scope

- The glossary does not replace the Logical Data Model for full entity/relationship structure, the Data Flow Diagram for data movement, or the Data Lifecycle for stage sequences; use those artefacts for diagrammatic views. Do not include application or technology implementation detail (e.g. column types, physical schemas) unless needed for definitions.

## Example diagram

- **Data Platform Implementation (example):** [Data-Platform-Data-Glossary.drawio](Example%20Drawings/Data-Platform-Data-Glossary.drawio) — Entity view with Data Object and Business Object, realization and taxonomy; use as a template. Full definitions belong in the glossary catalog/table. All Data Architecture examples (Data Platform topic): [Example Drawings](Example%20Drawings/README.md).

## Links and references

- **ArchiMate Business Layer** (Business Object, Representation): `references/Archimate-Business-Layer-Elements.md`
- **ArchiMate Application Layer** (Data Object): `references/Archimate-Application-Layer-Elements.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Logical Data Model** (entity structure): `references/Logical-Data-Model.md`
- **Data Lifecycle** (retention and stages): `references/Data-Lifecycle.md`
- **Business Object / Contract View** (business concepts): `references/Business-Object-Contract-View.md`
- **Draw.io**: If used, apply ArchiMate 3 Business and Application Layer shapes and consistent naming with the glossary.
