> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/UML/UML-Diagram-Types-and-Viewpoints.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# UML Diagram Types and Viewpoints (Reference)

Source: OMG UML® 2.5.1 Specification and common usage.  
Link: `https://www.omg.org/spec/UML/2.5.1/`

This document summarizes **UML diagram types** and when to use them. Use it to choose the right diagram for the stakeholder question.

## Draw.io and UML

Draw.io/diagrams.net provides built-in **UML** shapes (e.g. under *Arrange → Insert → Advanced → UML* or the UML shape library). Use these for consistent notation. If a style does not render as expected, insert the shape from the library, then right-click → **Edit Style** to capture the correct style string.

---

## Structural diagrams

- **Class diagram**
  - **Purpose**: Static structure of the system: classes, interfaces, attributes, operations, and relationships (association, dependency, generalization, realization).
  - **Typical use**: Domain model, API contracts, data model, design overview.
  - **Viewpoint**: "What types exist and how do they relate?"

- **Object diagram**
  - **Purpose**: Snapshot of instances and their links at a point in time.
  - **Typical use**: Example configurations, test scenarios, illustrating a Class diagram.
  - **Viewpoint**: "What do concrete objects and links look like?"

- **Component diagram**
  - **Purpose**: Logical or physical components, their interfaces, and dependencies.
  - **Typical use**: Module/package structure, deployment units, integration boundaries.
  - **Viewpoint**: "What are the main building blocks and how do they connect?"

- **Deployment diagram**
  - **Purpose**: Artifacts and nodes (hardware, run-time environments) and where artifacts are deployed.
  - **Typical use**: Infrastructure, run-time topology, DevOps view.
  - **Viewpoint**: "Where does what run?"

- **Package diagram**
  - **Purpose**: Organization of model elements into packages and package dependencies.
  - **Typical use**: Namespace structure, layering, high-level grouping.
  - **Viewpoint**: "How is the model organized?"

---

## Behavioral diagrams

- **Use case diagram**
  - **Purpose**: Actors, use cases, and relationships (include, extend, association).
  - **Typical use**: Functional scope, user–system interactions, requirements overview.
  - **Viewpoint**: "Who does what with the system?"

- **Activity diagram**
  - **Purpose**: Workflows, processes: actions, control flow, object flow, swimlanes.
  - **Typical use**: Business or system processes, algorithms, parallel flows.
  - **Viewpoint**: "What are the steps and who does what?"

- **State machine diagram**
  - **Purpose**: States, transitions, events, and actions for a classifier (e.g. an object or component).
  - **Typical use**: Lifecycle of an entity, protocol behaviour, UI or workflow states.
  - **Viewpoint**: "What states can this thing be in, and what causes changes?"

---

## Interaction diagrams

- **Sequence diagram**
  - **Purpose**: Lifelines and messages over time; focus on order of interactions.
  - **Typical use**: API flows, request–response, collaboration between objects or services.
  - **Viewpoint**: "In what order do these things interact?"

- **Communication diagram** (formerly collaboration diagram)
  - **Purpose**: Objects and links with numbered messages; structure and interaction combined.
  - **Typical use**: Alternative to Sequence when structure is as important as order.
  - **Viewpoint**: "Who talks to whom, and in what order?"

- **Timing diagram**
  - **Purpose**: State or value changes of one or more elements along a time axis.
  - **Typical use**: Real-time or hardware-oriented behaviour.
  - **Viewpoint**: "When do states or values change over time?"

- **Interaction overview diagram**
  - **Purpose**: High-level flow combining references to other interaction diagrams (e.g. Sequence or Activity fragments).
  - **Typical use**: Overview of interaction flows and decision points.
  - **Viewpoint**: "How do the main interaction scenarios fit together?"
