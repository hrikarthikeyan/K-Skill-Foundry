> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Archimate/Archimate-Relationships-and-Connectors.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# ArchiMate Relationships and Relationship Connectors (Reference)

Source: ArchiMate® 4.0 Specification, **Chapter 5 “Relationships”** (summary tables and relationship connectors)  
Reference: `i260.pdf` — ArchiMate 4.0 Specification (The Open Group, document C260)

This document captures the **relationship types** and **relationship connectors** used in ArchiMate diagrams, including their **definitions** and **role names**. The full set of **permitted relationships between elements** is defined in **Appendix B** (Relationship Tables).

ArchiMate 4.0 retains **11 relationship types**. Key 4.0 changes: **multiplicity** on relationship ends; **Composition** explicitly defined as a specialization of **Aggregation** with existence dependency; **Path** links use **realization** from active structure (replacing 3.2 aggregation patterns).

## Draw.io style notes (optional)

If you include Draw.io styles here, prefer **code formatting** so style strings are copy/paste safe.

## Structural relationships

- **Composition**
  - **Definition**: Represents that an element consists of one or more other concepts. In 4.0, composition is a **specialization of aggregation** with an **existence dependency**: if the composite is deleted, its parts are deleted.
  - **Role names**: → composed of, ← composed in
  - **Draw.io style reference (example edge style)**:
    ```text
    html=1;startArrow=diamondThin;startFill=1;edgeStyle=elbowEdgeStyle;elbow=vertical;startSize=10;endArrow=none;endFill=0;rounded=0;
    ```
- **Aggregation**
  - **Definition**: Represents that an element combines one or more other concepts (without necessarily implying existence dependency).
  - **Role names**: → aggregates, ← aggregated in
  - **Draw.io style reference (example edge style)**:
    ```text
    html=1;startArrow=diamondThin;startFill=0;edgeStyle=elbowEdgeStyle;elbow=vertical;startSize=10;endArrow=none;endFill=0;rounded=0;
    ```
- **Assignment**
  - **Definition**: Represents the allocation of responsibility, performance of behavior, storage, or execution.
  - **Role names**: → assigned to, ← has assigned
  - **Multiplicity (4.0)**: Express collective behaviour with multiplicity on assignment (e.g. `2..*` performers assigned to one **Process**).
  - **Draw.io style reference (example edge style)**:
    ```text
    endArrow=block;html=1;endFill=1;startArrow=oval;startFill=1;edgeStyle=elbowEdgeStyle;elbow=vertical;rounded=0;
    ```
- **Realization**
  - **Definition**: Represents that an element plays a critical role in the creation, achievement, sustenance, or operation of a more abstract element.
  - **Role names**: → realizes, ← realized by
  - **4.0 note**: Active structure elements **realize** **Path** (replacing 3.2 aggregation from Path to active structure). Cross-layer service realization in 3.2 may use **specialization** or **aggregation** between services in 4.0.
  - **Draw.io style reference (example edge style)**:
    ```text
    edgeStyle=elbowEdgeStyle;html=1;endArrow=block;elbow=vertical;endFill=0;dashed=1;rounded=0;
    ```

## Dependency relationships

- **Serving**
  - **Definition**: Represents that an element provides its functionality to another element.
  - **Role names**: → serves, ← served by
  - **Draw.io style reference (example edge style)**:
    ```text
    edgeStyle=elbowEdgeStyle;html=1;endArrow=open;elbow=vertical;endFill=0;rounded=0;
    ```
- **Access**
  - **Definition**: Represents the ability of behavior and active structure elements to observe or act upon passive structure elements.
  - **Role names**: → accesses, ← accessed by
  - **Draw.io style reference (example edge style)**:
  - **Note**: The “no arrows” variant can be useful as an internal/conceptual connector, but is **not** the canonical ArchiMate access notation (which is normally directional).
  - **No arrows**:

    ```text
    edgeStyle=elbowEdgeStyle;html=1;endArrow=none;elbow=vertical;dashed=1;startFill=0;dashPattern=1 4;rounded=0;
    ```
  - **Single arrow**:

    ```text
    edgeStyle=elbowEdgeStyle;html=1;endArrow=open;elbow=vertical;endFill=0;dashed=1;dashPattern=1 4;rounded=0;
    ```
  - **Double arrow**:

    ```text
    edgeStyle=elbowEdgeStyle;html=1;endArrow=open;elbow=vertical;endFill=0;dashed=1;startArrow=open;startFill=0;dashPattern=1 4;rounded=0;
    ```
