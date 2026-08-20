# Quality Assurance Review — BrandPresentationAgent_01 @ 5ed17a3b

**No upstream test or QA script was executed during this phase.** Every
finding below is based on reading source files only.

## Structural validation

`render_deck.py` validates that every asset path referenced in `deck.json`
exists before assembly and "fails loudly" if not (per its own docstring
and `CLAUDE.md`). This is real, code-level structural validation — a
genuine capability, not just documentation. It was **not exercised** by
execution in this phase.

## Schema validation

**Missing.** No JSON Schema file exists for either `story.json` or
`deck.json` — both schemas are documented only in prose/docstrings and by
example. There is no automated check that a given `story.json` or
`deck.json` conforms to its documented shape.

## PowerPoint validation

No script was found that opens and validates a produced `.pptx` file's
internal structure (e.g. confirming valid OOXML, slide count, or that
tokens actually resolved to the intended values) beyond the asset-path
check at render time and the QA image-inspection loop described below.

## Visual rendering checks

`CLAUDE.md`'s QA Loop: render to PDF via LibreOffice
(`soffice --headless --convert-to pdf`), convert to per-slide images via
`pdftoppm`, then inspect every slide image against a fixed, prioritized
checklist:

1. Text overflow / cutoff
2. Overlapping elements
3. Off-token colors or fonts
4. Inconsistent gaps, misaligned columns, <0.5" margins
5. Low-contrast text or icons
6. Leftover placeholders (via `grep -iE "lorem|TODO|\[insert"` on extracted
   text)

This is a real, documented visual-QA procedure — but it is an **agent-
performed visual inspection**, not an automated pass/fail test with
machine-checkable output.

## Slide overflow checks

Covered by QA Loop item 1 (agent visual inspection), with an explicit
caveat in `CLAUDE.md`'s "Rendering & Fonts" section: because LibreOffice
substitutes fonts it lacks, text containers should be sized with ~10%
slack and "pixel-exact overflow checks" on brand-font elements should not
be trusted when QA-rendered via LibreOffice rather than real PowerPoint.

## Missing-font checks

Not an automated check; addressed procedurally via `font_mode: custom |
fallback` in `brand.json` and the sizing-slack guidance above.

## Missing-asset checks

Automated, at render time: `render_deck.py` fails loudly if a referenced
asset path does not exist (see "Structural validation" above). This is a
genuine automated check, though it only fires during an actual render,
which was not performed in this phase.

## Deterministic-rendering checks

Automated and code-level: `scripts/check_portability.py`'s fourth check
renders the same `deck.json` twice in separate fresh subprocesses and
diffs the resulting `.pptx` files (excluding the two OOXML metadata parts
that always vary, `docProps/core.xml` and `docProps/app.xml`). This is a
genuine determinism test — the strongest QA-adjacent artifact found in
this repository, and something CursorTemplateDevelopment has no equivalent
of at all.

## Portability checks

Automated and code-level, within the same `check_portability.py` script:
`CLAUDE.md`/`AGENTS.md` byte-parity check, `skill/tools.json` freshness
check against the live `argparse` definitions, and a grep-based check for
agent-name coupling or hardcoded personal-machine paths inside the
scripts themselves.

## Regression tests

None found in the conventional sense (no test suite that runs against a
fixed set of expected outputs on every change). `check_portability.py`'s
determinism check is the closest analog, but it compares two fresh runs
against each other, not against a stored "golden" reference.

## Example-based tests

Not formal tests, but 4 worked `story-*.json`/`deck-*.json`/`out/*.pptx`
example sets exist from development, which could be repurposed as
regression fixtures if the renderer were re-executed and diffed against
them in a future phase.

## Human-review steps

The Narrative Pass confirmation (user reviews and confirms the `story.json`
spine before the Design Pass) is the one mandatory human checkpoint in the
documented workflow. Beyond that, QA is agent-performed, not
human-mandated, though nothing prevents a human from reviewing the same
rendered images.

## What was actually tested upstream (per this static inspection)

Nothing was executed by this phase. Based on `work/log.md`'s decision
history, the repository's own developers have exercised the pipeline
multiple times during development (e.g. the M1 entry describes a real
render, a real PowerPoint-COM QA pass, and a real bounded fix cycle that
found and corrected a slide-8 overlap and a mislabeled logo asset) — this
is evidence the pipeline has worked at least once per documented milestone,
but it is historical/self-reported, not something this intake verified
directly.

## What was only described but not verified (by this phase)

- Whether `render_deck.py` currently runs successfully end-to-end on this
  exact commit.
- Whether `scripts/check_portability.py`'s four checks currently pass on
  this exact commit.
- Whether the QA Loop's LibreOffice/Poppler path is actually available and
  produces usable output in a non-Windows environment.
- Whether the five existing `.pptx` files in `out/` still match what the
  current `render_deck.py` would produce from their corresponding
  `deck-*.json` files (they could be stale relative to script changes).

This phase does not execute upstream tests, and no claim is made here that
any test passed.
