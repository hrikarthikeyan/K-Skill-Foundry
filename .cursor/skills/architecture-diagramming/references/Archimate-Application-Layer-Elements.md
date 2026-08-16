> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-Application-Layer-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate Application Domain Elements (Reference)

Source: ArchiMate® 4.0 Specification, **Application Domain** summary tables  
Reference: `i260.pdf` — ArchiMate 4.0 Specification (The Open Group, document C260)

This document captures **application-domain-specific** element types. For generic behaviour (**Process**, **Function**, **Event**, **Service**) and shared structure (**Role**, **Collaboration**, **Path**, etc.), see `Archimate-Common-Domain-Elements.md`.

> **Filename note:** This file retains "Layer" in the path for repository compatibility; ArchiMate 4.0 uses **domain** terminology.

## Relationship abbreviations (Appendix B)

Permitted relationships use: **(a)**ccess, **(c)**omposition, **(f)**low, a**(g)**gregation, ass**(i)**gnment, i**(n)**fluence, ass**(o)**ciation, **(r)**ealization, **(s)**pecialization, **(t)**riggering, ser**(v)**ing.

---

| Application domain elements | Definition | Rules | Draw.io Style |
| --------------------------- | ---------- | ----- | ------------- |
| **Application Component** | Represents an encapsulation of application functionality aligned to implementation structure, which is modular and replaceable. | **Spec:** May be assigned to functions or processes; has application interfaces; may be served by interfaces of other components; may realize other application components. **Suggested:** Name preferably a noun. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#99ffff;shape=mxgraph.archimate3.application;appType=comp;archiType=square;` |
| **Application Interface** | Represents a point of access where application services are made available to a user, another application component, or a node. | **Spec:** May be part of an application component (composition); may be assigned to services. **Suggested:** Name preferably a noun. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#99ffff;shape=mxgraph.archimate3.application;appType=interface;archiType=square;` |
| **Data Object** | Represents data structured for automated processing. | **Spec:** May be accessed by functions, processes, or services; may realize a business object; may be realized by an artifact; may have association, specialization, aggregation, or composition with other data objects. **Suggested:** Name preferably a noun with clear business meaning. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#99ffff;shape=mxgraph.archimate3.application;appType=passive;archiType=square;` |

## Elements removed in 4.0 (use Common Domain or specialization)

| Removed 3.2 element | ArchiMate 4.0 approach |
| ------------------- | ---------------------- |
| Application Collaboration | **Collaboration** (Common Domain) |
| Application Function, Process, Event, Service, Interaction | **Function**, **Process**, **Event**, **Service** (Common Domain) with **assignment** to Application Component |

## General rules (from specification)

- **Component → Function/Process → Service pattern:** Assign Application Component to Function or Process; use **realization** from Function/Process to Service; use **serving** from Service to consumers (roles, other components, business actors).
- **Same-type relationships:** Every application domain element may have composition, aggregation, and specialization with elements of the same type.
- **Permitted relationships:** Full set in Appendix B.
- **Derivation:** **Access** may only target passive structure elements (**Data Object** in this domain).

## Related references

- Common Domain: `Archimate-Common-Domain-Elements.md`
- Technology Domain: `Archimate-Technology-Layer-Elements.md`
