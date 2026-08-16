> **Adapted source:** `CursorTemplateDevelopment/Development Rules&References/Architecture Diagrams/Business Architecture/Business-Motivation-Diagram.md`. SkillFoundry paths and interaction rules were normalized; methodology content was otherwise preserved where practical.

# Business Motivation Diagram

## Purpose

- Use this diagram to show **why** the organisation acts and **what** it wants to achieve: the link between **drivers** (internal or external pressures), **assessments** of their impact, **goals and outcomes** (ends), and **courses of action** (means—strategies or tactics). It supports requirements and early-stage design by making motivation, intent, and constraints explicit before handover to a Solution Architect.
- Typical uses: **business case justification**, **strategic alignment** (goals ↔ initiatives), **impact of drivers** (regulation, market, risk), **governance** (principles, requirements, constraints), **scope and prioritisation** (which goals and courses of action are in scope), and **traceability** from motivation to capability or process.
- Keep the view at **motivation and strategy level** (ArchiMate Motivation and Strategy layers): drivers, assessments, goals, outcomes, principles, requirements, constraints, and courses of action. Do not mix in application or technology elements; use separate diagrams for realisation of courses of action by capabilities or processes.

## TOGAF & ArchiMate alignment

- **TOGAF**: Aligns with the **Business Motivation Model (BMM)** and TOGAF’s emphasis on **business goals and drivers** in Phase A (Architecture Vision) and business architecture. TOGAF uses stakeholder concerns, goals, and drivers to derive requirements and scope; this diagram makes that chain explicit (driver → assessment → goal → course of action).
- **ArchiMate**: Uses **Motivation elements** (Stakeholder, Driver, Assessment, Goal, Outcome, Principle, Requirement, Constraint, Meaning, Value) and **Strategy elements** (Course of Action, Capability, Resource, Value Stream) where strategy is shown. **Influence** links drivers to assessments and assessments to goals/outcomes; **realization** links goals to courses of action and courses of action to capabilities or processes. Principles, requirements, and constraints **influence** goals or courses of action.

## OMG BMM 1.3 coverage

