# Onboarding deck — template-native prototype

**Status: PROTOTYPE, not production.** Built to demonstrate the template-native
rendering path (`ADR-0010`, Slices 1-5 in `.cursor/skills/brand-presentation/`)
against a real Autodesk template, at the project owner's request.

## Disclosure

- Rendered using the **disclosed, non-governed** development interpreter
  (`~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3`),
  not a governed Project Start environment. Nothing was installed into it.
- The governed Brand Presentation runtime remains blocked (see
  `.cursor/skills/brand-presentation/SKILL.md` "Current runtime status") —
  `installation_approval.project_package_approval_reference` is still `null`.
- This prototype is **not wired into `generate_presentation.py`** and does not
  touch `prerequisites.json` or the pinned managed source checkout.
- The governed onboarding deck (`SkillFoundry-Onboarding-v1.21.pptx`, repo
  root) and its pipeline (`./scripts/onboarding-sync`) are **untouched**.

## Template

- Source file: `skill-foundry-intake/inbox/autodesk-ppt-template.potx`
  (placed there by the project owner via the intake inbox).
- **Not a designated enterprise-canonical template** — no such template has
  been formally approved yet. Treat this deck as a design/content prototype,
  not an approved deliverable, until a project owner confirms this template's
  status.
- `.potx` support required a small, disclosed fix to
  `template_foundation.open_template()`: python-pptx refuses to open a
  `.potx`'s declared content type directly. The fix patches only that one
  content-type string in memory (never touching the file on disk) and
  reopens — see the function's docstring for detail.
- Full design decomposition (masters, layouts, placeholders, theme,
  defects found in the template itself): **`TEMPLATE_DECOMPOSITION.md`**
  in this folder.
- The template ships with **102 of its own example slides** already in the
  file. `template_foundation.clear_slides()` now runs automatically at the
  start of both renderers (`template_native_render.render_slides()`,
  `hybrid_render.render_hybrid_deck()`) before any new slide is added, so
  this deck's output contains only the 9 slides below — none of the
  template's originals. Masters/layouts are untouched by `clear_slides()`.

## Content

- `deck-onboarding-template-native.json` — the deck spec. Each slide has a
  `"layout"` field naming an exact layout from the template
  (`template_foundation.list_layout_names()` lists all of them) and a
  `"placeholder_bindings"` map from placeholder idx to a named field.
  **To change a slide's design, edit its `"layout"` value to a different
  real layout name and adjust `placeholder_bindings` to that layout's
  placeholder idx values** (see `describe_layout()` for a given layout's
  idx/type/name).
- Content is drawn from `START_HERE.md` (capabilities-by-outcome, Universal
  Work Continuity, getting-started steps) — the same source of truth as the
  governed onboarding deck.
- 9 slides: title, 4 section content slides, 3 dividers, close (Autodesk's
  own static "End Slide" layout — no placeholders, so no custom text was
  added there, consistent with "purely on the Autodesk template").

## Known limitations (disclosed, not fixed here)

- Only plain text is bridged (`deck_bridge.py`'s existing scope) — no charts,
  tables, or freeform diagrams were added to this deck.
- The email on the "Getting started" slide is plain text, not a hyperlink
  (adding a run-level hyperlink is straightforward but was out of scope for
  this prototype pass).
- One content-fit issue was found and fixed during QA: a divider slide title
  overflowed its placeholder box and overlapped the subtitle text below it
  (visually confirmed via `soffice`+`pdftoppm` render, not just eyeballing
  the JSON) — fixed by shortening that slide's title text. This class of
  issue is a per-slide authoring risk with real templates (box sizes are
  fixed), not a renderer bug — worth a visual QA pass on any new content
  before this path is used for real deliverables.
