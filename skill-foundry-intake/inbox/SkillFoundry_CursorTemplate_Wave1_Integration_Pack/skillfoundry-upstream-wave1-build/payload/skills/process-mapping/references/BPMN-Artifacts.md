> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/BPMN/BPMN-Artifacts.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# BPMN — Artifacts (Reference)

Source: BPMN 2.0 Getting Started Guide, Introduction to BPMN.  
Reference: `references/Reference/` (see Sources below)  
**Normative specification:** OMG BPMN 2.0 (OMG Document formal/2011-01-03) — `references/OMG BPMN - Specification.pdf`

This document captures **artifact types** used in BPMN: their **purpose**, **connection/notation rules**, and **Draw.io style** references.

## Specification rules (OMG BPMN 2.0)

Rules below are from the OMG BPMN 2.0 specification. **Spec** = normative (MUST/SHALL); **Suggested** = recommended or informative guidance from the spec.

| Rule | Type | Source |
| ---- | ---- | ------ |
| The two **standardized Artifacts** are **Group** and **Text Annotation**. Modelers or tools MAY add further Artifacts as needed. | Spec | §7.2, Table 7.1/7.2 |
| A new shape representing a kind of Artifact MAY be added to a diagram, but the new Artifact shape **SHALL NOT conflict** with the shape specified for any other BPMN element or marker. | Spec | §2.1.3 Visual Appearance |
| **Group**: A grouping of graphical elements within the same **Category**. This type of grouping **does not affect the Sequence Flows** within the Group. The Category name appears as the group label. Categories can be used for documentation or analysis. | Spec | §7.2.2, Table 7.2 |
| **Text Annotation**: A mechanism for the modeler to provide additional text information for the reader of a BPMN diagram. Attached with an Association; an arrowhead on the Association indicates direction of flow when appropriate. | Spec | §7.2.1, Table 7.2 |
| **Data Object**: Provides information about what Activities require to be performed and/or what they produce; can represent a singular object or a collection. Data Input and Data Output provide the same information for Processes. | Spec | §7.2.2, Table 7.2 |
| Extension attributes MUST NOT contradict the semantics of any BPMN element. The footprint of the basic flow elements (Events, Activities, Gateways) MUST NOT be altered. | Spec | §7.6 BPMN Extensibility |

## Element-specific rules (OMG BPMN 2.0)

Per-element normative rules from the specification. **Spec** = MUST/SHALL.

| Element | Rule | Source |
| ------- | ---- | ------ |
| **Artifact (any)** | An Artifact **MUST NOT** be a target for a Sequence Flow. An Artifact **MUST NOT** be a source for a Sequence Flow. | §8.3.1 Artifact Sequence Flow Connections |
| **Artifact (any)** | An Artifact **MUST NOT** be a target for a Message Flow. An Artifact **MUST NOT** be a source for a Message Flow. | §8.3.1 Artifact Message Flow Connections |
| **Association** | An Association **MUST** be drawn with a **dotted single line**. A line arrowhead **MAY** be added; directionality can be in one direction or both. associationDirection: **None** (default), **One** (arrow at target), **Both**. | §8.3.1 Association, Table 8.20 |
| **Group** | A Group **MUST** be a **rounded corner rectangle** drawn with a **solid dashed line**. A Group can stretch across Pool boundaries; it is not constrained by Pools and Lanes. A Group is a visual depiction of a single **CategoryValue**; graphical elements within the Group are assigned that CategoryValue. | §8.3.1 Group |
| **Text Annotation** | A Text Annotation **MUST** be an **open rectangle** drawn with a **solid single line**. Does not affect the flow of the Process. | §8.3.1 Text Annotation |
| **Data Object** | Data Object elements **MUST** be contained within **Process or Sub-Process** elements. Lifecycle is tied to the parent Process or Sub-Process (instantiated/disposed with it). A Data Object can only be accessed by its immediate parent or by sibling Flow Elements and their children (including Data Object References). | §10.3.1 Data Objects |
| **Data Object** | If an ItemDefinition is referenced, the Data Object's **isCollection** attribute **MUST** have the same value as the **isCollection** attribute of the referenced ItemDefinition. | Table 10.52 |
| **Data Store** | A Data Store provides a mechanism for Activities to retrieve or update stored information that will **persist beyond the scope of the Process**. Data Store Reference is an ItemAwareElement and can be source or target for a Data Association. | §10.3.1 Data Stores |
| **Data Input** | Visualized Data Inputs have the same notation as Data Objects, except they **MUST** contain a **small, unfilled block arrow**. If the Data Input is directly contained by the top-level Process, it **MUST NOT** be the target of Data Associations within the underlying model; only Data Inputs contained by Activities or Events MAY be the target. | §10.3.1 Data Input |
| **Data Output** | Visualized Data Outputs have the same notation as Data Objects, except they **MUST** contain a **small, filled block arrow**. If the Data Output is directly contained by the top-level Process, it **MUST NOT** be the source of Data Associations within the underlying model; only Data Outputs contained by Activities or Events MAY be the source. | §10.3.1 Data Output |
| **Embedded Sub-Process** | Embedded Sub-Processes **MUST NOT** define Data Inputs and Data Outputs directly; they **MAY** define them indirectly via MultiInstanceLoopCharacteristics. | §10.3.1 Data Inputs and Outputs |

