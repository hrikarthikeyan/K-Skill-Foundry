---
name: architecture-diagramming
description: Creates and updates governed Draw.io architecture diagrams from customer evidence and consulting context, and reviews existing architecture diagrams against standards. Use for stakeholder maps, business motivation/value streams/capability maps/organization/service/use-case/object views; logical data models, data flows/lifecycle/storage/glossaries; ArchiMate application/technology/cross-layer/migration views; UML class/sequence/use case/activity/component/state diagrams; and approved BIM or Datum reference patterns. Trigger when the user asks to create, draw, update, choose, review, critique, or QA an architecture visual. Do not use for BPMN process maps, architecture reasoning without a requested artifact, presentation slides, or general customer discovery.
---

# Architecture Diagramming

## Purpose

Create a useful architecture visual without making the consultant operate the diagramming machinery. Treat the diagram as a representation of evidence and design thinking, not as a substitute for architecture reasoning.

## Boundaries

- Use **process-mapping** for BPMN 2.0 process maps, detailed workflow handoffs, gateways, events, pools, or lanes.
- Use **AI-Native Lead Consultant** when the user needs architecture reasoning, solution strategy, capability design, or recommendations but has not asked for a diagram artifact.
- Use **Customer Context Intelligence** when the main task is evidence governance, discovery, customer context, current-state evidence, or opportunity reframing.
- Use **Brand Presentation** when the requested artifact is a PowerPoint. A diagram created here may later be used as presentation input.

## Operating principles

1. Read available project evidence and context before inventing diagram content.
2. Distinguish source-backed elements from assumptions. Do not silently add customer facts, systems, flows, owners, or relationships.
3. Infer the best diagram family and type when confidence is high. State the choice briefly and proceed.
4. Ask one focused question only when ambiguity would materially change the diagram.
5. Keep central reference material inside the skill. Do not copy methodology/reference files into a customer project.
6. Create or update **Draw.io (`.drawio`)** XML directly. Do not generate diagrams through a code-generation script.
7. Follow `.cursor/rules/artifact-output.mdc`. For a normal final diagram with an active project, resolve the destination with:

```bash
./scripts/artifact-output resolve diagram -f "<filename>.drawio"
```

If there is no active project, do not guess a customer location; ask the user to open/create a project or choose an explicit output path.

## Workflow

### 1. Understand the requested outcome

Identify the question the diagram must answer and the intended audience. Reuse current project context, CCI findings, ALC architecture reasoning, source files, and existing diagrams where relevant.

### 2. Select the diagram family

Use the smallest visual that answers the question:

| Need | Family / type | Load |
|---|---|---|
| Who is affected / influential? | Business Context / Stakeholder Map | `references/Business-Context-Stakeholder-Map.md` |
| Why act / drivers / goals / actions? | Business Motivation | `references/Business-Motivation-Diagram.md` |
| End-to-end value stages | Value Stream | `references/Value-Stream-Map.md` |
| Process decomposition or capability realization | Business Process / Capability Map | `references/Business-Process-Capability-Map.md` |
| Organisation, roles, accountability | Organization Map | `references/Organization-Map.md` |
| Stable business functions | Business Function | `references/Business-Function-Diagram.md` |
| Services, providers, consumers, interfaces | Business Service / Interaction | `references/Business-Service-Interaction.md` |
| Actors and business use cases | Business Use Case | `references/Business-Use-Case.md` |
| Business objects / contracts / domain boundaries | Business Object / Contract | `references/Business-Object-Contract-View.md` |
| Entities / attributes / relationships | Logical Data Model | `references/Logical-Data-Model.md` |
| Data movement | Data Flow | `references/Data-Flow-Diagram.md` |
| Creation-to-retirement stages | Data Lifecycle | `references/Data-Lifecycle.md` |
| Physical storage/deployment | Data Storage / Physical | `references/Data-Storage-Physical.md` |
| Data definitions / ownership / metadata | Data Glossary / Dictionary | `references/Data-Glossary-Dictionary.md` |
| Application/technology/cross-layer solution view | ArchiMate | `references/archimate-guide.md` plus relevant `references/Archimate-*.md` |
| Sequence/class/component/use-case/activity/state model | UML | `references/uml-guide.md` plus relevant `references/UML-*.md` |
| Reuse approved BIM or Datum architecture examples | Reference pattern | `references/patterns.md` |

A high-level **Business Process / Capability Map** belongs here. A detailed operational flow with BPMN events/gateways/pools/lanes belongs in **process-mapping**.

### 3. Plan before editing

Write a compact internal plan:

- diagram type and purpose;
- evidence-backed elements;
- assumed/provisional elements, if any;
- relationships and relationship labels;
- scope boundary;
- legend contents;
- destination filename.

Load `references/drawio-governance.md` before editing. Load only the domain references needed for the selected type.

### 4. Create or update the Draw.io file

For a new diagram:

- use a relevant example or stencil from `assets/` when it improves consistency;
- create valid Draw.io XML directly;
- include title, version/date, owner/maintainer role, legend, and scope;
- label relationship/flow types where meaning is not self-evident;
- keep the layout readable and split overcrowded concerns into multiple views.

For an update:

- read the existing `.drawio` completely first;
- preserve unrelated content and established legend/style unless the user requested a redesign;
- update version/date metadata;
- change only the requested or evidence-required elements.

### 5. Validate

Run:

```bash
python3 .cursor/skills/architecture-diagramming/scripts/validate_drawio.py "<path-to-file>"
```

Then manually check the type-specific reference and `references/drawio-governance.md` quality gates.

### 6. Complete

Tell the user, in plain language:

- what diagram was created/updated;
- why that type was selected when the type was inferred;
- the saved path;
- any assumptions or evidence gaps represented;
- one useful next step, if needed.

## Review an existing diagram

When the user asks to review, critique, assess, QA, or QC an existing `.drawio` architecture diagram (rather than create one), follow `review/review-architecture-diagram.md`. It routes to the matching domain procedure under `review/reviews/`, which cross-checks the diagram against the same `references/*.md` file used when that diagram type is created, then produces a structured findings report.

## Deterministic baseline QA

After creating or materially editing an architecture `.drawio`, run:

```bash
python3 .cursor/skills/architecture-diagramming/scripts/validate_drawio.py --require-edges --require-labeled-edges --require-scope-label <diagram.drawio>
```

This checks only objective Draw.io structure: readable XML, connected relationships, relationship labels, and an obvious scope/title. It does **not** replace the existing domain review procedures in `review/`; Business, Data, ArchiMate, UML, and pattern semantics still require the governed reference-driven review. Treat a validator PASS as a baseline prerequisite, not proof that the architecture is correct.

## Reference assets

- Business/data examples: `assets/examples/`
- ArchiMate stencil: `assets/stencils/Archimate-Shapes.drawio`
- UML stencil: `assets/stencils/UML-Shapes.drawio`
- Approved source-pattern examples: `assets/patterns/`
- Upstream provenance and adaptation notes: `references/source-provenance.md`
