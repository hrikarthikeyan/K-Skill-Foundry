# Intake Summary — BrandPresentationAgent_01

- **Candidate:** brand-presentation-agent-5ed17a3b
- **Repository:** https://git.autodesk.com/consulting/BrandPresentationAgent_01.git
- **Commit:** `5ed17a3bde60dab4700aa1051f7724cd14abfb87` (verified against
  the Phase 5B-1 baseline immediately before this intake, and confirmed to
  exactly match the previously supplied ZIP file — no drift)
- **Intake status:** inventoried
- **Promotion status:** not-approved
- **Preferred capability:** native editable PowerPoint presentation creation

## Human confirmation and final DAM classification

The repository creator (an Autodesk colleague) confirmed the internal
Autodesk Git repository was shared with Autodesk colleagues with the
explicit statement that colleagues could use it to create their own
presentations — confirming **intended internal Autodesk reuse**. This does
not establish approval for public distribution, external customer
distribution, a formal open-source license, unrestricted redistribution of
DAM assets, or formal legal approval.

**Final DAM classification:** Internal Autodesk DAM asset catalogue with
scoped, read-only delivery references. No conventional secret, personal
credential, authenticated API mechanism, signed URL, or expiring
credential mechanism was found through static inspection. The upstream
`README.md`'s phrase "asset-delivery tokens" is the upstream author's own
terminology, preserved rather than silently renamed. Practical risk level:
low credential risk for controlled Autodesk-internal use, subject to
normal asset-rights and internal-access governance. These are
Autodesk-internal DAM delivery references, not public URLs.

BrandPresentationAgent_01 remains inventoried and not approved, not
promoted, not integrated, and not production ready. This is not a security
certification or legal approval for external use.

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

Unknown overall repository license; no execution-verified renderer output;
no speaker notes; no explicit deck-update workflow; asset-rights metadata
completeness unverified; external/public distribution is not approved.
The embedded CDN access-identifier question is now resolved (see "Human
confirmation and final DAM classification" above), subject to the
mandatory DAM handling rules in `DECOMPOSITION_PLAN.md`. Full detail in
`INTAKE_DECISION.md`.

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
7. presentation-asset-tools — investigate/adapt (as a separate Autodesk DAM adapter)
8. autodesk-brand-pack — retain
9. presentation-quality-assurance — retain
10. presentation-tool-adapters — adapt
11. presentation-html-preview — investigate (source from CursorTemplateDevelopment)
12. presentation-deck-review — investigate (source from CursorTemplateDevelopment)

Full detail in `DECOMPOSITION_PLAN.md`.

## Intake decision

**Ready for decomposition review.** Full reasoning in `INTAKE_DECISION.md`.

## Exact next action

Begin a governed internal decomposition of BrandPresentationAgent_01,
keeping the generic presentation engine separate from the Autodesk-specific
brand and DAM adapter, while preserving asset-rights controls.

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
