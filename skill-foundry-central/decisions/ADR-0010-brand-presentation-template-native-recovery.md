# ADR-0010: Brand Presentation recovery — template-native rendering, remove pymupdf/svglib/reportlab

Status: Accepted (Slice 1 of a multi-slice recovery; full renderer migration not yet done)

Date: 2026-08-16

## Context

ADR-0008 quarantined the Brand Presentation managed Python environment after
finding `pymupdf` and `svglib` installed despite an open Autodesk license
disposition. A read-only architecture assessment of the pinned
`BrandPresentationAgent_01` source (commit `5ed17a3bde60dab4700aa1051f7724cd14abfb87`)
found:

- `pymupdf`, `svglib`, and `reportlab` are used **only** by one optional tool,
  `scripts/make_graphic.py` (custom SVG-icon rasterization) — never by the
  main assembly path (`scripts/render_deck.py`). The upstream project's own
  `requirements.txt` and dev log (`work/log.md`) independently confirm this.
- None of the shipped example decks in that repository actually use
  `make_graphic.py`'s output — the one deck with a generated graphic asset
  used `make_chart.py` (matplotlib) instead. There is no demonstrated
  production requirement for the SVG conversion path today.
- Separately, `render_deck.py` never loads a real PowerPoint template. It
  calls `Presentation()` with no template argument and draws every slide by
  hand onto the single default "Blank" layout at hardcoded coordinates — no
  named layouts, no placeholders. This means consultants cannot use
  PowerPoint's native Layout function or benefit from centrally-updated
  Autodesk master templates.

Two demonstrated blockers follow from this:

1. **Licensing/governance:** `pymupdf` is not an acceptable target
   dependency for this project, and no commercial PyMuPDF license will be
   purchased.
2. **Functionality:** generated presentations need to retain and use real
   Autodesk PowerPoint masters/layouts.

## Decision

- `pymupdf` will **not** be used by the future SkillFoundry Brand
  Presentation production path.
- No commercial PyMuPDF license will be procured for this initiative.
- **This is an architecture/dependency choice, not a legal conclusion about
  AGPL compliance.** No claim is made here, or should be inferred, about
  whether AGPL use would or would not have been compliant — Autodesk Legal's
  authority over that question is untouched by this decision.
- `svglib` is also removed from the target runtime, because no current
  production requirement for its SVG-conversion path has been demonstrated.
- `reportlab` should not be carried into the new runtime, since its only
  current purpose in this stack is the same removed conversion path.
- No substitute SVG/PDF renderer will be added unless a future demonstrated
  requirement requires one. (If dynamic SVG or PDF rendering is ever shown
  to be genuinely necessary, candidates such as `resvg_py` or `pypdfium2`
  can be assessed separately, later, on their own merits — not pre-approved
  by this decision.)
- The target renderer is **template-native**, built primarily on
  `python-pptx`: it opens a real, approved Autodesk PowerPoint template,
  selects slide layouts by their exact name, and populates that layout's
  placeholders.
- Approved Autodesk PowerPoint templates/master layouts are authoritative
  for standard slide layout geometry and branding — not hardcoded
  coordinates transcribed from a template into Python.
- Freeform diagrams and charts (e.g. hub-and-spoke, quadrant, KPI grid,
  chart images) may still use programmatically positioned shapes layered
  onto a chosen real layout. That is explicitly allowed and is not a
  failure of template-native design — no PowerPoint layout has a native
  placeholder shape for a custom infographic.
- The existing governed `BrandPresentationAgent_01` checkout remains
  immutable reference/provenance during this migration — not modified, not
  deleted, not re-pinned.
- **ADR-0008's quarantine remains active** until the replacement path is
  proven and separately, explicitly activated. This decision does not lift
  that quarantine.

## Consequences

### Positive

- Removes the licensing blocker entirely, with no demonstrated functional
  loss (the removed path had zero use in the upstream project's own
  examples).
- Opens a path to real, switchable, centrally-updatable Autodesk layouts —
  the second demonstrated blocker.
- No new dependency is required for the layout/template half of the fix —
  `python-pptx` already supports templates, named layouts, and placeholders
  natively.

### Trade-offs / not yet done

- The full renderer (`_title_slide`, `_agenda_slide`, `_end_slide`, chart
  and diagram rendering) is **not migrated by this decision** — see the
  Recovery Slice plan. Only a small, isolated template-inspection
  foundation exists so far
  (`.cursor/skills/brand-presentation/template_foundation.py`).
- The operational `prerequisites.json` still declares `pymupdf`/`svglib`/
  `reportlab` today — removing them happens only once the renderer
  migration is verified, per the slice plan, not as part of this ADR.
- No enterprise-canonical Autodesk template has been designated. A locally
  available template was used only as a technical pilot to prove the
  mechanism works; that is not an endorsement of it as the production
  template.

## References

- `skill-foundry-central/decisions/ADR-0008-quarantine-brand-presentation-environment-license-gap.md`
- `.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`
- `.cursor/skills/brand-presentation/template_foundation.py`
