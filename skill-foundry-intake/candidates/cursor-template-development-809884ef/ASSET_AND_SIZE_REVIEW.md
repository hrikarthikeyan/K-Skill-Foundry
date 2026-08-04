# Asset and Size Review — CursorTemplateDevelopment @ 809884ef

## Total repository size

- Working tree (excluding `.git`): approximately **148 MB**
- `.git` (shallow, depth-1 clone): approximately **128 MB**
- Combined temporary clone: **276 MB**

## Asset folders

- `Development Rules&References/Autodesk Brand Guidelines/Logos/` — the
  main brand-asset library (primary, alternate, and "design-make-platform"
  logo variants, each in print-vector EPS, screen-raster PNG, and
  screen-vector SVG forms).
- `.cursor/skills/deck-builder/resources/` — one file, the skill's own
  bundled `autodesk-logo.svg`.
- `tmp/` — extracted media from `.docx`/`.dotx` scratch work (not a
  reusable asset folder).

## Counts

| Asset type | Count |
|---|---|
| Image files (PNG + SVG + EPS + JPEG combined) | 476 (425 PNG, 19 SVG, 28 EPS, 4 JPEG) |
| PowerPoint files (`.pptx`) | 1 (`autodesk-reference.pptx`, the Pandoc reference doc) |
| PowerPoint templates (`.potx`) | 2 |
| PDF files | 7 (all specification/reference documents, none are example presentations) |
| Font files | 0 — no embedded font files; `deck-builder` relies on Artifakt Legend/Element with an Arial system-font fallback |
| Logos | Approximately 60 logo asset files across the three Logos subfolders |
| Templates | 2 PowerPoint (`.potx`), 2 Word (`.dotx`), plus 1 LaTeX/Pandoc template (`template.tex`) and 1 Pandoc template (`pandoc-template.tex`) |
| Example outputs | None found for `deck-builder` or `build-pptx.ps1`. `deck-review/input/` and `output/` are present but empty (only `.gitkeep`) |
| Large files (>1 MB) | At least 15 (see `REPOSITORY_INVENTORY.md` for the top 6; roughly a dozen more Autodesk logo EPS files are 1.2-1.9 MB each) |

## Duplicate-looking filenames

- Three parallel PDF/spec documents for BPMN (`BPMN 2.0 Standards.pdf`,
  `OMG BPMN - Specification.pdf`, `BPMN Complete Elements Poster.pdf`,
  `Introduction to BPMN.pdf`, `BPMN 2 0 Getting Started Guide.pdf`) —
  likely intentionally distinct references, not true duplicates, but not
  independently verified.
- The Autodesk logo library repeats the same logo across three format
  families (EPS/PNG/SVG) and two color modes (black/white) for each of
  three logo variants (primary, alternate, design-make-platform) — this is
  expected redundancy for a brand-asset kit, not accidental duplication.
- `tmp/dotx-base-expanded/` and `tmp/dotx-working-expanded/` contain
  near-identical expanded Office XML trees (two snapshots of the same
  extraction work) — this does look like accidental/leftover duplication.

## Rights, license, or permitted-use metadata

None found. No license file, rights statement, or usage-permission
metadata accompanies the Autodesk Brand Guidelines logo files or the
PowerPoint/Word reference templates. Since these are Autodesk's own brand
assets referenced from an Autodesk-owned repository, internal use is
plausible, but this was **not confirmed** — see `INTAKE_DECISION.md`.

## Suitability for packaging inside individual skills

The `deck-builder` skill's own bundled asset (`resources/autodesk-logo.svg`)
is small (a single SVG) and already scoped correctly for packaging inside
an individual skill. The broader `Autodesk Brand Guidelines/Logos/` library
is **not** suitable for bundling inside an individual skill — it is large,
serves multiple use cases beyond presentations, and would bloat any skill
package that included it wholesale.

## Whether large assets should remain in a separately managed brand pack

Yes. The logo library, the `autodesk-reference.pptx`/`.potx` templates, and
the Word reference templates are exactly the kind of shared,
multi-consumer assets that belong in a separately managed brand pack
(see `DECOMPOSITION_PLAN.md`, `autodesk-brand-pack`) rather than duplicated
into each presentation-related skill.

## Whether raw assets should be excluded from the central Git repository

Yes, for several reasons found during this review:

- The single largest file (40.2 MB `OneDrive_1_3-23-2026.zip`) and several
  multi-megabyte specification PDFs are entirely unrelated to the
  presentation capability and should not be carried into any
  presentation-focused component.
- `tmp/`'s extracted media and expanded Office XML (hundreds of PNGs) are
  scratch data, not deliverables, and should be excluded outright.
- Even the relevant brand assets (logos, `.potx`/`.pptx` templates) are
  large enough in aggregate that they warrant a dedicated, size-managed
  brand-pack component rather than being committed inline with instruction
  files.

## Limitation

Font rendering, image visual content, and the internal layout/theme
contents of the `.pptx`/`.potx`/`.dotx` files were **not manually opened or
reviewed** — this assessment is based on file listing, extension, and size
only, as required for this static-inspection phase. No font files were
found to extract or redistribute, so the restriction against sharing font
files did not arise in practice.
