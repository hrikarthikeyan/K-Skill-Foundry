> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/BPMN/BPMN-Relationships-and-Flows.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# BPMN — Relationships / Flows (Reference)

Source: BPMN Complete Elements Poster, BPMN 2.0 Getting Started Guide, Introduction to BPMN.  
Reference: `references/Reference/` (see Sources below)  
**Normative specification:** OMG BPMN 2.0 (OMG Document formal/2011-01-03) — `references/OMG BPMN - Specification.pdf`

In BPMN documentation, relationships are often described as **flows** (Sequence Flow, Message Flow) and **associations**. This document captures their **definitions**, **rules**, and **Draw.io style** references.

## Specification rules (OMG BPMN 2.0)

Rules below are from the OMG BPMN 2.0 specification. **Spec** = normative (MUST/SHALL); **Suggested** = recommended or informative guidance from the spec.

| Rule | Type | Source |
| ---- | ---- | ------ |
| **Sequence Flow**: SHALL NOT cross a **Pool** boundary. If a Sub-Process is expanded, objects within the Sub-Process **cannot** be connected to objects outside the Sub-Process; Sequence Flows cannot cross the Sub-Process boundary. | Spec | §7.5.1, Table 7.3 |
| Only Flow Objects that can have incoming/outgoing Sequence Flows are shown in the Sequence Flow connection rules. **Pool, Lane, Data Object, Group, and Text Annotation** are not valid source or target of Sequence Flow. | Spec | §7.5.1 |
| **Message Flow**: SHALL NOT connect to objects that are **within the same Pool**. Message Flow is used between Pools (participants) or elements in different Pools. | Spec | §7.5.2, Table 7.4 |
| Only objects that can have incoming/outgoing Message Flows are in the Message Flow connection rules. **Lane, Gateway, Data Object, Group, and Text Annotation** are not valid source or target of Message Flow. | Spec | §7.5.2 |
| **Conditional flow**: ConditionExpression is allowed only for Sequence Flow **out of Gateways**; it MAY be null. | Spec | Table 2.3 note c, Table 2.2 note a |
| **Default flow**: The **default** is an attribute of the **sourceRef** (Exclusive or Inclusive Gateway). Only one default per gateway. | Spec | Table 2.3 note d, Table 2.2 note b |
| **Common Executable**: Multiple **outgoing** Sequence Flow connections are only allowed for **diverging** Gateways. Multiple **incoming** Sequence Flow connections are only allowed for **converging** Gateways. | Spec | Table 2.3 notes a, b |
| **Compensation Association**: The **target** of the Association MUST be marked as a **Compensation Activity**. Compensation Association occurs outside normal flow and is based on a Compensation Intermediate Event (transaction failure or throw Compensation Event). | Spec | §7.2.2, Table 7.2 |
| The line styles of **Sequence Flows**, **Message Flows**, and **Text Associations** (Associations to annotations) **MUST NOT** be modified or duplicated when extending the notation. | Spec | §7.4 |
| **Association**: Used to link information and Artifacts (e.g. Text Annotations, Data Objects, Group) with BPMN graphical elements. An arrowhead on the Association indicates direction of flow (e.g. data) when appropriate. | Spec | §7.2.1, Table 7.2 |
| Incoming/outgoing Sequence Flow or Message Flow can connect to any location on a Flow Object (left, right, top, or bottom). **Suggested:** Use a consistent direction (e.g. left-to-right or top-to-bottom) for Sequence Flows and direct Message Flows at 90° for clarity. | Suggested | §7.5 Flow Object Connection Rules |

## Element-specific rules (OMG BPMN 2.0)

Per-element normative rules for flows and associations. **Spec** = MUST/SHALL.

