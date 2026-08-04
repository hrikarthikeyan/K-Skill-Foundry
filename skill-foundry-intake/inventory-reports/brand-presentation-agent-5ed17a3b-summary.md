# Intake Summary — BrandPresentationAgent_01

- **Candidate:** brand-presentation-agent-5ed17a3b
- **Repository:** https://git.autodesk.com/consulting/BrandPresentationAgent_01.git
- **Commit:** `5ed17a3bde60dab4700aa1051f7724cd14abfb87` (verified against
  the Phase 5B-1 baseline immediately before this intake, and confirmed to
  exactly match the previously supplied ZIP file — no drift)
- **Intake status:** inventoried
- **Promotion status:** not-approved
- **Preferred capability:** native editable PowerPoint presentation creation

## Security and credential review required

- The upstream asset manifest (`assets/manifest.json`) contains Widen CDN
  access identifiers.
- No identifier values were copied into any AI_Native_LC report.
- No credential or token value may be printed, committed, duplicated, or
  moved into a central component.
- Static inspection alone cannot determine whether these identifiers are:
  - public scoped identifiers,
  - non-secret read-only access identifiers,
  - expiring credentials,
  - or secrets requiring rotation.
- A human security or repository-owner review is required before any
  asset manifest or asset-retrieval configuration is copied into the
  governed decomposition workspace.
- Until that review is completed, the asset manifest and related
  authentication configuration must remain excluded from decomposition.
- The generic presentation workflow, story contract, design contract,
  renderer, and QA architecture can be reviewed separately from the asset
  credentials.
- BrandPresentationAgent_01 remains inventoried and not approved, not
  promoted, not integrated, and not production ready.

## Main capabilities

A two-pass, contract-first AI presentation system: a narrative contract
(`story.json`, confirmed with the user), a design contract (`deck.json`,
fully brand-token-based), a deterministic native-PowerPoint renderer
(`scripts/render_deck.py`, using `python-pptx`), chart/diagram/asset tools,
a structured Autodesk brand-token system (`brand.json`), a rights-aware
asset manifest (~6,850 entries), a documented QA loop, and a genuine
code-level determinism + cross-agent-portability self-test
(`scripts/check_portability.py`).

## Presentation workflow

Intake (braindump/outline/interview) → Narrative Pass (`story.json`,
user-confirmed) → Design Pass (`deck.json`) → Asset Pass (all images/
charts/diagrams produced first) → Assembly (`render_deck.py`, zero design
decisions) → QA Loop (render → inspect against a 6-point checklist → one
bounded fix cycle). Full detail in `PRESENTATION_WORKFLOW.md`.

## Native PowerPoint findings

Text and shapes are native, editable PowerPoint elements (confirmed by
contract and by actual element types found in `work/deck.json`: text,
roundrect, connector, icon_circle, badge, kpi_grid). Charts and complex
diagrams are intentionally raster (not editable as native chart/shape
objects) — a deliberate design choice, not an oversight. No speaker-notes
capability exists. Full detail in `PPTX_RENDERER_ASSESSMENT.md`.

## Story contract findings

`story.json` is a well-specified, schema-documented, brand-agnostic
narrative contract with a mandatory human-confirmation checkpoint — the
strongest, most reusable artifact found across both intakes. No formal
JSON Schema file exists yet. Full detail in `STORY_CONTRACT_ASSESSMENT.md`.

## Design contract findings

`deck.json` is fully `$token`-based (no hardcoded hex/font values),
structurally brand-agnostic, and validated for asset existence at render
time. No formal JSON Schema file exists yet. Full detail in
`DESIGN_CONTRACT_ASSESSMENT.md`.

## Brand and asset findings

`brand.json` is a comprehensive, structured token system. The asset
manifest carries explicit rights/permitted-use metadata per entry — a
meaningful strength — but its `download_url`/`preview_url` fields embed
Widen CDN access identifiers, self-disclosed by the repository's own
README as scoped, read-only tokens. Full detail in
`BRAND_AND_ASSET_REVIEW.md` and `SECURITY_STATIC_REVIEW.md`.

## QA findings

A documented visual-QA loop plus a real, code-level determinism test and
portability self-test exist. No automated pixel-correctness or
schema-validation testing exists. Nothing was executed in this phase — no
claim is made that any test currently passes. Full detail in
`QUALITY_ASSURANCE_REVIEW.md`.

## Dependencies

7 Python packages, all exactly version-pinned (`python-pptx`, `matplotlib`,
`numpy`, `Pillow`, `svglib`, `reportlab`, `pymupdf`); LibreOffice + Poppler
for portable QA; optional Windows-only PowerPoint-COM QA path. Full
breakdown in `DEPENDENCY_REVIEW.md`.

