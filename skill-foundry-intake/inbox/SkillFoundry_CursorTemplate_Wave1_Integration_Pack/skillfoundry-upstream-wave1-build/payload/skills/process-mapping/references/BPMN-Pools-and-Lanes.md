> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/BPMN/BPMN-Pools-and-Lanes.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# BPMN — Pools & Lanes (Reference)

Source: BPMN Complete Elements Poster, BPMN 2.0 Getting Started Guide.  
Reference: `references/Reference/` (see Sources below)  
**Normative specification:** OMG BPMN 2.0 (OMG Document formal/2011-01-03) — `references/OMG BPMN - Specification.pdf`

This document captures **Pool** and **Lane** concepts: their **definitions** and **usage**.

## Specification rules (OMG BPMN 2.0)

Rules below are from the OMG BPMN 2.0 specification. **Spec** = normative (MUST/SHALL); **Suggested** = recommended or informative guidance from the spec.

| Rule | Type | Source |
| ---- | ---- | ------ |
| **Pool**: Graphical representation of a **Participant** in a Collaboration. It acts as a swimlane and graphical container for partitioning a set of Activities from other Pools (e.g. B2B). A Pool **MAY** have internal details (the Process that will be executed) or **MAY** have no internal details (a "black box"). | Spec | §7.2.2, Table 7.2 |
| The **Process flow** is contained within the Pool and **cannot cross the boundaries** of the Pool. The flow of **Messages** can cross the Pool boundary to show interactions between separate Processes/Participants. | Spec | §7.1.1 Private (Internal) Business Processes |
| **Lane**: A sub-partition **within a Process**, sometimes within a Pool. A Lane will extend the **entire length** of the Process (or Pool), either vertically or horizontally. Lanes are used to organize and categorize Activities. | Spec | §7.2.2, Table 7.2 |
| **Collaboration**: A Collaboration depicts the interactions between two or more business entities. It usually contains two or more Pools. Message exchange between Participants is shown by Message Flow connecting two Pools (or objects within the Pools). | Spec | §7.1.1 Collaborations |

## Element-specific rules (OMG BPMN 2.0)

Per-element normative rules. **Spec** = MUST/SHALL.

| Element | Rule | Source |
| ------- | ---- | ------ |
| **Pool (Participant)** | When a Lane in a Process represents a **Conversation**, the Flow Elements in that Lane (or elements nested or called in them) that send or receive Messages **MUST** do so as part of the Conversation represented by the Lane. | §9.5 Process within Collaboration |
| **Pool** | A Pool **MAY** contain a Process (not required). Participant has attributes processRef, name; processRef links to the Process contained in the Pool. | §9.2 Participant |
| **Lane** | A Lane is a sub-partition within a Process (sometimes within a Pool). It extends the **entire length** of the Process (or Pool), either vertically or horizontally. Lanes are used to organize and categorize Activities. | §7.2.2, Table 7.2 |
| **Lane** | Lane has flowNodeRef to assign Flow Elements to the Lane. childLaneSet allows nested sub-lanes. | Ch. 9 / 10 metamodel |

## Pools and Lanes


| Element  | Definition                                                                                  | Rules / Common usage                                                                                                                                                                                                                                                                                   |
| -------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Pool** | Represents a **Participant** in a Process (e.g., a company, external entity, or role).      | **White Box Pool**: the primary participant whose internal process flow and activities are shown. **Black Box Pool**: an external participant shown without internal flow/activities (often collapsed). **Collaboration**: Pools (and elements within pools) may be connected using **Message Flows**. |
| **Lane** | A sub-partition of a Pool used to organize work by **participant/role** within the process. | Lanes can be further broken down into **sub-lanes**.                                                                                                                                                                                                                                                   |


## Sources

- **Normative:** `references/OMG BPMN - Specification.pdf` (OMG BPMN 2.0)
- `references/Reference/BPMN Complete Elements Poster.pdf`
- `references/Reference/BPMN 2 0 Getting Started Guide.pdf`

