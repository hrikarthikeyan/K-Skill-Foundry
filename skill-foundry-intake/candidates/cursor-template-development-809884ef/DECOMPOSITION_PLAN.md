# Decomposition Plan — CursorTemplateDevelopment @ 809884ef

This is a **proposal for human review**, based only on verified source
content from the static inspection. No files have been copied yet. Nothing
here is approved.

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

## 1. presentation-authoring

- **Purpose:** Core presentation-creation workflow and instructions.
- **Supporting upstream paths:** `.cursor/skills/deck-builder/SKILL.md`,
  `create.md`, `update.md`.
- **Dependencies:** None beyond the AI tool itself for the HTML path;
  PowerShell for the documented image-embedding procedure.
- **Inputs:** Topic, key messages, slide count, images (create); change
  instructions plus existing 4-file set (update).
- **Outputs:** 4 HTML files (deck, notes, tiles, launcher).
- **Tests available:** None (manual checklist only).
- **Tests missing:** Any automated or repeatable test.
- **Generic or Autodesk-specific:** Mixed — slide-template structure is
  generic; brand styling is Autodesk-specific (see `autodesk-brand-pack`).
- **Portable or environment-specific:** Mostly portable (HTML/CSS/JS
  output); the update-mode image-embedding procedure is PowerShell-only.
- **Recommended action:** **normalize** — separate the generic
  slide-template/workflow logic from Autodesk brand specifics and from the
  PowerShell-only image procedure before considering promotion. Does not
  produce native PowerPoint, so cannot alone satisfy the "preferred
  capability" as stated.

## 2. presentation-story-contract

- **Purpose:** Narrative planning and story structure for a presentation.
- **Supporting upstream paths:** `Development Rules&References/Storytelling/`
  (reference material) and `deck-review/knowledge/storytelling-*` (used
  only for review, not creation).
- **Dependencies:** None.
- **Inputs/Outputs:** Not defined anywhere as a creation-time contract.
- **Tests available / missing:** None either way — no contract file exists
  to test.
- **Generic or Autodesk-specific:** Generic (frameworks like Pyramid
  Principle, SCQA are industry-standard, not Autodesk-specific).
- **Portable or environment-specific:** Portable (plain Markdown
  reference).
- **Recommended action:** **investigate** — no creation-time story contract
  exists in the source at all; this component would have to be designed
  largely from scratch, only informed by the review-side frameworks that
  do exist.

## 3. presentation-design-contract

- **Purpose:** Slide design rules and deck schema.
- **Supporting upstream paths:** `deck-builder/create.md` (12 slide-type
  templates, visual rules), the in-HTML `notes` array / `SYNC_KEY`
  structure.
- **Dependencies:** None.
- **Inputs/Outputs:** Implicit HTML/JS structure, not a separate schema
  file.
- **Tests available / missing:** Missing — no schema validation exists.
- **Generic or Autodesk-specific:** Generic slide-type structure, with
  Autodesk-specific visual rules layered on top.
- **Portable or environment-specific:** Portable in principle, but
  currently expressed only as inline HTML/CSS/JS embedded in `create.md`,
  not as an independent, tool-agnostic schema.
- **Recommended action:** **split** — extract the slide-type structure and
  visual rules into an independent, renderer-agnostic design contract,
  separate from any specific HTML or PowerPoint implementation.

## 4. pptx-renderer

- **Purpose:** Native PowerPoint generation.
- **Supporting upstream paths:** `scripts/docs/build-pptx.ps1`,
  `scripts/docs/_common.ps1`, `autodesk-reference.pptx`/`.potx`.
- **Dependencies:** Pandoc (external CLI), PowerShell, the reference
  `.pptx` document.
- **Inputs:** Markdown file(s), output directory, reference doc path.
- **Outputs:** `.pptx` file(s).
- **Tests available:** A `-DryRun` switch exists (prints the Pandoc
  command without executing) — useful for verification but not a
  correctness test.
- **Tests missing:** Any check that the produced `.pptx` is visually or
  structurally correct.
- **Generic or Autodesk-specific:** The Pandoc-invocation logic is generic;
  only the default reference document is Autodesk-specific.
- **Portable or environment-specific:** Environment-specific — requires
  Pandoc and PowerShell to be separately installed; not verified on
  macOS/Linux.
- **Recommended action:** **investigate** — this is the only path in the
  repository that produces real `.pptx` output, but it has none of
  `deck-builder`'s narrative/branding/slide-template intelligence. Worth
  evaluating as one possible rendering backend, but not yet proven
  sufficient alone, and its actual output quality was not verified (no
  execution performed).

## 5. presentation-asset-tools

