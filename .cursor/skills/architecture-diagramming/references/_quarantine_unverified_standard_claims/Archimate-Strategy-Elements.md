> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-Strategy-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate Strategy Domain Elements (Reference)

Source: ArchiMate® 4.0 Specification, **Strategy Domain** summary tables  
Reference: `i260.pdf` — ArchiMate 4.0 Specification (The Open Group, document C260)

This document captures the **strategy element types** used in ArchiMate, their **definitions**, and **rules** from the specification. Where the spec states a rule explicitly it is marked as such; otherwise rules are **suggested** for consistent modeling.

## Relationship abbreviations (Appendix B)

Permitted relationships use: **(a)**ccess, **(c)**omposition, **(f)**low, a**(g)**gregation, ass**(i)**gnment, i**(n)**fluence, ass**(o)**ciation, **(r)**ealization, **(s)**pecialization, **(t)**riggering, ser**(v)**ing. Every element may have composition, aggregation, and specialization with elements of the same type; other permitted relationships are in Appendix B.

---

| Strategy elements | Definition | Rules | Draw.io Style |
| ----------- | ----------- | ----------- | ----------- |
| **Resource** | Represents an asset owned or controlled by an individual or organization. | **Spec:** Is realized by active and passive structure elements. **Suggested:** Name preferably a noun (tangible, intangible, or human assets). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#F5DEAA;shape=mxgraph.archimate3.application;appType=resource;archiType=square;` |
| **Capability** | Represents an ability that an active structure element possesses. | **Spec:** Typically aimed at achieving some goal. Realized by core elements (use **grouping** to denote a set). May have serving relationships between capabilities. Use specialization for increments; aggregate in plateaus for evolution. **Suggested:** Compound noun or gerund — "what we do" not "how". | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#F5DEAA;shape=mxgraph.archimate3.application;appType=capability;archiType=rounded;` |
| **Value Stream** | Represents a sequence of activities that create an overall result for a customer, stakeholder, or end user. | **Spec:** Can be composition or aggregation of value-adding stages; stages related by **flow**. Resources assigned to value streams; capabilities **serve** value streams. Typically realized by processes and other behaviour (Common Domain). **Suggested:** Verb-noun in active tense (e.g. "Acquire Insurance Product"). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#F5DEAA;shape=mxgraph.archimate3.application;appType=valueStream;archiType=rounded;` |
| **Course of Action** | Represents an approach or plan for configuring capabilities and resources to achieve a goal. | **Spec:** Represents what an enterprise has decided to do. Behaviour may realize value streams and capabilities; structure may realize a resource. Capabilities, value streams, courses of action, and resources may realize or influence requirements (and indirectly principles, goals). **Suggested:** Strategies (long-term) or tactics (shorter-term); use composition for hierarchy. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#F5DEAA;shape=mxgraph.archimate3.application;appType=course;archiType=rounded;` |

### Value Stage (modeling pattern)

Represents one stage within a value stream. Model the overall stream as **Value Stream**; model each stage with the same element type or value-stage notation. Relate stages using **composition** or **aggregation**. Draw.io: `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#F5DEAA;shape=mxgraph.archimate3.valueStream;`

## General rules (from specification)

- **Same-type relationships:** Every strategy element may have composition, aggregation, and specialization with elements of the same type.
- **Relationships with Motivation and Core:** Behaviour realizes value streams and capabilities; structure realizes resources. Strategy elements may realize or influence requirements, principles, and goals.
- **Strategy vs operational domains:** Strategy models direction and choices; Business/Application/Technology domains model operational structure and behaviour. Strategy has no service or interface elements — use Common Domain **Service** with realization links where needed.
- **Permitted relationships:** Full set in Appendix B; derivation restrictions in B.4 apply.

## Related references

- Common Domain (Process, Service for operational realization): `Archimate-Common-Domain-Elements.md`
- Business Domain (Business Object, Product): `Archimate-Business-Layer-Elements.md`
