# PowerPoint Renderer Assessment — BrandPresentationAgent_01 @ 5ed17a3b

The renderer was **not executed** during this static-inspection phase.
Every statement below is based on reading `scripts/render_deck.py`'s source
and docstring, and `CLAUDE.md`.

## Rendering language and scripts

Python, via the `python-pptx` library (pinned `==1.0.2`). Single script:
`scripts/render_deck.py`. Supporting Asset Pass scripts:
`make_chart.py` (matplotlib), `make_graphic.py` (svglib → reportlab →
pymupdf).

## Expected inputs

`work/deck.json` (or any `deck-*.json`), plus an implicit `brand.json`
(overridable via `--brand`). Usage per the module docstring:
`python scripts/render_deck.py work/deck.json -o out/deck.pptx [--brand brand.json]`.

## Produced outputs

A `.pptx` file at the path given by `-o`. Five example outputs already
exist in `out/`: `deck.pptx`, `proposal.pptx`, `architecture.pptx`,
`bcworkshop.pptx`, `qbr.pptx`.

## Is PowerPoint native and editable?

Yes, by design and by the element types actually observed in
`work/deck.json` (`text`, `roundrect`, `connector`, `icon_circle`, `badge`,
`kpi_grid`, `title_slide`) — all resolved through `python-pptx`'s native
shape/text-frame APIs, not image flattening.

- **Text:** Always native pptx text per `CLAUDE.md`'s "Assembly" section
  ("Text is always native pptx text — editable, searchable, resizable by
  the user afterwards. Never bake headlines, labels, or captions into an
  image."). The only documented exception is diagram-internal labels that
  live inside a rasterized PNG diagram.
- **Shapes:** Native — "cards, tinted backgrounds, dividers, connectors,
  arrows, callout boxes, icon circles — all built with python-pptx
  shapes/connectors using `$token` fills and strokes."
- **Charts:** **Not editable as native PowerPoint chart objects.** Charts
  are produced by `make_chart.py` as static PNG images and placed as an
  `image` element — this is raster, not a native/editable PowerPoint
  chart. This is an explicit, deliberate design choice (documented rule:
  "Raster only what must be raster: photos, data charts, complex
  diagrams, icons"), not an oversight, but it means chart data itself is
  not editable inside PowerPoint after the fact.
- **Diagrams and connectors:** Mixed. The 10-pattern native diagram
  catalog (D1–D10) is built from native, editable python-pptx
  shapes/connectors when using the catalog. Custom diagrams authored via
  `make_graphic.py` (SVG → PNG) are rasterized and **not** editable as
  shapes afterward — this is an explicit tradeoff documented in
  `CLAUDE.md` ("python-pptx has no reliable native SVG path").

## How images are embedded

Resolved from `assets/manifest.json` (library-first) or generated as
fallback, converted/cropped to `.jpg` in `out/run/assets/` during the
Asset Pass, then referenced by path from `deck.json`'s `image` elements
and embedded by `render_deck.py`. Charts and diagrams/icons follow the
same embed mechanism but as `.png` with a transparent background.

## Speaker notes

**Not found.** No reference to `python-pptx`'s speaker-notes API, no
notes field in the `deck.json` schema, and no mention of speaker notes
anywhere in `CLAUDE.md`, `README.md`, or `design-system.md`. This is a
capability gap relative to CursorTemplateDevelopment, whose `deck-builder`
does produce a dedicated notes file (see `CURSOR_TEMPLATE_COMPARISON.md`).

## How existing decks are updated

No dedicated "update" procedure or script was found (see
`PRESENTATION_WORKFLOW.md`). The implied path is editing `deck.json`
directly and re-running `render_deck.py`, which always produces a fresh
`.pptx` from the JSON rather than modifying an existing `.pptx` in place.

## External dependencies

`python-pptx`, `matplotlib`, `numpy`, `Pillow` for the core pipeline;
`svglib`, `reportlab`, `pymupdf` for the vector-graphics chain
(deliberately chosen as "a pure-Python, no-native-Cairo chain," per
`README.md`, to avoid a native system dependency). For QA:
LibreOffice (`soffice`) + Poppler (`pdftoppm`) for the documented portable
path, or PowerShell + PowerPoint COM automation (Windows-only) as an
alternative higher-fidelity path.

## Operating-system assumptions

The renderer itself (`render_deck.py`) and the Asset Pass scripts are
plain Python with no OS-specific code paths evident from the dependency
choices (the pure-Python graphics chain was explicitly chosen to avoid a
native Cairo dependency, which is a portability-motivated decision). The
**QA step** has one portable path (LibreOffice + Poppler, cross-platform)
and one Windows-only path (`render_qa.ps1`, PowerPoint COM). See
`PORTABILITY_REVIEW.md`.

## Deterministic rendering support

Directly addressed: `scripts/check_portability.py`'s fourth check renders
the same `deck.json` twice in two independent fresh subprocesses (no
shared Python state) and diffs the outputs, "as a stand-in for 'run under
agent A' vs. 'run under agent B'," explicitly excluding the two
volatile OOXML metadata parts (`docProps/core.xml`, `docProps/app.xml`,
which normally contain timestamps) from the comparison. This is a genuine,
code-level determinism test — not found anywhere in CursorTemplateDevelopment.

## Portability tests

`scripts/check_portability.py` (see above) also checks for hidden
agent-name coupling (grepping scripts for terms like "Cursor", "Claude
Code", "Codex", "ChatGPT", "win32com", "comtypes") and hardcoded
personal-machine absolute paths in the scripts themselves — a built-in,
self-enforcing portability contract.

## Existing renderer tests

`scripts/check_portability.py` is the only test-like artifact found. It
was **not executed** during this static-inspection phase, so its actual
pass/fail result on this exact commit is **not verified** by this report.

## Missing tests

- No test verifies visual/pixel correctness of the rendered `.pptx` against
  an expected reference beyond the manual QA checklist.
- No test verifies that `python-pptx`'s output actually opens correctly in
  real PowerPoint (as opposed to LibreOffice, used for the portable QA
  path) — `work/log.md` notes PowerPoint COM was used for at least one QA
  pass during development, but this is not a repeatable, scripted check.
- No automated check that charts/diagrams remain visually on-brand beyond
  the `make_chart.py`/`make_graphic.py` rcParams/token enforcement at
  generation time.

## Recommended normalized central renderer

`scripts/render_deck.py` is a strong candidate to become the core of the
proposed `pptx-renderer` component, given its deterministic design,
explicit native-element-first contract, and existing determinism test.
Before promotion, its actual output would need to be verified by execution
(outside this static-inspection phase) against real PowerPoint, and the
missing speaker-notes capability would need a decision (add it, or
explicitly scope it out).
