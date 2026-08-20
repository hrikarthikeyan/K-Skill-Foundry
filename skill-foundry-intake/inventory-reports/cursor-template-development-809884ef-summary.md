# Intake Summary — CursorTemplateDevelopment

- **Candidate:** cursor-template-development-809884ef
- **Repository:** https://git.autodesk.com/isaace/CursorTemplateDevelopment
- **Commit:** `809884efc310f74614b352da3201fe2ff8276945` (verified against the
  Phase 3 baseline in `tracked-repos/current-state.yaml` immediately before
  this intake — no upstream drift)
- **Intake status:** inventoried
- **Promotion status:** not-approved
- **Preferred capability:** native PowerPoint presentation creation (not yet
  achieved by any single component found — see below)

## Source reconciliation required

- The inspected CursorTemplateDevelopment repository at commit
  `809884efc310f74614b352da3201fe2ff8276945` does not contain the
  previously reviewed **BrandPresentationAgent_01** native PowerPoint
  system.
- It contains an HTML deck builder, a presentation-review capability, and
  a Pandoc-based PowerPoint conversion script.
- These components may be useful, but they are not the authoritative
  source of the preferred native PowerPoint creation system.
- The authoritative Git repository, branch, and commit for
  BrandPresentationAgent_01 must be identified before decomposing or
  selecting the primary PowerPoint capability.
- Do not guess the missing source.
- CursorTemplateDevelopment remains inventoried, not approved, not
  promoted, not integrated, and not production ready.

## Main capabilities found

- `deck-builder` — Cursor/Claude skill that creates and updates
  **Autodesk-branded HTML slide decks** (not native PowerPoint).
- `deck-review` — skill that reviews existing `.pptx`/`.pdf` decks against
  storytelling frameworks and rubrics.
- `scripts/docs/build-pptx.ps1` — a generic Pandoc-based Markdown-to-`.pptx`
  converter using an Autodesk reference template (produces real
  PowerPoint, but has no agent/narrative/branding logic of its own).
- A large volume of unrelated reference material (architecture diagramming,
  BPMN/Archimate/UML, Autodesk platform API docs) makes up most of the
  repository's 799 tracked files.

## Important dependencies

Pandoc and, for PDF only, a LaTeX engine (both external, not bundled);
PowerShell/`pwsh` (required by all document-build scripts and the
`deck-builder` update-mode image procedure); Python 3 with the undeclared
`python-docx` package. Full breakdown in `DEPENDENCY_REVIEW.md`.

## Main risks

- License is unknown (no LICENSE file found anywhere).
- No component alone produces native PowerPoint with agent-driven
  narrative and branding — two disconnected partial paths exist instead.
- No automated tests or rendering verification exist for any presentation
  path.
- Windows/PowerShell-only assumptions throughout the native-`.pptx` and
  image-embedding paths.
- Repository housekeeping issues: a 40.2 MB unrelated ZIP, a committed
  `.pyc` file, and a `tmp/` folder full of leftover scratch data.

## Security observations

No embedded secrets, executable-bit scripts, or credential-bearing URLs
were found. A handful of low/medium-severity credential-keyword pattern
matches exist in unrelated third-party API documentation and require human
confirmation — none are in the presentation capability itself. Hardcoded
personal Windows paths were found only in scratch scripts and a config
file, not in the presentation capability. Full details in
`SECURITY_STATIC_REVIEW.md`.

## Portability observations

Strong fit for Cursor (native convention); partial fit for Claude Code
(`deck-builder` only, via a bundled plugin manifest); no GitHub Copilot or
ChatGPT adapters exist. PowerShell-only scripts limit verified portability
to Windows; macOS/Linux behavior was not tested (static inspection only).
Full details in `PORTABILITY_REVIEW.md`.

## Proposed components (decomposition plan, not yet actioned)

1. presentation-authoring — normalize
2. presentation-story-contract — investigate
3. presentation-design-contract — split
4. pptx-renderer — investigate
5. presentation-asset-tools — adapt
6. autodesk-brand-pack — retain
7. presentation-quality-assurance — retain
8. presentation-tool-adapters — adapt

Full detail, including supporting upstream paths for each, in
`DECOMPOSITION_PLAN.md`.

## Intake decision

**Ready for decomposition review.** Full reasoning, strengths, risks, and
required human decisions in `INTAKE_DECISION.md`.

## Exact next action

Identify and verify the authoritative Git source for
BrandPresentationAgent_01, then perform a separate governed intake of that
exact source before selecting the primary PowerPoint capability.

## Detailed candidate reports

All in `skill-foundry-intake/candidates/cursor-template-development-809884ef/`:

- [candidate-manifest.yaml](../candidates/cursor-template-development-809884ef/candidate-manifest.yaml)
- [SOURCE_PROVENANCE.md](../candidates/cursor-template-development-809884ef/SOURCE_PROVENANCE.md)
- [REPOSITORY_INVENTORY.md](../candidates/cursor-template-development-809884ef/REPOSITORY_INVENTORY.md)
- [CAPABILITY_MAP.md](../candidates/cursor-template-development-809884ef/CAPABILITY_MAP.md)
- [POWERPOINT_CAPABILITY_ASSESSMENT.md](../candidates/cursor-template-development-809884ef/POWERPOINT_CAPABILITY_ASSESSMENT.md)
- [DEPENDENCY_REVIEW.md](../candidates/cursor-template-development-809884ef/DEPENDENCY_REVIEW.md)
- [ASSET_AND_SIZE_REVIEW.md](../candidates/cursor-template-development-809884ef/ASSET_AND_SIZE_REVIEW.md)
- [SECURITY_STATIC_REVIEW.md](../candidates/cursor-template-development-809884ef/SECURITY_STATIC_REVIEW.md)
- [PORTABILITY_REVIEW.md](../candidates/cursor-template-development-809884ef/PORTABILITY_REVIEW.md)
- [DECOMPOSITION_PLAN.md](../candidates/cursor-template-development-809884ef/DECOMPOSITION_PLAN.md)
- [INTAKE_DECISION.md](../candidates/cursor-template-development-809884ef/INTAKE_DECISION.md)
- [git-tree.tsv](../candidates/cursor-template-development-809884ef/git-tree.tsv)
