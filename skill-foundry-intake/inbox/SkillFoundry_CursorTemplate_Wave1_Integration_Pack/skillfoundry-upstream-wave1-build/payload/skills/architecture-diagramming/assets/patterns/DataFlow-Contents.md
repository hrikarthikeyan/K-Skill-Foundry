> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Patterns/Datum/Data Flow Diagram/DataFlow Contents.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Data Flow Diagram

![Business Layer Diagram](IS17-data-flow.drawio.png)

## Purpose of the Diagram

The **IS17 Data Flow Diagram** describes **how data moves** through the Datum Pilot from origin to outcome. It shows:

- **Where data comes from** (data sources and authoring tools).
- **How data enters** the platform (ingestion, collection, and integration interfaces).
- **Where data is processed and stored** (validation, approval, publishing, and data stores).
- **What is produced** (registers, reports, dashboards, audit history).
- **Where data goes next** (downstream systems and reporting).
- **What constrains the flow** (data governance).

The diagram is intended for stakeholders who need to understand the path of data: which systems and files feed the platform, which integration layer (e.g. Autodesk Platform Services, MDX) is used, how data is validated and published inside the Data Platform (Autodesk Datum), and how governance applies. It supports solution design, integration planning, and compliance discussions without detailing low-level implementation.

---

## Story the Diagram Tells

The diagram tells the story of data flowing **from many sources, through a central integration and ingestion layer, into the Autodesk Datum data platform, and out to downstream consumers**, with governance applied along the way.

### 1. Data Sources (Authoring Tools and Files)

Data originates in several places on the left of the diagram:

- **Design and authoring tools:** Revit, Civil 3D, Plant 3D, and Other Design Software produce model and design data.
- **Structured data:** Excel spreadsheets for completing data required and the **Client Requirements Platform** holds requirements for the class libarary.
- **Model hosting:** Forma (Model Hosting) holds model files; **Autodesk Document Management (Models)** is the data store for those models.
- **Collection tool:** The **Datum Data Collector** is method of processing data from Forma and then process it throught integration layer.

### 2. Integrations (Middle Layer)

The **Integrations** zone is the bridge between sources and the data platform:

- **MDX** receives flows from Revit, Civil 3D, and Plant 3D. MDX then flows to **Autodesk Platform Services** (the interface used for project/data ingestion).
- **Autodesk Platform Services** (with **Datum APIs**) receives:
  - Data from MDX (design data),
  - Data from the **Datum Data Collector** (from Forma),
  - Data from **Other Design Software**,
  - And, on a separate path, from the **Client Requirements Platform** via **Datum APIs** for class-library-related ingestion.
- **Ingestion / Collection** (project data path) receives from Autodesk Platform Services and from **Excel spreadsheet**, then flows into the **Data Platform (Autodesk Datum)**.
- A separate **Ingestion / Collection** path (class library) receives from Autodesk Platform Services and flows into the **Datum Class Library** inside the platform.
- **Data Extraction** takes data from the **Data Platform** (Forma / model hosting side) and sends it **out** to **MDX** and to **Excel spreadsheet**, showing that data can be extracted from the platform back to authoring or analysis tools.

### 3. Data Platform (Autodesk Datum)

The right-hand **Data Platform** holds processing, storage, and outputs:

- **Forma** (Model Hosting, model files containing data) and **Autodesk Datum (Forma module)** represent the core platform. Ingested data flows into the Autodesk Datum module.
- **Forma Library Management** and **Datum Class Library** sit inside the platform and receive the class-library ingestion flow.
- **Validation / Quality Checks** and **Approval / Publish** represent the processing steps applied to data within the platform.
- **Outputs (Registers, Reports, Dashboards, etc)** and **Audit History / Versioning** are the resulting data objects and services that users and systems consume.
- **Data Governance** (constraint) influences the Autodesk Datum (Forma module) with a +/- relationship, so governance constrains or enables how data is handled.

### 4. Downstream Systems

Outside the platform, **Downstream Systems** consume results:

- **Upstream / Downstream System** and **Reporting** receive flows from **Forma** (the model-hosting side of the platform), showing that published models and data are consumed by other systems and by reporting.

## Elements and Legend

- **Application Component** — Systems or applications (e.g. Revit, Civil 3D, MDX, Forma, Autodesk Datum).
- **Application Process** — Processing steps (e.g. Ingestion / Collection, Data Extraction, Validation / Quality Checks, Approval / Publish).
- **Application Service** — Capabilities exposed to consumers (e.g. Outputs: Registers, Reports, Dashboards).
- **Data Object** — Data at rest (e.g. Autodesk Document Management (Models), Datum Class Library, Audit History / Versioning).
- **Application Interface** — Integration points (e.g. Autodesk Platform Services, Datum APIs).
- **Constraint** — Restriction or policy (e.g. Data Governance).
- **Flow** — Data movement between elements (dashed arrows, often labeled “Flow”).

---

## Summary

The diagram answers: *Where does data come from, how does it get in, what happens to it inside the platform, and where does it go?* It tells the story of the Datum Pilot as a **data pipeline**: from authoring tools and model hosting, through Autodesk Platform Services and ingestion/collection, into validation and publishing on the Autodesk Datum platform, then out to registers, reports, dashboards, and downstream systems—with data governance applied to the core Datum module and with the option to extract data back to MDX and Excel.
