---
name: process-mapping
description: Creates and updates governed BPMN 2.0 process maps in Draw.io from customer evidence, workshop notes, transcripts, current-state findings, or defined target workflows. Use when the user asks to map a process, document a workflow, show operational handoffs, model decisions, create BPMN, create a Level 1/Level 2 process, or update an existing process diagram. Do not use for stakeholder/capability/data/UML/ArchiMate architecture diagrams, general process analysis without a requested visual, presentation slides, or customer discovery itself.
---

# Process Mapping

## Purpose

Turn evidence-backed process understanding into an editable BPMN 2.0 Draw.io artifact while keeping the consultant experience simple.

## Boundaries

- Use **architecture-diagramming** for stakeholder maps, value streams, capability maps, data architecture, ArchiMate, UML, or architecture patterns.
- Use **Customer Context Intelligence** to discover or validate the current process when evidence is incomplete or contradictory.
- Use **AI-Native Lead Consultant** to redesign the process, define operating-model changes, or develop recommendations when the user is not yet asking for the diagram artifact.
- Use **Brand Presentation** when the requested artifact is a PowerPoint.

## Operating principles

1. Read current project evidence before drawing the process.
2. Never invent a process step, role, system, approval, timing, or exception as fact. Mark uncertain items as assumptions or open questions.
3. Infer Level 1 versus Level 2 when obvious; ask only when the requested detail cannot be inferred safely.
4. Use standard BPMN 2.0 notation and keep one consistent level of detail per diagram.
5. Create or update Draw.io XML directly; do not script-generate the process diagram.
6. Keep BPMN references centrally in this skill; do not copy them into customer projects.
7. Follow `.cursor/rules/artifact-output.mdc`. For a normal final process map with an active project, resolve the destination with:

```bash
./scripts/artifact-output resolve diagram -f "<process-name>-l1.drawio"
```

If there is no active project, do not guess a customer location.

## Workflow

### 1. Establish process context

Use the user's request and available project context to identify:

- process name;
- current-state or target-state intent;
- Level 1 or Level 2+ detail;
- pools (organisations/systems/major actors);
- lanes when roles within a pool matter;
- start trigger;
- end outcome(s);
- main activities;
- decision points;
- known exceptions and message exchanges.

If enough context exists, proceed. Ask one focused question only for a material missing item.

### 2. Load references

Always read `references/bpmn-procedure.md`. Load the notation references needed for the map:

- `references/BPMN-Events.md`
- `references/BPMN-Gateways-and-Activities.md`
- `references/BPMN-Pools-and-Lanes.md`
- `references/BPMN-Relationships-and-Flows.md`
- `references/BPMN-Artifacts.md`

Use `assets/stencils/BPMN-Shapes.drawio` as the shape/style reference.

### 3. Plan the map

Before editing:

1. list pools and lanes;
2. sequence the main activities using **verb + noun** names;
3. place start and end events;
4. identify gateways and label outgoing paths;
5. identify message flows between pools and sequence flows within pools;
6. split Level 2+ subprocess detail when one diagram would become unreadable;
7. plan title, version/date, owner/maintainer role, and legend/annotation.

### 4. Create or update

For a new diagram, create valid Draw.io XML directly using BPMN shapes and the planned sequence.

For an update:

- read the existing `.drawio` fully;
- preserve unrelated structure and styling;
- apply requested/evidence-backed changes;
- update version/date metadata;
- re-check pool/lane and flow consistency.

### 5. Validate

Run:

```bash
python3 .cursor/skills/process-mapping/scripts/validate_drawio.py --require-edges "<path-to-file>"
```

Then use `references/bpmn-quality.md` for semantic QA.

### 6. Complete

Report the process, level, saved file, pools/lanes, assumptions/open questions, and the most useful next step. Keep the summary short.

## Deterministic BPMN baseline QA

After creating or materially editing a BPMN `.drawio`, run:

```bash
python3 .cursor/skills/process-mapping/scripts/validate_bpmn_semantics.py <process.drawio>
```

The validator intentionally checks only objective structural defects: BPMN shapes are present, start/end events exist, activities are labelled, and flows point to existing cells. It does **not** claim full BPMN 2.0 conformance; the existing process-mapping references and human/agent semantic review remain authoritative for process meaning.

## Process levels

- **Level 1**: end-to-end flow, major stages, handoffs, and decisions.
- **Level 2+**: subprocess detail. Link from the parent using a Call Activity or explicit note/path.

## Common routing examples

- "Create a Level 1 BPMN for issue approval." -> process-mapping
- "Map the handoffs in this transcript." -> process-mapping after reading evidence
- "Create a capability map for this operating model." -> architecture-diagramming
- "Why is this process failing?" -> CCI/ALC reasoning unless a process-map artifact is also requested

## Provenance

See `references/source-provenance.md` for the upstream source and adaptation decisions.
