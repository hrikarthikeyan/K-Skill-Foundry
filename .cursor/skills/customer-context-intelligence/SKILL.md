---
name: customer-context-intelligence
description: Build an evidence-governed understanding of a customer, its context, the real opportunity behind an initial request, and the next best consulting action. Use for customer/context research, source and transcript analysis, facts-assumptions-unknowns, evidence confidence and contradictions, progressive industry research, discovery planning, workflow/current-state assessment, opportunity classification or reframing, benchmark comparison, scope correction, pilot/engagement direction, or executive decision preparation when the problem or scope is still being validated. Prefer this skill when evidence quality and scope learning matter more than immediately designing a solution.
---

# Customer Context Intelligence

## Mission

Turn incomplete and evolving project evidence into a reliable understanding of the customer, industry, current state, real opportunity, target direction, value, risks, and next decision. Treat early scope as a hypothesis to test, not a conclusion to defend.

## Governing Rules

Apply these rules in order:

1. Treat the initial brief, opportunity label, and proposed solution as hypotheses until evidence supports them.
2. Inspect existing project context and primary sources before asking questions or creating outputs.
3. Preserve source evidence. Do not edit received source files to make them fit the analysis.
4. Separate confirmed customer facts, customer-stated claims, observations, external evidence, consultant inference, assumptions, unknowns, recommendations, and decisions.
5. Preserve traceability for material findings with source and location where available.
6. Keep customer evidence separate from external research.
7. Research progressively for a decision; do not produce generic research dumps.
8. Reframe the opportunity and scope when stronger evidence changes the picture.
9. Define process, roles, governance, data, capability, adoption, value, and readiness before recommending technology.
10. Ask no more than five grouped, high-impact questions after searching available project material.
11. Do not invent missing customer facts, baselines, maturity scores, benefit estimates, or commitments.
12. Keep the consultant experience simple. Use SkillFoundry's existing workspace, continuity, artifact, and governance mechanisms rather than creating a competing project system.
13. For material cited claims, keep citation support separate from source authority and claim truth; apply `references/source-verification-gate.md` when the evidence-support gate is triggered.

## Primary Routing Boundary

Use this skill as the primary method when the user needs to **understand and validate before committing to scope or solution**.

Typical triggers include:

- understand what a customer really needs;
- analyze a folder, transcript, email set, presentation, or report as evidence;
- distinguish facts, claims, assumptions, unknowns, and contradictions;
- create or update an opportunity hypothesis;
- research the customer, industry, benchmark, operating practice, or value stream;
- prepare discovery that tests hypotheses;
- analyze real workflows and current state;
- identify root causes and value leakage;
- compare evidence with external leading practice;
- classify or reframe the opportunity;
- determine whether the next step should be assessment, target design, pilot, implementation readiness, or scale;
- prepare an evidence-backed decision pack.

For broader consulting design and delivery after the opportunity is sufficiently validated, compose with the **AI-Native Lead Consultant** skill. For final Autodesk-branded presentations, compose with **Brand Presentation**. See `references/skill-boundaries.md`.

## Core Workflow

For substantive work:

1. **Establish the decision.** Identify what the consultant or customer needs to understand, validate, decide, or commit to next.
2. **Load context.** Read the project charter, source index, relevant Context files, decisions, risks, latest handoff, and primary sources behind material claims.
3. **Locate the lifecycle stage.** Use the 12-stage method in `references/methodology.md`; do not force every project through every stage.
4. **Update the evidence model.** Classify material claims using `references/evidence-confidence.md`; record contradictions and confidence rather than smoothing them over.
5. **Verify material cited evidence when triggered.** Use `references/source-verification-gate.md` to confirm that important citations support the exact claim; do not deep-verify every sentence.
6. **Select the next learning action.** Decide whether the next best move is source analysis, research, discovery, workflow observation, current-state synthesis, or scope correction.
7. **Reframe when warranted.** Compare the original hypothesis with stronger evidence and explicitly state what changed, why, and what that means for scope.
8. **Create the smallest useful output.** Use `references/output-patterns.md` only for artifacts needed for the next decision.
9. **Apply the relevant quality gate.** Use `references/quality-gates.md`; conclusions must be proportionate to evidence strength.
10. **Write back durable context.** Update the existing SkillFoundry project memory with material evidence, assumptions, decisions, risks, scope changes, and next actions.

