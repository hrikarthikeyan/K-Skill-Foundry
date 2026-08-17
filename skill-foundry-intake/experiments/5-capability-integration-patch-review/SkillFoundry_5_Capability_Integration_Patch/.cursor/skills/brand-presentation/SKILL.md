---
name: brand-presentation
description: >
  Generates an editable, Autodesk-branded PowerPoint by invoking the existing,
  whole, unmodified BrandPresentationAgent_01 engine (managed checkout,
  pinned commit -- see `source-lock.json`). Use when a user asks to create a
  PowerPoint, generate an Autodesk-branded presentation, convert content into
  slides, create an editable PPTX, revise a generated presentation, or
  validate a presentation.
---

# brand-presentation

Reusable AI_Native_LC skill: generate an editable, Autodesk-branded
PowerPoint by invoking the existing, whole, unmodified BrandPresentationAgent_01
engine (managed checkout, pinned commit — see `source-lock.json`).

Trigger this skill when a user asks to:

- create a PowerPoint;
- generate an Autodesk-branded presentation;
- convert content into slides;
- create an editable PPTX;
- revise a generated presentation;
- validate a presentation.

## What this skill is (and is not)

This is a thin connection layer, not a new presentation engine. It never
reimplements the upstream narrative model, design/deck model, renderer,
branding, or QA. See the upstream agent contract at
`~/.ai-native-lc/managed-sources/brand-presentation-agent/CLAUDE.md` (also
`AGENTS.md`, byte-identical) for the real workflow: Narrative Pass -> Design
Pass -> Asset Pass -> Assembly -> QA Loop.

## Deliverable content (admin)

When building `story.json`, `deck.json`, or any customer presentation content,
**never** include **`karthikeyan.thirumaran@autodesk.com`** unless the user
explicitly requests it for that deck. See
`skill-foundry-central/policies/DELIVERABLE_CONTENT_POLICY.md`.

## SkillFoundry deck chrome, contrast, and layout (internal decks)

For **SkillFoundry onboarding** and other **internal** decks (not customer
deliverables), use the governed chrome, contrast, and layout rules in
`skill-foundry-central/onboarding/ppt/deck-chrome-spec.json`:

- **Contrast rule (mandatory):** never use light colors on light backgrounds or
  dark colors on dark backgrounds — including text inside dark panels (`$black`
  cards need `$white` or `$yellow` text).
- **No text overlap (mandatory):** no text may collide with or overlap other
  text. Background shapes behind text (table row fills, cards) are allowed.
  Keep all content above the footer clearance zone (`content_bottom_max_in` in
  the spec).
- **Table cell vertical centering (mandatory for tabular layouts):** set
  `anchor: "middle"` on the **text element** (not only on paragraphs) so cell
  copy is vertically centered within the row height. Governed by
  `table_layout.cell_text_anchor` in `deck-chrome-spec.json`.
- **Pre-render audit (mandatory):** run the deck quality audit before finalizing
  any render — see `scripts/onboarding_sync.py` (`require_deck_contrast_audit`).
  It blocks render on contrast failures **and** text-on-text overlap or content
  intruding into the footer zone.
- **Footer** — left-aligned (`x` 0.18, `y` 7.13); do not use the upstream
  renderer's centered `chrome.footer`.
- **Page numbers** — right-aligned (`x` 12.0, `y` 7.13); set
  `chrome.page_number` to `false` and add explicit page-number text elements
  at those coordinates (see `scripts/onboarding_sync.py`).
- **Contrast on `$bone` backgrounds** — avoid `$twilight_100`, `$morning_100`,
  `$warm_slate_100`, and `$yellow_100` fills; use `$white` cards, `$black`
  callout bars with `$yellow` text, and `$slate_700` body copy.

Customer-facing decks follow upstream narrative/design passes; when no customer
template overrides apply, prefer these positions and contrast rules for
SkillFoundry-branded material.

## Review-only QA layers

When the user asks to **review, critique, validate, or improve** an existing presentation, keep `brand-presentation` as the owning capability and route internally rather than creating a competing review skill:

- **Narrative/storytelling review:** read `review/narrative/README.md`, select one primary review track, and use the common review dimensions. Storytelling frameworks are diagnostic tools, not mandatory templates.
- **Autodesk brand compliance review:** read `review/brand/README.md`. The review must identify an approved/current Autodesk brand source; if source authority cannot be established, report the brand result as Limited/Partial rather than asserting compliance.
- **Technical/render QA:** preserve the existing template-native/rendering and deck-quality checks described elsewhere in this skill.

The three QA layers are independent. Do not convert a narrative issue into a rendering rewrite, and do not use brand QA to alter customer facts. Validate generated review reports with:

```bash
python3 .cursor/skills/brand-presentation/scripts/validate_review_report.py narrative <report.md>
python3 .cursor/skills/brand-presentation/scripts/validate_review_report.py brand <report.md>
```

## Files in this skill

- `SKILL.md` — this file.
- `prerequisites.json` — Project Start Gate manifest for this skill (Python
  3.13, the managed source checkout, the managed isolated environment, and
  the 4 pinned direct dependencies).
