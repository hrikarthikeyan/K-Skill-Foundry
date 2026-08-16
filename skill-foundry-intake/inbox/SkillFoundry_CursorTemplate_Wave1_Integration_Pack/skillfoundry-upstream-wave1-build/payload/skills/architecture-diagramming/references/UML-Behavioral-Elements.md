> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/UML/UML-Behavioral-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# UML Behavioral Elements (Reference)

Source: OMG UML® 2.5.1 Specification, use cases, activities, and state machines.  
Link: `https://www.omg.org/spec/UML/2.5.1/`

This document captures **behavioral element types** used in UML (Use Case, Activity, State Machine), including their **definitions** and Draw.io usage notes.

## Draw.io style notes

Use the **UML** shape library in Draw.io for Use Case, Activity, and State Machine diagrams. To capture the exact style string, insert the shape from the library, then right-click → **Edit Style**.

---

## Use case diagram elements

- **Use case**
  - **Definition**: A unit of functionality that the system provides, described from the perspective of actors. Represents a goal or scenario.
  - **Notation**: Oval (ellipse) with the use case name inside.
  - **Draw.io**: Use **Use Case** (oval) from UML library.

- **Actor**
  - **Definition**: A role played by a user or external system that interacts with the system. Can be human or system.
  - **Notation**: Stick figure, or rectangle with «actor» and name.
  - **Draw.io**: Use **Actor** (stick figure) from UML library.

- **System boundary**
  - **Definition**: Optional rectangle that groups use cases belonging to the system under discussion.
  - **Notation**: Rectangle with optional system name at top.
  - **Draw.io**: Use a rectangle and place use cases inside it.

---

## Activity diagram elements

- **Action**
  - **Definition**: A single step that executes behaviour (e.g. invoke an operation, run a script). Rounded rectangle.
  - **Notation**: Rounded rectangle with action description.
  - **Draw.io**: Use **Action** (rounded rectangle) from UML/Activity library.

- **Initial node**
  - **Definition**: Start of the flow; one per (control or object) flow.
  - **Notation**: Filled circle.
  - **Draw.io**: Use **Initial** (filled circle) from UML.

- **Final node (activity final)**
  - **Definition**: Terminates the entire activity when reached.
  - **Notation**: Circle with inner filled circle (target/bull’s-eye).
  - **Draw.io**: Use **Final** (target shape) from UML.

- **Decision / Merge**
  - **Definition**: Decision: branch on a condition. Merge: combine alternate flows.
  - **Notation**: Diamond; usually one incoming and multiple outgoing (decision) or multiple incoming and one outgoing (merge).
  - **Draw.io**: Use **Decision** diamond from UML.

- **Fork / Join**
  - **Definition**: Fork: split into concurrent flows. Join: synchronize concurrent flows.
  - **Notation**: Horizontal or vertical bar (thick line).
  - **Draw.io**: Use **Fork/Join** (bar) from UML.

- **Swimlane**
  - **Definition**: Partition of activity nodes by actor, role, or component (who/what performs the actions).
  - **Notation**: Horizontal or vertical lane with a label.
  - **Draw.io**: Use **Swimlane** or pool/lane shapes.

---

## State machine diagram elements

- **State**
  - **Definition**: A condition during the life of an object in which it satisfies a condition, performs an activity, or waits for an event.
  - **Notation**: Rounded rectangle with optional name, entry/exit actions, internal transitions.
  - **Draw.io**: Use **State** (rounded rectangle) from UML/State library.

- **Initial (pseudostate)**
  - **Definition**: Single start of the state machine; one outgoing transition, no incoming.
  - **Notation**: Filled circle.
  - **Draw.io**: Use **Initial state** (filled circle).

- **Final state**
  - **Definition**: Terminates the state machine.
  - **Notation**: Circle with inner filled circle (bull’s-eye).
  - **Draw.io**: Use **Final state** (target shape).

- **Transition**
  - **Definition**: Relationship between two states: when an event occurs (and optional guard), the object moves from source to target state and may execute an effect.
  - **Notation**: Arrow from source state to target state; label: `[event] [guard] / action`.
  - **Draw.io**: Use directed edge; label on the transition.

- **Choice (pseudostate)**
  - **Definition**: Dynamic branch based on guards; one incoming, multiple outgoing transitions with guards.
  - **Notation**: Diamond.
  - **Draw.io**: Use **Choice** diamond in state diagram library if available.