## Main risks

Unknown license; embedded CDN access identifiers requiring a human
handling decision; no execution-verified renderer output; no speaker
notes; no explicit deck-update workflow; asset-rights metadata
completeness unverified. Full detail in `INTAKE_DECISION.md`.

## Comparison with CursorTemplateDevelopment

BrandPresentationAgent_01 is the substantially stronger candidate for
native PowerPoint creation: real native editable output, better dependency
hygiene, real determinism/portability tests, and no personal-path or
large-unrelated-file housekeeping issues. CursorTemplateDevelopment
contributes two things BrandPresentationAgent_01 lacks entirely: speaker
notes and an independent deck-review methodology. Full detail in
`CURSOR_TEMPLATE_COMPARISON.md`.

## Proposed components (decomposition plan, not yet actioned)

1. presentation-authoring — normalize
2. presentation-story-contract — retain
3. presentation-design-contract — retain
4. pptx-renderer — retain
5. presentation-chart-tools — retain
6. presentation-diagram-tools — split
7. presentation-asset-tools — investigate
8. autodesk-brand-pack — retain
9. presentation-quality-assurance — retain
10. presentation-tool-adapters — adapt
11. presentation-html-preview — investigate (source from CursorTemplateDevelopment)
12. presentation-deck-review — investigate (source from CursorTemplateDevelopment)

Full detail in `DECOMPOSITION_PLAN.md`.

## Intake decision

**Ready for decomposition review.** Full reasoning in `INTAKE_DECISION.md`.

## Exact next action

Review and approve the decomposition plan, and obtain a human security
decision on the Widen CDN access identifiers before copying any asset
manifest or credential-related configuration.

## Detailed candidate reports

All in `skill-foundry-intake/candidates/brand-presentation-agent-5ed17a3b/`:

- [candidate-manifest.yaml](../candidates/brand-presentation-agent-5ed17a3b/candidate-manifest.yaml)
- [SOURCE_PROVENANCE.md](../candidates/brand-presentation-agent-5ed17a3b/SOURCE_PROVENANCE.md)
- [REPOSITORY_INVENTORY.md](../candidates/brand-presentation-agent-5ed17a3b/REPOSITORY_INVENTORY.md)
- [CAPABILITY_MAP.md](../candidates/brand-presentation-agent-5ed17a3b/CAPABILITY_MAP.md)
- [PRESENTATION_WORKFLOW.md](../candidates/brand-presentation-agent-5ed17a3b/PRESENTATION_WORKFLOW.md)
- [STORY_CONTRACT_ASSESSMENT.md](../candidates/brand-presentation-agent-5ed17a3b/STORY_CONTRACT_ASSESSMENT.md)
- [DESIGN_CONTRACT_ASSESSMENT.md](../candidates/brand-presentation-agent-5ed17a3b/DESIGN_CONTRACT_ASSESSMENT.md)
- [PPTX_RENDERER_ASSESSMENT.md](../candidates/brand-presentation-agent-5ed17a3b/PPTX_RENDERER_ASSESSMENT.md)
- [BRAND_AND_ASSET_REVIEW.md](../candidates/brand-presentation-agent-5ed17a3b/BRAND_AND_ASSET_REVIEW.md)
- [QUALITY_ASSURANCE_REVIEW.md](../candidates/brand-presentation-agent-5ed17a3b/QUALITY_ASSURANCE_REVIEW.md)
- [DEPENDENCY_REVIEW.md](../candidates/brand-presentation-agent-5ed17a3b/DEPENDENCY_REVIEW.md)
- [SECURITY_STATIC_REVIEW.md](../candidates/brand-presentation-agent-5ed17a3b/SECURITY_STATIC_REVIEW.md)
- [PORTABILITY_REVIEW.md](../candidates/brand-presentation-agent-5ed17a3b/PORTABILITY_REVIEW.md)
- [CURSOR_TEMPLATE_COMPARISON.md](../candidates/brand-presentation-agent-5ed17a3b/CURSOR_TEMPLATE_COMPARISON.md)
- [DECOMPOSITION_PLAN.md](../candidates/brand-presentation-agent-5ed17a3b/DECOMPOSITION_PLAN.md)
- [INTAKE_DECISION.md](../candidates/brand-presentation-agent-5ed17a3b/INTAKE_DECISION.md)
- [git-tree.tsv](../candidates/brand-presentation-agent-5ed17a3b/git-tree.tsv)
