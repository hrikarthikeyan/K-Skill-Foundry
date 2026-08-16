> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-Technology-Layer-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate Technology Domain Elements (Reference)

Source: ArchiMate® 4.0 Specification, **Technology Domain** summary tables (includes physical elements merged from 3.2 Physical layer)  
Reference: `i260.pdf` — ArchiMate 4.0 Specification (The Open Group, document C260)

This document captures **technology-domain-specific** elements (digital and physical). For **Path**, generic behaviour, **Role**, **Collaboration**, **Grouping**, and **Location**, see `Archimate-Common-Domain-Elements.md`.

> **Filename note:** This file retains "Layer" in the path for repository compatibility; ArchiMate 4.0 uses **domain** terminology.

## Relationship abbreviations (Appendix B)

Permitted relationships use: **(a)**ccess, **(c)**omposition, **(f)**low, a**(g)**gregation, ass**(i)**gnment, i**(n)**fluence, ass**(o)**ciation, **(r)**ealization, **(s)**pecialization, **(t)**riggering, ser**(v)**ing.

---

| Technology domain elements | Definition | Rules | Draw.io Style |
| -------------------------- | ---------- | ----- | ------------- |
| **Node** | Represents a computational or physical resource that hosts, manipulates, or interacts with other computational or physical resources. | **Spec:** Can be interconnected by paths; may be assigned to an artifact; may consist of sub-nodes. **Suggested:** Name preferably a noun. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=node;archiType=square;` |
| **Device** | Represents a physical IT resource upon which system software and artifacts may be stored or deployed for execution. | **Spec:** May be part of a node; can be assigned to artifacts and system software; node can contain devices. **Suggested:** Name preferably a noun phrase (hardware type). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=device;archiType=square;` |
| **System Software** | Represents software that provides or contributes to an environment for storing, executing, and using software or data deployed within it. | **Spec:** May be assigned to other system software or artifacts; may realize other system software; node may compose or aggregate system software. **Suggested:** Name preferably a noun (e.g. "JEE server"). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=sysSw;archiType=square;` |
| **Technology Interface** | Represents a point of access where technology services can be accessed. | **Spec:** May be part of technology internal active structure (composition); assigned to technology services. **Suggested:** Name preferably a noun. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=interface;archiType=square;` |
| **Communication Network** | Represents a set of structures that connects devices or system software for transmission, routing, and reception of data. | **Spec:** Connects devices or system software; realizes paths. Can consist of sub-networks. **Suggested:** Name reflects network scope. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=netw;archiType=square;` |
| **Distribution Network** | Represents a physical network used to transport materials or energy. | **Spec:** Connects facilities; may realize paths. **Suggested:** Use for rail, road, water, power, gas networks. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=distribution;archiType=square;` |
| **Equipment** | Represents physical machines, tools, or instruments that can create, use, store, move, or transform materials. | **Spec:** Material can be accessed by equipment; equipment may be assigned to material; may be composed of sub-equipment or devices; may be aggregated in a location. **Suggested:** Name preferably a noun. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=equipment;archiType=square;` |
| **Facility** | Represents a physical structure or environment. | **Spec:** Can be interconnected by distribution networks; can serve other facilities; can be composed of facilities or nodes; may be aggregated in a location. **Suggested:** Name preferably a noun. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=facility;archiType=square;` |
| **Artifact** | Represents a piece of data used or produced in software development, deployment, or IT operation. | **Spec:** May be accessed by behaviour; application components or system software may be realized by artifacts; data objects may be realized by artifacts; deployment via assignment to device or system software. **Suggested:** Name preferably the file or deployable unit name. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=artifact;archiType=square;` |
| **Material** | Represents tangible physical matter or energy. | **Spec:** Can be accessed by behaviour; equipment may be assigned to material; may be composed of other material. **Suggested:** Name a noun (raw materials, energy sources). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#AFFFAF;shape=mxgraph.archimate3.application;appType=material;archiType=square;` |

## Elements removed in 4.0 (use Common Domain or specialization)

| Removed 3.2 element | ArchiMate 4.0 approach |
| ------------------- | ---------------------- |
| Path | **Path** (Common Domain); active structure **realizes** path (not aggregation from path) |
| Technology Collaboration | **Collaboration** (Common Domain) |
| Technology Function, Process, Event, Service, Interaction | **Function**, **Process**, **Event**, **Service** (Common Domain) with assignment to Node, Device, System Software, etc. |

## General rules (from specification)

- **Physical and digital:** Equipment, Facility, Distribution Network, and Material remain distinct within the Technology Domain for cyber-physical and operational modelling.
- **Path relationships:** Use **realization** from active structure elements to **Path**; communication/distribution networks realize paths.
- **Same-type relationships:** Every technology domain element may have composition, aggregation, and specialization with elements of the same type.
- **Derivation:** **Access** may only target passive structure elements (Artifact, Material).

## Related references

- Common Domain: `Archimate-Common-Domain-Elements.md`