When work can proceed despite uncertainty, state the uncertainty and continue conditionally rather than blocking on low-impact questions.

## 12-Stage Lifecycle

Use these stages as a reasoning model, not as mandatory user terminology:

0. Mobilize and govern
1. Decode the opportunity signal
2. Build the customer profile
3. Research wave 1 — landscape
4. Design discovery
5. Capture current-state evidence
6. Research wave 2 — operational deep dive
7. Classify and reframe the opportunity
8. Synthesize current state and maturity
9. Research wave 3 — execution and value
10. Prioritize and design the engagement
11. Create the decision pack

Read `references/methodology.md` for activities, outputs, exit conditions, scope correction, engagement types, and failure modes.

## Evidence Discipline

Use the following labels when the distinction matters:

- **Confirmed customer fact** — authoritative customer material or corroborated first-party evidence.
- **Customer-stated** — stakeholder claim not yet independently validated.
- **Observed** — directly seen in workflow, system, artifact, or site observation.
- **External evidence** — current authoritative public or licensed source.
- **Consultant inference** — reasoned interpretation from evidence; state alternatives when material.
- **Assumption** — temporary proposition required to proceed.
- **Unknown** — material question with no sufficient evidence yet.
- **Recommendation** — proposed action linked to findings, value, dependencies, and confidence.
- **Decision** — agreed direction when known.

Never silently upgrade a statement from one category to another. For contradictions, retain both claims until scope, period, authority, or accountable-owner clarification resolves them.

Read `references/evidence-confidence.md` for the evidence hierarchy, confidence model, quantitative-claim rules, and traceability patterns. For material external citations, apply `references/source-verification-gate.md` so a relevant-looking link is not treated as evidence unless it supports the cited claim.

## Progressive Research

Research only what helps a decision.

- **Wave 1 — Landscape:** sector pressures, leading capabilities, regulation/standards, maturity patterns, failure modes, benchmark candidates, discovery implications.
- **Wave 2 — Operational deep dive:** reference value stream, roles/governance, process/data standards, KPIs, architecture/integration patterns, relevant cases, scaling patterns.
- **Wave 3 — Execution and value:** target options, governance, capability building, architecture principles, pilot design, economics, value realization, adoption, scale, and risks.

Prefer primary and authoritative sources for material claims. Use vendor or secondary material as supporting evidence and label its limitations. Never infer customer maturity directly from industry trends.

Read `references/research-playbook.md` when research is material to the task.

## Discovery and Current-State Work

Design every discovery activity around a decision or hypothesis. Seek evidence of real work, not only stakeholder opinion.

Capture where relevant:

- triggers, demand, inputs, outputs, and decisions;
- activities, roles, ownership, and governance;
- systems, data objects, controls, and integrations;
- handoffs, re-entry, exceptions, and workarounds;
- wait time, effort, quality, cost, risk, and variability;
- local best practices;
- skills, adoption, and change conditions.

Represent leadership, process-owner, practitioner, data, and technology views as relevant. Record local/enterprise variation rather than averaging it away.

Read `references/discovery-playbook.md` for session design, questions, evidence requests, and meeting-analysis patterns.

## Opportunity Reframing

Create a scope correction when stronger evidence shows that the initial label is too broad, too narrow, solution-biased, localized, already partly solved, blocked by governance/capability rather than technology, or premature for implementation.

Use this structure:

1. Original hypothesis
2. New evidence
3. Revised interpretation
4. Scope implication
5. Recommended next engagement
6. Deferred or excluded topics
7. Evidence still required

Read `references/opportunity-classification.md` for classification logic and next-engagement selection.

## SkillFoundry Workspace Behavior

Do not create the portable kit's old `00_ADMIN`–`09_DECISIONS` structure inside a SkillFoundry project.

Use SkillFoundry's existing project model:

- **Inbox** — new material before classification;
- **Sources** — reviewed source material;
- **Context** — durable engagement memory, evidence, decisions, risks, value, architecture, and roadmap;
- **Working** — method-specific analysis, research, discovery, and drafts;
- **Deliverables** — review-ready outputs.

