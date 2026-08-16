> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Patterns/Datum/Data Layer Diagram/Data Layer Contents.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Data Layer Diagram

![Business Layer Diagram](IS17-data-layer.drawio.png)

## Purpose of the Diagram

The **Data Layer Diagram** describes **how data is stored, structured, and governed** across the Datum Pilot. It shows:

- **Where data originates** (source systems and authoring tools).
- **How data is ingested and processed** (ingestion, validation, approval, and publishing).
- **Where data lives** (core data stores, entity types, and ownership).
- **How data is consumed** (outputs, access methods, and consumers).
- **Security boundaries** that separate external sources, the tenant, and external software-as-a-service.

The diagram is intended for stakeholders who need to understand the data landscape: which stores hold which entity types, who owns each store, how data moves from source through ingestion into published and work-in-progress stores, and how governance and security zones apply. It supports data governance, integration design, and stewardship discussions without detailing physical schemas or implementation.

---

## Story the Diagram Tells

The diagram tells the story of data moving **from external sources, across security boundaries, through ingestion and processing, into clearly owned core data stores, and out to registers, dashboards, and consumers**—with ownership and security made explicit.

### 1. Source Data and Security Boundary (External)

Data originates **outside** the tenant, in the **Security Boundary: External Sources**:

- **Design and authoring:** Revit, Civil 3D, Plant 3D, Excel Spreadsheet, **Other Design Software**.
- **Collection and systems:** **Datum Data Collector**, **External Systems**, **Client Requirements Systems**.

### 2. Ingestion and Processing (Inside the Tenant)

Once data crosses into the **Security Boundary: Forma (incl Datum) Tenant**, it passes through **Ingestion and Processing**:

- **MDX** receives flows from Revit, Civil 3D, and Plant 3D, then flows to **Autodesk Platform Services** (and **Datum Application Programming Interface**).
- **Autodesk Platform Services** / **Datum Application Programming Interface** also receive data from the **Datum Data Collector**, **Other Design Software**, **External Systems**, and **Client Requirements Systems**.
- **Ingestion and Collection** receives from Autodesk Platform Services and from **Excel**, then feeds both the **Engineering Information Context (Work in Progress)** store and **Validation and Quality Checks**.
- **Validation and Quality Checks** flows to **Approval and Publish**, which then feeds **Live Data (Published)**. **Document Records** also feed into the approval/publish path (into the Engineering Information Context), and after approval, data flows into **Live Data**.

### 3. Core Data Stores (Structure, Ownership, and Entities)

The **Core Data Stores** zone shows **what** is stored and **who** owns it:

- **Class Library (Reference Data)** — Owner: **Classification Admin / Data Governance**. Entity types include: Asset Classes (Functional/Physical), Attributes (info/measure) and Groups, Data types and lookup values, Document classes, ETL Sources and mappings, Registers, Tag number formats. The **Class Library** has a reference flow to **MDX** (e.g. for structuring data).
- **Engineering Information Context (Work in Progress)** — Owner: **Information Manager**. Entity types: EIC attributes (number/status), Deliverables (document number), Tagged items/objects, Facility, Associations (tag-doc, tag-tag). Ingested data flows here before validation and approval.
- **Live Data (Published)** — Owner: **Information Manager**. Entity types: Published tags/objects, Attribute values, Register entries, Published associations. This is the approved, published dataset that feeds outputs.
- **Document Records** — Owner: **Document Control Lead**. Entity types: Document Associations, Document Metadata. Flows into the approval/publish path and has an optional/reference flow to **Forma Document Management (Models)**.
- **Forma Document Management (Models)** — Owner: **BIM/VDC Lead**. Sits in a separate **Security Boundary: External SaaS (Forma)** to show that model files are held in an external service.
- **Audit History and Versioning** receives flows from **Live Data** and from **Engineering Information Context**, so both published and work-in-progress changes can be audited.

### 4. Outputs and Consumption

The **Outputs and Consumption** zone shows how data is used:

- **Registers and Reports** and **Dashboards and Data Exports** receive flows from **Live Data (Published)**.
- **Access Methods** are listed: PIM360 user interface (LiveView, Registers), Datum Application Programming Interface, Data exports (CSV/Excel), Business intelligence and integration feeds.
- **Consumers** are listed: Engineering teams, Project controls, Asset operations, Document control, BIM/VDC.

---

## Elements and Legend

- **Application Component** — Systems or applications (e.g. Revit, Civil 3D, MDX, External Systems).
- **Application Process** — Processing steps (e.g. Ingestion and Collection, Validation and Quality Checks, Approval and Publish).
- **Application Service** — Capabilities consumed by users or systems (e.g. Registers and Reports, Dashboards and Data Exports).
- **Data Store** — Data at rest; often with an **Owner** label (e.g. Class Library, Engineering Information Context, Live Data, Document Records, Forma Document Management (Models)).
- **Application Interface** — Integration points (e.g. Autodesk Platform Services, Datum Application Programming Interface).
- **Primary data flow** — Main path of data (solid arrows).
- **Reference or optional flow** — Supporting or optional path (dashed, open arrows).
- **Security boundary / zone** — Red dashed box separating External Sources, Tenant (Internal), and External SaaS (Forma).

---

## Summary

The diagram answers: *Where does data come from, how is it ingested and processed, where is it stored (and who owns it), and how is it consumed?* It tells the story of the Datum Pilot **data layer** as a governed, ownership-clear landscape: external sources feed ingestion and processing inside the tenant; data lands in work-in-progress (EIC) and reference (Class Library) stores, then moves through validation and approval into **Live Data (Published)**; document records and model storage are explicitly placed with their owners; and published data drives registers, reports, dashboards, and exports for defined consumer roles—all within explicit security boundaries (External Sources, Tenant, External SaaS).
