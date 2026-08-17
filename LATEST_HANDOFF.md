# Handoff — 20260816-131802-claude-code

## Session identity

- Tool: claude-code
- Session ID: 20260816-131802-claude-code
- Started: 2026-08-16T13:18:02+02:00
- Ended: 2026-08-17T00:02:39+02:00

## Objective

Apply ChatGPT code-review feedback to SkillFoundry, one instruction at a time

## Completed work

1. **Brand Presentation recovery architecture (ADR-0010).** A read-only
   assessment of the pinned `BrandPresentationAgent_01` source (commit
   `5ed17a3b`) found `pymupdf`/`svglib`/`reportlab` are used only by one
   optional tool (`make_graphic.py`, not used by any shipped example deck),
   and that `render_deck.py` never loads a real template — it draws every
   slide by hand on the default "Blank" layout. Built and proved (Slices
   1-5) a template-native/hybrid renderer that uses real Autodesk named
   layouts and placeholders without those three packages:
   `template_foundation.py`, `template_native_render.py`, `deck_bridge.py`,
   `hybrid_render.py`, `freeform_connector.py` — each with its own focused
   `test_*.py` suite that reports `BLOCKED` (not a false PASS) when
   python-pptx isn't importable in the interpreter running it.
2. **ADR-0011.** Recorded a 3-month controlled internal key-user pilot
   (2026-08-16 to 2026-11-16) for Brand Presentation. Explicitly not a
   license/production approval and does not unblock installation —
   `installation_approval.project_package_approval_reference` stays `null`.
3. **Two prototype onboarding decks** built against a real Autodesk `.potx`
   template (`skill-foundry-intake/inbox/autodesk-ppt-template.potx`,
   placed by the project owner) to pressure-test the new renderer, using a
   disclosed non-governed dev interpreter — nothing installed, governed
   pipeline untouched:
   - `skill-foundry-intake/experiments/onboarding-template-native-prototype/`
     — 9-slide prototype.
   - `skill-foundry-intake/experiments/onboarding-v121-based-sample/` —
     20-slide deck, content taken verbatim from the governed v1.21 deck.
   - Real defects were found and fixed during visual QA (render-to-PNG, not
     eyeballing JSON): a KPI grid where value numbers overlapped their own
     labels below a tile-height threshold; hub-spoke diagrams using a
     light fill on a light background (a real contrast-rule violation) plus
     spoke labels colliding with connector lines/each other; and lines that
     mixed a manually-typed "1." prefix with the layout's own bullet
     character. Auto-numbering (`_apply_auto_numbering()`) was added as a
     real capability to fix the last one. These became standing quality
     rules documented in the prototype READMEs (render-and-zoom before
     claiming "no overlap"; never light-on-light or dark-on-dark fill,
     including diagram node defaults; never mix bullets and numbering on
     one line).
4. **`project_start.py` hardening** (43/43 self-test cases pass, verified
   in this resume session):
   - `check_path_writable` no longer creates the target directory as a side
     effect of checking it — a check must not mutate what it's checking;
     it now only probes the nearest existing ancestor via `tempfile.mkstemp`.
   - Auto-generated report filenames are now sanitized (`_safe_report_stem`)
     so a project name containing `/` or other unsafe characters can't
     escape the reports directory or crash generation; an explicitly
     supplied `--report` path is still used as-is, unsanitized.
   - An unsupported manifest `schema_version` now fails closed (`BLOCKED`,
     returns `None`) instead of a `WARNING` that let the rest of the checks
     continue anyway.
5. **`onboarding_sync.py` catalogue parser rewritten.** New
   `parse_catalogue_implementations()` preserves every implementation entry
   (including duplicates) with its owning `capability_id` and source line
   number — needed for real structural validation.
   `parse_catalogue_implementation_ids()` is kept as a deduped view for
   existing callers. `parse_catalogue_capabilities()` now also captures
   `input_types`/`output_types`/`default_implementation`/`project_context`
   and which fields were literally present (`_seen`), so
   `recommended: false` / `default: false` count as present, not missing.
