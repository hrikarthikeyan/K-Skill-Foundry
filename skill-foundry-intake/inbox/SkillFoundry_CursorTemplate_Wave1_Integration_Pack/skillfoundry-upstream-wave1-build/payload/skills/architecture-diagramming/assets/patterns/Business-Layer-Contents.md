> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Patterns/Datum/Business Layer Diagram/Business Layer Contents.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Business Layer Diagram

![Business Layer Diagram](IS17-business-layer.drawio.png)

## Purpose of the Diagram

The **Business Layer Diagram** describes the **business architecture** of the Datum Pilot. It shows:

- **Who** performs work (business roles).
- **What** they do (business processes).
- **What capabilities** support that work (business services).
- **How** roles, processes, and services connect (assignments, realizations, triggering, and governance).

The diagram is intended for stakeholders who need to understand the pilot’s business structure: which roles own which processes, how processes trigger one another, which services realize those processes, and how governance and access apply across the landscape. It supports solution design, onboarding, and alignment with governance (e.g. Governance Structure and Processes) without going into technical implementation.

---

## Story the Diagram Tells

The diagram tells the story of the Datum Pilot in two main domains, including where governance is important to the deployment of a connected data platform.

### 1. Class Library Management

The top of the diagram describes **class library** lifecycle and control:

- The **Class Library Administrator** maintains the class library and publishes it. Publishing then **triggers** control of versions and audit.
- The **Platform Administrator** is assigned to **Configure Permissions and Governance** and to **Manage Integrations and Application Programming Interface Access**. The Access and Governance Service is influenced by **Governance Structure and Processes**.

Processes are realized by:

* **Class Library Management Service**.
* **Access and Governance Service**
* **Integration and Application Programming Interface Access Service**

### 2. Governance and Access

Across the diagram:

- **Governance Structure and Processes** (constraint) **access** the Access and Governance Service and the Information Management services (Data Intake and Review, Deliverables and Data Collection, Live Data Publishing and Register).
- The **Class Library Administrator** has an influence (e.g. +/-) on **Configure Permissions and Governance**, linking class library administration to governance.

The **Platform Administrator** also manages **Integrations and Application Programming Interface Access**, realized by the **Integration and Application Programming Interface Access Service**. **Governance Structure and Processes** influence access to the Data Intake and Review, Deliverables and Data Collection, and Live Data Publishing and Register services.

### 3. Information Management

The lower part of the diagram describes **information management**: intake, deliverables, data collection, and live data/registers.

- The **Information Manager** is assigned to manage engineering information data imports and to manage deliverables and data collection forms.
- The **Discipline Lead** is assigned to the same processes plus **Publish/Consume Live Data and Registers**.
- **Manage Engineering Information Data Imports** and **Manage Deliverables and Data Collection Forms** both **trigger** **Publish/Consume Live Data and Registers**.
- The **Information Author** is assigned to **Creates Deliverables and Completes Data Collection** and to **Consume Deliverables and Complete Data Collection Forms** (both creating and consuming deliverables and data collection).
- **Contractors** and **Owner/Operator** consume deliverables and complete data collection forms, and consume live data and registers.

Processes are realized by:

- **Engineering Information Data Intake and Review Service**
- **Deliverables and Data Collection Service**
- **Live Data Publishing and Register Service**

Elements and Legend

- **Business Role** — Who (e.g. Class Library Administrator, Platform Administrator, Discipline Lead, Information Manager, Information Author, Contractor, Owner/Operator).
- **Business Process** — What is done (e.g. Maintain Class Library, Publish Class Library, Manage Engineering Information Data Imports, Publish/Consume Live Data and Registers).
- **Business Service** — Capability that realizes processes (e.g. Class Library Management Service, Access and Governance Service, Engineering Information Data Intake and Review Service).
- **Relationships**
  - **Assignment** — Role is assigned to perform a process (solid arrow from role to process).
  - **Realization** — Process is realized by a service (dashed arrow from process to service).
  - **Triggering** — One process triggers another (solid arrow between processes).
  - **Access** — Governance/structure accesses or constrains a service (dashed arrow from constraint to service).

---

## Summary

The diagram answers: *Who does what, which services support it, how processes chain, and how governance and access apply.* It tells the story of the Datum Pilot as a governed, role-based business architecture for class library management and information management, from maintenance and intake through to publishing and consumption of live data and registers.