This diagram type covers all motivation items specified in the [OMG Business Motivation Model (BMM) 1.3](https://www.omg.org/spec/BMM/1.3/About-BMM). **Use ArchiMate elements only on the diagram;** BMM is used for coverage only. The table below shows the **primary** ArchiMate object to use for each BMM dimension (with an alternative only where the mapping is many-to-one).

| BMM 1.3 dimension | BMM elements | ArchiMate objects to use (prefer first where listed) |
|-------------------|--------------|------------------------------------------------------|
| **Ends** | Vision, Desired Result, Goal, Objective | **Goal** first (vision, ongoing goals, time-bound objectives); **Outcome** when showing only a measurable end result. Driver → Assessment → Goal/Outcome chain. |
| **Means** | Mission, Course of Action (Strategy, Tactic) | **Course of Action** only (mission = highest-level course of action; use **composition** for strategy–tactic hierarchy). **Realization** from Goal to Course of Action. |
| **Directives** | Business Policy, Business Rule | **Principle** (Business Policy). **Constraint** first (Business Rule); **Requirement** only when the rule is a stated need for a specific system. **Influence** to Goal or Course of Action. |
| **Influencers** | Influencer (internal/external) | **Driver** only. **Influence** from Driver to Assessment. |
| **Assessment** | Assessment (of an influencer) | **Assessment** only. **Influence** from Driver to Assessment, and from Assessment to Goal/Outcome or Course of Action. |
| **Stakeholder** | Stakeholder (and impact on ends/means) | **Stakeholder** only. **Influence** or **association** to Goal, Outcome, or Course of Action. |

For the full BMM → ArchiMate mapping (including when to use the alternative element), see **ArchiMate Motivation elements**: `references/Archimate-Motivation-Elements.md` (section *OMG BMM 1.3 alignment*).

## Rules for this diagram

- **ArchiMate first**: Use **ArchiMate** Motivation and Strategy layer elements only on the diagram. BMM (and other frameworks) are covered via the mapping in this document and in `Archimate-Motivation-Elements.md`—do not introduce BMM-only or framework-specific shapes.
- **Tool and location**: Create and maintain the diagram in **Draw.io**; store under `Deliverables/Diagrams/` (or the relevant solution folder) using a relative path. Reusable reference material may live under `references/`.
- **Flow of motivation**: Show a clear **cause–effect chain** where it helps: **Driver** → (influences) **Assessment** → (influences) **Goal** or **Outcome**; **Goal** → (realized by) **Course of Action**. Optionally show **Course of Action** → (realized by) **Capability** or **Business Process** to bridge to implementation; if the diagram becomes crowded, keep realisation to capability/process on a separate diagram or limit to one level.
- **Naming**: Use **consistent, outcome-oriented names** for goals (e.g. “Reduce time-to-market”, “Meet regulatory compliance”); **clear, actionable names** for courses of action (e.g. “Automate order validation”, “Centralise risk reporting”). Name drivers and assessments so their impact is understandable (e.g. “New regulation X”, “Assessment: high compliance risk”).
- **Governance elements**: Where principles, requirements, or constraints shape goals or courses of action, use **influence** from Principle/Requirement/Constraint to Goal or Course of Action. Keep the set small and documented in the legend.
- **Legend and metadata**: Include a **legend** (element and relationship meanings) and **title, version/date, owner**. Update when drivers, goals, or scope change until handover to the Solution Architect.

## Elements and relationships

- **Primary elements (Motivation layer)**
  - **Driver**: An external or internal condition that motivates the organisation to set goals and implement change. Use for regulatory, market, risk, or internal pressures.
  - **Assessment**: The result of analysing the state of affairs with respect to a driver (e.g. “High compliance risk”, “Customer satisfaction declining”). Use **influence** from Driver to Assessment.
  - **Goal**: A high-level statement of intent, direction, or desired end state. Use for strategic or initiative-level ends.
  - **Outcome**: An end result, effect, or consequence. Use for measurable or observable results that goals aim to achieve; optionally **realization** (goal **realized by** outcome) or keep outcomes as sibling ends.
  - **Stakeholder**: Role of an individual, team, or organisation with an interest in the effects of the architecture. Use **influence** (stakeholder **influences** goal) or **association** where relevant.
- **Governance elements (Motivation layer)**
  - **Principle**: A general property that applies to any system in a certain context. Use **influence** from Principle to Goal or Course of Action.
  - **Requirement**: A statement of need that applies to a specific system. Use **influence** from Requirement to Goal or Course of Action; optionally **realization** (course of action **realizes** requirement).
  - **Constraint**: A limitation on the architecture or its realisation. Use **influence** from Constraint to Goal or Course of Action.
- **Strategy elements (when showing means)**
  - **Course of Action**: An approach or plan to configure capabilities and resources to achieve a goal. Use **realization** (goal **realized by** course of action). Optionally **composition** (course of action **composed of** sub–courses of action).
  - **Capability** (Strategy layer): Ability that an active structure element possesses. Use **realization** (course of action **realized by** capability) when linking strategy to ability without going to process level.
- **Optional elements**
  - **Value**: Relative worth, utility, or importance of a concept; **influence** or **association** to goals/outcomes where useful.
  - **Meaning**: Knowledge or expertise present in, or interpretation of, a concept; use where definitions or context matter.
- **Recommended relationships**
  - **Influence** (driver **influences** assessment; assessment **influences** goal/outcome; principle/requirement/constraint **influences** goal or course of action): cause–effect and governance.
  - **Realization** (goal **realized by** course of action; course of action **realized by** capability or business process; course of action **realizes** requirement): ends–means and implementation.
  - **Association** (e.g. stakeholder **associated with** goal): where a simple link is sufficient.
  - **Composition** (goal **composed of** sub-goals; course of action **composed of** sub–courses of action): decomposition only.
- Use only **valid ArchiMate relationships**; label influence or realisation where the direction or meaning is not obvious.

## Should include

- **Title, version/date, owner** in an annotation or corner.
- **Legend** (element and relationship meanings).
- **At least one of**: Driver → Assessment → Goal/Outcome chain, or Goal → Course of Action, or governance (Principle/Requirement/Constraint influencing goals or courses of action).
- **Goals** (and optionally **Outcomes**) with consistent outcome-oriented names.
- **Courses of Action** where means are in scope, with **realization** from goals.
- **Optional**: **Stakeholders** influencing goals; **Capability** (or **Business Process**) realising courses of action; **Principles**, **Requirements**, **Constraints** influencing goals or courses of action.

## Out of scope

- Do not include application or technology components; use Solution Architecture or Application diagrams for system realisation. Detailed process or value-stream flow belongs in Value Stream Map or Business Process/Capability Map.

## Example diagram

- **Data Platform Implementation (example):** [Data-Platform-Motivation-Example.drawio](Example%20Drawings/Data-Platform-Motivation-Example.drawio) — Driver → Assessment → Goal → Course of Action / Outcome, with Principle and Stakeholder; use as a template and copy to `Deliverables/Diagrams/` for a specific solution. All Business Architecture examples (Data Platform topic): [Example Drawings](Example%20Drawings/README.md).

## Links and references

- **OMG BMM 1.3** (Business Motivation Model—Ends, Means, Directives, Influencers, Assessment): <https://www.omg.org/spec/BMM/1.3/About-BMM>
- **ArchiMate Motivation elements** (Driver, Assessment, Goal, Outcome, Principle, Requirement, Constraint, Stakeholder, Value, Meaning): `references/Archimate-Motivation-Elements.md`
- **ArchiMate Strategy elements** (Course of Action, Capability, Resource): `references/Archimate-Strategy-Elements.md`
- **ArchiMate relationships and connectors** (Influence, Realization, Association, Composition): `references/Archimate-Relationships-and-Connectors.md`
- **General architecture diagram rules**: `references/Archimate-Rules-for-Solution-Architecture-Diagrams.md`
- **Architecture Diagramming rules** (purpose, reference index): `references/drawio-governance.md`
- **Draw.io**: Use ArchiMate 3 Motivation and Strategy layer shapes; keep style consistent with the motivation and strategy layers.
