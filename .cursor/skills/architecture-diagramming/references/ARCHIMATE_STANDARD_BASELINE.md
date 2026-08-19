# ArchiMate Standard Baseline — SkillFoundry

**Status:** Governed baseline  
**Authority:** The Open Group  
**Approved version:** ArchiMate 3.2  
**Verified:** 19 August 2026  
**Machine-readable lock:** `standards-lock.json`

## Purpose

This file is the canonical ArchiMate baseline for SkillFoundry architecture-diagram creation and review. It exists so an imported repository, generated reference, model answer, or future-looking draft cannot silently change the standard used by the architecture skill.

As of the verification date, The Open Group's public ArchiMate licensing and certification pages identify **ArchiMate 3.2** as the current specification. Upstream material claiming **ArchiMate 4.0**, **C260**, or **i260.pdf** is therefore **unverified and not approved for governed use** until authoritative evidence is independently verified and an owner-approved baseline change is recorded.

## Conformance modes

Every ArchiMate-based diagram must declare one mode in its metadata:

- **STRICT — ArchiMate 3.2:** only ArchiMate elements/relationships and documented viewpoint conventions; non-standard notation is not allowed unless explicitly documented as an allowed viewpoint convention.
- **INFORMED — ArchiMate 3.2-informed:** ArchiMate semantics are used for typed elements and named ArchiMate relationships, while presentation groupings, trust boundaries, sequence numbers, or explanatory arrows may be custom. Every custom notation must be declared in the legend.
- **CUSTOM:** no claim of ArchiMate conformance. ArchiMate shapes/stereotypes must not be used in a way that implies formal semantics.

Use **INFORMED** for stakeholder/executive views when strict notation would make the story harder to understand. Use **STRICT** when the artifact will be treated as an architecture model rather than a communication view.

## Core element rules used by SkillFoundry

These rules are intentionally concise. They do not reproduce the full specification.

### Active structure

- **Business Actor** — an organizational entity/person capable of behavior. Use for roles such as a consultant only when the view is about the actor itself; use Business Role when the responsibility is the point of the model.
- **Application Component** — an encapsulated application/software component. Use for Cursor, Claude Code, GitHub Copilot, ChatGPT/Microsoft 365 Copilot, or other software products when the product/system is what the box represents.
- **Application Interface** — a point of access through which application services are exposed. Do **not** use it as a synonym for an application/tool/product. Typical examples are an API, endpoint, UI/channel, or other access point.

### Behavior

- **Application Function / Application Process** — internal application behavior. Active structure is assigned to internal behavior; nesting may be used as a presentation shorthand when the viewpoint convention says so.
- **Application Service** — externally exposed application behavior meaningful to a consumer. Internal function/process may realize a service. A list of documents, presentations, diagrams, or other work products is **not** itself an Application Service.

### Passive structure and results

- **Data Object** — logical data structured for automated processing. Use Access to show read/write interaction with behavior or active structure.
- **Artifact** — a physical/deployable/file-level realization when implementation detail is needed.
- **Outcome** — an end result in the motivation domain. Do not use Outcome to mean a file or generated artifact.
- **Deliverable** — an implementation/migration result. Do not use it as a generic synonym for every consulting work product unless that is the intended implementation/migration semantics.

### Composite/presentation concepts

- **Grouping** — collects concepts that belong together for a chosen reason. Grouping is not runtime behavior. Do not use Flow, Triggering, Serving, Access, or Realization from a Grouping as though the Grouping executes something.
- **Location** — place/position. Use only when place or deployment geography matters.

## Relationship rules

Use a relationship only when both the meaning and direction are correct:

- **Assignment** — active structure performs/is responsible for behavior.
- **Realization** — a more concrete element realizes a more abstract one; common pattern: internal behavior realizes an exposed service.
- **Serving** — provider functionality serves a consumer. Direction is provider → consumer.
- **Access** — active structure or behavior reads/writes passive structure. Direction is from the actor/behavior to the passive object; use the visual read/write convention deliberately.
- **Triggering** — temporal/causal precedence or invocation.
- **Flow** — transfer/exchange between compatible active-structure/behavior concepts. Do not use passive data objects or Groupings as if they execute a flow.
- **Association** — deliberately weak/unspecified relation. Prefer a more precise relation when the semantics are known.
- **Composition / Aggregation / Specialization / Influence** — use only with the meaning defined by ArchiMate 3.2 and a valid source/target pair.

## Viewpoint and communication rules

An architecture view must state: audience/stakeholder, concern or question answered, level of detail, conformance mode, and scope. A custom viewpoint is acceptable; do not label a custom viewpoint as a named standard viewpoint unless it actually follows that viewpoint's conventions.

For non-specialist readers:

- target about **20 primary concepts**; treat **40 as a hard readability ceiling** unless there is a documented reason;
- prefer 2–3 element types and 2–3 relationship types in one executive view;
- use nesting/whitespace to reduce connector noise where semantics remain clear;
- always include a legend, title, date/version/status, and readable relationship labels;
- color may support communication but must not be the only carrier of meaning.

## Standards change rule

A standards-version change is a SkillFoundry **governance + behavior** change and at least **R3** because it can invalidate diagrams, reviews, and generated advice. It requires:

1. authoritative-source verification;
2. provenance record and contradiction check;
3. impact assessment against references, stencils, validators, review procedures, examples, and existing diagrams;
4. regression tests;
5. owner approval before becoming the governed default.

Until all five are complete, the previous approved standard remains authoritative.