- **Purpose:** Asset discovery and retrieval.
- **Supporting upstream paths:** `deck-builder/update.md`'s
  local-file/remote-URL-to-base64 procedure.
- **Dependencies:** PowerShell (`Invoke-WebRequest`, `[IO.File]`).
- **Inputs:** A file path or URL.
- **Outputs:** A base64 data URL string.
- **Tests available / missing:** None either way.
- **Generic or Autodesk-specific:** Generic.
- **Portable or environment-specific:** Environment-specific
  (PowerShell-only).
- **Recommended action:** **adapt** — reimplement the same intent
  (embed/reference an asset) in a portable way, rather than carrying the
  PowerShell-only version forward as canonical.

## 6. autodesk-brand-pack

- **Purpose:** Autodesk-specific brand configuration and approved assets.
- **Supporting upstream paths:**
  `Development Rules&References/Autodesk Brand Guidelines/` (guidelines +
  logo library), `deck-builder/resources/autodesk-logo.svg`,
  `deck-builder/create.md`'s brand-rules section,
  `autodesk-reference.pptx`/`.potx`, Word reference templates.
- **Dependencies:** None.
- **Inputs/Outputs:** Static reference assets and rules.
- **Tests available / missing:** None either way.
- **Generic or Autodesk-specific:** Entirely Autodesk-specific.
- **Portable or environment-specific:** Portable content, but large — see
  `ASSET_AND_SIZE_REVIEW.md` for the size-management recommendation.
- **Recommended action:** **retain** (as a separately managed brand pack,
  not inline with any single skill) — subject to resolving the unknown
  license/rights status first (see `INTAKE_DECISION.md`).

## 7. presentation-quality-assurance

- **Purpose:** Validation, rendering checks, and regression tests.
- **Supporting upstream paths:** `deck-builder`'s manual QA checklists in
  `create.md`/`update.md`; the entire `deck-review` skill and its
  `knowledge/` subtree (rubrics, review tracks, storytelling frameworks).
- **Dependencies:** None beyond the AI tool itself.
- **Inputs:** A finished deck (`.pptx`/`.pdf` for `deck-review`; the 4 HTML
  files for `deck-builder`'s own checklist).
- **Outputs:** Structured review findings (`deck-review/output/`, empty in
  this snapshot) or a pass/fail against the manual checklist.
- **Tests available:** None automated for either.
- **Tests missing:** Everything — no automated test exists anywhere in
  this area.
- **Generic or Autodesk-specific:** `deck-review`'s frameworks/rubrics are
  generic; nothing QA-related is Autodesk-specific.
- **Portable or environment-specific:** Portable (Markdown-based
  knowledge, no OS dependency).
- **Recommended action:** **retain** `deck-review` as a candidate
  independent QA component (it already operates on finished `.pptx`/`.pdf`
  files, decoupled from any specific renderer); **normalize** the
  `deck-builder` checklists if `deck-builder`-style output is retained in
  any form.

## 8. presentation-tool-adapters

- **Purpose:** Claude Code, Cursor, Copilot, and ChatGPT-specific
  instructions.
- **Supporting upstream paths:** `.cursor/skills/deck-builder/.claude-plugin/plugin.json`
  (Claude), the `.cursor/skills/*/SKILL.md` + `.cursor/rules/*.mdc`
  conventions (Cursor). No Copilot or ChatGPT adapters exist.
- **Dependencies:** None.
- **Inputs/Outputs:** Tool-specific packaging metadata.
- **Tests available / missing:** None either way.
- **Generic or Autodesk-specific:** Generic (packaging mechanics), not
  Autodesk-specific.
- **Portable or environment-specific:** By definition tool-specific — that
  is their purpose.
- **Recommended action:** **adapt** — keep as thin, tool-specific wrappers
  around whatever canonical presentation-authoring/design/render
  components are eventually normalized; write new Copilot/ChatGPT adapters
  rather than assuming the Cursor/Claude ones generalize.

## Explicitly excluded from this decomposition

- `tmp/` (scratch/extraction data, personal paths, no deliverable value)
- `scripts/__pycache__/*.pyc` (build artifact)
- `Development Rules&References/Archimate/`, `BPMN/`, `UML/`,
  `Architecture Diagrams/`, `Architecture Patterns/`, `Desktop API
  Reference/`, `Platform API Documentation/` (unrelated to presentations;
  a separate intake candidate if ever pursued)
- `scripts/deploy.ps1`, `scripts/smoke-test.ps1`,
  `scripts/copy_template_folders.py`/`.json` (generic project-template
  tooling, unrelated to presentations, and the `.json` config contains
  personal paths)
- `Outputs/`, `Documentation/` (empty placeholders)
