> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-Motivation-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate Motivation Domain Elements (Reference)

Source: ArchiMate® 4.0 Specification, **Motivation Domain** summary tables  
Reference: `i260.pdf` — ArchiMate 4.0 Specification (The Open Group, document C260)

This document captures the **motivation element types** used in ArchiMate, their **definitions**, and **rules** from the specification. Where the spec states a rule explicitly it is marked as such; otherwise rules are **suggested** for consistent modeling.

## Relationship abbreviations (Appendix B)

Permitted relationships use: **(a)**ccess, **(c)**omposition, **(f)**low, a**(g)**gregation, ass**(i)**gnment, i**(n)**fluence, ass**(o)**ciation, **(r)**ealization, **(s)**pecialization, **(t)**riggering, ser**(v)**ing. Every element may have composition, aggregation, and specialization with elements of the same type; other permitted relationships are in Appendix B.

---

## OMG BMM 1.3 alignment

**Always use ArchiMate objects first.** When modelling motivation, use only ArchiMate elements; BMM is used here for coverage and traceability.

| BMM 1.3 (Ends, Means, Directives, Influencers) | ArchiMate element (use this first) | Mapping notes |
|-----------------------------------------------|------------------------------------|----------------|
| **Influencer** (internal or external factor) | **Driver** | Use **influence** from Driver to Assessment. |
| **Assessment** (judgment of an influencer) | **Assessment** | Single mapping. |
| **Goal** (ongoing desired result) | **Goal** | Single mapping. |
| **Objective** (time-targeted desired result) | **Goal** (preferred); **Outcome** (alternative) | Prefer **Goal** with time-bound wording. |
| **Desired Result** (umbrella: Goal + Objective) | **Goal** and **Outcome** | Use **Goal** for intent, **Outcome** for end results. |
| **Vision** (highest-level aspiration) | **Goal** | Model as top-level Goal. |
| **Mission** (overall approach to achieving ends) | **Course of Action** (preferred); **Principle** (alternative) | See Strategy Domain. |
| **Strategy** / **Tactic** (course of action) | **Course of Action** (Strategy Domain) | Use **composition** for strategy–tactic hierarchy. |
| **Business Policy** (governs means/ends) | **Principle** | Use **influence** to Goal or Course of Action. |
| **Business Rule** (constrains or governs) | **Requirement** (with `«constraint»` specialization if needed) | In 4.0, model limitations as **Requirement** specializations rather than a separate Constraint element. |
| **Stakeholder** (interest in effects) | **Stakeholder** | Use **influence** or **association** to goals/outcomes. |

All BMM motivation items are covered by ArchiMate Motivation (and Strategy) elements. Do not introduce BMM-only symbols.

## Draw.io style notes (optional)

The styles below are **shape styles** (not edge styles). They assume the **ArchiMate 3** shape library (`mxgraph.archimate3.*`) until Draw.io adds ArchiMate 4 shapes.

## Motivation elements (table)

| Motivation elements | Definition | Rules | Draw.io Style |
| ----------- | ----------- | ----------- | ----------- |
| **Stakeholder** | Represents the role of an individual, team, or organization that represents their interests in the effects of the architecture. | **Spec:** Has interests/concerns; may influence each other. Drivers associated with a stakeholder are often "concerns". **Suggested:** Name preferably a noun. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=role;archiType=oct;` |
| **Driver** | Represents an external or internal condition that motivates an organization to define its goals and implement changes. | **Spec:** May be associated with a stakeholder (concerns). **Suggested:** Use **influence** from Driver to Assessment. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=driver;archiType=oct;` |
| **Assessment** | Represents the result of an analysis of the state of affairs with respect to some driver. | **Spec:** May be associated with drivers; may influence each other. May reveal SWOT. **Suggested:** Name preferably a noun or short sentence. In 4.0, **Gap** (removed) may be modeled as an Assessment specialization. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=assess;archiType=oct;` |
| **Goal** | Represents a high-level statement of intent, direction, or desired end state. | **Spec:** Can be decomposed; often associated with outcomes. Requirement (and indirectly principle, outcome, goal) can relate to structure/behavior by **realization**; **influence** also allowed. **Suggested:** Use qualitative words (increase, improve). | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=goal;archiType=oct;` |
| **Outcome** | Represents an end result, effect, or consequence of a certain state of affairs. | **Spec:** High-level results from capabilities; can be associated with assessments; may have different value for different stakeholders. **Suggested:** Name unambiguously identifies end result. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=outcome;archiType=oct;` |
| **Principle** | Represents a statement of intent defining a general property that applies to any system in a certain context. | **Spec:** Broader and more abstract than requirements; can be realized by requirements. **Suggested:** Use for normative guidelines. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=principle;archiType=oct;` |
| **Requirement** | Represents a statement of need defining a property that applies to a specific system as described by the architecture. | **Spec:** May realize goals; related to structure/behavior by **realization** or **influence**. In 4.0, **Constraint** (removed) is modeled as a **specialization** of Requirement where a limitation must be preserved. **Suggested:** Decompose until realizable by system properties. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=requirement;archiType=oct;` |
| **Meaning** | Represents the knowledge or expertise present in, or the interpretation given to, a concept in a particular context. | **Spec:** Can be **associated** with any concept. **Suggested:** Name preferably a noun or noun phrase. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=meaning;archiType=oct;` |
| **Value** | Represents the relative worth, utility, or importance of a concept. | **Spec:** Can be **associated** with any concept. Stakeholder can be associated for whom value applies. **Suggested:** Express functional value as an action or state reachable when the element is available. | `html=1;outlineConnect=0;whiteSpace=wrap;fillColor=#CCCCFF;shape=mxgraph.archimate3.application;appType=amValue;archiType=oct;` |

## Elements removed in 4.0

| Removed 3.2 element | ArchiMate 4.0 approach |
| ------------------- | ---------------------- |
| **Constraint** | Specialization of **Requirement** (e.g. `«constraint» Requirement`) |

## General rules (from specification)

- **Same-type relationships:** Every motivation element may have composition, aggregation, and specialization with elements of the same type.
- **Relationships with core elements:** Requirement (and indirectly principle, outcome, goal) can be related to structure or behavior by **realization**; **influence** is also allowed. **Meaning** and **value** can be associated with any structure or behavior element. Internal active structure may be **assigned** to a stakeholder.
- **Permitted relationships:** Full set in Appendix B; derivation restrictions in B.4 apply.
