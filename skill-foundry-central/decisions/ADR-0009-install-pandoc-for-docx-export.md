# ADR-0009: Install Pandoc for DOCX export

Status: Accepted

Date: 2026-08-16

## Context

A connection-first review of `CursorTemplateDevelopment` identified a
Pandoc + Autodesk-branded Word reference template (`autodesk-reference.docx`)
as a lightweight path to a DOCX-export capability SkillFoundry does not
currently have, independent of the quarantined Brand Presentation Python
environment (see ADR-0008). Pandoc was not installed on this machine.

## Decision

Installed `pandoc` via Homebrew (`brew install pandoc`), version `3.10.2`,
at the project owner's explicit request.

## Scope

- This installs the **tool only**. No LaTeX engine was installed — the PDF
  path (which needs one) remains a separate, later decision.
- No skill has been built yet. This ADR only unblocks the "testing" step
  that was deferred pending Pandoc's availability.

## License note

Pandoc itself is GPL-licensed. This is a materially different situation
from the `pymupdf`/`svglib` question in `LICENSE_AND_PYTHON_DECISION.md`:
those packages' licenses can attach to *output* they help produce
(dual AGPL/commercial, LGPL obligations). Using Pandoc as a local CLI
conversion tool does not, by the standard understanding of GPL tool use,
license-encumber the documents it converts. This is a factual observation,
not a legal conclusion on Autodesk's behalf — Autodesk Legal remains the
authority on license acceptability if this is ever formally reviewed.

## Consequences

- DOCX generation can now actually be tested once the `document-export`
  skill (scoped, not yet built) is authored.
- PPTX and PDF paths remain deferred (PPTX: limited fidelity via Pandoc;
  PDF: needs a separate, larger LaTeX engine install).

## References

- `skill-foundry-central/decisions/ADR-0008-quarantine-brand-presentation-environment-license-gap.md`
- `.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`
