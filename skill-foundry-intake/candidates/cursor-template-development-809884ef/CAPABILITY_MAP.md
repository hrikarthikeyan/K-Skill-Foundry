# Capability Map — CursorTemplateDevelopment @ 809884ef

Every entry below is backed by a specific source path actually observed
during static inspection. Nothing here is inferred without evidence.

## Instructions and orchestration

- `.cursor/rules/*.mdc` (9 files) — Cursor rule files for architecture
  diagramming, code development, code deployment, development/testing,
  documentation, general workspace conduct, process mapping, storytelling,
  and UI documentation.
- `.cursor/commands/Rebuild&Redploy.md`, `.cursor/commands/check-deployment.md`
  — Cursor slash-command style instructions, unrelated to presentations.
- `.cursor/skills/deck-builder/SKILL.md` — entry point and mode-detection
  logic (create vs. update) for the HTML deck-building skill.
- `.cursor/skills/deck-review/SKILL.md`, `.cursor/skills/select-review-track/SKILL.md`
  — entry points for the deck-review workflow.

## Presentation planning / narrative or story design

- `Development Rules&References/Storytelling/Storytelling-Reference.md`,
  `Development Rules&References/Storytelling/README.md` — general
  storytelling reference material.
- `.cursor/skills/deck-review/knowledge/storytelling-principles.md` and
  `.cursor/skills/deck-review/knowledge/storytelling-frameworks/` (Hero's
  Journey, Pyramid Principle, SCQA, Three-Stage Progression) — narrative
  frameworks used only for **reviewing** existing decks, not for planning
  new ones.
- No narrative-planning step exists in `deck-builder/create.md` beyond
  taking a topic and key messages directly from the user's prompt — there
  is no story-structuring contract file.

## Slide and deck design

- `.cursor/skills/deck-builder/create.md` — 12 named slide-type templates
  (cover, hero image, split, stat spotlight, three-up cards, pull quote,
  section divider, timeline, data chart, comparison, full image, closing/CTA),
  an "Autodesk Brand Reference" section (colors, typography, logo rules),
  visual rules, and a manual quality checklist.
- `.cursor/skills/deck-builder/update.md` — procedures for editing an
  existing 4-file deck set while keeping slide/notes/tiles counts in sync.

## PowerPoint rendering

Two independent, unconnected code paths claim PowerPoint-related output:

1. `.cursor/skills/deck-builder/` — produces **HTML**, not PowerPoint. Its
   four output files (`[slug]-deck.html`, `-notes.html`, `-tiles.html`,
   `OPEN THIS.html`) are self-contained HTML/CSS/JS with base64-embedded
   images. There is no `.pptx` output anywhere in this skill.
2. `scripts/docs/build-pptx.ps1` (with `scripts/docs/_common.ps1`) —
   produces a **real `.pptx`** file, by shelling out to the external
   `pandoc` command-line tool with `--from=gfm --to=pptx` and a reference
   document at `Development Rules&References/LaTeX/PowerPoint/Autodesk
   PowerPoint Reference Template/autodesk-reference.pptx`. This is a
   generic Markdown-to-Office converter, not an AI-agent skill, and has no
   narrative, branding-decision, or slide-template logic of its own beyond
   whatever the reference `.pptx`'s built-in styles provide.

These two paths do not call each other and share no code.

## Charts and diagrams

- `deck-builder/create.md` includes a "Data Chart" slide-type template,
  implemented as inline HTML/CSS/SVG — not a charting library or dynamic
  data-binding mechanism.
- Unrelated: `Development Rules&References/Archimate/`, `BPMN/`, `UML/`, and
  `Architecture Diagrams/` contain extensive `.drawio` diagram references
  for enterprise-architecture work, with no connection to slide decks.

## Image and asset retrieval

- `deck-builder/update.md` documents converting local files or remote URLs
  to base64 data URLs using PowerShell (`[IO.File]::ReadAllBytes`,
  `Invoke-WebRequest`). There is no cross-platform (non-PowerShell) version
  of this procedure.

## Brand configuration

- `deck-builder/create.md`, "Autodesk Brand Reference" section — color
  rules (black/white dominant, `#FFFF00` "Hello Yellow" accent ≤15%),
  Artifakt Legend/Element typography, logo usage rules.
- `Development Rules&References/Autodesk Brand Guidelines/Brand-Guidelines.md`
  — the broader, non-skill-specific brand guideline document.

## Brand assets

- `.cursor/skills/deck-builder/resources/autodesk-logo.svg` — the skill's
  own bundled copy of the Autodesk mark.
- `Development Rules&References/Autodesk Brand Guidelines/Logos/` — a large
  library of primary/alternate/design-make-platform logo variants in EPS
  (print), PNG (screen raster), and SVG (screen vector) formats.

## Quality assurance

- `deck-builder/create.md` and `update.md` each end with a manual "Quality
  Checklist" (structural consistency checks such as slide/notes/tiles
  counts matching, `SYNC_KEY` consistency, image-embedding rules). This is
  a checklist for the AI agent to self-verify before saving files — it is
  **not** an automated or executable test.
- `.cursor/skills/deck-review/` — a separate, **not integrated**, skill
  that reviews existing `.pptx`/`.pdf` decks against
  `knowledge/review-rubrics/` and `knowledge/review-tracks/` (10 tracks:
  change-management, customer-story, data-presentation, executive-decision,
  keynote, product-launch, project-update, sales-pitch, strategy,
  technical-review). `deck-review/input/` and `output/` are present but
  empty (only `.gitkeep`; real content is git-ignored).

## Tests

- No automated test suite, CI configuration, or rendering/regression tests
  were found for `deck-builder`, `deck-review`, or the Pandoc build
  scripts.

## Examples

- No example decks, example `.pptx` outputs, or worked examples were found
  for `deck-builder`. `deck-review/input/` (sample decks to review) and
  `deck-review/output/` (sample findings) are both empty in this
  repository.

## Tool-specific adapters

- `.cursor/skills/deck-builder/.claude-plugin/plugin.json` — Claude Code
  plugin metadata (name, description, version, author, keywords) enabling
  installation via the `ta-marketplace` Claude plugin marketplace.
- Everything else presentation-related is Cursor-specific by construction
  (the `.cursor/` directory layout and `.mdc` rule format). No
  GitHub-Copilot-specific or ChatGPT-specific adapter files were found.

## Documentation

- `README.md` (root) — describes this repository as a generic Cursor
  "Project Template — Solution Root", not a presentation-specific project.
- `TODO.md`, `git-history-consolidated.md` — process/history notes.
- Numerous per-folder `README.md` files throughout
  `Development Rules&References/`.

## Dependencies

See `DEPENDENCY_REVIEW.md` for the full breakdown (Pandoc, PowerShell,
LaTeX, Python, `python-docx`, and several dependencies unrelated to the
presentation capability).

## Generated outputs

- `tmp/` — leftover scratch/extraction data (expanded Office XML, extracted
  media, one-off scripts). Not an intentional deliverable.
- `scripts/__pycache__/*.pyc` — a compiled artifact that should not have
  been committed.
- `Outputs/`, `Documentation/build/` — declared as output locations but
  empty or git-ignored in this snapshot.