6. **New `scripts/validate_capability_catalogue.py` +
   `scripts/test_validate_capability_catalogue.py`.** Structural integrity
   checker for `capabilities.yaml` (duplicate capability/implementation
   ids, orphaned or contradictory `default_implementation`, missing skill
   package for an approved implementation, onboarding references to
   unknown implementation ids, missing required fields, unsupported schema
   version). 16/16 own tests pass; running it against the real catalogue
   passes (43 capabilities, no problems found).
7. **document-export skill:** `setup.sh` moved to `scripts/setup.sh` (matches
   brand-presentation's layout convention) with the matching path-resolution
   fix; `project_name` in `prerequisites.json` simplified.
8. `capabilities.yaml`, `capability-slide-items.json`, `deck-onboarding.json`,
   and `sync-state.json` updated to register the brand-presentation
   `SKILL.md` changes above.

## Verified in this resume session (2026-08-17 — not the original session's own record)

- `python3 scripts/project_start.py --self-test` — **43/43 PASS**.
- `python3 scripts/test_validate_capability_catalogue.py` — **16/16 PASS**.
- `python3 scripts/validate_capability_catalogue.py` (real catalogue) — **PASS**.
- `.cursor/skills/brand-presentation/test_generate_presentation.py`
  (stdlib-only, no install needed) — **6/6 PASS**.
- `test_template_foundation.py`, `test_deck_bridge.py`,
  `test_hybrid_render.py`, `test_template_native_render.py` — all report
  **BLOCKED** (python-pptx not importable in this interpreter; governance
  still blocks installing it). This is the designed honest behavior, not a
  failure — no test claims a false PASS.
- `python3 scripts/onboarding_sync.py --check` — correctly reports changes
  needed ("Capability slide: review recommended") because
  brand-presentation's user-facing `SKILL.md` changed. This is an
  outstanding action, not a bug.
- No packages were installed to run any of the above.

## Decisions

- **ADR-0010** (Accepted, Slice 1 of a multi-slice recovery — full renderer
  migration not yet done): remove `pymupdf`/`svglib`/`reportlab` from Brand
  Presentation's target runtime; adopt template-native rendering.
- **ADR-0011** (Accepted, project-pilot scope only): 3-month controlled
  internal key-user pilot, 2026-08-16 to 2026-11-16, exactly 4 packages
  (`python-pptx`, `matplotlib`, `numpy`, `Pillow`) as target runtime,
  explicitly not a license/production approval.

## Important sources/files

- `.cursor/skills/brand-presentation/` — `SKILL.md`, `generate_presentation.py`,
  `prerequisites.json`, `template_foundation.py`, `template_native_render.py`,
  `deck_bridge.py`, `hybrid_render.py`, `freeform_connector.py`, and their
  `test_*.py` files.
- `skill-foundry-central/decisions/ADR-0010-*.md`, `ADR-0011-*.md`.
- `scripts/project_start.py`, `scripts/onboarding_sync.py`,
  `scripts/validate_capability_catalogue.py`.
- `skill-foundry-intake/experiments/onboarding-template-native-prototype/`,
  `onboarding-v121-based-sample/` — prototypes, disclosed non-governed, not
  wired into production.
- `skill-foundry-intake/inbox/autodesk-ppt-template.potx` — owner-provided
  template, not yet designated enterprise-canonical.

## Open questions

- **OPEN, explicitly deferred by the project owner:**
  `.cursor/skills/brand-presentation/prerequisites.json` claims a
  project-owner written confirmation (2026-08-05) authorizing
  pymupdf/svglib for internal use — this contradicts
  `LICENSE_AND_PYTHON_DECISION.md` and `PROJECT_STATUS.md`, which say the
  same licenses are open/unresolved. Not investigated further; owner said
  to leave it for now.
- No pilot template has been designated yet under ADR-0011 — a separate,
  explicit action.

## Important constraints

- `installation_approval.project_package_approval_reference` in
  `.cursor/skills/brand-presentation/prerequisites.json` is still `null` —
  Project Start remains blocked; no package may be installed for this
  skill without that approval, even for the 4-package pilot runtime named
  in ADR-0011.
- The two prototype decks and the renderer proof behind them were built
  with a disclosed, non-governed dev interpreter — nothing was installed
  by it, and it must not be treated as, or confused with, a governed
  Project Start environment.

## Recommended next actions

- **AI RECOMMENDATION:** run `./scripts/onboarding-sync --apply` (after
  reviewing `--check`'s output) — it currently reports a review is needed
  because brand-presentation's user-facing `SKILL.md` changed.
- **AI RECOMMENDATION:** decide whether/how to commit the ~39 changed/
  untracked paths from this session — nothing has been committed yet; the
  working tree matches exactly what was there at sign-off.
- **Not started:** BPMN process review (same shape as
  architecture-diagram-review; real BPMN reference content already exists
  from Wave 1 in the process-mapping skill).
- Designate (or explicitly decline to designate) a pilot template under
  ADR-0011 before Brand Presentation is used further, even via the
  disclosed dev-interpreter path.

## Files the next AI should read

- `skill-foundry-central/decisions/ADR-0010-brand-presentation-template-native-recovery.md`
- `skill-foundry-central/decisions/ADR-0011-brand-presentation-controlled-key-user-pilot.md`
- `.cursor/skills/brand-presentation/SKILL.md` ("Current runtime status")
- `skill-foundry-intake/experiments/onboarding-v121-based-sample/README.md`
  (the quality-bug catalogue: KPI overlap, light-on-light fill, mixed
  bullets/numbering)

## Git state

- Branch: main
- Starting commit: 2db47ca25486414b18cae126e6934ccbe293eb55
- Ending commit: 2db47ca25486414b18cae126e6934ccbe293eb55 (nothing committed
  this session)
- Git status at sign-off:

```
 M .cursor/skills/brand-presentation/QUICKSTART.md
 M .cursor/skills/brand-presentation/SKILL.md
 M .cursor/skills/brand-presentation/generate_presentation.py
 M .cursor/skills/brand-presentation/prerequisites.json
 M .cursor/skills/document-export/SKILL.md
 M .cursor/skills/document-export/prerequisites.json
RM .cursor/skills/document-export/setup.sh -> .cursor/skills/document-export/scripts/setup.sh
 M CURRENT_SESSION.md
 M LATEST_HANDOFF.md
 M ONBOARDING_PPT.md
 M START_HERE.md
 M docs/CAPABILITIES.md
 M scripts/onboarding_sync.py
 M scripts/project_start.py
 M sessions/SESSION_LOG.md
 M sessions/current-session.json
 M skill-foundry-central/catalog/capabilities.yaml
 M skill-foundry-central/onboarding/ppt/capability-slide-items.json
 M skill-foundry-central/onboarding/ppt/deck-onboarding.json
 M skill-foundry-central/onboarding/sync-state.json
?? .cursor/skills/brand-presentation/deck_bridge.py
?? .cursor/skills/brand-presentation/freeform_connector.py
?? .cursor/skills/brand-presentation/hybrid_render.py
?? .cursor/skills/brand-presentation/template_foundation.py
?? .cursor/skills/brand-presentation/template_native_render.py
?? .cursor/skills/brand-presentation/test_deck_bridge.py
?? .cursor/skills/brand-presentation/test_generate_presentation.py
?? .cursor/skills/brand-presentation/test_hybrid_render.py
?? .cursor/skills/brand-presentation/test_template_foundation.py
?? .cursor/skills/brand-presentation/test_template_native_render.py
?? scripts/test_validate_capability_catalogue.py
?? scripts/validate_capability_catalogue.py
?? sessions/archive/2026/2026-08-16/
?? sessions/archive/2026/2026-08-17/
?? skill-foundry-central/decisions/ADR-0010-brand-presentation-template-native-recovery.md
?? skill-foundry-central/decisions/ADR-0011-brand-presentation-controlled-key-user-pilot.md
?? skill-foundry-intake/experiments/onboarding-template-native-prototype/
?? skill-foundry-intake/experiments/onboarding-v121-based-sample/
?? skill-foundry-intake/inbox/autodesk-ppt-template.potx
```

## Notes for the next tool

This was a **SkillFoundry platform maintainer session** — not customer
project work. The repository's `work-continuity` tooling filed this
handoff under project `MY-Own-Company-GmbH--platform-proposal` (that
project's own context/handoff is otherwise empty), which is a labeling
mismatch worth knowing about, not a sign that this content belongs to that
customer engagement.
