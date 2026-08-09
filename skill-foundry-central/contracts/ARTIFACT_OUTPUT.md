# Artifact output contract

Artifact-producing skills and capabilities must save customer-facing outputs
under the **active consultant project** using these standard paths.

This contract is shared infrastructure. Skills depend on
`scripts/artifact_output.py` and `~/.ai-native-lc/work-context.json` — not on
each other.

## Standard directories (work layout)

When the active project uses the default Work layout:

| Artifact type | Output directory |
|---------------|------------------|
| Presentation (`.pptx`, etc.) | `<project>/Deliverables/Presentations/` |
| Word / document (`.docx`, `.md`, etc.) | `<project>/Deliverables/Documents/` |
| PDF | `<project>/Deliverables/PDFs/` |
| Diagram (`.drawio`, `.vsdx`, image exports, etc.) | `<project>/Deliverables/Diagrams/` |
| Anything else | `<project>/Deliverables/Other/` |

Legacy engagement folders use lowercase `deliverables/` with the same
subfolder names.

## Active project

The active project is read from `~/.ai-native-lc/work-context.json`
(managed by `./scripts/project-context`). Skills do not maintain their own
project pointer.

## When no active project exists

Skills **must not guess** a customer location. The agent must ask the user to:

1. **Select or create a project** — e.g. `./scripts/project-context open "…"`
   or conversational project setup; or
2. **Explicitly choose another output path** — skill-specific explicit flag
   (e.g. brand-presentation `-o`).

## Shared resolver (for skills and agents)

From the SkillFoundry repository root:

```bash
./scripts/artifact-output resolve presentation -f "Executive Roadmap.pptx"
./scripts/artifact-output resolve document -f "Discovery Summary.docx"
./scripts/artifact-output resolve pdf -f "Proposal.pdf"
./scripts/artifact-output resolve diagram -f "Target Architecture.drawio"
./scripts/artifact-output dirs
./scripts/artifact-output check presentation
```

Python import (from repository `scripts/`):

```python
from artifact_output import resolve_artifact_path, ArtifactOutputError

path = resolve_artifact_path("presentation", "Executive Roadmap.pptx")
```

## Skill integration pattern

1. Prefer `./scripts/artifact-output resolve <type> -f "<filename>"` when the
   user has an active project and did not specify a path.
2. Keep an explicit output-path option for overrides and for machines without
   an active project.
3. On `ArtifactOutputError`, stop and ask the user — do not fall back to
   `~/Documents` or another guessed folder.

## Examples by capability

| Capability | Type | Example resolve command |
|------------|------|-------------------------|
| Brand presentation | `presentation` | `artifact-output resolve presentation -f "Q3 Roadmap.pptx"` |
| Future Word export | `document` | `artifact-output resolve document -f "Workshop Notes.docx"` |
| Future PDF export | `pdf` | `artifact-output resolve pdf -f "Signed SOW.pdf"` |
| Future diagram export | `diagram` | `artifact-output resolve diagram -f "Process Map.drawio"` |

## Governance

- Customer artifact bytes stay outside the SkillFoundry Git repository.
- Do not store customer file content in `work-context.json`.
- **Deliverable content (admin):** never include
  **`karthikeyan.thirumaran@autodesk.com`** in customer-facing artifacts —
  see `skill-foundry-central/policies/DELIVERABLE_CONTENT_POLICY.md`.
- New artifact-producing skills should reference this contract in their
  `SKILL.md` and use the shared resolver.
- **Internal SkillFoundry decks** (onboarding PPT under
  `skill-foundry-central/onboarding/ppt/`) must pass
  `./scripts/deck-quality --require` before render. Rules:
  `skill-foundry-central/onboarding/ppt/deck-chrome-spec.json`. See
  `ONBOARDING_PPT.md`.
