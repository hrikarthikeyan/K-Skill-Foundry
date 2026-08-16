# Source Provenance

- Upstream repository: `https://git.autodesk.com/isaace/CursorTemplateDevelopment`
- Upstream commit: `1ee6bf3105e76c420d015108652a3a77ddb26ac4` (verified current HEAD, 2026-08-16)
- Upstream path: `Development Rules&References/LaTeX/Word/Autodesk Word Reference Template/autodesk-reference.docx`
- Intake date: 2026-08-16

## Adaptation decisions

- Brought in only the binary Word reference template — the one genuinely
  reusable asset. Did not port upstream's PowerShell wrapper scripts
  (`scripts/docs/build-docx.ps1`, `_common.ps1`): they add an abstraction
  layer around a single Pandoc command that SkillFoundry documents directly
  in `SKILL.md` instead, matching this repository's existing skill style
  (e.g. `architecture-diagramming` calls its validator inline, no wrapper).
- Replaced upstream's `Documentation/build` output convention with
  SkillFoundry's `artifact-output` document-resolution contract.
- Did not bring in the PDF path (needs a LaTeX engine, not installed and a
  separate, larger acquisition decision) or the PPTX path (Pandoc's
  Markdown-to-PPTX conversion is basic compared to Brand Presentation's
  python-pptx approach — kept as a possible later phase, not this one).
- Did not bring in the "Implementation Services Request" form template or
  its field-pack fill script — that is a narrow, single-purpose internal
  form, not a general document-export capability.
- Pandoc itself was installed via Homebrew at the project owner's explicit
  request (2026-08-16) — see
  `skill-foundry-central/decisions/ADR-0009-install-pandoc-for-docx-export.md`.
