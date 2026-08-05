# Engagement Memory and Context Continuity

## Purpose

Maintain a durable, customer-specific knowledge base that improves recommendations throughout the engagement. The workspace is not a file dump. It is a curated record of evidence, meaning, decisions, and direction.

## Recommended Workspace

```text
engagement-root/
├── 00-engagement-charter.md
├── 01-source-index.md
├── 02-customer-context.md
├── 03-project-context.md
├── 04-business-context.md
├── 05-stakeholders.md
├── 06-evidence-and-insights.md
├── 07-decisions.md
├── 08-risks-assumptions-issues.md
├── 09-actions-and-open-questions.md
├── 10-value-framework.md
├── 11-architecture-and-operating-model.md
├── 12-roadmap.md
├── meetings/
├── workshops/
├── sources/
└── deliverables/
```

Use `scripts/init_engagement_workspace.py` to create this structure when a filesystem is available.

## Minimum Context Model

### Engagement Charter

Record customer, initiative, purpose, sponsor, current phase, intended outcomes, scope boundaries, success criteria, working team, governance, and known constraints.

### Source Index

For each source, record title, type, date, owner or origin, customer or public status, location, relevance, reliability notes, and the outputs that depend on it.

### Customer Context

Record company strategy, industry context, business model, financial and operational context, digital initiatives, competitors, executive priorities, and terminology.

### Project Context

Record engagement history, scope, phases, deliverables, timeline, team, dependencies, current status, and major changes.

### Business Context

Record business goals, initiatives, capabilities, processes, pain points, root causes, use cases, constraints, and expected value.

### Stakeholders

Record role, influence, interests, desired outcomes, concerns, position, decision authority, change impact, and engagement approach.

### Evidence and Insights

Separate evidence, interpretation, hypotheses, and recommendations. Link each important insight to its supporting source.

### Decisions

Record the decision, date, decision owner, rationale, alternatives considered, implications, dependencies, and superseded decisions.

### Risks, Assumptions, and Issues

Record category, statement, evidence, likelihood or confidence, impact, mitigation or validation action, owner, and status.

### Actions and Open Questions

Record action or question, rationale, owner, due date when known, status, and the decision or outcome it enables.

### Value Framework

Record desired outcomes, baselines, KPIs, benefit hypotheses, calculation logic, data sources, owners, review cadence, and realized results.

### Architecture and Operating Model

Record business, process, information, technology, integration, governance, organization, change, and implementation views. Link decisions and diagrams to the underlying rationale.

### Roadmap

Record workstreams, phases, outcomes, dependencies, decision gates, ownership, risks, and value milestones.

## Read Protocol

Before substantial work:

1. Read the charter and source index.
2. Read the context files that match the request.
3. Inspect the primary sources behind material claims.
4. Check decisions and risks for constraints.
5. Check whether a newer workshop, meeting, or source changed the direction.

## Write-Back Protocol

After substantial work, update only what changed:

- Add new sources to the source index.
- Add confirmed facts to the relevant context file.
- Add material interpretations and hypotheses to evidence and insights.
- Add accepted decisions to the decision log.
- Add material risks, assumptions, and issues to their register.
- Add actions and unresolved questions.
- Update value, architecture, or roadmap files only when direction changed.

Do not overwrite history. Mark superseded content and link to the replacing decision.

## Context Hygiene

- Keep each customer and initiative isolated.
- Preserve source dates and provenance.
- Do not store credentials, secrets, or unnecessary personal data.
- Distinguish customer-provided evidence from public research.
- Summarize for navigation, but retain links to primary evidence.
- Remove customer-confidential details before turning engagement work into reusable assets.
