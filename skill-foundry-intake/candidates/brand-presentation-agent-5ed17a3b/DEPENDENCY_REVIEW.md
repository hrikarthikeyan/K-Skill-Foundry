# Dependency Review — BrandPresentationAgent_01 @ 5ed17a3b

No dependency was installed, upgraded, or executed during this review.

## Runtime languages

- **Python** — all 9 scripts. No minimum version stated anywhere (no
  `pyproject.toml`, `setup.py`, or `python_requires`).
- **PowerShell** — one script only (`scripts/render_qa.ps1`, an optional
  Windows-only QA path).

## Required Python version

Not specified anywhere. **Unknown.**

## Package manifest

`requirements.txt` — a single, flat, fully version-pinned (`==`) list:

| Package | Version | Purpose |
|---|---|---|
| `python-pptx` | `1.0.2` | Assembly (`render_deck.py`) — **Required** |
| `matplotlib` | `3.11.0` | Charts (`make_chart.py`) — **Required** |
| `numpy` | `2.5.0` | Charts — **Required** |
| `Pillow` | `12.2.0` | Image handling (`fetch_assets.py` + shared) — **Required** |
| `svglib` | `2.0.2` | Vector graphics chain (`make_graphic.py`) — **Required** |
| `reportlab` | `5.0.0` | Vector graphics chain — **Required** |
| `pymupdf` | `1.28.0` | Vector graphics chain — **Required** |

Every dependency the pipeline actually needs is declared and version-pinned
in one place — a stronger practice than CursorTemplateDevelopment, which
had an undeclared `python-docx` dependency and no pinning anywhere.

## Lock files

None beyond the `==` pins in `requirements.txt` itself (no `requirements.lock`
or `poetry.lock`); given the flat, small dependency list this is a
reasonable approach rather than a gap.

## External command-line tools

- **LibreOffice (`soffice`)** — required for the documented, portable QA
  render path (`--headless --convert-to pdf`). Not bundled.
- **Poppler (`pdftoppm`)** — required alongside LibreOffice to convert the
  QA PDF to per-slide images. Not bundled.
- **PowerShell + PowerPoint (COM automation)** — optional, Windows-only,
  higher-fidelity alternative QA path via `render_qa.ps1`. Requires
  PowerPoint actually installed, not just PowerShell.

## Office / PowerPoint dependencies

`python-pptx` is a pure-Python OOXML library — it does not require
PowerPoint or any Office installation to *produce* a `.pptx`. PowerPoint
(or LibreOffice) is only needed for the QA rendering step, not for
generation itself. This is a meaningfully lighter dependency footprint
than CursorTemplateDevelopment's `build-pptx.ps1`, which requires Pandoc
(an external non-Python binary) just to produce the file at all.

## Image tools

`Pillow` for raster handling (cropping, aspect-aware cover-cropping per
`work/log.md`'s "_add_cover_image helper" entry).

## Chart tools

`matplotlib` + `numpy`, styled from `brand.json` rcParams.

## Network services / APIs

- `scripts/fetch_assets.py` and `scripts/fetch_product_logo.py` download
  from Autodesk's Widen-hosted DAM CDN (`autodesk.widen.net`) using the
  URLs embedded in `assets/manifest.json` — see `SECURITY_STATIC_REVIEW.md`
  for the access-identifier finding on those URLs.
- `brand.json.image_gen.endpoint` is explicitly `null` — no image-
  generation API is currently wired up; the note in `brand.json` explicitly
  instructs not to fabricate one.
- No other network calls were found in any script.

## APIs / MCP servers

None. `CLAUDE.md`'s portability rules explicitly forbid relying on MCP
servers or model-specific tools — every capability is a plain CLI.

## Environment variables

None found referenced in any script (a deliberate contrast to
CursorTemplateDevelopment's `MIRO_ACCESS_TOKEN` pattern — this repository
keeps its one credential-like value in a data file, not an environment
variable, which is its own tradeoff — see `SECURITY_STATIC_REVIEW.md`).

## Build commands

None in the traditional sense — `render_deck.py` is invoked directly as a
CLI, no build step precedes it.

## Test commands

`python scripts/check_portability.py` (optionally `--deck
work/deck-qbr.json` to target a specific deck for the determinism check).
Not executed in this phase.

## Version pinning

**All 7 declared dependencies are exactly pinned** (`==`), with no ranges.
This is stronger dependency hygiene than CursorTemplateDevelopment, whose
only two `requirements-*.txt` files (both unrelated to presentations) used
open-ended `>=` pins.

## Missing dependency declarations

- LibreOffice, Poppler, and PowerShell/PowerPoint are all required for
  various QA paths but are **not declared anywhere** as prerequisites
  beyond prose in `README.md`/`CLAUDE.md` — there is no manifest,
  version-check script, or `requirements`-style declaration for these
  external tools (unlike the Python packages, which are fully pinned).
- No Python minimum-version constraint is declared.

## Dependency classification summary

| Dependency | Classification |
|---|---|
| `python-pptx`, `matplotlib`, `numpy`, `Pillow`, `svglib`, `reportlab`, `pymupdf` | Required (pinned in `requirements.txt`) |
| LibreOffice + Poppler | Required for the portable QA path; undeclared as a formal dependency |
| PowerShell + PowerPoint (COM) | Optional (Windows-only alternative QA path) |
| Python interpreter | Required; version unspecified |
