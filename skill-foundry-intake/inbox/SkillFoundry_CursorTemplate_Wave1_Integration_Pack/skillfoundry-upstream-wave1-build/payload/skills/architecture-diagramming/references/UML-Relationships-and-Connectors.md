> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/UML/UML-Relationships-and-Connectors.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# UML Relationships and Connectors (Reference)

Source: OMG UML® 2.5.1 Specification, relationships between classifiers and between instances.  
Link: `https://www.omg.org/spec/UML/2.5.1/`

This document captures **relationship types** used in UML diagrams, their **definitions**, and Draw.io style notes.

## Draw.io style notes

Use **code formatting** (e.g. fenced code blocks) for any style strings so they remain copy/paste safe. Arrow and line styles in Draw.io depend on the UML library; the descriptions below focus on **notation** and **meaning**.

---

## Class diagram relationships

- **Association**
  - **Definition**: Structural relationship between classifiers (e.g. classes); instances of one can be linked to instances of the other. Can have multiplicity, role names, and navigability.
  - **Notation**: Solid line between classes. Optional arrow for navigability; multiplicity at ends (e.g. `1`, `*`, `0..1`).
  - **Draw.io**: Solid line; set start/end arrows and multiplicity labels as needed.

- **Aggregation**
  - **Definition**: Special association meaning "whole–part" where the part can exist without the whole (shared aggregation).
  - **Notation**: Solid line with an **unfilled diamond** on the whole (aggregate) side.
  - **Draw.io**: `startArrow=diamondThin;startFill=0;` (or use UML Aggregation connector).

- **Composition**
  - **Definition**: Strong whole–part: the part belongs to exactly one whole and is often created/destroyed with it.
  - **Notation**: Solid line with a **filled diamond** on the whole (composite) side.
  - **Draw.io**: `startArrow=diamondThin;startFill=1;` (or use UML Composition connector).

- **Dependency**
  - **Definition**: One element uses or depends on another (e.g. uses a type, invokes an operation). Weaker than association.
  - **Notation**: **Dashed arrow** from dependent to used element. Stereotype optional (e.g. «use», «create»).
  - **Draw.io**: Dashed line with open or block arrow: `dashed=1;endArrow=open;` or `endArrow=block;`.

- **Generalization**
  - **Definition**: Specialization: the subclass inherits from the superclass.
  - **Notation**: Solid line with **hollow triangle** on the superclass side.
  - **Draw.io**: Solid line, arrow style with triangle: `endArrow=block;endFill=0;` (triangle) or use UML Generalization connector.

- **Realization**
  - **Definition**: A classifier (e.g. class, component) realizes a contract (e.g. interface): it provides the operations specified by the contract.
  - **Notation**: **Dashed line** with hollow triangle on the interface side.
  - **Draw.io**: Dashed line with triangle: `dashed=1;endArrow=block;endFill=0;`.

---

## Use case diagram relationships

- **Association (actor–use case)**
  - **Definition**: Links an actor to a use case (the actor participates in the use case).
  - **Notation**: Solid line between actor and use case.

- **Include**
  - **Definition**: The including use case always includes the behaviour of the included use case.
  - **Notation**: Dashed arrow from including to included use case, stereotyped «include».

- **Extend**
  - **Definition**: The extending use case optionally extends the extended use case at extension points.
  - **Notation**: Dashed arrow from extending to extended use case, stereotyped «extend»; optional extension point listed.

---

## Activity and state machine

- **Control flow**
  - **Definition**: Flow of control from one node to the next in an activity.
  - **Notation**: Solid arrow between actions/nodes.

- **Object flow**
  - **Definition**: Flow of an object (data or artifact) between actions.
  - **Notation**: Dashed or solid arrow; optional object type on the arrow or on a pin.

- **Transition (state machine)**
  - **Definition**: Change from one state to another triggered by an event (with optional guard and effect).
  - **Notation**: Solid arrow from source state to target state; label: `[event] [guard] / action`.

---

## Sequence diagram

- **Message**
  - **Definition**: Directed communication from one lifeline to another (call, signal, etc.).
  - **Notation**: Arrow between lifelines; synchronous (filled arrow), asynchronous (open arrow), return (dashed open arrow).
