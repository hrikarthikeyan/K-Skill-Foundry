# Intake Decision — BrandPresentationAgent_01 @ 5ed17a3b

## Decision

**Ready for decomposition review.**

This is not an approval for public distribution, external customer
distribution, a formal open-source license, unrestricted redistribution of
DAM assets, security certification, or legal approval for external use.
The candidate remains inventoried and not approved, not promoted, not
integrated, and not production ready.

## Human confirmation of intended reuse

The repository creator (an Autodesk colleague) shared the internal
Autodesk Git repository with Autodesk colleagues and explicitly stated
that colleagues could use it to create their own presentations. This
confirms **intended internal Autodesk reuse** of the repository at the
reviewed commit (`5ed17a3bde60dab4700aa1051f7724cd14abfb87`). It does not
establish approval for public or external distribution.

## Final DAM classification

Internal Autodesk DAM asset catalogue with scoped, read-only delivery
references. No conventional secret, personal credential, authenticated API
mechanism, signed URL, or expiring credential mechanism was found through
static inspection. The upstream `README.md`'s phrase "asset-delivery
tokens" is the upstream author's own terminology, preserved here rather
than silently renamed or removed. Practical risk level: low credential
risk for controlled Autodesk-internal use, subject to normal asset-rights
and internal-access governance. These are Autodesk-internal DAM delivery
references, not public URLs. Full detail in `SECURITY_STATIC_REVIEW.md`.

## Permitted decomposition scope

The following may proceed to controlled internal decomposition review:
presentation story contract, presentation design contract, native
PowerPoint renderer, layout and design logic, chart tools, diagram tools,
QA workflow, determinism tests, portability tests, brand-token structure,
the Autodesk DAM asset-selection and retrieval adapter, and asset-rights
validation logic. The Autodesk DAM portion must remain a separate,
Autodesk-specific component and must not become part of the generic
presentation engine. Full detail, including the mandatory DAM handling
rules, in `DECOMPOSITION_PLAN.md`.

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

## Reasoning

Static inspection found a coherent, purpose-built, two-contract
(story/design) presentation-generation system that directly matches the
stated preferred capability — native, editable PowerPoint creation — far
more closely than CursorTemplateDevelopment. The renderer produces genuine
native pptx text and shapes, dependencies are fully version-pinned, and
the repository includes real code-level determinism and portability
self-tests. No blocking security issue was found, though one significant,
self-disclosed finding (embedded CDN access identifiers in the asset
manifest) requires a human decision before that specific file is handled
further. This is exactly the situation the decomposition-review process
exists for: strong verified signal to proceed to structured, per-component
human review, but not enough (and not this phase's role) to promote
anything as-is.

## Major strengths

- A genuine two-pass, contract-first architecture (`story.json` →
  `deck.json` → deterministic render) with a mandatory human-confirmation
  checkpoint before design work begins.
- Native, editable PowerPoint text and shapes, produced directly by
  `python-pptx` — not an HTML simulation, not a generic document
  converter.
- A comprehensive, structured brand-token system (`brand.json`) and a
  rights-aware asset manifest (`assets/manifest.json`), both far more
  complete than anything found in CursorTemplateDevelopment.
- Fully version-pinned dependencies (7 packages, all `==`).
- Real, code-level determinism testing (`check_portability.py` renders
  the same input twice and diffs the output) and a self-enforcing
  cross-agent portability contract — capabilities neither this repository
  nor CursorTemplateDevelopment's candidate had verified by execution, but
  which exist as genuine code here, unlike CursorTemplateDevelopment.
- No personal absolute paths, no executable-bit scripts, no destructive
  commands, and no repository-housekeeping issues on the scale of
  CursorTemplateDevelopment's 40 MB unrelated ZIP.

## Major risks

- **License is unknown.** No `LICENSE` file or statement exists anywhere.
- **Embedded CDN access identifiers** in `assets/manifest.json`,
  self-disclosed by the repository's own README as "scoped, read-only
  asset-delivery tokens." **Resolved for the purpose of proceeding to
  controlled internal decomposition** — see "Final DAM classification"
  above — but the mandatory DAM handling rules in `DECOMPOSITION_PLAN.md`
  still apply, and public/external distribution of these references
  remains not approved.
- **No execution was performed**, so it is not verified that
  `render_deck.py` currently produces a correct `.pptx` on this exact
  commit, nor that `check_portability.py`'s four checks currently pass.
- **No speaker-notes capability** — a real functional gap relative to
  CursorTemplateDevelopment's `deck-builder`.
- **No explicit "update an existing deck" workflow** is documented,
  unlike CursorTemplateDevelopment.
- **QA relies on LibreOffice font substitution** for non-Windows/
  non-PowerPoint environments, which the contract itself says makes
  pixel-exact overflow checks unreliable for brand-font elements.
- **Asset-rights metadata completeness is unverified** — the manifest
  structurally carries rights/permitted-use fields, but whether every
  entry is correctly populated was not checked at this level of review.

## Licensing findings

No LICENSE file or statement found. Unknown status — same open question as
CursorTemplateDevelopment, must be resolved before promotion of any
component.

## Security findings

One significant, self-disclosed finding (embedded, scoped, read-only CDN
access identifiers in `assets/manifest.json`), now resolved via a
dedicated read-only technical re-check plus human confirmation — see
"Final DAM classification" above. No other credential material, no
personal paths, no unsafe execution patterns, no unexplained binaries.
Full detail in `SECURITY_STATIC_REVIEW.md`.

## Portability findings

Strong, deliberate cross-agent design (Claude Code, Codex/ChatGPT) with a
self-test script; no Cursor- or Copilot-specific adapter exists yet, but
none is structurally required given the plain-CLI design. One optional,
clearly-alternative Windows-only QA path. Full detail in
`PORTABILITY_REVIEW.md`.

## Missing evidence

- Whether `render_deck.py`, `make_chart.py`, `make_graphic.py`, and
  `check_portability.py` actually run successfully on this exact commit —
  not verified by this static-inspection phase.
- Whether the five existing `.pptx` files in `out/` still match what the
  current scripts would produce.
- Whether every `assets/manifest.json` entry's rights/permitted-use
  metadata is accurate and complete.
- Whether the embedded CDN access identifiers are still valid/active, and
  what Autodesk's policy is on their handling outside this repository.

## Required human decisions

1. Confirm the license/rights status of this repository before any
   component is promoted.
2. ~~Decide how to handle the embedded CDN access identifiers in
   `assets/manifest.json`.~~ **Resolved:** classified as internal,
   scoped, read-only DAM delivery references (see "Final DAM
   classification" above); the mandatory DAM handling rules in
   `DECOMPOSITION_PLAN.md` govern their use going forward.
3. Decide whether to add a speaker-notes capability and an explicit
   update workflow during normalization, given neither exists here.
4. Decide whether `presentation-html-preview` and `presentation-deck-review`
   (absent here, present in CursorTemplateDevelopment) should be sourced
   from that repository during decomposition.
5. Decide whether and how to verify `render_deck.py` and
   `check_portability.py` by actual execution, in a controlled environment,
   before proceeding to promotion of the renderer component.

## Exact next action

Begin a governed internal decomposition of BrandPresentationAgent_01,
keeping the generic presentation engine separate from the Autodesk-specific
brand and DAM adapter, while preserving asset-rights controls.