| Element | Rule | Source |
| ------- | ---- | ------ |
| **Association** | **MUST** be drawn with a **dotted single line**. Arrowhead **MAY** be added; associationDirection **None** \| **One** (arrow at target) \| **Both**. Used to link Artifacts and information with Flow Objects; also used to show the Activity used for compensation. | §8.3.1 Association, Table 8.20 |
| **Compensation Association** | The **target** of the Association **MUST** be marked as a **Compensation Activity**. | §7.2.2, Table 7.2 |
| **Data Association** | Has one or more sources and a target; data is copied to the target. The ItemDefinition from sourceRef and targetRef **MUST** have the same ItemDefinition, or the DataAssociation **MUST** have a **transformation** Expression. If no transformation, **only one source MUST** be defined. Tokens do not flow along a Data Association. | §10.3.1 Data Associations |
| **Sequence Flow (default)** | The default Sequence Flow **should not** have a conditionExpression; any such Expression **SHALL be ignored**. The default is an attribute of the sourceRef (Exclusive or Inclusive Gateway). | Table 10.3, Table 2.3 note d |
| **Conditional flow** | conditionExpression is allowed **only** for Sequence Flow **out of Gateways**; it MAY be null. If conditional flow is outgoing from an Activity, the Sequence Flow has a mini-diamond at the beginning; if from a Gateway, the line does not have a mini-diamond. | §7.2.2, Table 2.3 note c |
| **Conversation Link** | Conversation Links **MUST** be drawn with **double thin lines**. A Conversation Link **MUST** connect to exactly one ConversationNode (either sourceRef or targetRef must be a ConversationNode). | §9.4.6 Conversation Link, Table 9.13 |

## Flow vs Association

| Type          | Definition                                                                                                                                 |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **Flow**      | Connects BPMN flow objects to describe execution order or cross-participant messaging.                                                     |
| **Association** | Connects artifacts (data objects/annotations) to flow objects to add context.                                                           |

## Sequence Flow

| Aspect   | Definition / Rules                                                                                                                                                                                                                                                                                                                                 |
| -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Definition** | Shows the **order** in which activities are performed within a process (between events, activities, and gateways). Typically used **within a Pool** to represent the process logic.                                                                                              |
| **Scope**     | Sequence Flow **must not cross Pool boundaries** (use **Message Flow** between Pools).                                                                                                                                                                                                                                                      |
| **Conditions** | Conditions belong to the **outgoing sequence flow** (not the gateway shape). **Event-Based Gateways**: Do **not** put conditional/default markers on flows leaving an **Event-Based Gateway** (its branching is determined by events).                                                                                                  |

### Sequence Flow variants

| Variant       | Meaning / Rule                                                                                                                                 | Draw.io style (example shape style)                                                                                                                                     |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Normal**    | Standard control-flow connection (solid line with solid arrowhead).                                                                             | `edgeStyle=elbowEdgeStyle;fontSize=12;html=1;endArrow=blockThin;endFill=1;rounded=0;`                                                                                   |
| **Default**   | Fallback path taken when no other outgoing conditions evaluate true (shown with a **slash** marker at the source). Typically used on an outgoing flow from an **Exclusive (XOR)** or **Inclusive (OR)** gateway (only one default per gateway). | `edgeStyle=elbowEdgeStyle;fontSize=12;html=1;endArrow=blockThin;endFill=1;startArrow=dash;startFill=0;endSize=6;startSize=6;rounded=0;`                                    |
| **Conditional** | Path taken when a condition evaluates true (shown with a **diamond** marker at the source). Used on flows leaving a **decision point** (commonly XOR/OR gateways, sometimes activities with conditional branching). | `edgeStyle=elbowEdgeStyle;fontSize=12;html=1;endArrow=blockThin;endFill=1;startArrow=diamondThin;startFill=0;endSize=6;startSize=10;rounded=0;`                             |

## Message Flow

