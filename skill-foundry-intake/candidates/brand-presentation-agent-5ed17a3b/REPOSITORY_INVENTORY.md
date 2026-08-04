# Repository Inventory — BrandPresentationAgent_01 @ 5ed17a3b

Full per-file listing (mode, Git object type, object ID, size, path) is in
`git-tree.tsv`, generated from `git ls-tree -r -l` at the inspected commit.
This file summarizes it.

## Totals

- **Total tracked files:** 1,013
- **Total working-tree size (excluding `.git`):** approximately 96 MB
  (shallow clone total was 148 MB, of which `.git` is about 52 MB)
- **Symlinks:** none found
- **Git submodules:** none
- **Git LFS pointer files:** none
- **Hidden files/folders at top level:** `.gitignore` only

## Top-level folders

| Item | Contents |
|---|---|
| `CLAUDE.md` / `AGENTS.md` | The agent contract — byte-identical (confirmed via `diff`) |
| `README.md` | Human-facing map of the system |
| `brand.json` | Hard design tokens: colors, fonts, type scale, spacing, logo, imagery, confidentiality, chart styling, image-gen config |
| `design-system.md` | Soft design rules: composition principles, narrative library, native diagram catalog |
| `requirements.txt` | Pinned Python dependencies |
| `assets/` | Brand images, icons, logos, and the asset manifest |
| `data/source/` | Raw DAM CSV/docx exports kept for provenance (not the queried artifact) |
| `scripts/` | 10 tool scripts (9 Python + 1 PowerShell) |
| `skill/` | Machine-generated tool manifest (`tools.json`) for cross-agent function-calling, plus `README.md` |
| `work/` | Current and demo `story.json`/`deck.json` contract pairs, plus an append-only decision log (`log.md`) |
| `out/` | Rendered `.pptx` decks and QA slide images |

## File types (from the extension histogram)

| Type | Count | Notes |
|---|---|---|
| PNG | 871 | Brand icons (224, black+white pairs), logos, QA slide-render images |
| JPG | 55 | Brand photography |
| EPS | 26 | Autodesk logo vector files (print) |
| SVG | 16 | Autodesk logo vector files (screen) |
| JSON | 16 | `brand.json`, `skill/tools.json`, `assets/manifest.json`, `work/story*.json`/`deck*.json` contract pairs, one chart spec |
| Python | 9 | All in `scripts/` |
| `.pptx` | 6 | 5 rendered decks in `out/` plus 1 Office lock file (`out/~$bcworkshop.pptx`) |
| Markdown | 6 | `README.md`, `CLAUDE.md`, `AGENTS.md`, `design-system.md`, `skill/README.md`, `work/log.md` |
| CSV | 3 | Raw DAM exports in `data/source/` |
| Plain text | 2 | `requirements.txt`, `work/_workshop_dump.txt` |
| PowerShell | 1 | `scripts/render_qa.ps1` |
| DOCX | 1 | `data/source/Workshop Presentation Redesigning BC Methods.docx` |
| YAML / TOML | 0 | None found |
| Fonts | 0 | None bundled — relies on system-installed Artifakt Element with an Arial fallback (`font_mode: custom \| fallback` in `brand.json`) |
| Executable-bit files | 0 | No file in the tree has the executable bit set |
| Symlinks | 0 | None |

## Markdown and agent instruction files

`CLAUDE.md` and `AGENTS.md` are the canonical agent contract (byte-identical
— this is itself verified by the repository's own `check_portability.py`
tool, though that tool was not executed here). `README.md` is the
human-facing overview. `design-system.md` documents composition rules and
the narrative/diagram libraries referenced by the contract. `skill/README.md`
explains the generated tool manifest. `work/log.md` is the append-only
decision history.

## Package manifests and lock files

`requirements.txt` pins exact versions (`==`) for all 6 required Python
packages. There is no separate lock file, but exact pinning serves the same
purpose for a small, flat dependency set. No `package.json` or other
non-Python manifest exists.

## PowerPoint and other Office files

- `out/deck.pptx`, `out/proposal.pptx`, `out/architecture.pptx`,
  `out/bcworkshop.pptx`, `out/qbr.pptx` — five rendered example decks,
  produced by `scripts/render_deck.py` from the corresponding
  `work/deck-*.json` contracts.
- `out/~$bcworkshop.pptx` — a Microsoft Office temporary lock file (165
  bytes). This should not have been committed; it is leftover from a local
  PowerPoint session and has no content value.
- `data/source/Workshop Presentation Redesigning BC Methods.docx` — a raw
  source document, not a template.

## Images, logos, and brand assets

871 PNGs and 55 JPGs, plus 26 EPS and 16 SVG vector logo files — see
`BRAND_AND_ASSET_REVIEW.md` for the full breakdown, including the
~6,850-entry `assets/manifest.json` index (13.0 MB) covering images not
directly checked into the repository.

## Test files

No files under a `tests/` folder or named `test_*`/`*_test.py` exist.
`scripts/check_portability.py` functions as a self-contained acceptance
test (see `QUALITY_ASSURANCE_REVIEW.md`), but it is a top-level script, not
a conventional test suite.

## Example files

`work/story-architecture.json`, `work/story-bcworkshop.json`,
`work/story-proposal.json`, `work/story-qbr.json` and their matching
`deck-*.json` files are worked examples from development, each with a
corresponding rendered `.pptx` in `out/`. `out/qa/Slide*.PNG` and
`slide-*.png` are QA-render examples from at least two different QA runs
(two naming conventions present — see limitation note below).

## Generated / non-deliverable files

- `out/~$bcworkshop.pptx` (Office lock file — housekeeping issue, should be
  removed/ignored upstream).
- `out/qa/*.PNG` / `*.png` and `out/qbr/assets/burn.png` are generated QA
  and chart outputs, reasonable to keep as examples but not source material.
- `.gitignore` excludes `/Example/` (described in `README.md` as "hundreds
  of MB of pre-M1 reference decks, already fully distilled into
  design-system.md") and `/dist/` (packaged test bundles) — neither is
  present in this clone, consistent with the ignore rule.

## Large files

The two largest tracked files are `assets/manifest.json` (13.0 MB) and
`data/source/Brandpictures.csv` (10.05 MB). The next largest are individual
Autodesk logo EPS files (~1.3–1.9 MB each) and a handful of brand-campaign
PNGs (~1.6–1.8 MB each). No file approaches the scale of
CursorTemplateDevelopment's 40 MB unrelated ZIP — see
`CURSOR_TEMPLATE_COMPARISON.md`.

## Limitation

Image, logo, and `.pptx` contents were **not manually opened**. This
inventory is based on file listing, extension, size, and — for JSON/text
files — direct reading. The two different QA slide-image naming
conventions (`Slide1.PNG` uppercase-extension vs. `slide-01.png`
lowercase, zero-padded) were not reconciled; both appear to be genuine QA
runs from different points in development (see `work/log.md`), not
duplicates, but this was not independently confirmed by opening the
images.
