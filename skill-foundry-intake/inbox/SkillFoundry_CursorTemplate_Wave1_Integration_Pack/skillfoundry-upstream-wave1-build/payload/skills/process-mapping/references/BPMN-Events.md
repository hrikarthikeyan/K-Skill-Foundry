> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/BPMN/BPMN-Events.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# BPMN — Events (Reference)

Source: BPMN 2.0 Getting Started Guide, Introduction to BPMN.  
Reference: `references/Reference/` (see Sources below)  
**Normative specification:** OMG BPMN 2.0 (OMG Document formal/2011-01-03) — `references/OMG BPMN - Specification.pdf`

This document captures **event types** in BPMN: their **purpose**, **notation/BPMN notes**, and **Draw.io style** references.

## Specification rules (OMG BPMN 2.0)

Rules below are from the OMG BPMN 2.0 specification. **Spec** = normative (MUST/SHALL); **Suggested** = recommended or informative guidance from the spec.

| Rule | Type | Source |
| ---- | ---- | ------ |
| An **Event** is something that "happens" during the course of a Process (or Choreography) and affects the flow. Events usually have a **cause (trigger)** or an **impact (result)**. Events are circles with open centers to allow internal markers to differentiate triggers or results. | Spec | §7.2.1, Table 7.1 |
| Three types of Events by **when** they affect the flow: **Start**, **Intermediate**, and **End**. | Spec | §7.2.1, Table 7.1 |
| **Start Event**: Indicates where a Process (or Choreography) will start. **End Event**: Indicates where a Process will end. **Intermediate Event**: Occurs between Start and End; affects the flow but will not start or (directly) terminate the Process. | Spec | §7.2.2, Table 7.2 |
| Start and some Intermediate Events have **triggers** (cause); End Events MAY define a **result** (consequence). **Start Events can only react to ("catch") a trigger. End Events can only create ("throw") a result. Intermediate Events can catch or throw.** | Spec | §7.2.2, Table 7.2 |
| For **catching** triggers the markers are **unfilled**; for **throwing** triggers and results the markers are **filled**. The markers for "throwing" Events **MUST** have a **dark fill**. | Spec | §7.2.2, §7.4 |
| **Non-interrupting** boundary (or start) events are shown with a **dashed** boundary. | Spec | §7.2.2, Table 7.2 |
| A **Start Event** generates a **token** that **MUST** eventually be consumed at an **End Event** (which MAY be implicit if not graphically displayed). The path of tokens should be traceable through Sequence Flows, Gateways, and Activities. (A token does not traverse Message Flow.) | Spec | §7.1 Understanding the Behavior of Diagrams |
| An implementation that creates and displays BPMN Process Diagrams **SHALL** use the graphical elements, shapes, and markers illustrated in the specification. Extension **SHALL NOT** change the specified shape of a defined graphical element or marker. | Spec | §2.1.3 Visual Appearance |

## Element-specific rules (OMG BPMN 2.0)

Per-element normative rules for event types. **Spec** = MUST/SHALL.

