> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/UML/UML-Interaction-Diagrams.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# UML Interaction Diagrams (Reference)

Source: OMG UML® 2.5.1 Specification, Interactions.  
Link: `https://www.omg.org/spec/UML/2.5.1/`

This document captures **interaction diagram** concepts: Sequence and Communication diagrams, including **lifelines**, **messages**, and **fragments**.

## Draw.io style notes

Use the **UML** or **Sequence** shape library in Draw.io for lifelines, messages, and combined fragments. Insert the shape, then right-click → **Edit Style** to capture or adjust the style string.

---

## Sequence diagram elements

- **Lifeline**
  - **Definition**: Represents an individual participant in the interaction over time. Usually an instance of a class, component, or actor.
  - **Notation**: Vertical dashed line below a head (rectangle with name/type). Head shows name and optionally type (`name : Type`).
  - **Draw.io**: Use **Lifeline** from UML/Sequence library (rectangle head + vertical line).

- **Message**
  - **Definition**: Communication between lifelines: call, signal, create, destroy, or reply. Can be synchronous (solid arrow, block) or asynchronous (open arrow).
  - **Notation**: Arrow from sender to receiver lifeline. Label: message name and optional arguments. Return: dashed open arrow with return value.
  - **Draw.io**: Use **Message** (solid or open arrow); **Return** (dashed arrow). Style examples:
    - Synchronous call: solid line, filled arrowhead.
    - Asynchronous: solid line, open arrowhead.
    - Return: dashed line, open arrowhead.

- **Activation (execution specification)**
  - **Definition**: Period when the lifeline is performing an action or waiting for a return. Shown as thin rectangle on the lifeline.
  - **Notation**: Narrow rectangle overlaying the lifeline.
  - **Draw.io**: Use **Activation** bar on the lifeline where supported.

- **Combined fragment**
  - **Definition**: Expression of control or iteration: alt/opt, loop, par, ref, etc.
  - **Notation**: Rectangle with operator in a corner (e.g. `alt`, `loop`, `opt`, `par`) and one or more regions (separated by dashed horizontal lines for `alt`).
  - **Draw.io**: Use **Fragment** (frame with operator label) from UML/Sequence library.

- **Common operators**
  - **alt**: Alternative (if/else); one region is chosen.
  - **opt**: Optional; one region may execute.
  - **loop**: Iteration; region executes multiple times (with optional bounds).
  - **par**: Parallel; regions run concurrently.
  - **ref**: Reference to another interaction (e.g. another Sequence diagram).

---

## Communication diagram elements

- **Object / instance**
  - **Definition**: Participant in the interaction; same concept as lifeline but shown as an object symbol with links to others.
  - **Notation**: Rectangle with optional name and type; links (lines) to other objects.

- **Link**
  - **Definition**: Connector between two objects over which messages can be sent.
  - **Notation**: Solid line between two object rectangles.

- **Message**
  - **Definition**: Same as in Sequence diagrams, but shown as a labeled arrow along a link. Order is indicated by sequence numbers (e.g. 1, 2, 2.1).
  - **Notation**: Arrow on link with sequence number and message name (e.g. `1: request()`, `2.1: validate()`).
