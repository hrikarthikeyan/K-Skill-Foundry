> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/UML/UML-Rules-for-Solution-Diagrams.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# UML Rules for Solution Diagrams

These rules define how UML-style solution and design diagrams must be created and maintained for this solution.

## 1. General Principles

- Use **UML 2.x diagram types** (Class, Sequence, Use Case, Activity, Component, Deployment, State Machine, etc.) where they add clarity and match the stakeholder question.
- Create and maintain solution/design diagrams in **Draw.io** and store them under the project using **relative paths** (e.g. `Documentation`, `Outputs`, or as specified in the project).
- Each diagram must have a **title**, **version/date**, and **owner** noted in an annotation or legend.

## 2. Diagram Types and Viewpoints

- Choose the **right diagram type** for the question: structure (Class, Component, Deployment), behaviour (Use Case, Activity, State Machine), or interaction (Sequence, Communication).
- Avoid mixing unrelated concerns on one diagram; use **separate diagrams** for structure vs. behaviour vs. interaction.
- Clearly indicate diagram type and scope (e.g. "Class diagram – domain model", "Sequence – submit workflow").

## 3. Elements and Relationships

- Use **consistent UML notation** for each diagram type (correct shapes for classes, lifelines, use cases, etc.).
- Use **valid relationships** for the diagram type (e.g. association, dependency, generalization in Class diagrams; messages in Sequence diagrams).
- Label relationships and messages where the meaning is not obvious from context.

## 4. Naming and Clarity

- Name classes, components, use cases, and lifelines with clear, stable names that match implementation or domain language where possible.
- Prefer **orthogonal routing** and spacing; avoid unnecessary line crossings and overlaps.
- Keep diagrams readable: when in doubt, split into multiple diagrams or use packages/ Swimlanes.

## 5. Versioning and Governance

- Maintain a simple **version history** in the diagram legend or in associated documentation.
- Keep diagrams **up to date** for each development interval when the design or behaviour changes.
- Archive superseded diagrams in an `Archive` folder, mirroring the active folder structure.
