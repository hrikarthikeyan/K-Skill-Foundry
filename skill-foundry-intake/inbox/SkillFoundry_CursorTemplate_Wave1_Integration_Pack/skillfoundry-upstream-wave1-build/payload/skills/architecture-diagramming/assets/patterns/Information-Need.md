> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Patterns/BIM/Information Management/Information Need.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Information Need — Level of Information Need

Reference summary based on **BS EN ISO 7817-1:2024** — *Building information modelling — Level of information need — Part 1: Concepts and principles* (identical to ISO 7817-1:2024). This standard supersedes BS EN 17412-1:2020.

**Source document:** `Development Rules&References/Architecture Patterns/BIM/Information Management/BS EN ISO 7817‑1 Level of Information Need.pdf`

**Related standards:** ISO 19650-1 (information management), ISO 29481-1 (information delivery manual), ISO 23387 (data templates for construction objects).

---

## Purpose

The level of information need provides a **common, comparable framework** for defining what information must be exchanged and delivered during the life cycle of built assets when using building information modelling.

Its primary goals are to:

- Ensure the **right information** is delivered at the **agreed time** for the **agreed purpose**.
- **Prevent delivery of too much information** (over-modelling and over-documentation).
- Support **verification** (requirements fulfilled) and **validation** (information fit for intended use).
- Enable information requirements to be expressed in ways that are **human-readable** and **machine-interpretable**.

The standard applies across the **whole asset life cycle**: strategic planning, design, engineering, construction, operation, maintenance, refurbishment, repair, and end-of-life.

> The standard advises against using a single acronym for “level of information need”, because the concept is multi-dimensional and should not be oversimplified.

---

## Core definition

| Term | Definition |
|------|------------|
| **Level of information need** | A framework that defines the **extent and granularity** of information to be exchanged. |
| **Information** | Meaningful data. |
| **Information exchange** | The act of satisfying an information requirement (or part of it). |
| **Information delivery milestone** | A scheduled event for a predefined information exchange. |
| **Information container** | A named, persistent set of information retrievable from a file, system, or application (for example a model, document, schedule, or layer). |
| **Information model** | A set of structured and unstructured information containers. |
| **Object** | Any part of the perceivable or conceivable world (for example a wall, door, space, or system). |
| **Breakdown structure** | Decomposition of a defined scope into progressive levels (for example by classification, spatial grouping, or systems engineering). |
| **Verification** | Confirmation, with objective evidence, that **specified requirements** have been fulfilled. |
| **Validation** | Confirmation, with objective evidence, that requirements for a **specific intended use** have been fulfilled. |

---

## Three dimensions of information need

The level of information need is described through three independent but combinable dimensions:

1. **Geometrical information** — shape, size, and location expressed as geometry.
2. **Alphanumerical information** — properties and identifiers expressed as characters, digits, and symbols.
3. **Documentation** — collections of documents supporting processes, decisions, approvals, and verification.

Any requirement can be answered by a combination of these three. Where an aspect is not relevant, it may be marked **not applicable**.

Information may overlap across dimensions (for example a property duplicated in a model and a specification). Where this occurs, a **clear hierarchy** between information containers should be established to avoid inconsistency.

---

## Prerequisites for specifying information need

Before defining the level of information need, four prerequisites must be **considered**. The standard is informed by these factors but **does not itself specify** them:

| Prerequisite | Question answered | Notes |
|--------------|-------------------|-------|
| **Purpose** | Why is the information needed? | Different purposes need different information for the same object (for example cost analysis versus rendering). Purposes may be drawn from organisational, project, or asset information requirements (ISO 19650-1). |
| **Information delivery milestone** | When is the information needed? | The same purpose may need different detail at different milestones (for example energy analysis). |
| **Actors** | Who receives and who provides the information? | Different actors may need different information at the same milestone. Responsibility may be assigned later in the supply chain. |
| **Objects within a breakdown structure** | What is the information about? | Objects are identified through semantic, functional, and/or spatial decomposition. Different purposes may require different breakdown structures. |

These prerequisites sit **outside** the level of information need definition but shape it. Annex B of the standard illustrates two presentation methods (tabular and clause-based) using the sequence: purpose → milestone → actors → objects → level of information need.

---

## Geometrical information

Geometrical information is specified through five **independent** aspects. Each aspect varies on a continuum and may differ by purpose, milestone, or object.

### Detail

Describes how closely the model geometry approximates the real-world object — from **simplified** to **detailed**.

Examples from the standard:

- A door represented as a hole in a wall for structural analysis.
- A simplified box for asset management.
- Component-level detail (threshold, casing) for clash detection.
- Manufacturer-level detail for visualization.

### Dimensionality

The spatial dimensions used to represent an object:

| Dimensionality | Description | Example use |
|----------------|-------------|-------------|
| **0D** | Location point | Position only |
| **1D** | Line, curve, path | Pipe length for quantity take-off |
| **2D** | Surface, face | Parcel management of a road; furniture planning |
| **3D** | Body, volume | Clash detection; accessibility analysis |

The same object may require different dimensionality for different purposes at the same milestone.

### Location

Position and orientation of an object:

- **Absolute** — relative to a reference system (grid, alignment, survey point, coordinate reference system).
- **Relative** — relative to another object (for example a window positioned along a wall).

### Appearance

Visual representation, ranging from **symbolic** to **realistic**:

- Symbolic colouring (for example red/blue pipes for hot/cold water).
- Thematic colouring for function analysis.
- Material-based colouring for building permit submissions.
- Realistic textures for rendering.

Appearance may be **not applicable** where visual representation adds no value (for example coordination-only models).

### Parametric behaviour

Whether shape, position, and orientation remain **dependent on other information** and can be reconfigured:

| Geometry type | Behaviour |
|---------------|-----------|
| **Explicit geometry** | Boundary representation (vertices, edges, faces); shape not modifiable by parameters. |
| **Constructive geometry** | Primitives and swept solids; modifiable by shape parameters. |
| **Parametric geometry** | Equations drive shape parameters; full reconfiguration from object or context characteristics. |

Parametric behaviour may be fully requested, partially requested, or not requested as part of an information delivery.

---

## Alphanumerical information

Alphanumerical information is specified through two aspects. It should be represented by or linked to a **data template** (ISO 23387).

### Identification

Positions an object within a breakdown structure.

Examples: name, type name, classification, codification, reference structuring, index, numbering.

### Information content

The list of **required properties** for the object or object set. Properties may be grouped for management.

Examples:

- Early design: external walls identified with type name, classification, and load-bearing indicator.
- Handover for operations: all maintainable objects with product, manufacturer, and warranty data.
- Cost estimation: only objects with a “load bearing” property retained.

Information content is typically specified by **type** or **set of objects with similar characteristics**, not only for individual instances.

---

## Documentation

Documentation specifies the **set of required documents** for an object or object set to support processes, decisions, approvals, and verification.

Typical document types include:

- Reports (geotechnical, condition surveys, pre-calculations).
- Specifications.
- Manuals (maintenance, user).
- Photographs (as-built records, existing conditions).
- Hand-drawn sketches.
- Signed documents (test certificates, insurance, delivery notes).
- Hard copies of geometrical or alphanumerical information.

Documents may be interoperable and machine-interpretable. They can be linked to, attached to, or referenced from the information model using classification and identification against a breakdown structure.

---

## Metadata, status, and quality

The following attributes should be managed through **metadata** (authored initially and amended through approval processes):

- Status
- Tolerance
- Accuracy
- Reliability

Metadata applies to geometrical information, alphanumerical information, and documentation associated with objects.

---

## Verification and validation

The level of information need framework supports checking information deliverables against exchange information requirements and acceptance criteria.

| Process | Checks |
|---------|--------|
| **Verification** | Presence of required objects, properties, geometry aspects, and documents (for example fire resistance property present on fire doors). |
| **Validation** | Values and representations are **fit for the stated purpose** (for example fire resistance expressed as a time-based value per national legislation). |

Requirements should be specified **clearly and unambiguously** to support both manual and machine-interpretable checking.

---

## Relationship to information management (ISO 19650)

The standard positions level of information need within the wider information exchange process:

- **Exchange information requirements** define what information is wanted.
- **Exchange requirements** (in process maps) define transactions between parties.
- **Information containers** carry the delivered information.
- **Information deliverables** fulfil appointments.

Level of information need contributes prerequisites and content to exchange information requirements. It can describe exchanges between two parties (for example appointing party and lead appointed party) or between multiple parties in a collaborative process — with or without a formal appointment.

Geometrical information, alphanumerical information, and documentation can be **derived from each other** (for example dimensions extracted from geometry, schedules from properties, geometry generated from nominal widths).

---

## Specifying information need in practice

The standard provides two informal presentation methods (Annex B):

### Table approach

A reusable table with columns for prerequisites (purpose, milestone, actors, object, breakdown structure) and rows for each aspect of geometrical information, alphanumerical information, and documentation.

### Clause-based approach

Structured text, for example:

> Purpose: visualization; information delivery milestone: preliminary design; information receiver: designer; information provider: surveyor; object: wall; breakdown structure: classification xxx.
>
> Level of information need:
> - Geometrical information: simplified volume with openings; 3D; absolute location; realistic material textures; parametric behaviour not requested.
> - Alphanumerical information: wall type identification; type properties as required.
> - Documentation: not requested.

---

## Key principles to apply

1. **Purpose-driven** — specify only what is needed for the stated use; omit or mark not applicable what is not.
2. **Milestone-aware** — the same object may need different information at different delivery points.
3. **Actor-aware** — receivers and providers may need different views of the same exchange.
4. **Object-scoped** — requirements apply to identified objects within an agreed breakdown structure.
5. **Multi-aspect** — geometrical aspects are independent; combine only what each purpose requires.
6. **Verifiable** — write requirements so presence and fitness-for-purpose can be checked manually or by machine.
7. **Avoid over-delivery** — the framework exists partly to prevent unnecessary modelling, properties, and documents.

---

## Change from the previous standard

BS EN ISO 7817-1:2024 replaces BS EN 17412-1:2020. The concepts align with the prior “level of information need” work under EN 17412, but this edition is the current British and European normative reference for specifying information need in building information modelling exchanges.
