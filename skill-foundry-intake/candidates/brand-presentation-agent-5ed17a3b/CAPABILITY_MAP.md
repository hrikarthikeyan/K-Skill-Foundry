# Capability Map — BrandPresentationAgent_01 @ 5ed17a3b

Every entry below is backed by a specific source path actually observed
during static inspection.

## Agent instructions and orchestration

- `CLAUDE.md` / `AGENTS.md` (byte-identical) — the full agent contract:
  mission, two-pass architecture, phase-by-phase rules, anti-patterns, and
  a "Definition of Done" checklist.
- `README.md` — human-facing map of the same system.

## Narrative planning

- `CLAUDE.md`'s "Phase 0 — Intake" (three input modes: braindump, outline,
  interview) and "Phase 1 — Narrative Pass" (one message per slide,
  explicit story arc, assertion-style titles, mandatory `visual_intent`
  per slide).

## Story contract

- `work/story.json` (current) and `work/story-architecture.json`,
  `story-bcworkshop.json`, `story-proposal.json`, `story-qbr.json` (worked
  examples) — a documented JSON schema (`meta`, `arc`, `slides[]` with
  `id`/`role`/`message`/`support`/`visual_intent`/`emphasis`).

## Deck and design contract

- `work/deck.json` (current) and matching `deck-architecture.json`,
  `deck-bcworkshop.json`, `deck-proposal.json`, `deck-qbr.json` — exact
  slide layouts, coordinates (inches), and `$token` references resolved
  against `brand.json`. Schema documented directly in
  `scripts/render_deck.py`'s module docstring.

## Native PowerPoint rendering

- `scripts/render_deck.py` — deterministic `deck.json` → `.pptx` assembly
  using `python-pptx`. Per `CLAUDE.md`'s "Assembly" section: text is always
  native pptx text, shapes/lines/connectors are native python-pptx objects
  with token-based fills/strokes; only photos, charts, and complex diagrams
  are raster.

## Editable text and shapes

- Directly asserted and structurally supported: `CLAUDE.md`'s "Assembly"
  section states native text/shapes/connectors are used specifically so
  the user can edit them afterward in PowerPoint; `render_deck.py`'s own
  docstring states "Native pptx elements first (shapes, connectors, text).
  Raster only for image/icon."

## Charts

- `scripts/make_chart.py` — chart spec → branded PNG via `matplotlib`,
  styled from `brand.json` rcParams (never library defaults).
- `out/qbr/assets/burn.png` + `burn.spec.json` — a real worked chart
  example (spec + generated output).

## Diagrams and connectors

- `design-system.md` §7, the "native diagram catalog": 10 named patterns
  (D1–D10). D1–D7 were extracted from the brand's own reference decks
  (documented in `work/log.md`'s 2026-07-04 entry); D8 (KPI grid), D9
  (Quadrant), D10 (Hub-and-spoke) are implemented as parametric composites
  directly in `render_deck.py` per `README.md`.
- `scripts/make_graphic.py` — custom SVG diagrams/icons, brand-token aware,
  rasterized to PNG (never embedded as raw SVG, since `python-pptx` has no
  reliable native SVG path).

## Image and logo retrieval

- `scripts/find_asset.py` — read-only manifest search by tags/subject/mood.
- `scripts/fetch_assets.py` — on-demand photography download.
- `scripts/fetch_product_logo.py` — on-demand product-logo `.zip`
  download + extraction.
- `scripts/build_manifest.py` — regenerates `assets/manifest.json` from raw
  DAM CSV exports.

## Autodesk branding

- `brand.json` — the single source of truth for colors, fonts, type scale,
  spacing, logo rules, imagery rules, chart styling, and per-deck-type
  confidentiality footers. `deck.json` never contains a raw hex value or
  literal font name, only `$token` references.
- `design-system.md` — soft rules layered on top: color behavior, the
  one-motif-per-deck principle, dark/light rhythm, imagery voice, icon
  usage.

## Brand assets

- `assets/manifest.json` (13.0 MB, ~6,850 entries across 3 collections:
  `brand-abstract`, `photography`, `product-logos`).
- `assets/icons/` (224 brand icon PNGs, black+white pairs).
- `assets/logos/` and the top-level Autodesk logo library (EPS/SVG/PNG).
- `assets/images/` — locally cached, deck-ready JPGs.

## Quality assurance

- `CLAUDE.md`'s "QA Loop" section: render → `soffice --headless
  --convert-to pdf` → `pdftoppm` → inspect every slide against a
  6-point priority checklist (overflow, overlap, off-token colors,
  spacing, contrast, leftover placeholders) → one bounded fix-and-verify
  cycle.
- `scripts/render_qa.ps1` — an alternative, higher-fidelity Windows-only QA
  render path using PowerPoint COM automation.
- `out/qa/` — example QA slide-image output from prior runs.

## Determinism and portability testing

- `scripts/check_portability.py` — a 4-part self-test: (1) `CLAUDE.md`/
  `AGENTS.md` byte parity, (2) `skill/tools.json` freshness against the
  actual scripts, (3) a grep-based check for agent-name coupling or
  hardcoded personal paths in the scripts, (4) a cold-start determinism
  test that renders the same `deck.json` twice in separate subprocesses
  and diffs the output.

## Presentation-update workflow

- Not explicitly documented as a separate "update mode" the way
  CursorTemplateDevelopment's `deck-builder/update.md` is. The two-pass
  contract model implies updates happen by editing `story.json`/`deck.json`
  and re-running `render_deck.py`, but no dedicated update procedure file
  exists — see `PRESENTATION_WORKFLOW.md`.

## Documentation

- `README.md`, `design-system.md`, `skill/README.md`, `work/log.md`
  (append-only decision history going back to milestone M1).

## Examples

- `work/story-*.json` / `deck-*.json` pairs (4 worked examples beyond the
  current one) and their corresponding rendered decks in `out/`.

## Tool-specific adapters

- None of the core capability is tool-specific by design — `CLAUDE.md`'s
  "Cross-Agent Portability Rules" explicitly require plain Python CLIs
  with JSON in/out, no MCP servers, no IDE-specific tools.
- `skill/tools.json` is the one cross-agent packaging artifact: a
  machine-generated, JSON-Schema tool manifest usable directly as an
  OpenAI function-calling or Anthropic tool spec — not tied to any single
  tool.

## Dependencies

See `DEPENDENCY_REVIEW.md` for the full, version-pinned breakdown.

## Generated outputs

- `out/*.pptx` (rendered decks), `out/qa/*` (QA images),
  `out/qbr/assets/*` (a generated chart + its spec), and the Office lock
  file `out/~$bcworkshop.pptx` (housekeeping issue, not a deliverable).
