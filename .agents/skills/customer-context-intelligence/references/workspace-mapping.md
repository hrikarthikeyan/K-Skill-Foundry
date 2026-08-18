# SkillFoundry Workspace Mapping

## Purpose

Use the Customer Context Intelligence method inside SkillFoundry without creating a second project operating system.

## Canonical SkillFoundry project model

```text
Work/Projects/<customer>--<initiative>/
├── Inbox/
├── Sources/
├── Context/
├── Working/
└── Deliverables/
```

Use the layout already present in the project. Do not migrate legacy projects automatically.

## Method-to-workspace mapping

| Method need | SkillFoundry location / behavior |
|---|---|
| New received material | `Inbox/` first; classify later |
| Reviewed source material | `Sources/` |
| Source register | `Context/01-source-index.md` |
| Durable customer/project/business context | Relevant numbered files under `Context/` |
| Evidence and insight memory | `Context/06-evidence-and-insights.md` when present |
| Decisions | `Context/07-decisions.md` |
| Risks, assumptions, issues | `Context/08-risks-assumptions-issues.md` |
| Actions and open questions | `Context/09-actions-open-questions.md` when present |
| Value framework | Relevant value Context file |
| Architecture / operating model | Relevant architecture/operating-model Context file |
| Roadmap | Relevant roadmap Context file |
| Detailed CCI evidence ledger | `Working/Customer-Context-Intelligence/evidence-ledger.md` only when atomic claim tracking is useful |
| Facts / assumptions / unknowns working view | `Working/Customer-Context-Intelligence/facts-assumptions-unknowns.md` |
| Opportunity hypothesis and scope corrections | `Working/Customer-Context-Intelligence/opportunity-hypothesis.md`; write accepted changes into Context/decisions |
| External research working material | `Working/Customer-Context-Intelligence/research/` |
| Discovery plans and analyses | `Working/Customer-Context-Intelligence/discovery/` |
| Current-state assessments and comparisons | `Working/Customer-Context-Intelligence/current-state/` until review-ready |
| Review-ready customer output | `Deliverables/` using SkillFoundry artifact routing |

## Rules

1. Read existing project Context before creating method-specific working files.
2. Do not duplicate information merely because the source method had a dedicated file for it.
3. Keep durable accepted state in `Context/`; keep exploratory analysis in `Working/`.
4. Preserve received source material and provenance. Create derived notes rather than editing source evidence.
5. Use the existing SkillFoundry project initializer and project-context mechanisms. Do not add a CCI-specific project initializer.
6. Use the existing SkillFoundry work-continuity protocol for session and cross-system movement.
7. Use existing artifact routing for final documents, presentations, PDFs, diagrams, or spreadsheets.

## Minimum method footprint

For a small engagement, do not create a large folder tree. The minimum can be:

```text
Context/
Working/Customer-Context-Intelligence/
    opportunity-hypothesis.md
    facts-assumptions-unknowns.md
```

Add a detailed evidence ledger, research, discovery, or assessment files only when the work requires them.

## Legacy compatibility

If a project uses the older flat SkillFoundry engagement-memory layout, resolve the context location using the existing AI-Native Lead Consultant engagement-memory rules. Do not force a migration as part of Customer Context Intelligence work.
