> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-Implementation-and-Migration-Layer-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate Implementation and Migration Domain Elements (Reference)

Source: ArchiMate® 4.0 Specification, **Implementation and Migration Domain** summary tables  
Reference: `i260.pdf` — ArchiMate 4.0 Specification (The Open Group, document C260)

This document captures the **implementation and migration element types** used in ArchiMate, their **definitions**, and **rules** from the specification. Where the spec states a rule explicitly it is marked as such; otherwise rules are **suggested** for consistent modeling.

## Relationship abbreviations (Appendix B)

Permitted relationships use: **(a)**ccess, **(c)**omposition, **(f)**low, a**(g)**gregation, ass**(i)**gnment, i**(n)**fluence, ass**(o)**ciation, **(r)**ealization, **(s)**pecialization, **(t)**riggering, ser**(v)**ing. Every element may have composition, aggregation, and specialization with elements of the same type; other permitted relationships are in Appendix B.

---

| Implementation and migration elements | Definition | Rules | Draw.io Style |
| ------------------------------------- | ---------- | ----- | ------------- |
| **Work Package** | Represents a series of actions designed to achieve specific results within specified time and resource constraints. | **Spec:** Produces goals, outcomes, or deliverables. Internal active structure may be assigned (e.g. Project Manager role). Composite elements may aggregate a work package. Use **association** for architecture parts affected. Use **access** (not realization) to deliverables. **Suggested:** Name clearly indicates the work (project, program, sprint). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#FFE0E0;shape=mxgraph.archimate3.application;appType=workPackage;archiType=rounded;` |
| **Deliverable** | Represents a precisely defined result of a work package. | **Spec:** Work packages produce deliverables. Any core concept may be linked by **realization**. Requirements realized by deliverables; goals and outcomes indirectly. In 4.0, **Gap** (removed) may be modeled as a Deliverable specialization. **Suggested:** Reports, software, services, or intangible results (organizational change). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#FFE0E0;shape=mxgraph.archimate3.application;appType=deliverable;archiType=square;` |
| **Plateau** | Represents a relatively stable state of the architecture during a limited period of time. | **Spec:** May **aggregate or compose** core concepts (parts of architecture belonging to that plateau). **Realization** from plateau to architecture also permitted (e.g. capability increment). Goals, outcomes, and requirements can be composed in plateaus. **Suggested:** TOGAF Baseline, Target, Transition Architectures. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#FFE0E0;shape=mxgraph.archimate3.application;appType=plateau;archiType=square;` |

## Elements removed in 4.0 (use Common Domain or specialization)

| Removed 3.2 element | ArchiMate 4.0 approach |
| ------------------- | ---------------------- |
| **Implementation Event** | **Event** (Common Domain) — e.g. "release to production", "phase completed" |
| **Gap** | Specialization of **Assessment** (difference between plateaus) or **Deliverable** (documented gap analysis output); or infer differences from plateau composition without a separate element |

## General rules (from specification)

- **Same-type relationships:** Every implementation and migration element may have composition, aggregation, and specialization with elements of the same type.
- **Relationships with Core:** Deliverables realize core concepts. Plateaus aggregate, compose, or realize core concepts. Work packages may have roles/actors assigned.
- **Relationships with Motivation:** Requirements realized by deliverables; goals/outcomes indirectly. Goals, outcomes, and requirements can be composed in plateaus.
- **Derivation:** From Implementation & Migration to Core: **Realization** or **Association** only; from Core to Implementation & Migration: **Assignment** or **Association**; to Motivation: Assignment, Realization, Influence, or Association.
- **Work Package → Deliverable:** Use **access**, not realization.

## Related references

- Common Domain (**Event** for implementation milestones): `Archimate-Common-Domain-Elements.md`
- Motivation Domain (**Assessment** for gap analysis): `Archimate-Motivation-Elements.md`