- **Influence**
  - **Definition**: Represents that an element affects the implementation or achievement of some motivation element.
  - **Role names**: → influences, ← influenced by
  - **Draw.io style reference (example edge style)**:
    ```text
    edgeStyle=elbowEdgeStyle;html=1;endArrow=open;elbow=vertical;endFill=0;dashed=1;dashPattern=6 4;rounded=0;
    ```
- **Association**
  - **Definition**: Represents an unspecified relationship, or one that is not represented by another ArchiMate relationship.
  - **Role names**: associated with, → associated to, ← associated from
  - **4.0 note**: Use when a 3.2 relationship is no longer permitted between specific element pairs.
  - **Draw.io style reference (example edge style)**:
    ```text
    edgeStyle=elbowEdgeStyle;html=1;startArrow=none;endArrow=none;elbow=vertical;rounded=0;
    ```

## Dynamic relationships

- **Triggering**
  - **Definition**: Represents a temporal or causal relationship between elements.
  - **Role names**: → triggers, ← triggered by
  - **Draw.io style reference (example edge style)**:
    ```text
    edgeStyle=elbowEdgeStyle;html=1;endArrow=block;dashed=0;elbow=vertical;endFill=1;rounded=0;
    ```
- **Flow**
  - **Definition**: Represents transfer from one element to another.
  - **Role names**: → flows to, ← flows from
  - **Draw.io style reference (example edge style)**:
    ```text
    edgeStyle=elbowEdgeStyle;html=1;endArrow=block;dashed=1;elbow=vertical;endFill=1;dashPattern=6 4;rounded=0;
    ```

## Other relationships

- **Specialization**
  - **Definition**: Represents that an element is a particular kind of another element.
  - **Role names**: → specializes, ← specialized by
  - **4.0 note**: Primary mechanism for preserving 3.2 distinctions (e.g. `«business» Process`, `«constraint» Requirement`, `«contract» Business Object`) without separate element types.
  - **Draw.io style reference (example edge style)**:
    ```text
    endArrow=block;html=1;endFill=0;edgeStyle=elbowEdgeStyle;elbow=vertical;rounded=0;
    ```

## Relationship multiplicity (new in 4.0)

Relationships may specify **multiplicity** on either end using UML-style cardinalities (e.g. `1`, `0..1`, `1..*`, `2..*`). Document multiplicity in diagram labels or repository attributes where tooling supports it.

Common uses:

- **Assignment** `2..*` — collective behaviour (replaces Interaction elements)
- **Realization** `1..1` — mandatory implementation links
- Infrastructure and cluster modelling constraints

## Relationship connectors

- **Junction**
  - **Definition**: Used to connect relationships of the same type.
  - **Types**:
    - **(And) Junction**
      - **Draw.io style reference (example shape style)**:

        ```text
        ellipse;html=1;verticalLabelPosition=bottom;labelBackgroundColor=#ffffff;verticalAlign=top;strokeColor=#000000;fillColor=#000000;
        ```
    - **Or Junction**
      - **Draw.io style reference (example shape style)**:

        ```text
        ellipse;html=1;verticalLabelPosition=bottom;labelBackgroundColor=#ffffff;verticalAlign=top;strokeColor=#000000;fillColor=#ffffff;
        ```

## 3.2 → 4.0 relationship migration notes

| 3.2 pattern | 4.0 approach |
| ----------- | ------------ |
| Aggregation from Path to active structure | **Realization** from active structure to **Path** |
| Realization between services in different layers | **Specialization** or **Aggregation** between services |
| Relationships no longer in validity matrix | **Association**, or restructure per Appendix B |

## Related references

- Element definitions by domain: `Archimate-Common-Domain-Elements.md` and domain-specific files in this folder
- ArchiMate 4.0 Specification: `i260.pdf`