## Artifact concept

| Concept    | Definition                                                                                                                                 |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| **Artifact** | Artifacts provide **additional information** about a process model without being part of the core sequence/message flow.                |

## Common artifacts

| Element                 | Purpose                                                                                                                                 | Connection / Notation                                                                 | Draw.io style (example shape style)                                                                                                                                 |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Data Object**         | Represents information that is **required or produced** by activities (e.g., documents, data, or other objects passed between activities). | Typically associated to flow objects using an **Association**.                         | `shape=mxgraph.bpmn.data2;labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;size=15;html=1;`                                          |
| **Data Object Collection** | Represents a **collection** (multiple instances) of a data object.                                                                   | Typically associated to flow objects using an **Association**.                         | `shape=mxgraph.bpmn.data2;labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;size=15;html=1;bpmnTransferType=none;isCollection=1;`   |
| **Data Input**          | Represents a **named input** to a process or activity (used to show required data explicitly).                                        | Typically associated to flow objects using an **Association**.                         | `shape=mxgraph.bpmn.data2;labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;size=15;html=1;bpmnTransferType=input;`                    |
| **Data Input Collection** | Represents a **collection** (multiple inputs) for a data input.                                                                     | Typically associated to flow objects using an **Association**.                         | `shape=mxgraph.bpmn.data2;labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;size=15;html=1;bpmnTransferType=input;isCollection=1;`   |
| **Data Output**         | Represents a **named output** from a process or activity (used to show produced data explicitly).                                      | Typically associated to flow objects using an **Association**.                         | `shape=mxgraph.bpmn.data2;labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;size=15;html=1;bpmnTransferType=output;`                  |
| **Data Output Collection** | Represents a **collection** (multiple outputs) for a data output.                                                                   | Typically associated to flow objects using an **Association**.                         | `shape=mxgraph.bpmn.data2;labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;size=15;html=1;bpmnTransferType=output;isCollection=1;`  |
| **Data Store**          | Represents a place where the process can read/write data that **persists beyond the scope of the process**.                           | —                                                                                      | `shape=datastore;html=1;labelPosition=center;verticalLabelPosition=bottom;align=center;verticalAlign=top;`                                                            |
| **Annotation**          | Allows the modeller to provide additional information for the reader.                                                                  | Can be associated with any object in the diagram.                                     | `text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;`                                                          |
| **Group**               | Visual grouping of elements.                                                                                                            | Drawn with a **solid dashed black line**.                                             | `points=[[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0.25,0],[1,0.5,0],[1,0.75,0],[0.75,1,0],[0.5,1,0],[0.25,1,0],[0,0.75,0],[0,0.5,0],[0,0.25,0]];rounded=1;dashed=1;dashPattern=5 2 1 2;labelPosition=center;verticalLabelPosition=middle;align=center;verticalAlign=middle;fontSize=8;html=1;whiteSpace=wrap;` |

## Sources

- **Normative:** `references/OMG BPMN - Specification.pdf` (OMG BPMN 2.0)
- `references/Reference/BPMN 2 0 Getting Started Guide.pdf`
- `references/Reference/Introduction to BPMN.pdf`
