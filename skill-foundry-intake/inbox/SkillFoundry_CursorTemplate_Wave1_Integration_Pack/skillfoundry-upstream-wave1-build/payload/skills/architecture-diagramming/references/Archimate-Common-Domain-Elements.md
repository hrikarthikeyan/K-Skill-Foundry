> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-Common-Domain-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate Common Domain Elements (Reference)

Source: ArchiMate® 4.0 Specification, **Chapter 4 “Common Domain”** and summary tables for generic elements  
Reference: `i260.pdf` — ArchiMate 4.0 Specification (The Open Group, document C260)

ArchiMate 4.0 replaces layer-specific behaviour and several shared structure elements with a **Common Domain** — generic concepts used across Business, Application, and Technology domains. Execution context (manual, automated, infrastructure) is expressed through **assignment** to domain-specific active structure elements, not through separate per-layer behaviour types.

> **Migration from 3.2:** Business/Application/Technology Process, Function, Event, Service, Collaboration, and Business Role map to the generic elements below. See each domain file for removed 3.2-only elements and specialization guidance.

## Relationship abbreviations (Appendix B)

Permitted relationships use: **(a)**ccess, **(c)**omposition, **(f)**low, a**(g)**gregation, ass**(i)**gnment, i**(n)**fluence, ass**(o)**ciation, **(r)**ealization, **(s)**pecialization, **(t)**riggering, ser**(v)**ing. Every element may have composition, aggregation, and specialization with elements of the same type; other permitted relationships are in Appendix B.

Relationships may carry **multiplicity** (e.g. `1`, `0..1`, `2..*`) on either end — use this for collective behaviour, mandatory realizations, and infrastructure constraints instead of removed Interaction elements.

---

| Common domain elements | Definition | Rules | Draw.io Style |
| ---------------------- | ---------- | ----- | ------------- |
| **Process** | Represents a sequence of behaviours that achieves a specific result. | **Spec:** May be triggered by, or trigger, any other behaviour element (event, process, function); may access passive structure elements; may realize one or more services; may be served by services; active structure elements may be **assigned** to it (performers). Replaces Business, Application, Technology, and Implementation Process in 3.2. **Suggested:** Name: verb or verb-noun (e.g. "adjudicate claim", "boot system"). Use **assignment** to Business Actor, Application Component, Node, etc. to show who/what performs the process. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=proc;archiType=rounded;` |
| **Function** | Represents a collection of behaviour based on chosen criteria (resources, competencies), managed or performed as a whole. | **Spec:** May be triggered by, or trigger, other behaviour elements; may access passive structure; may realize services; may be served by services; active structure may be assigned to it. Replaces per-layer Function elements in 3.2. Business functions can realize capabilities. **Suggested:** Name clearly indicates well-defined behaviour (e.g. "customer management"). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=func;archiType=rounded;` |
| **Event** | Represents a state change. | **Spec:** May trigger or be triggered by a function, process, or work package; may access passive structure; may be composed of other events. Event is instantaneous (no duration). Replaces Business, Application, Technology, and Implementation Event in 3.2. **Suggested:** Name preferably a verb in the perfect tense (e.g. "claim received", "release to production"). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=event;archiType=rounded;` |
| **Service** | Represents explicitly defined exposed behaviour. | **Spec:** May serve behaviour or active structure elements across domains; may be realized by a function or process; interfaces may be assigned to it; may access passive structure. Should be meaningful from the environment's point of view. Replaces per-layer Service elements in 3.2. **Suggested:** Name preferably a verb ending in "-ing" or containing "service". | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=serv;archiType=rounded;` |
| **Role** | Represents the responsibility for performing specific behaviour, to which an active structure element can be assigned, or the part an element plays in a particular action or event. | **Spec:** Generic — assignable to **any internal active structure element** (Business Actor, Application Component, Node, Device, etc.), not only business actors. May be assigned to processes or functions; interfaces may serve a role. Replaces **Business Role** in 3.2. **Suggested:** Name preferably a noun. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=role;archiType=square;` |
| **Collaboration** | Represents an aggregate of two or more internal active structure elements that work together to perform collective behaviour. | **Spec:** May aggregate roles, actors, components, nodes, or other collaborations; may be assigned to processes, functions, or other behaviour; interfaces may serve it. Replaces Business, Application, and Technology Collaboration in 3.2. For collective behaviour without a named collaboration, use **Process** or **Function** with multiplicity ≥ 2 on assignment. **Suggested:** Name preferably a noun; may be left unnamed. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=collab;archiType=square;` |
| **Path** | Represents a link between two or more internal active structure elements through which elements can exchange data, energy, or material. | **Spec:** Connects active structure elements; realized by communication or distribution networks. Moved from Technology layer to Common Domain in 4.0. Active structure elements **realize** a path (replacing 3.2 aggregation from path to active structure). **Suggested:** Properties (bandwidth, latency) may be documented as attributes or annotations. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=path;archiType=square;` |
| **Grouping** | Represents a collection of concepts that belong together based on a chosen characteristic. | **Spec:** Aggregates or composes any ArchiMate elements to express boundaries (security zones, product domains, transition scopes, architectural building blocks). Not a behaviour or structure element — a composite for views and analysis. **Suggested:** Name the grouping criterion (e.g. "Target State Scope", "Payments Domain"). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=grouping;archiType=square;` |
| **Location** | Represents a place or position where structure elements can be located or behaviour can be performed. | **Spec:** May aggregate active structure and behaviour elements to indicate where they are located or performed (sites, regions, cloud regions, data residency areas). **Suggested:** Name preferably a noun (e.g. "EU-West Data Centre", "Rotterdam Plant"). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#E8E8E8;shape=mxgraph.archimate3.application;appType=location;archiType=square;` |

## General rules (from specification)

- **Domains, not layers:** ArchiMate 4.0 organises elements into peer **domains** (Common, Business, Application, Technology, Strategy, Motivation, Implementation & Migration). Domains collaborate; there is no implied "lower serves upper" hierarchy.
- **Same-type relationships:** Every common domain element may have composition, aggregation, and specialization with elements of the same type.
- **Assignment determines context:** Whether behaviour is manual, application-automated, or technology-operated is determined by which active structure elements are **assigned** to Process, Function, or Service — not by duplicating behaviour per domain.
- **Specialization-first:** Organisations may specialize generic elements (e.g. `«business» Process`, `«application» Service`) to preserve 3.2 semantics without separate element types.
- **Permitted relationships:** Full set in Appendix B; derivation restrictions in Appendix B.4 apply.
- **Removed 3.2 equivalents:** Business/Application/Technology Interaction → Process or Function with collaboration and/or assignment multiplicity `2..*`; Implementation Event → Event.

## 3.2 → 4.0 quick mapping (behaviour and common structure)

| ArchiMate 3.2 | ArchiMate 4.0 |
| ------------- | ------------- |
| Business Process, Application Process, Technology Process | **Process** |
| Business Function, Application Function, Technology Function | **Function** |
| Business Event, Application Event, Technology Event, Implementation Event | **Event** |
| Business Service, Application Service, Technology Service | **Service** |
| Business Collaboration, Application Collaboration, Technology Collaboration | **Collaboration** |
| Business Role | **Role** |
| Path (Technology layer) | **Path** (Common Domain) |
| Business/Application/Technology Interaction | **Process** or **Function** + assignment multiplicity / **Collaboration** |
