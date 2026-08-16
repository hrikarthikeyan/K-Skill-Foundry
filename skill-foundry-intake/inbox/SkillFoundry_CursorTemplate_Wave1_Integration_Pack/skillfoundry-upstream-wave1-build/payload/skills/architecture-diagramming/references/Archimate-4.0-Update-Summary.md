> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-4.0-Update-Summary.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate 4.0 Update Summary

**Date:** July 2026  
**Specification:** ArchiMate® 4.0 (`i260.pdf`, The Open Group document C260)  
**Replaces:** ArchiMate® 3.2 (C226, 2022)

This document summarises the repository updates made to align ArchiMate reference markdowns and architecture rules with the 4.0 specification. Draw.io shape files and existing Draw.io style strings were **not** changed.

---

## What changed in the specification

ArchiMate 4.0 is a structural simplification of the language:

| Area | ArchiMate 3.2 | ArchiMate 4.0 |
| ---- | ------------- | ------------- |
| Organisation | 6 layers + Motivation | 7 **domains** (peer model, no implied hierarchy) |
| Element count | 60 element types | 42 element types |
| Behaviour | Duplicated per layer (Business/Application/Technology Process, Function, Event, Service, Collaboration) | Single generic set in **Common Domain** |
| Role | Business Role only | Generic **Role** assignable to any active structure |
| Path | Technology layer | **Common Domain** |
| Relationships | 11 types | 11 types (unchanged count); **multiplicity** added; Composition clarified as aggregation with existence dependency |

---

## New Common Domain elements

A new reference file documents domain-independent concepts:

| Element | Purpose |
| ------- | ------- |
| **Process** | Sequence of behaviours achieving a result |
| **Function** | Collection of behaviour managed as a whole |
| **Event** | State change (instantaneous) |
| **Service** | Exposed behaviour |
| **Role** | Responsibility assignable to any internal active structure |
| **Collaboration** | Aggregate of active structure elements working together |
| **Path** | Link for exchange of data, energy, or material |
| **Grouping** | Collection of concepts sharing a characteristic |
| **Location** | Place where structure or behaviour is located/performed |

**Reference:** `Archimate-Common-Domain-Elements.md`

---

## Elements removed in 4.0

| Removed (3.2) | Migration approach |
| ------------- | ------------------ |
| Business / Application / Technology **Interaction** | **Process** or **Function** + **Collaboration** and/or assignment multiplicity `2..*` |
| **Constraint** | Specialization of **Requirement** |
| **Contract** | Specialization of **Business Object** |
| **Representation** | Specialization of **Data Object**, **Artifact**, or **Material** |
| **Gap** | Specialization of **Assessment** or **Deliverable** |
| **Implementation Event** | **Event** (Common Domain) |

---

## Domain-specific elements retained

After removing merged and deprecated concepts, each domain file now lists only domain-specific elements:

| Domain | Elements retained |
| ------ | ----------------- |
| **Business** | Business Actor, Business Interface, Business Object, Product |
| **Application** | Application Component, Application Interface, Data Object |
| **Technology** | Node, Device, System Software, Technology Interface, Communication Network, Distribution Network, Equipment, Facility, Artifact, Material |
| **Strategy** | Resource, Capability, Value Stream, Course of Action |
| **Motivation** | Stakeholder, Driver, Assessment, Goal, Outcome, Principle, Requirement, Meaning, Value |
| **Implementation & Migration** | Work Package, Deliverable, Plateau |

---

## Relationship changes

| Change | Detail |
| ------ | ------ |
| **Multiplicity** | UML-style cardinalities (e.g. `1`, `0..1`, `2..*`) on relationship ends |
| **Composition** | Explicitly a specialization of aggregation with existence dependency |
| **Path links** | Active structure **realizes** Path (replaces 3.2 aggregation from Path to active structure) |
| **Cross-layer services** | Realization between layer-specific services → specialization or aggregation between generic services |
| **Invalid 3.2 pairs** | Use **Association** or restructure per Appendix B validity matrix |

**Reference:** `Archimate-Relationships-and-Connectors.md`

---

## Repository files updated

| File | Change |
| ---- | ------ |
| `Archimate-Common-Domain-Elements.md` | **New** — Common Domain reference |
| `Archimate-Business-Layer-Elements.md` | Slimmed to 4 business-specific elements; migration table added |
| `Archimate-Application-Layer-Elements.md` | Slimmed to 3 application-specific elements |
| `Archimate-Technology-Layer-Elements.md` | Path and behaviour removed; physical elements retained |
| `Archimate-Motivation-Elements.md` | Constraint removed; BMM mapping updated |
| `Archimate-Strategy-Elements.md` | Updated for 4.0 domain terminology |
| `Archimate-Implementation-and-Migration-Layer-Elements.md` | Gap and Implementation Event removed |
| `Archimate-Relationships-and-Connectors.md` | Multiplicity, Path realization, migration notes |
| `../Architecture Diagrams/Archimate-Rules-for-Architecture-Diagrams.md` | 4.0 domains, Common Domain usage, removed-element policy |
| `references/drawio-governance.md` | References updated to 4.0 and Common Domain |

### Not changed

- `Archimate Shapes.drawio`
- Draw.io style strings in existing markdown tables

### Filename note

Domain files retain "Layer" in filenames for repository link compatibility. Content uses **domain** terminology per ArchiMate 4.0.

---

## Modelling guidance for this repository

1. **Start with Common Domain** for Process, Function, Event, Service, Role, Collaboration, Path, Grouping, and Location.
2. **Use assignment** to Business Actor, Application Component, Node, etc. to show who or what performs behaviour — do not duplicate behaviour per domain.
3. **Use specialization** when preserving 3.2 distinctions is needed (e.g. `«business» Process`, `«constraint» Requirement`).
4. **Use multiplicity** on assignment for collective behaviour instead of Interaction elements.
5. **Label relationships** on diagrams; include multiplicity where architecturally significant.

---

## Outstanding work (not in this update)

Business Architecture diagram-type guides under `references/` still reference 3.2 element names (e.g. Business Process, Business Role, Contract, Constraint). Those guides can be updated separately to use Common Domain terminology and 4.0 migration patterns.

---

## Quick 3.2 → 4.0 element mapping

| ArchiMate 3.2 | ArchiMate 4.0 |
| ------------- | ------------- |
| Business Process, Application Process, Technology Process | **Process** |
| Business Function, Application Function, Technology Function | **Function** |
| Business Event, Application Event, Technology Event, Implementation Event | **Event** |
| Business Service, Application Service, Technology Service | **Service** |
| Business Collaboration, Application Collaboration, Technology Collaboration | **Collaboration** |
| Business Role | **Role** |
| Path (Technology layer) | **Path** (Common Domain) |
| Business/Application/Technology Interaction | **Process** or **Function** + collaboration / multiplicity |
| Constraint | **Requirement** (specialization) |
| Contract | **Business Object** (specialization) |
| Representation | **Data Object**, **Artifact**, or **Material** (specialization) |
| Gap | **Assessment** or **Deliverable** (specialization) |