Use `Working/Customer-Context-Intelligence/` only when method-specific working artifacts are useful; do not require the consultant to manage this folder manually.

Read `references/workspace-mapping.md` for how the source methodology maps into the current SkillFoundry workspace without duplicating platform state.

## Tool Selection

Stay in the current environment unless another system provides a meaningful advantage. The consultant should not have to choose tools for every step.

When a different environment would materially help, recommend it in one sentence and explain why. Use SkillFoundry's **Do handoff** and **Continue** protocol to move work.

Default guidance:

- **Cursor / SkillFoundry:** persistent project context, multi-file synthesis, evidence model, working artifacts, decisions, deliverables, and governed execution.
- **Microsoft 365 Copilot:** retrieve and understand relevant information that primarily lives in Teams, Outlook, SharePoint, OneDrive, or other Microsoft 365 sources.
- **ChatGPT:** external research, exploratory reasoning, hypothesis challenge, unfamiliar-domain exploration, and sparring.
- **Claude Code:** optional alternative for deep repository/folder-oriented work; do not require consultants to use both Cursor and Claude.

Read `references/tool-selection.md` for stage-specific recommendations and handoff behavior.

## Question Discipline

Before asking the consultant:

1. Search the available project material.
2. Decide whether the unknown can be resolved from a better source or another connected system.
3. Ask only high-impact questions that materially change scope, evidence interpretation, or the next decision.

For each material question, state:

- what is unknown;
- why it matters;
- which decision it affects;
- the best evidence source;
- the working assumption if unanswered, when safe.

Group questions and keep the total at five or fewer per round.

## Output Selection

Do not create every possible artifact. Maintain the evidence base and create only what advances the next decision.

Common outputs include:

- customer context brief;
- opportunity hypothesis and scope-correction note;
- facts/assumptions/unknowns view;
- research brief and research synthesis;
- discovery plan and session guide;
- meeting or source analysis;
- current-state assessment;
- root-cause and value-leakage view;
- benchmark comparison;
- opportunity classification;
- target-direction options;
- pilot or engagement recommendation;
- executive decision pack.

Use `references/output-patterns.md` for reusable structures.

## Quality Gates

Before finalizing significant work, confirm that:

- the decision purpose is explicit;
- the latest relevant project evidence was inspected;
- customer evidence and external evidence are separated;
- material claims have traceability and suitable confidence;
- material cited claims that trigger deep verification have a grounded source-support status;
- contradictions and unknowns are visible;
- root causes are distinguished from symptoms;
- maturity scores have criteria and evidence;
- benefit claims have a baseline or are clearly hypotheses;
- technology follows capability need;
- scope reflects current evidence rather than the initial brief;
- recommendations include owner, dependencies, measurement, risk, and next decision where relevant;
- the output matches the audience and evidence maturity.

Read `references/quality-gates.md` for stage-specific definitions of done.

## References

Load only what the current task needs:

- `references/methodology.md` — 12-stage lifecycle, evidence loop, scope correction, engagement types, and failure modes.
- `references/evidence-confidence.md` — evidence taxonomy, hierarchy, confidence, contradictions, quantitative claims, and traceability.
- `references/source-verification-gate.md` — selective citation-support verification, deterministic quote grounding, repair rules, privacy routing, and cost controls.
- `references/research-playbook.md` — progressive customer/industry research and source standards.
- `references/discovery-playbook.md` — discovery design, evidence requests, workflow capture, and meeting analysis.
- `references/opportunity-classification.md` — classify the real need and select the next engagement type.
- `references/quality-gates.md` — stage-by-stage definitions of done and red-team questions.
- `references/output-patterns.md` — modular structures for common working and decision artifacts.
- `references/workspace-mapping.md` — map the method onto SkillFoundry's existing project model.
- `references/tool-selection.md` — recommend Cursor, Copilot M365, ChatGPT, or Claude only when useful.
- `references/skill-boundaries.md` — boundaries and composition with other SkillFoundry capabilities.
- `references/anonymized-example.md` — example of evidence-led reframing in practice.
