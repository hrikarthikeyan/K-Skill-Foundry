> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-Business-Layer-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate Business Domain Elements (Reference)

Source: ArchiMate® 4.0 Specification, **Business Domain** summary tables  
Reference: `i260.pdf` — ArchiMate 4.0 Specification (The Open Group, document C260)

This document captures **business-domain-specific** element types — elements that are not generic across domains. For **Process**, **Function**, **Event**, **Service**, **Role**, **Collaboration**, **Path**, **Grouping**, and **Location**, see `Archimate-Common-Domain-Elements.md`.

> **Filename note:** This file retains "Layer" in the path for repository compatibility; ArchiMate 4.0 uses **domain** terminology.

## Relationship abbreviations (Appendix B)

Permitted relationships use: **(a)**ccess, **(c)**omposition, **(f)**low, a**(g)**gregation, ass**(i)**gnment, i**(n)**fluence, ass**(o)**ciation, **(r)**ealization, **(s)**pecialization, **(t)**riggering, ser**(v)**ing.

---

| Business domain elements | Definition | Rules | Draw.io Style |
| ------------------------ | ---------- | ----- | ------------- |
| **Business Actor** | Represents a business entity that is capable of performing behavior. | **Spec:** May be assigned to one or more **roles**; may be aggregated in a **location**. **Suggested:** Name preferably a noun. May be specific (e.g. "ABC Corporation") or generic (e.g. "customer"). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#ffff99;shape=mxgraph.archimate3.application;appType=actor;archiType=square;` |
| **Business Interface** | Represents a point of access where services are made available to the environment. | **Spec:** May be part of a role or actor (composition); may serve a role; may be assigned to services. Same service may be exposed through different interfaces. **Suggested:** Name preferably a noun; often a channel (telephone, Internet, local office). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#ffff99;shape=mxgraph.archimate3.application;appType=interface;archiType=square;` |
| **Business Object** | Represents a concept used within a particular business domain. | **Spec:** May be accessed by behaviour elements; may have association, specialization, aggregation, or composition with other business objects; may be realized by a data object, artifact, or material (or specialization thereof). **Suggested:** Name preferably a noun; models a type, not an instance. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#ffff99;shape=mxgraph.archimate3.application;appType=bus;archiType=square;` |
| **Product** | Represents a coherent collection of services and/or passive structure elements, accompanied by an agreement, offered as a whole to customers. | **Spec:** May aggregate or compose services, business objects, data objects, artifacts, material, and agreement-related business objects across domains. A value may be associated with a product. **Suggested:** Name usually the customer-facing product name. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#ffff99;shape=mxgraph.archimate3.application;appType=product;archiType=square;` |

## Elements removed in 4.0 (use Common Domain or specialization)

| Removed 3.2 element | ArchiMate 4.0 approach |
| ------------------- | ---------------------- |
| Business Role | **Role** (Common Domain) |
| Business Collaboration | **Collaboration** (Common Domain) |
| Business Process, Function, Event, Service, Interaction | **Process**, **Function**, **Event**, **Service** (Common Domain); Interaction → Process/Function + collaboration or assignment multiplicity |
| Contract | Specialization of **Business Object** |
| Representation | Specialization of **Data Object**, **Artifact**, or **Material** |

## General rules (from specification)

- **Cross-domain behaviour:** Use Common Domain Process, Function, Event, and Service with **assignment** to Business Actor (or Role) for manual behaviour; link to Application Component or technology elements when automated or hosted.
- **Same-type relationships:** Every business domain element may have composition, aggregation, and specialization with elements of the same type.
- **Permitted relationships:** Full set in Appendix B; metamodel figures do not show all permitted relationships.
- **Derivation:** **Access** may only target passive structure elements (Business Object in this domain).

## Related references

- Common Domain (Process, Function, Event, Service, Role, Collaboration, Path, Grouping, Location): `Archimate-Common-Domain-Elements.md`
- Strategy Domain (Capability, Value Stream): `Archimate-Strategy-Elements.md`