- `setup.sh` — thin delegation to `scripts/project_start.py` for this
  manifest. Check-only by default; installs nothing without
  `--install --approve-install`.
- `generate_presentation.py` — thin wrapper that invokes the existing
  upstream `scripts/render_deck.py` (assembly) and upstream QA render path
  (`soffice` + `pdftoppm`). Never invents a workflow step.
- `QUICKSTART.md` — concise team usage guide.
- `example-brief.json` — one example presentation brief (outline-mode
  input for the upstream Narrative Pass).

## Workflow

1. Run a quick setup check: `sh setup.sh` (or `sh setup.sh --verify`).
2. If not ready, run `sh setup.sh --show-plan` to see exactly what is
   missing, then `sh setup.sh --install --approve-install` only once the
   required approvals below are actually recorded.
3. The calling agent (Claude Code or Cursor) accepts or constructs a
   presentation brief (see `example-brief.json`) and performs the upstream
   Narrative Pass and Design Pass itself, per upstream `CLAUDE.md`, producing
   `story.json` and `deck.json`. This skill does not automate those two
   passes — they require agent judgment, exactly as upstream specifies.
4. Once `deck.json` exists, run the **deck quality audit** when the deck uses
   SkillFoundry chrome (onboarding decks under `skill-foundry-central/onboarding/ppt/`,
   or any deck with `"quality_profile": "skillfoundry"`):

   ```bash
   ./scripts/deck-quality --require path/to/deck.json
   ```

   `generate_presentation.py` runs this automatically before render (use
   `--no-deck-quality-audit` only when explicitly skipping). Checks: contrast,
   text overlap, footer clearance, table cell vertical centering, and chrome.
   See `deck-chrome-spec.json` and `ONBOARDING_PPT.md`.
5. Choose an output path:
   - **Active project (preferred):** `python3 generate_presentation.py generate
     deck.json --project-output "Executive Roadmap.pptx" --qa`
   - **Explicit path:** `python3 generate_presentation.py generate
     deck.json -o <output.pptx> --qa`
   If no active project is set and the user did not choose a path, ask them to
   open/create a project (`./scripts/project-context`) or name an explicit `-o`
   path. See `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md`.
6. Report back: the editable `.pptx` path, the QA result, and the pinned
   upstream source commit (`5ed17a3bde60dab4700aa1051f7724cd14abfb87`).

Future runs only need step 1 (quick readiness check) — the managed
environment, once created, is reused.

## Current runtime status

**NOT READY -- superseded architecture, new narrower blocker.** The original
license-blocked runtime remains quarantined (renamed, not deleted) per
`skill-foundry-central/decisions/ADR-0008-quarantine-brand-presentation-environment-license-gap.md`
and is not being reused. `ADR-0010` records a replacement, template-native
rendering path (this skill's `template_foundation.py` / `deck_bridge.py` /
`freeform_connector.py` / `hybrid_render.py`, Slices 1-5) that never imports
`pymupdf`, `svglib`, or `reportlab` -- verified by source inspection and a
poison-pill test. `prerequisites.json` now declares only the 4 packages this
path actually needs (`python-pptx`, `matplotlib`, `numpy`, `Pillow`), all
previously evidenced with **no factual license blocker**
(`LICENSE_AND_PYTHON_DECISION.md`). The remaining blocker is narrower and
purely procedural: `installation_approval.project_package_approval_reference`
is still `null` -- a human has not yet recorded governance sign-off for
those 4 packages, so no clean managed environment can be created via the
governed Project Start path, and generation remains blocked. `generate_presentation.py`
has not been repointed at the new renderer yet -- that happens only once a
clean environment exists and verifies correctly. Even once approved and
activated, generation will also require an explicitly supplied/approved
production template (no automatic fallback to any technical pilot template).

On a machine where setup hasn't run yet, `generate_presentation.py` prints
`RUNTIME SETUP REQUIRED` with the exact remaining steps instead of
installing or executing anything on its own.

## Controlled key-user pilot (2026-08-16 to 2026-11-16)

See `skill-foundry-central/decisions/ADR-0011-brand-presentation-controlled-key-user-pilot.md`
for the full decision. Four things to keep distinct:

- **Technical architecture:** proven/recovered (ADR-0010, Slices 1-5).
- **Pilot:** approved as a 3-month project testing phase, scoped to a
  designated Autodesk-internal key-user cohort — not a broad or
  team-wide rollout, and not customer-facing production use.
- **Runtime installation:** still blocked until a legitimate
  `installation_approval.project_package_approval_reference` is recorded
  in `prerequisites.json` (still `null`; ADR-0011 does not set it).
- **General production:** not yet approved.
- **Output quality target:** production-quality slides, for controlled
  key-user testing — not a claim of enterprise/general-production approval.

## Windows

`setup.sh` is macOS/Linux (`sh`). A Windows-equivalent bootstrap already
exists at `scripts/project-start.ps1` (repo root) and works the same way
against this skill's manifest:

```powershell
powershell -File ..\..\..\scripts\project-start.ps1 --manifest prerequisites.json
```

This has not been run on a real Windows machine and requires one
real-machine pilot before team-wide use, same as `project-start.ps1` itself.