| Aspect   | Definition / Rules                                                                                                                                                                                                                                                                 |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Definition** | Shows the flow of information as **messages between participants**. Connects **two Pools** (participants) or elements within them. Used for **cross-participant** communication (not for ordering steps within a single pool). |
| **Scope**     | Message Flow is used **between Pools** (participants). It is **not** used inside a single Pool to represent execution order.                                                                                                                                                |
| **Semantics** | Represents communication; it does **not** imply sequence/order inside either participant. Notation: commonly a **dashed line** with an **open arrowhead** (and often an envelope marker depending on tooling).   |

### Message Flow styles

| Variant                          | Draw.io style (edge)                                                                                                                                 | Draw.io style (decorator / envelope)                                                                 |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| **Message Flow (basic)**         | `dashed=1;dashPattern=8 4;endArrow=blockThin;endFill=1;startArrow=oval;startFill=0;endSize=6;startSize=4;html=1;rounded=0;`                             | —                                                                                                    |
| **Initiating Message flow with Decorator** | `endArrow=blockThin;html=1;labelPosition=left;verticalLabelPosition=middle;align=right;verticalAlign=middle;dashed=1;dashPattern=8 4;endFill=0;startArrow=oval;startFill=0;endSize=6;startSize=4;rounded=0;` | `shape=message;html=1;outlineConnect=0;labelPosition=left;verticalLabelPosition=middle;align=right;verticalAlign=middle;spacingRight=5;labelBackgroundColor=#ffffff;` |
| **Non-Initiating Message flow with Decorator** | `endArrow=blockThin;html=1;labelPosition=left;verticalLabelPosition=middle;align=right;verticalAlign=middle;dashed=1;dashPattern=8 4;endFill=0;startArrow=oval;startFill=0;endSize=6;startSize=4;rounded=0;` | `shape=message;html=1;outlineConnect=0;labelPosition=left;verticalLabelPosition=middle;align=right;verticalAlign=middle;spacingRight=5;labelBackgroundColor=#ffffff;fillColor=#C0C0C0;` |

## Association

| Aspect   | Definition / Rules                                                                                                                                 |
| -------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Definition** | Used to associate information (Artifacts such as **Data Objects** or **Annotations**) with Flow Objects. Often used to attach data/artifacts to activities. |
| **No control-flow** | Associations do **not** affect execution order.                                                                                                 |
| **Usage**     | Use to connect **Artifacts** (annotations, data objects, groups) to flow objects for context.                                                    |
| **Direction** | Can be **undirected**, **unidirectional**, or **bidirectional** (tooling-specific rendering).                                                     |

### Association variants

| Variant                 | Draw.io style (example shape style)                                                                                                                                     |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Association**         | `edgeStyle=elbowEdgeStyle;fontSize=12;html=1;endFill=0;startFill=0;endSize=6;startSize=6;dashed=1;dashPattern=1 4;endArrow=none;startArrow=none;rounded=0;`                 |
| **Directional Association** | `edgeStyle=elbowEdgeStyle;fontSize=12;html=1;endFill=0;startFill=0;endSize=6;startSize=6;dashed=1;dashPattern=1 4;endArrow=openThin;startArrow=none;rounded=0;`         |
| **Bi-Directional Association** | `edgeStyle=elbowEdgeStyle;fontSize=12;html=1;endFill=0;startFill=0;endSize=6;startSize=6;dashed=1;dashPattern=1 4;endArrow=openThin;startArrow=openThin;rounded=0;`     |
| **Data Association**    | `edgeStyle=elbowEdgeStyle;fontSize=12;html=1;endFill=0;startFill=0;endSize=6;startSize=6;dashed=1;dashPattern=1 4;endArrow=none;startArrow=none;rounded=0;`                 |
| **Conversation Link**   | `edgeStyle=elbowEdgeStyle;fontSize=12;html=1;shape=link;rounded=0;`                                                                                                      |

## Sources

- **Normative:** `references/OMG BPMN - Specification.pdf` (OMG BPMN 2.0)
- `references/Reference/BPMN Complete Elements Poster.pdf`
- `references/Reference/BPMN 2 0 Getting Started Guide.pdf`
- `references/Reference/Introduction to BPMN.pdf`