| Element | Rule | Source |
| ------- | ---- | ------ |
| **Event Sub-Process** | An Event Sub-Process **MUST NOT** have any incoming or outgoing Sequence Flows. | §10.2.5 Event Sub-Process |
| **Event Sub-Process** | The Start Event of an Event Sub-Process **MUST** have a **defined trigger**. The trigger (EventDefinition) **MUST** be one of: Message, Error, Escalation, Compensation, Conditional, Signal, Multiple. | §10.2.5 Event Sub-Process |
| **Event Sub-Process** | An Event Sub-Process **MUST** have **one and only one** Start Event. | §10.2.5 Event Sub-Process |
| **Event Sub-Process** | An Event Sub-Process **MUST** be drawn with a **single thin dotted line** (rounded corner rectangle). If collapsed, its Start Event is used as a marker in the upper left corner. | §10.2.5 Event Sub-Process |
| **Cancel End Event** | A Cancel End Event **can only be used within** a Transaction Sub-Process. | §10.2.5 Transaction |
| **Cancel Intermediate Event** | A Cancel Intermediate Event **can only be used when attached to the boundary of a Transaction Sub-Process**. It cannot be used in normal flow or attached to a non-Transaction Sub-Process. | §10.2.5 Transaction |
| **Events carrying data** | For Message, Escalation, Error, Signal, Multiple: if the Event is associated with multiple EventDefinitions, there **MUST** be one Data Input (throw) or one Data Output (catch) for each EventDefinition. For each pair, if the Data Input/Output is present, it **MUST** have an ItemDefinition equivalent to that of the Message/Escalation/Error/Signal on the EventDefinition. | §10.4.1 Data Modeling and Events |
| **Catch None Event** | If there is no EventDefinition defined, the Event will not have an internal marker. | Table 10.82 |
| **Catch/Throw Multiple Event** | If more than one EventDefinition is defined, the Event will have the **pentagon** internal marker. | Table 10.82, 10.83 |
| **parallelMultiple** (Start) | For a Start Event with multiple triggers: if parallelMultiple is true, **all** listed trigger types **MUST** be triggered before the Process is instantiated. | Table 10.82 |

## Event concept

| Concept | Definition |
| ------- | ---------- |
| **Event** | An Event is **something that happens** during the course of a business process and affects the flow. Events typically show a **trigger or result** using a marker inside the event symbol. |

## Event types (by when they affect flow)

| Type | Purpose | Notation |
| ---- | ------- | -------- |
| **Start Event** | Indicates where a Process starts (often because something has happened, e.g., a message received or a date reached). | Circle with a **thin border**. **Interrupting** (default) interrupt the containing scope when they trigger; **Non-interrupting** are commonly used for **Event Sub-Processes** (they do not interrupt the containing scope). |
| **Intermediate Event** | Occurs between Start and End; affects flow but does not start/end it. May be **throwing** or **catching**. **Boundary events are always catching** and are **never throwing**. | Circle with a **double-line border**. |
| **End Event** | Indicates where a Process ends; usually has a **result**. | Circle with a **thick border**. |

## Start Event variants

| Element | Purpose | BPMN notes | Draw.io style (example shape style) |
| ------- | ------- | ---------- | ------------------------------------ |
| **Start** | Unspecified trigger start. | — | `points=[[0.145,0.145,0],[0.5,0,0],[0.855,0.145,0],[1,0.5,0],[0.855,0.855,0],[0.5,1,0],[0.145,0.855,0],[0,0.5,0]];shape=mxgraph.bpmn.event;html=1;verticalLabelPosition=bottom;labelBackgroundColor=#ffffff;verticalAlign=top;align=center;perimeter=ellipsePerimeter;outlineConnect=0;aspect=fixed;outline=standard;symbol=general;` |
| **Message Start (Interrupting)** | Starts on receipt of a message (interrupting). | — | `points=[[0.145,0.145,0],...];shape=mxgraph.bpmn.event;...;outline=standard;symbol=message;` |
| **Message Start (Non-Interrupting)** | Starts on receipt of a message (non-interrupting). | — | `...;outline=eventNonint;symbol=message;` |
| **Timer Start (Interrupting)** | Starts based on a time condition (interrupting). | — | `...;outline=standard;symbol=timer;` |
| **Timer Start (Non-Interrupting)** | Starts based on a time condition (non-interrupting). | — | `...;outline=eventNonint;symbol=timer;` |
| **Escalation Start (Interrupting)** | Starts on escalation trigger (interrupting). | Typically used for **Event Sub-Processes**. | `...;outline=eventInt;symbol=escalation;` |
| **Escalation Start (Non-Interrupting)** | Starts on escalation trigger (non-interrupting). | Non-interrupting starts are typically used for **Event Sub-Processes**. | `...;outline=eventNonint;symbol=escalation;` |
| **Error Start (Interrupting)** | Starts on an error trigger (interrupting). | Used for **Event Sub-Processes**; **always interrupting**. | `...;outline=eventInt;symbol=error;` |
| **Compensation Start (Interrupting)** | Starts on compensation trigger (interrupting). | Used for **Event Sub-Processes**; **always interrupting**. | `...;outline=eventInt;symbol=compensation;` |
| **Conditional Start (Interrupting)** | Starts when a condition becomes true (interrupting). | — | `...;outline=standard;symbol=conditional;` |
| **Conditional Start (Non-Interrupting)** | Starts when a condition becomes true (non-interrupting). | — | `...;outline=eventNonint;symbol=conditional;` |
| **Signal Start (Interrupting)** | Starts on receipt of a signal (interrupting). | — | `...;outline=standard;symbol=signal;` |
| **Signal Start (Non-Interrupting)** | Starts on receipt of a signal (non-interrupting). | — | `...;outline=eventNonint;symbol=signal;` |
| **Multiple Start (Interrupting)** | Starts based on one of multiple possible triggers (interrupting). | — | `...;outline=standard;symbol=multiple;` |
| **Multiple Start (Non-Interrupting)** | Starts based on one of multiple possible triggers (non-interrupting). | — | `...;outline=eventNonint;symbol=multiple;` |
| **Parallel Multiple Start (Interrupting)** | Starts when multiple triggers occur (interrupting). | — | `...;outline=eventInt;symbol=parallelMultiple;` |
| **Parallel Multiple Start (Non-Interrupting)** | Starts when multiple triggers occur (non-interrupting). | — | `...;outline=eventNonint;symbol=parallelMultiple;` |

