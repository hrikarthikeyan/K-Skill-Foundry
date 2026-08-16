# Review Architecture Diagram — Router

Run this procedure when reviewing an existing architecture `.drawio` file against standards, rather than creating one.

## Step 1 — Identify domain and load domain procedure

| Domain | Load this review procedure | Same reference used at creation |
|--------|----------------------------|----------------------------------|
| Business Architecture | `reviews/review-business-architecture-diagram.md` | `references/Business-*.md`, `references/Organization-Map.md`, `references/Value-Stream-Map.md` |
| Data Architecture | `reviews/review-data-architecture-diagram.md` | `references/Logical-Data-Model.md`, `references/Data-*.md` |
| ArchiMate | `reviews/review-archimate-diagram.md` | `references/archimate-guide.md`, `references/Archimate-*.md` |
| UML | `reviews/review-uml-diagram.md` | `references/uml-guide.md`, `references/UML-*.md` |
| Architecture pattern | `reviews/review-architecture-pattern.md` | `references/patterns.md`, `assets/patterns/` |

Open and read the `.drawio` file. Do not review from filename alone. If domain is unclear, infer from title/legend/shapes with stated confidence, or ask one focused question.

## Step 2 — Follow domain procedure

Each domain procedure lists domain-specific check dimensions and points back to the same `references/*.md` file used when creating that diagram type, so review and creation stay consistent.

## Step 3 — Universal checks (all domains)

Always verify against `references/drawio-governance.md`:

- Valid Draw.io XML, edited directly (not script-generated).
- Every relationship/flow labelled where meaning is not self-evident.
- Title, version/date, owner/maintainer role, and legend present.
- Role/group names used instead of personal names, unless a named-person view was explicitly requested.
- Crowded concerns split into multiple views rather than shrunk unreadably.
- Unknown customer facts marked as assumptions/open questions, not stated as fact.

## Step 4 — Produce the report

Write findings directly to the user, and save a copy as a document deliverable:

```bash
./scripts/artifact-output resolve document -f "<diagram-slug>-architecture-review.md"
```

If there is no active project, ask the user for an explicit output path instead of guessing one.

Every report must include:

### 1. Review configuration

| Field | Value |
|-------|-------|
| Source file | Path |
| Diagram domain | Business, Data, ArchiMate, UML, Pattern |
| Diagram type / viewpoint / pattern | Name and reference |
| Domain review procedure used | Which `reviews/*.md` |
| Confidence | High, Medium, or Low |

### 2. Executive assessment

Overall quality (**Pass** / **Pass with fixes** / **Fail**), strongest aspect, most important gap, highest-priority fix.

### 3. Dimension results

| Dimension | Result | Summary |
|-----------|--------|---------|

### 4. Findings

| Location | Severity | Dimension | Finding | Reference | Recommendation |

**Severity:** Critical (blocks Solution Architect handover), High, Medium, Low.

### 5. Priority actions

Ordered list mapped to the relevant `references/*.md` section.

### 6. Limitations

Unreadable layers, missing reference, ambiguous type, or sections not assessable from the file as provided.
