# Source Provenance

- Upstream repository: `https://git.autodesk.com/isaace/CursorTemplateDevelopment`
- Supplied snapshot: `CursorTemplateDevelopment-latest.zip`
- Snapshot SHA-256: `5626c0f5f3984926f744f9e057dd89b11836741b0b28ec997b6ff790757967b7`
- Upstream commit: recorded at apply time because the ZIP contains no reliable current `.git` metadata
- Intake date: 2026-08-11

## Adaptation decisions

- Preserved substantive business/data/ArchiMate/UML diagram knowledge, examples, stencils, and selected BIM/Datum patterns.
- Replaced upstream `Documentation/` output paths with SkillFoundry's active-project artifact-output contract.
- Replaced mandatory Guided/Best-effort confirmation ceremony with consultant-friendly inference plus one focused question only when ambiguity is material.
- Did not copy upstream global Cursor rules; governance is embedded in this skill and SkillFoundry's existing rules remain authoritative.
- Did not import TOGAF/ArchiMate/BPMN standards PDFs, the 42 MB TOGAF archive, PNG renderings, `tmp/`, or other repository scaffolding.
- Did not promote empty/incomplete Forma or AI Context pattern areas.

## Wave 2 addition (2026-08-16)

- Added the diagram **review** workflow (`review/`), adapted from upstream
  `.cursor/skills/review/review-architecture-diagram/` at upstream commit
  `1ee6bf3105e76c420d015108652a3a77ddb26ac4` (verified as the current HEAD,
  unchanged since the 2026-08-11 Wave 1 snapshot).
- Re-pointed domain review procedures at this skill's own `references/*.md`
  files instead of upstream's separate `create-procedure.md` Step 5
  checklists, since SkillFoundry does not split create/review into
  separate checklist files.
- Replaced upstream's `output/` folder convention with SkillFoundry's
  `artifact-output` document-resolution contract.
- Deferred: brand-compliance review (needs Autodesk Brand Guidelines
  content decomposition — separate decision).