## Intermediate Event variants

| Element | Purpose | BPMN notes | Draw.io style (outline; symbol) |
| ------- | ------- | ---------- | --------------------------------- |
| **None Intermediate (Throwing)** | Unspecified trigger/result intermediate event (throwing). | — | `outline=throwing;symbol=general;` |
| **Message Intermediate (Throwing)** | Message intermediate event (throwing). | — | `outline=throwing;symbol=message;` |
| **Message Intermediate (Catching)** | Message intermediate event (catching). | — | `outline=catching;symbol=message;` |
| **Message Intermediate Boundary (Interrupting)** | Boundary message event attached to an activity (interrupting). | — | `outline=boundInt;symbol=message;` |
| **Message Intermediate Boundary (Non-Interrupting)** | Boundary message event attached to an activity (non-interrupting). | — | `outline=boundNonint;symbol=message;` |
| **Timer Intermediate (Catching)** | Timer intermediate event (catching). | — | `outline=catching;symbol=timer;` |
| **Timer Intermediate Boundary (Interrupting)** | Boundary timer event attached to an activity (interrupting). | — | `outline=boundInt;symbol=timer;` |
| **Timer Intermediate Boundary (Non-Interrupting)** | Boundary timer event attached to an activity (non-interrupting). | — | `outline=boundNonint;symbol=timer;` |
| **Escalation Intermediate (Throwing)** | Throws an escalation during process flow (throwing). | — | `outline=throwing;symbol=escalation;` |
| **Escalating Intermediate Boundary (Interrupting)** | Boundary escalation intermediate event (interrupting). | — | `outline=boundInt;symbol=escalation;` |
| **Escalating Intermediate Boundary (Non-Interrupting)** | Boundary escalation intermediate event (non-interrupting). | — | `outline=boundNonint;symbol=escalation;` |
| **Error Intermediate Boundary (Interrupting)** | Boundary error intermediate event (interrupting). | — | `outline=boundInt;symbol=error;` |
| **Compensation Intermediate (Throwing)** | Compensation intermediate event (throwing). | — | `outline=throwing;symbol=compensation;` |
| **Compensation Intermediate (Catching)** | Compensation intermediate event (catching). | — | `outline=catching;symbol=compensation;` |
| **Compensation Intermediate Boundary (Non-Interrupting)** | Boundary compensation intermediate event attached to an activity (**non-interrupting**). | Compensation boundary events are **non-interrupting by definition**. | `outline=boundNonint;symbol=compensation;` |
| **Link Intermediate (Catching)** | Link intermediate event (catching). | — | `outline=catching;symbol=link;` |
| **Link Intermediate (Throwing)** | Link intermediate event (throwing). | — | `outline=throwing;symbol=link;` |
| **Signal Intermediate (Catching)** | Signal intermediate event (catching). | — | `outline=catching;symbol=signal;` |
| **Signal Intermediate (Throwing)** | Signal intermediate event (throwing). | — | `outline=throwing;symbol=signal;` |
| **Signal Intermediate Boundary (Interrupting)** | Boundary signal intermediate event (interrupting). | — | `outline=boundInt;symbol=signal;` |
| **Signal Intermediate Boundary (Non-Interrupting)** | Boundary signal intermediate event (non-interrupting). | — | `outline=boundNonint;symbol=signal;` |
| **Multiple Intermediate (Catching)** | Multiple intermediate event (catching). | — | `outline=catching;symbol=multiple;` |
| **Multiple Intermediate (Throwing)** | Multiple intermediate event (throwing). | — | `outline=throwing;symbol=multiple;` |
| **Multiple Intermediate Boundary (Interrupting)** | Boundary multiple intermediate event (interrupting). | — | `outline=boundInt;symbol=multiple;` |
| **Multiple Intermediate Boundary (Non-Interrupting)** | Boundary multiple intermediate event (non-interrupting). | — | `outline=boundNonint;symbol=multiple;` |
| **Parallel Multiple Intermediate (Catching)** | Parallel multiple intermediate event (catching). | — | `outline=catching;symbol=parallelMultiple;` |
| **Parallel Multiple Intermediate Boundary (Interrupting)** | Boundary parallel multiple intermediate event (interrupting). | — | `outline=boundInt;symbol=parallelMultiple;` |
| **Parallel Multiple Intermediate Boundary (Non-Interrupting)** | Boundary parallel multiple intermediate event (non-interrupting). | — | `outline=boundNonint;symbol=parallelMultiple;` |
| **Cancel Intermediate Boundary (Interrupting)** | Boundary cancel intermediate event (interrupting). | Cancel boundary events are only valid on **Transaction** activities. | `outline=boundInt;symbol=cancel;` |

