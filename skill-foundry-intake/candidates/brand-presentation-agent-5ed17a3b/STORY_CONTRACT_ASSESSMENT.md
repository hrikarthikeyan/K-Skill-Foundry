# Story Contract Assessment — BrandPresentationAgent_01 @ 5ed17a3b

## Does a separate narrative contract exist?

Yes. `story.json` is a distinct artifact, written and confirmed with the
user **before** any design or rendering work begins. This is the single
mandatory human-checkpoint in the entire workflow (see
`PRESENTATION_WORKFLOW.md`).

## Format

Plain JSON, documented directly in `CLAUDE.md`'s "Phase 1 — Narrative Pass"
section, with real examples in `work/story.json` and 4 other
`work/story-*.json` files.

## Schema / required fields

```json
{
  "meta": { "audience": "", "goal_action": "", "time_limit_min": 0, "language": "de|en" },
  "arc": "situation-complication-resolution",
  "slides": [
    {
      "id": "s01",
      "role": "hook | context | complication | evidence | resolution | ask",
      "message": "The single assertion this slide makes.",
      "support": ["fact or data point", "..."],
      "visual_intent": "e.g. line chart showing cost decline 2024-2026",
      "emphasis": "primary | supporting | breather"
    }
  ]
}
```

The actual `work/story.json` example also includes a top-level
`north_star` field (a one-sentence thesis for the whole deck) and a `note`
inside `meta` — these appear to be organically useful extensions beyond the
documented minimum schema, not formally specified in `CLAUDE.md`.

## How slide purposes and sequencing are represented

Each slide has an explicit `role` (hook, context, complication, evidence,
resolution, ask) and an `emphasis` (primary, supporting, breather).
Sequencing is simply array order, with `id` values (`s01`, `s02`, ...)
tracking position independently of array index — useful if slides are
reordered by editing the array without renumbering.

## How evidence, messages, or narrative flow are represented

- `message` — a single required assertion per slide (contract explicitly
  forbids "and"-joined compound messages — split into two slides instead).
- `support` — an array of supporting facts/data points backing the message.
- `arc` — a named, top-level story arc for the whole deck (default
  Situation → Complication → Resolution → Evidence → Ask; alternatives like
  chronological, problem/solution, before/after are explicitly allowed and
  must be named).
- `visual_intent` — mandatory per slide; the contract explicitly forbids
  "bullets" as a visual_intent value, forcing every slide toward a
  concrete visual (chart, diagram, photo, big number, comparison).

## Reusable independently of PowerPoint rendering?

Yes, structurally. `story.json` contains no layout, coordinate, or
rendering information at all — it is pure narrative content and could in
principle drive a different output format (HTML deck, PDF, spoken script)
without modification. This is a genuine separation of concerns, stronger
than anything found in CursorTemplateDevelopment (see
`CURSOR_TEMPLATE_COMPARISON.md`).

## Missing validation

- No JSON Schema file (e.g. a `.schema.json`) was found for `story.json` —
  the schema exists only as documentation in `CLAUDE.md` and by example.
  There is no automated structural validation of a `story.json` file
  before it proceeds to the Design Pass.
- No enforcement was found (beyond prose instruction to the agent) that
  `role` values are restricted to the documented enum, that `emphasis` is
  restricted to its three documented values, or that `message` is
  genuinely single-assertion (the "no 'and'" rule is a contract
  instruction to the AI agent, not a programmatic check).

## Recommended normalized central component

This maps directly to the proposed `presentation-story-contract`
component: the JSON schema, the phase-0 intake-mode logic, and the
Narrative Pass rules are generic (not Autodesk-specific) and could be
formalized with an actual JSON Schema file and a lightweight validator,
independent of any specific brand or renderer.
