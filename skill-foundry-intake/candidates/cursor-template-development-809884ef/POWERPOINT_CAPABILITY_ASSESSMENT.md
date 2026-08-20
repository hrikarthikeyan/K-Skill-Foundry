# PowerPoint Capability Assessment — CursorTemplateDevelopment @ 809884ef

**CursorTemplateDevelopment is a preferred candidate source only. It is not
approved, not promoted, and not production-ready.** This assessment is based
entirely on static reading of the source at commit `809884ef`; no renderer,
build script, or Pandoc conversion was executed.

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

## Where the "Brand Presentation Agent" begins

There is no single file named "Brand Presentation Agent" in this repository.
The closest match is `.cursor/skills/deck-builder/SKILL.md`, which is the
agent entry point for the HTML-deck-building skill. A second, unconnected
path, `scripts/docs/build-pptx.ps1`, is the entry point for producing an
actual `.pptx` file, but it is a manual documentation-build script, not an
agent skill with its own instructions file.

## Primary instruction files

- `deck-builder`: `SKILL.md` (entry/routing) → `create.md` (new decks,
  726 lines, templates + brand rules + QA checklist) or `update.md`
  (existing decks, 101 lines).
- `build-pptx.ps1`: `scripts/docs/build-pptx.ps1` plus the shared helper
  `scripts/docs/_common.ps1`. Documented in `scripts/docs/README.md`.

## Expected inputs

- `deck-builder`: a natural-language topic and key messages from the user's
  prompt (create mode), or a set of change instructions plus the existing
  four HTML files (update mode).
- `build-pptx.ps1`: one or more Markdown file paths (`-InputFiles`), an
  output directory, and a reference `.pptx` (defaults to
  `Development Rules&References/LaTeX/PowerPoint/Autodesk PowerPoint
  Reference Template/autodesk-reference.pptx`).

## Outputs

- `deck-builder`: four self-contained HTML files per deck
  (`[slug]-deck.html`, `[slug]-notes.html`, `[slug]-tiles.html`,
  `OPEN THIS.html`). **No `.pptx` is produced.**
- `build-pptx.ps1`: one `.pptx` file per input Markdown file, written to
  `Documentation/build/` (git-ignored).

## Intermediate files or contracts

Neither path defines a structured intermediate contract (e.g. a JSON or
YAML "story plan" or "slide spec" that a separate renderer consumes).
`deck-builder`'s only structured state is the in-HTML JavaScript `notes`
array and `SYNC_KEY` string, which the agent reads and rewrites directly.

## How presentation narrative is planned

Not really addressed. `deck-builder/create.md` takes the topic and key
messages as given and maps them onto slide templates; there is no dedicated
narrative-structuring step or file. Storytelling frameworks
(`deck-review/knowledge/storytelling-frameworks/`) exist only on the
**review** side, and are not invoked during creation.

## How visual design is specified

`deck-builder/create.md`'s "Autodesk Brand Reference" and "Visual Rules"
sections specify colors (black/white dominant, `#FFFF00` accent ≤15%),
Artifakt Legend/Element typography (with an Arial fallback), and 12 named
slide-type templates with example HTML/CSS markup.

## How PowerPoint is rendered

- `deck-builder` does not render PowerPoint at all — its "rendering" is
  writing HTML/CSS/JS text files, viewed in a browser.
- `build-pptx.ps1` does not render PowerPoint itself either — it shells out
  to the external `pandoc` binary (`--from=gfm --to=pptx`), which performs
  the actual OOXML generation using the reference `.pptx`'s built-in
  layouts and styles.

## Whether text and shapes remain editable

- `deck-builder` output is HTML text — trivially editable as text/CSS, but
  it is not a PowerPoint file, so "editable shapes in PowerPoint" does not
  apply.
- `build-pptx.ps1`'s output is a genuine `.pptx`; Pandoc's Markdown-to-PPTX
  conversion generally produces editable text placeholders based on the
  reference document's slide layouts, but this was **not verified** here
  since no conversion was run. Whether complex shapes, diagrams, or custom
  positioning remain editable depends on Pandoc's converter and the
  reference template's layout definitions, not on any logic in this
  repository.