## End Event variants

| Element | Purpose | BPMN notes | Draw.io style (outline; symbol) |
| ------- | ------- | ---------- | --------------------------------- |
| **End** | Unspecified result end. | — | `outline=end;symbol=terminate2;` |
| **Message End** | Ends by sending/throwing a message. | — | `outline=end;symbol=message;` |
| **Escalation End** | Ends by throwing an escalation. | — | `outline=end;symbol=escalation;` |
| **Error End** | Ends by throwing an error. | — | `outline=end;symbol=error;` |
| **Compensation End** | Ends by triggering compensation. | — | `outline=end;symbol=compensation;` |
| **Signal End** | Ends by throwing a signal. | — | `outline=end;symbol=signal;` |
| **Multiple End** | Ends by throwing one of multiple possible results. | — | `outline=end;symbol=multiple;` |
| **Cancel End** | Ends by canceling. | Cancel end events are only valid inside a **Transaction Sub-Process**. | `outline=end;symbol=cancel;` |
| **Terminate** | Immediately terminates the process (and typically all contained activity). | — | `outline=end;symbol=terminate;` |

**Note:** All event shapes share the same base `points=...;shape=mxgraph.bpmn.event;html=1;verticalLabelPosition=bottom;labelBackgroundColor=#ffffff;verticalAlign=top;align=center;perimeter=ellipsePerimeter;outlineConnect=0;aspect=fixed;` — the **outline** and **symbol** attributes distinguish Start, Intermediate (catching/throwing/boundary), and End variants. Full style strings are in the original bullet-list reference if needed for copy-paste.

## Sources

- **Normative:** `references/OMG BPMN - Specification.pdf` (OMG BPMN 2.0)
- `references/Reference/BPMN 2 0 Getting Started Guide.pdf`
- `references/Reference/Introduction to BPMN.pdf`
