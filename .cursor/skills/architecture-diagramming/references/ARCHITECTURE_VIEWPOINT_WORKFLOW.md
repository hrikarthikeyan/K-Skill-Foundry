# SkillFoundry Architecture Viewpoint-First Workflow

**Status:** Proposed governed baseline
**Applies to:** architecture diagram creation, major redesign, and audience-specific derivative views

## 1. Core rule

Do not start in Draw.io.

Architecture communication starts with the viewer, their concern, and the decision or understanding the artifact must support. The required sequence is:

`stakeholder -> concern -> purpose -> time/familiarity -> viewpoint contract -> text-first candidates -> consultant selection -> notation/model -> Draw.io -> semantic/factual/audience review -> governed release`

A diagram that is semantically correct but wrong for the intended viewer is not a successful architecture communication artifact.

## 2. Recover context before asking questions

Before interviewing the consultant, inspect the active project/context for information already known about the audience, meeting, customer, requested output, architecture state, scope, and available explanation time.

- Do not ask questions already answered by trusted project context.
- Do not infer a named stakeholder's concerns solely from their job title.
- If important information is uncertain, ask the smallest focused set of questions needed to choose a materially different view.
- If the user explicitly requests fast mode, state the proposed defaults, ask for one confirmation, and proceed. Do not silently choose a viewpoint.

## 3. Mandatory consultant viewpoint interview

Ask the following as one compact interview when the answers are not already known.

1. **Primary viewer / Prepared for:** Who is the main person/role that must understand this? Who are important secondary viewers, and what should the visible `Prepared for` field say (customer, viewer, company, or audience group)?
2. **View identity / required outcome:** Is there a preferred short view name? After seeing it, what must the viewer be able to **understand, decide, approve, compare, or design**? Reduce this to one primary question/decision.
3. **Audience depth:** Is the audience primarily `BUSINESS`, `MIXED`, `TECHNICAL`, or `DEEP_TECHNICAL`?
4. **Notation familiarity:** `NONE`, `BASIC`, or fluent in a named notation such as `ARCHIMATE`, `C4`, `UML`, `BPMN`, or another agreed notation?
5. **Consumption time:** How much time is realistically available: `1-3 min`, `5-10 min`, `15-30+ min/workshop`, or `SELF_SERVICE` without a presenter?
6. **Architecture state and scope:** Is the view `CURRENT`, `TARGET`, `TRANSITION`, `OPTIONS`, or `REFERENCE/CONCEPTUAL`? What is explicitly in scope and out of scope?
7. **Concerns that matter:** Which matter to this viewer: business/value/process, application/integration, data/information, security/trust/privacy, platform/deployment/operations, roadmap/governance, or another concern?
8. **Quality drivers when relevant:** For a deciding/designing technical view, which 3-5 qualities drive the architecture, for example security, interoperability, availability, performance, maintainability, operability, extensibility, cost, compliance, or data residency?
9. **Publication intent:** `INTERNAL`, `CUSTOMER_FACING`, or `BOTH`? Are there confidentiality or disclosure constraints?

Do not turn the interview into a long questionnaire when only one or two answers are missing.

## 4. Create and confirm a Viewpoint Contract

Before visual modeling, synthesize the interview into a short **Viewpoint Contract** using `VIEWPOINT_CONTRACT_TEMPLATE.md`.

Mandatory fields:

- Viewpoint name / working ID
- Visible `View` name for the diagram control block
- `Prepared for` customer/viewer/company/audience
- Primary viewer role and secondary viewers
- Stakeholder concern(s)
- Purpose: `INFORM`, `DECIDE`, or `DESIGN`
- Primary question / decision
- Audience depth
- Notation familiarity
- Available explanation / consumption time
- Architecture state
- Scope and explicit exclusions
- Must-show concepts / must-omit or defer details
- Decision-driving quality attributes when applicable
- Publication intent / disclosure constraints
- Candidate notation / representation
- Evidence sources and assumptions
- Selected detail profile after draft review
- Related views / superseded views when known

Ask the consultant to correct the contract if any assumption would materially change the view.

## 5. Generate text-first architecture candidates before Draw.io

By default create three low-cost candidates from the **same evidence and architecture facts**. They are alternative view designs, not independent inventions.

### LIGHT profile

Best for rapid informing, senior stakeholders, mixed audiences, or 1-3 minute explanation.

SkillFoundry heuristic:
- roughly 8-12 primary concepts;
- 1-2 dominant relationship types;
- emphasize purpose, value, major boundaries, key actors/systems, and the single message;
- omit implementation detail unless essential to the decision.

### MEDIUM profile

Best for solution/enterprise architecture discussion, mixed business-technical audiences, or 5-10 minute explanation.

SkillFoundry heuristic:
- roughly 12-20 primary concepts;
- usually 2-3 element/relationship families;
- show cross-layer dependencies, key integrations, data/trust boundaries, and major responsibilities relevant to the concern;
- enough detail to test architectural coherence without becoming an implementation drawing.

### DETAILED profile

Best for designing, technical review, security/operations review, or 15-30+ minute working sessions.

SkillFoundry heuristic:
- roughly 20-35 primary concepts in one view;
- include protocols, interfaces, deployment/data/security/runtime details only when relevant to the chosen concern;
- when the view approaches 40 concepts or carries multiple distinct questions, split it into linked detail views rather than shrinking labels.

These counts are SkillFoundry communication heuristics, not ArchiMate metamodel rules.

## 6. Required format for each text candidate

Before any Draw.io file is produced, show each candidate in simple text with:

1. **One-sentence takeaway** - what the viewer should remember.
2. **Why this fits the audience/time**.
3. **Text/ASCII skeleton** - layout and major relationships.
4. **Element inventory** - the concepts that will appear.
5. **Relationship inventory** - the important connections and their meaning.
6. **Boundaries/state** - trust, ownership, current/target, or scope boundaries that must be explicit.
7. **Assumptions/open questions**.
8. **Deliberately omitted detail** - what is deferred to another view.
9. **Estimated explanation time**.
10. **Recommended notation** - ArchiMate, C4, UML, BPMN, data-flow/business/custom, or hybrid/informed, with rationale.

The consultant may select one candidate, request a merge, or ask for a different emphasis. Only the validated/selected candidate proceeds to Draw.io unless the user explicitly asks to visualize multiple variants.

When the selected visual uses numbered sequencing, reserve space in the composition **before** routing connectors for a `HOW TO READ` instruction. The guide must make the diagram self-explanatory to a minimally trained viewer: where to start, how to follow `1 → N`, what the numbers mean, what they do **not** mean, and where formal notation/relationship semantics are explained. Plan routing corridors at the text-prototype/layout stage so lines never need to cross labels later.

## 7. View, model, and version are different things

Do not use version numbers to represent audience zoom levels.

- **Architecture/model facts** are the underlying knowledge about the system or enterprise.
- A **view** is a selected representation of those facts for a concern/audience.
- `LIGHT`, `MEDIUM`, and `DETAILED` candidates are view variants or candidate viewpoints, not `V0.01`, `V0.02`, `V0.03` of one artifact.
- A **version** is a revision of the same logical view.
- A new audience, concern, scope, or abstraction level may justify a new view identity even when it reuses the same architecture facts.

Longer-term SkillFoundry maturity should maintain a stable model/view lineage (`model_id`, `view_id`, related/superseded view references) so executive and engineering views do not become disconnected truths. Until that capability is implemented, record related-view lineage in the Viewpoint Contract and artifact notes rather than fabricating IDs.

## 8. Representation selection - do not force ArchiMate

Choose notation after the viewpoint contract, not before it.

- **ArchiMate:** coherent enterprise/cross-layer business-application-technology-strategy relationships and architecture-level decisions.
- **C4:** software system/container/component context and technical zoom where that vocabulary is clearer to the audience.
- **UML:** software/domain design detail when UML semantics add value.
- **BPMN:** process behavior/orchestration where process semantics are the concern.
- **Data-flow / information view:** information movement, ownership, classification, trust or residency concerns.
- **Business/custom context view:** executive or mixed audience where formal notation would reduce comprehension.

A non-standard or simplified representation is acceptable when intentionally declared and its legend makes the semantics clear. Do not claim strict standard conformance unless it is actually enforced.

## 9. Starting audience heuristics - never stereotypes

Use this only to seed a proposal; confirm with the consultant.

| Audience | Typical purpose | Starting detail | Usually emphasize |
|---|---|---|---|
| Executive / sponsor | INFORM / DECIDE | LIGHT | outcomes, scope, ownership, risks, choices, major dependencies |
| Business/process owner | INFORM / DECIDE | LIGHT-MEDIUM | capabilities, process, information, value, responsibilities |
| Solution / enterprise architect | DECIDE / DESIGN | MEDIUM | cross-layer coherence, integrations, data, boundaries, constraints |
| Engineering / platform | DESIGN | MEDIUM-DETAILED | components, interfaces, runtime, protocols, error/operational concerns |
| Security / privacy | DECIDE / DESIGN | MEDIUM-DETAILED | identity, data flows, trust zones, controls, residency, sensitive paths |
| Operations / SRE | DESIGN | DETAILED | deployment, runtime topology, observability, availability, recovery |
| Mixed customer workshop | INFORM -> DECIDE | LIGHT then MEDIUM | common language first, drill-down only where discussion requires it |

Job title never overrides the actual interview answers.

## 10. Review must be separated into three questions

A single `Reviewed by` field is provenance, not proof that every type of review occurred.

1. **Architecture/notation review:** Are element types, relationships, abstraction and stated standard/conventions correct?
2. **Factual/domain validation:** Are customer systems, responsibilities, flows, current/target facts and assumptions accurate? This may require the consultant/customer SME.
3. **Governance/release approval:** Is the artifact approved for the intended use and publication? This follows existing SkillFoundry authority/promotion rules.

Record the applicable review type in the review evidence/notes. Do not let a semantic validator impersonate factual validation or approval.

## 11. Audience acceptance test

Before release, ask:

> Can the intended viewer, in the available time and without the architect translating every symbol, identify the main question, understand the answer, distinguish facts from assumptions/current from target, and know what decision or action follows?

If not, the view fails audience fit even if the XML and ArchiMate semantics are valid.

For important/customer-facing artifacts, use a short peer walkthrough or critique with someone representative of the target audience when practical.

## 12. Lifecycle and maintenance

- Record architecture state and artifact status separately: for example `TARGET` architecture inside a `DRAFT` artifact.
- Record an `evidence as of` date when freshness matters; do not treat the file creation/review date as evidence freshness.
- Keep decision/rationale references for architecturally significant choices; do not overload the diagram with full ADR text.
- Mark replaced views `SUPERSEDED` and identify the replacement rather than silently deleting historical context.
- Revisit the Viewpoint Contract when the audience, primary concern, scope, architecture state, or available presentation time changes materially.
- Preserve customer-facing terminology and define acronyms; internal implementation names should not leak into a customer view unless they help the audience.

## 13. Fast mode

When the consultant explicitly needs a diagram immediately:

1. Recover known context.
2. Present a one-paragraph proposed Viewpoint Contract with defaults.
3. Produce one **recommended** text candidate plus one short alternative rather than all three full candidates.
4. Ask for a single confirmation.
5. Then create Draw.io and run the normal assurance gates.

Fast mode reduces ceremony, not truth, audience fit, metadata, or governance requirements.