## How charts and diagrams are created

`deck-builder`'s "Data Chart" slide type is static inline HTML/CSS/SVG
markup, not a data-driven charting library. `build-pptx.ps1` has no
chart-generation logic at all — any charts would have to already exist as
images or text/tables in the source Markdown.

## How brand assets are selected

`deck-builder` embeds its own bundled `resources/autodesk-logo.svg`
directly and instructs the agent to convert any other user-supplied images
to base64 data URLs. There is no automatic selection from the broader
`Development Rules&References/Autodesk Brand Guidelines/Logos/` library —
that library is a general reference, not wired into the skill.

## How quality assurance is performed

Both `create.md` and `update.md` end with a manual checklist for the AI
agent to self-verify (e.g. slide/notes/tiles counts matching, `SYNC_KEY`
consistency, image embedding rules, accent-color ratio). This is a
**checklist, not an automated test** — nothing executes or measures these
conditions in code. `deck-review` provides a more substantive review
methodology (storytelling frameworks, rubrics, review tracks) but only for
already-created decks, and it is not wired to run automatically after
`deck-builder` produces one.

## Whether deterministic or repeatable rendering tests exist

No. No automated test, CI configuration, or repeatable rendering-comparison
mechanism was found for either `deck-builder` or `build-pptx.ps1`.

## How the repository handles updates to existing presentations

Only `deck-builder` addresses this, via `update.md`: read all four existing
files, extract slide count / `SYNC_KEY` / notes-array length, apply the
requested change, then regenerate the tiles and launcher files so all four
stay in sync. `build-pptx.ps1` has no update concept — it always generates
a fresh `.pptx` from Markdown.

## Generic vs. Autodesk-specific vs. tool-specific

- **Generic:** the 12 slide-template structures in `deck-builder/create.md`
  (cover, hero, split, etc.) are generic patterns, only styled with
  Autodesk branding; `build-pptx.ps1`'s Pandoc-invocation logic is entirely
  generic.
- **Autodesk-specific:** the brand color/typography/logo rules, the bundled
  logo SVG, and the `autodesk-reference.pptx`/`.potx` reference documents.
- **Claude-specific:** only `.cursor/skills/deck-builder/.claude-plugin/plugin.json`
  (Claude Code plugin metadata for marketplace installation).
- **Cursor-specific:** the entire `.cursor/skills/` and `.cursor/rules/`
  layout and `.mdc`/`SKILL.md` conventions that both `deck-builder` and
  `deck-review` depend on to be invoked at all.
- **Environment/personal-path dependent:** `deck-builder/update.md`'s image
  embedding snippet is Windows PowerShell syntax
  (`[IO.File]::ReadAllBytes('C:\path\to\image.jpg')`); `build-pptx.ps1` and
  its sibling scripts require `pwsh` and external tools (Pandoc, a LaTeX
  engine) that are not bundled and were not verified as available.

## Recommendation on primary vs. adapter role

- **Neither existing path is ready to become the primary central
  presentation system as-is.** `deck-builder` never produces native
  PowerPoint; `build-pptx.ps1` produces native PowerPoint but has no
  narrative, branding-decision, or agent-driven logic — it is a thin
  wrapper around Pandoc plus a reference template.
- A plausible future direction (for the decomposition-review stage, not
  decided here) is to treat `deck-builder`'s brand/slide-template knowledge
  and QA checklist as candidate input to a **new, dedicated native-`.pptx`
  renderer**, while `build-pptx.ps1`'s Pandoc + reference-template approach
  is evaluated as one possible rendering backend among others.
- `deck-review` is a reasonable candidate to become a **quality-assurance
  adapter/service** independent of whichever renderer is chosen, since it
  already operates on finished `.pptx`/`.pdf` files rather than being
  coupled to `deck-builder`'s HTML format.

This is an assessment of what exists in the source, not a recommendation to
adopt, promote, or integrate any of it.
