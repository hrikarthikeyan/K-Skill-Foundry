# Comparison with CursorTemplateDevelopment

Source for the CursorTemplateDevelopment side of this comparison: the
published intake reports on branch `intake/cursor-template-development-809884ef`
(commit `809884ef`), read via `git show` without checking out or merging
that branch.

| Dimension | BrandPresentationAgent_01 | CursorTemplateDevelopment |
|---|---|---|
| **HTML deck generation** | None — no HTML output path exists. | Yes — `deck-builder` produces a 4-file self-contained HTML deck (deck, notes, tiles, launcher). |
| **Native PowerPoint generation** | Yes — `scripts/render_deck.py` (`python-pptx`), agent-driven, token-based, with a documented two-pass contract. | Only via `build-pptx.ps1`, a generic Pandoc + reference-template converter with no agent/narrative logic. |
| **Narrative planning** | Yes — `story.json` is a dedicated, schema-documented contract with a mandatory user-confirmation checkpoint. | No dedicated creation-time narrative contract; storytelling frameworks exist only on the review side (`deck-review`). |
| **Design contracts** | Yes — `deck.json`, fully `$token`-based, explicit coordinate/element schema, asset-path validation at render time. | No separate design contract; slide templates and brand rules exist as prose inside `deck-builder/create.md`. |
| **Autodesk branding** | Comprehensive, structured `brand.json` token system (colors, fonts, type scale, spacing, logo, imagery, confidentiality, charts). | Prose-only brand rules inside one skill's `create.md`; no separate token file. |
| **Asset handling** | Structured `assets/manifest.json` (~6,850 entries) with explicit rights/permitted-use metadata per entry; on-demand fetch scripts. | A single bundled SVG logo plus a large, unstructured Autodesk logo folder with no rights metadata and no programmatic search/fetch tooling. |
| **Quality assurance** | Documented QA loop (render → image inspection against a 6-point checklist → one bounded fix cycle) plus a code-level asset-existence validator. | A manual, unenforced QA checklist inside `create.md`/`update.md`; a separate, unintegrated `deck-review` skill for reviewing already-finished decks. |
| **Determinism** | Yes — `scripts/check_portability.py` includes an actual cold-start determinism test (renders the same `deck.json` twice, diffs output). | None found anywhere. |
| **Portability** | Explicit cross-agent design (Claude Code, Codex, ChatGPT) with a self-enforcing portability test script; pure-Python graphics chain chosen specifically to avoid a native dependency. | PowerShell-only for both the native-`.pptx` path and the image-embedding procedure; no cross-agent design or self-test. |
| **Dependencies** | 7 Python packages, all exactly version-pinned in one `requirements.txt`. | Pandoc + a LaTeX engine (external, unpinned, undeclared as a formal Python dependency) plus an undeclared `python-docx` import. |
| **Test coverage** | One real, code-level test (`check_portability.py`, not executed in this phase, but genuinely exists as code). | No test of any kind found. |
| **Update workflow** | Not explicitly documented — implied re-run of `render_deck.py` after editing `deck.json`. | Explicitly documented in `deck-builder/update.md`, including sync-count validation across the 4 output files. |
| **Tool-specific assumptions** | Minimal in the core pipeline; one optional Windows-only QA script (`render_qa.ps1`) with a documented portable alternative. | PowerShell required throughout, with no documented alternative for the image-embedding procedure. |

## Capabilities unique to BrandPresentationAgent_01

- A genuine two-contract (story/design) architecture with a mandatory
  human-confirmation checkpoint.
- Native, editable PowerPoint text and shapes produced directly (not via
  an external converter).
- A structured, rights-aware asset-manifest system.
- A real determinism test and a real cross-agent portability self-test.
- Fully version-pinned dependencies.

## Capabilities unique to CursorTemplateDevelopment

- A working HTML-based deck format with speaker notes and a tile/overview
  view — BrandPresentationAgent_01 has no speaker-notes capability at all.
- An explicit, documented update workflow for revising an existing deck in
  place.
- A more developed independent deck-*review* methodology (`deck-review`'s
  storytelling frameworks and review-track rubrics) than anything found in
  BrandPresentationAgent_01, which has no equivalent review-of-existing-decks
  capability.

## Useful components to retain from both

- From BrandPresentationAgent_01: the story/design contract architecture,
  the native renderer, the brand-token system, the asset manifest, and the
  determinism/portability test approach.
- From CursorTemplateDevelopment: the `deck-review` methodology (storytelling
  frameworks + review-track rubrics) as an independent QA capability, and
  the speaker-notes concept (not present in BrandPresentationAgent_01 at
  all) as a gap to fill when normalizing the renderer.

## Which repository is the stronger candidate for primary native PowerPoint?

**BrandPresentationAgent_01**, clearly. It is purpose-built for exactly the
stated preferred capability (native, editable PowerPoint via an
agent-driven, brand-token-based, two-contract pipeline), has materially
better dependency hygiene, has an actual determinism test, and has no
personal-path or repository-housekeeping issues. CursorTemplateDevelopment's
only true native-PowerPoint path is a generic, un-opinionated Pandoc
conversion script with no agent intelligence of its own.

## Why the repositories must remain separate upstream sources

They serve different, non-overlapping purposes and have different owners
(`isaace` vs. `consulting`). CursorTemplateDevelopment is a broad,
general-purpose Cursor project template with presentation capability as a
small subset; BrandPresentationAgent_01 is a focused, single-purpose
presentation-generation system. Merging their tracking or treating one as
a subset of the other would obscure provenance and make future upstream
updates to either impossible to reason about independently. Per
`skill-foundry-central/decisions/ADR-0003` and `ADR-0004`, both remain
registered as distinct, independently tracked upstream sources.
