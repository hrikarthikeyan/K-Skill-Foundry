# Presentation Workflow — BrandPresentationAgent_01 @ 5ed17a3b

Based entirely on `CLAUDE.md`/`AGENTS.md` (the agent contract) and
`README.md`. No step described here was executed during this inspection.

## Expected user input

One of three modes, auto-detected by the agent (`CLAUDE.md` Phase 0):

- **Braindump** — raw notes, transcripts, half-thoughts.
- **Outline** — an already-structured input to be pressure-tested, not
  blindly executed.
- **Interview** — the user says "interview me" or gives almost nothing; the
  agent asks up to 5 questions (audience, desired action, the one thing to
  remember, strongest evidence, time limit).

In every mode, the agent must be able to answer "who is the audience, and
what should they do after slide N?" before proceeding — if not, it asks.

## Planning stages

1. **Narrative Pass** → writes `story.json`. One assertion-style message per
   slide, an explicit named story arc (default: Situation → Complication →
   Resolution → Evidence → Ask), and a `visual_intent` per slide. The agent
   presents the slide-by-slide spine to the user and **requires
   confirmation before continuing** — this is the one mandatory human
   checkpoint in the whole workflow.
2. **Design Pass** → writes `deck.json`. For each slide: layout pattern,
   asset or generated graphic, text hierarchy — free composition, bound by
   `brand.json` tokens. Layouts must vary; no pattern repeats
   back-to-back.
3. **Asset Pass** → produces every visual (photos as `.jpg`, charts/
   diagrams/icons as `.png`) *before* assembly. No mid-build generation, no
   placeholders. Library images are resolved from `assets/manifest.json`
   first; generation is a documented fallback (currently unconfigured —
   `brand.json.image_gen.endpoint` is `null`).
4. **Assembly** → `python scripts/render_deck.py deck.json -o out/deck.pptx`.
   Zero design decisions here — purely deterministic: native shapes/text/
   connectors, raster only for photos/charts/diagrams, asset paths
   validated up front (fails loudly if anything is missing).
5. **QA Loop** → render to images (`soffice --headless --convert-to pdf`
   then `pdftoppm`), inspect every slide against a fixed 6-point checklist,
   fix issues, then **one bounded re-verify cycle** (the contract explicitly
   says "stop after one fix-and-verify cycle unless a new user-visible
   defect appears").

## Important intermediate files (actual names found in the repository)

- **`story.json`** — the narrative contract (matches the task's expected
  naming exactly).
- **`deck.json`** — the design contract (matches the task's expected naming
  exactly).
- **`brand.json`** — the hard token source of truth (matches the task's
  expected naming exactly), at the repository root, not per-deck.
- `work/log.md` — an append-only decision log; the contract requires all
  three (`story.json`, `deck.json`, `log.md`) to be sufficient for any
  agent to reconstruct full context after a cold start.

## Automated vs. human-reviewed steps

| Step | Automation |
|---|---|
| Narrative Pass | Agent-authored, but **requires explicit human confirmation** before Design Pass |
| Design Pass | Agent-authored, no mandatory human checkpoint described |
| Asset Pass | Agent-authored; contract requires the agent to visually review produced assets itself before assembly, but does not mandate a human checkpoint here |
| Assembly (`render_deck.py`) | Fully deterministic script — makes no design decisions |
| QA Loop | Agent-driven visual inspection against a checklist (not a human review step, though a human could review the same rendered images) |

## Final output

A `.pptx` file written to `out/`, e.g. `out/deck.pptx`, plus the `story.json`
and `deck.json` that produced it (kept in `work/` for provenance and
reproducibility).

## Update / rework cycle

The contract's only explicit rework step is the bounded QA fix cycle
described above. There is no dedicated "update an existing deck" procedure
comparable to CursorTemplateDevelopment's `deck-builder/update.md` — the
implied path is to edit `story.json` and/or `deck.json` directly and
re-run `render_deck.py`, but this was not found written down anywhere as an
explicit workflow. This is noted as a gap in `STORY_CONTRACT_ASSESSMENT.md`
and `DESIGN_CONTRACT_ASSESSMENT.md`.
