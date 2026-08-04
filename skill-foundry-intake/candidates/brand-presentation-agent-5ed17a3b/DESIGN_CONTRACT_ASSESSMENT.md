# Design Contract Assessment — BrandPresentationAgent_01 @ 5ed17a3b

## Does a separate design/deck contract exist?

Yes. `deck.json` is a distinct artifact produced in the Design Pass, after
`story.json` is confirmed. It is the direct input to the deterministic
renderer.

## Format

Plain JSON. Schema documented in `scripts/render_deck.py`'s module
docstring, with real examples in `work/deck.json` and 4 other
`work/deck-*.json` files.

## Schema

```json
{
  "meta": {"title": "...", "brand": "brand.json"},
  "slides": [
    {
      "bg": "$white | #000000",
      "chrome": {"logo": "black|white|none", "footer": "text", "page_number": true},
      "elements": [ "<element>", "..." ]
    }
  ]
}
```

Coordinates are in inches. Verified actual element `type` values present
in `work/deck.json`: `title_slide`, `text`, `roundrect`, `connector`,
`icon_circle`, `badge`, `kpi_grid` — confirming the diagram/connector and
composite-widget capability described in `CLAUDE.md` is real and used, not
just documented.

## Slide layouts

Not a fixed enum of named layouts — `deck.json` is a free composition of
elements per slide. `CLAUDE.md`'s "Phase 2 — Design Pass" lists suggested
patterns to draw from (two-column text/visual, half-bleed image with
overlay, big-stat callout, icon+text rows, 2×2 grid, timeline/process flow,
full-bleed section divider) and mandates variety (no repeated pattern
back-to-back), but these are compositional guidance, not a closed layout
library.

## Typography

Fully token-based via `brand.json.fonts` and `type_scale` — title
36–44pt bold, section header 20–24pt, body 14–16pt, captions 10–12pt, body
always left-aligned. `deck.json` never contains a literal font name.

## Color tokens

Fully token-based via `brand.json.colors`/`color_roles`/`surfaces`/
`text_colors` — `render_deck.py`'s own contract states it will flag any
literal `#RRGGBB` value found in `deck.json` rather than silently honoring
it.

## Spacing

Token/rule-based: ≥0.5" slide margins, 0.3–0.5" between blocks, one gap
size per deck (from `CLAUDE.md`'s "Design System — Hard" rules).

## Components

Confirmed composite element types beyond primitives: `title_slide` (a
fixed-geometry composite per `work/log.md`'s "Title-slide system" entry),
`kpi_grid` (diagram D8), plus documented but not directly observed in this
sample deck: quadrant (D9), hub-and-spoke (D10), agenda-slide and
closing/sign-off systems.

## Charts

Not represented inside `deck.json` directly as chart data — charts are
pre-rendered to PNG by `scripts/make_chart.py` in the Asset Pass, then
referenced as an `image` element in `deck.json`. The chart *specification*
(e.g. `out/qbr/assets/burn.spec.json`) is a separate artifact from
`deck.json` itself.

## Diagrams

Two paths: (1) the native diagram catalog (D1–D10) implemented as
composite element types resolved directly by `render_deck.py` (native,
editable shapes/connectors), and (2) custom SVG-authored diagrams via
`scripts/make_graphic.py`, rasterized to PNG and referenced as an `image`
element (not editable as shapes once rasterized).

## Imagery

Referenced by path (`assets/manifest.json` entries or generated `.jpg`
files in `out/run/assets/`) inside `image`-type elements; no imagery is
embedded inline in `deck.json`.

## Branding

Entirely delegated to `brand.json` via `$token` references — `deck.json`
itself contains no Autodesk-specific literal values (colors, fonts,
confidentiality text are all tokens/keys resolved elsewhere).

## Generic or Autodesk-specific?

`deck.json`'s **schema and element-type system** (the coordinate/element
model, `$token` resolution mechanism, and the diagram-composite pattern)
are generic and brand-agnostic. The **actual token values** it resolves
against (via `brand.json`) are Autodesk-specific. This is a clean
separation.

## Can the design contract support multiple brand packs?

Structurally, yes — because `deck.json` never hardcodes color/font
literals and always resolves `$token` names against whatever `brand.json`
is passed to `render_deck.py` (`--brand brand.json` is an explicit CLI
argument, not a hardcoded path), a different `brand.json` (different
color palette, fonts, logo) could in principle drive the same `deck.json`
schema and renderer. This was **not tested** by execution in this phase,
but the design is structurally sound for that use case.

## Missing validation

- No JSON Schema file for `deck.json` — schema exists only as documentation
  and by example, same limitation as `story.json`.
- `render_deck.py` does validate that every referenced asset path exists
  before assembly and "fails loudly" if not (per its docstring and
  `CLAUDE.md`) — this is real, code-level validation, stronger than
  anything found in CursorTemplateDevelopment. It was **not exercised** in
  this phase since no code was executed.
- No validation was found that would catch a literal hex/font value in
  `deck.json` at parse time versus at render time (the contract says
  `render_deck.py` "flags" this, but the exact behavior — warning vs.
  hard failure — was not verified without running it).

## Recommended normalized central component

Maps directly to the proposed `presentation-design-contract` component:
the JSON schema and `$token` resolution mechanism are generic and
brand-agnostic and should be extracted and formalized (ideally with an
actual JSON Schema file) independently of `brand.json`'s Autodesk-specific
contents, which belong in the separate `autodesk-brand-pack` component.
