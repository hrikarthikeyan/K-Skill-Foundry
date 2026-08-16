> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/UML/UML-Structural-Elements.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# UML Structural Elements (Reference)

Source: OMG UML® 2.5.1 Specification, structural classifiers and related concepts.  
Link: `https://www.omg.org/spec/UML/2.5.1/`

This document captures **structural element types** used in UML (Class, Component, Deployment, Package, etc.), including their **definitions** and Draw.io usage notes.

## Draw.io style notes

Draw.io includes UML shapes (e.g. `mxgraph.uml` or similar). To get the exact style string for a shape, insert it from the UML library, then right-click → **Edit Style** and copy the style. The references below describe the **notation**; actual style keys may depend on your Draw.io version.

---

## Class diagram elements

- **Class**
  - **Definition**: Describes a set of objects that share the same attributes, operations, and relationships. Shown as a rectangle with optional compartments: name, attributes, operations.
  - **Notation**: Rectangle with optional horizontal dividers for name, attributes, operations.
  - **Draw.io**: Use the **Class** shape from the UML library (three compartments by default).

- **Interface**
  - **Definition**: A contract: a set of operations (and optionally receptions) that a classifier realizes. No attributes; often shown with «interface».
  - **Notation**: Class-like rectangle, often with «interface» above the name; or circle (lollipop).
  - **Draw.io**: Use **Interface** shape or a Class shape stereotyped «interface».

- **Enumeration**
  - **Definition**: A data type whose values are a fixed set of literals.
  - **Notation**: Rectangle with «enumeration» and a list of literals.
  - **Draw.io**: Use **Enumeration** from UML library if available.

- **Package**
  - **Definition**: A namespace for grouping model elements; can contain classes, diagrams, other packages.
  - **Notation**: Rectangle with a tab (folder-like) and package name in the tab or body.
  - **Draw.io**: Use **Package** shape from UML library.

---

## Component diagram elements

- **Component**
  - **Definition**: A modular part of the system that encapsulates its contents and exposes its behaviour through one or more interfaces.
  - **Notation**: Rectangle with «component» and optional interface symbols (provided/required).
  - **Draw.io**: Use **Component** shape from UML library.

- **Artifact**
  - **Definition**: A physical piece of information used or produced by the system (e.g. file, script, executable).
  - **Notation**: Rectangle with «artifact» and document icon.
  - **Draw.io**: Use **Artifact** or document-style shape if available.

---

## Deployment diagram elements

- **Node**
  - **Definition**: A computational resource (e.g. device, execution environment) that can host artifacts.
  - **Notation**: 3D box (cuboid) or stereotyped «device» / «executionEnvironment».
  - **Draw.io**: Use **Node** or **Device** from UML/Deployment library.

- **Deployment**
  - **Definition**: The allocation of an artifact to a node for execution.
  - **Notation**: Dependency (dashed arrow) from artifact to node, stereotyped «deploy».
  - **Draw.io**: Dashed arrow with label «deploy».

---

## Object diagram elements

- **Object (instance)**
  - **Definition**: A concrete instance of a class at a point in time; has a name and optional attribute values.
  - **Notation**: Rectangle with name underlined (e.g. `objectName : ClassName`) and optional attribute slots.
  - **Draw.io**: Use **Object** shape or Class shape with underlined name and instance values.
