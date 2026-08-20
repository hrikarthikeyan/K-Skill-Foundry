# Decomposition Plan — BrandPresentationAgent_01 @ 5ed17a3b

This is a **proposal for human review**, based only on verified source
content from static inspection. No files have been copied yet. Nothing
here is approved.

## Human confirmation and final DAM classification

The repository creator confirmed the internal Autodesk Git repository was
shared with Autodesk colleagues with the explicit statement that
colleagues could use it to create their own presentations — confirming
**intended internal Autodesk reuse** of the repository at the reviewed
commit. This does not establish approval for public distribution, external
customer distribution, a formal open-source license, unrestricted
redistribution of DAM assets, or formal legal approval.

**Final DAM classification:** Internal Autodesk DAM asset catalogue with
scoped, read-only delivery references. No conventional secret, personal
credential, authenticated API mechanism, signed URL, or expiring
credential mechanism was found through static inspection. The upstream
`README.md`'s phrase "asset-delivery tokens" is the upstream author's own
terminology, preserved rather than silently renamed — see
`SECURITY_STATIC_REVIEW.md`.

**Practical risk level:** Low credential risk for controlled
Autodesk-internal use, subject to normal asset-rights and internal-access
governance. These are Autodesk-internal DAM delivery references, not
public URLs.

## Permitted decomposition scope

Following the human confirmation and final DAM classification above, the
following may proceed to **controlled internal decomposition review**:

- presentation story contract
- presentation design contract
- native PowerPoint renderer
- layout and design logic
- chart tools
- diagram tools
- QA workflow
- determinism tests
- portability tests
- brand-token structure
- Autodesk DAM asset-selection and retrieval adapter
- asset-rights validation logic

**The Autodesk DAM portion must remain a separate, Autodesk-specific
component. It must not become part of the generic presentation engine.**
This applies specifically to the DAM asset-selection/retrieval adapter and
asset-rights validation logic listed above — they are Autodesk-internal by
nature and must not be folded into `pptx-renderer`,
`presentation-story-contract`, `presentation-design-contract`, or any other
component intended to be brand-agnostic.

## Mandatory DAM handling rules

These controls apply to any work that touches BrandPresentationAgent_01's
DAM integration, now or during any future decomposition phase:

1. Preserve exact upstream repository and commit provenance.
2. Treat DAM references and URLs as Autodesk-internal information.
3. Do not publish DAM references outside Autodesk.
4. Preserve and enforce the manifest's `rights`, `permitted_users`,
   `credit_required`, `credit_line`, and `source` fields.
5. Do not assume every DAM asset is approved for every presentation.
6. Do not copy the full DAM asset library into AI_Native_LC.
7. Retrieve only the assets required for a specific presentation.
8. Do not commit downloaded DAM assets unless a specific governed use case
   explicitly requires it.
9. Keep large asset libraries outside portable skill packages.
10. Do not package DAM references or the full manifest inside a public or
    externally distributed ChatGPT skill.
11. Keep the Autodesk DAM adapter separate from the generic renderer.
12. Do not redistribute font files.
13. Treat external use and public distribution as not approved unless
    separate approval is recorded.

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

## 1. presentation-authoring

- **Purpose:** Core orchestration — intake mode detection, phase sequencing.
- **Supporting paths:** `CLAUDE.md`/`AGENTS.md` (Phase 0, Mission,
  Architecture sections).
- **Inputs:** Braindump/outline/interview input from the user.
- **Outputs:** Drives the story/design/asset/assembly/QA pipeline.
- **Dependencies:** None directly (orchestration is prose instruction to
  the agent, not code).
- **Tests available:** None. **Tests missing:** Any automated check of
  phase sequencing.
- **Generic or Autodesk-specific:** Generic.
- **Portable or environment-specific:** Portable.
- **Recommended action:** **normalize** — extract the phase-sequencing
  logic and intake-mode rules as the canonical orchestration contract.

## 2. presentation-story-contract

- **Purpose:** Narrative planning and story structure.
- **Supporting paths:** `CLAUDE.md` Phase 1, `work/story.json` and
  `work/story-*.json`.
- **Dependencies:** None.
- **Inputs:** User's story input. **Outputs:** `story.json`.
- **Tests available:** None. **Tests missing:** JSON Schema validation.
- **Generic or Autodesk-specific:** Generic.
- **Portable or environment-specific:** Portable.
- **Recommended action:** **retain** — this is the strongest, most
  reusable artifact in the repository; formalize with an actual JSON
  Schema file.

## 3. presentation-design-contract

- **Purpose:** Slide design rules and deck schema.
- **Supporting paths:** `CLAUDE.md` Phase 2, `scripts/render_deck.py`'s
  docstring schema, `work/deck.json` and `work/deck-*.json`.
- **Dependencies:** None directly (consumed by `pptx-renderer`).
- **Inputs:** `story.json` + brand tokens. **Outputs:** `deck.json`.
- **Tests available:** Asset-path existence check (in `render_deck.py`,
  not standalone). **Tests missing:** JSON Schema validation.
- **Generic or Autodesk-specific:** Generic schema, resolves against
  brand-specific tokens.
- **Portable or environment-specific:** Portable.
- **Recommended action:** **retain** — already well-separated from brand
  specifics via `$token` resolution; formalize with a JSON Schema file.

## 4. pptx-renderer

- **Purpose:** Native PowerPoint generation.
- **Supporting paths:** `scripts/render_deck.py`.
- **Dependencies:** `python-pptx==1.0.2`.
- **Inputs:** `deck.json` + `brand.json`. **Outputs:** `.pptx`.
- **Tests available:** Asset-path validation at render time; the
  determinism check in `check_portability.py`. **Tests missing:**
  Visual/pixel correctness verification against a reference; verification
  under real PowerPoint (not just LibreOffice).
- **Generic or Autodesk-specific:** Generic engine, brand-agnostic via
  token resolution.
- **Portable or environment-specific:** Portable (pure Python).
- **Recommended action:** **retain** — the strongest renderer candidate
  seen across both intakes; verify by execution in a later phase before
  promotion.

## 5. presentation-chart-tools

- **Purpose:** Chart generation.
- **Supporting paths:** `scripts/make_chart.py`, `out/qbr/assets/
  burn.spec.json` (example spec).
- **Dependencies:** `matplotlib==3.11.0`, `numpy==2.5.0`.
- **Inputs:** A chart spec. **Outputs:** Branded `.png`.
- **Tests available:** None. **Tests missing:** Visual correctness check.
- **Generic or Autodesk-specific:** Generic tool, Autodesk-specific
  styling via `brand.json` rcParams.
- **Portable or environment-specific:** Portable.
- **Recommended action:** **retain**.

## 6. presentation-diagram-tools

- **Purpose:** Diagrams, connectors, and icon graphics.
- **Supporting paths:** `scripts/make_graphic.py`; the native diagram
  catalog (D1–D10) documented in `design-system.md` §7 and implemented in
  `scripts/render_deck.py` (D8–D10 confirmed present as element types
  `kpi_grid`, etc. in `work/deck.json`).
- **Dependencies:** `svglib==2.0.2`, `reportlab==5.0.0`, `pymupdf==1.28.0`.
- **Inputs:** SVG source or a diagram-catalog pattern name. **Outputs:**
  Transparent `.png`, or native shapes/connectors (catalog patterns).
- **Tests available:** None. **Tests missing:** Visual correctness check.
- **Generic or Autodesk-specific:** Generic mechanism; D1–D7 were
  extracted from Autodesk's own reference decks so may carry
  Autodesk-specific composition choices worth reviewing before treating
  as fully generic.
- **Portable or environment-specific:** Portable.
- **Recommended action:** **split** — separate the generic native-diagram
  rendering mechanism (D8–D10, parametric) from the Autodesk-derived
  composition patterns (D1–D7) so the mechanism can be reused with
  different pattern libraries.

## 7. presentation-asset-tools

- **Purpose:** Asset discovery and retrieval.
- **Supporting paths:** `scripts/find_asset.py`, `scripts/fetch_assets.py`,
  `scripts/fetch_product_logo.py`, `scripts/build_manifest.py`.
- **Dependencies:** `Pillow==12.2.0`; network access to
  `autodesk.widen.net`.
- **Inputs:** Search tags / DAM CSV exports. **Outputs:** Local asset
  files + manifest updates.
- **Tests available:** None. **Tests missing:** Manifest-integrity checks.
- **Generic or Autodesk-specific:** Generic mechanism, Autodesk-specific
  data source.
- **Portable or environment-specific:** Portable, but depends on network
  access to Autodesk's DAM and the embedded access identifiers discussed
  in `SECURITY_STATIC_REVIEW.md`.
- **Recommended action:** **investigate/adapt** — the human security review
  of the embedded Widen CDN access identifiers is now complete (see "Human
  confirmation and final DAM classification" above). This component may
  proceed to controlled internal decomposition review **as a separate,
  Autodesk-specific DAM adapter**, subject to the "Mandatory DAM handling
  rules" above — it must not be merged into the generic
  `pptx-renderer`/`presentation-design-contract` components, and the
  asset-rights fields (`rights`, `permitted_users`, `credit_required`,
  `credit_line`, `source`) must be preserved and enforced.

## 8. autodesk-brand-pack

- **Purpose:** Autodesk-specific brand configuration and approved assets.
- **Supporting paths:** `brand.json`, `design-system.md`, `assets/`
  (icons, logos, manifest), `data/source/` (raw DAM exports).
- **Dependencies:** None.
- **Inputs/Outputs:** Static reference tokens and assets.
- **Tests available:** None. **Tests missing:** None applicable.
- **Generic or Autodesk-specific:** Entirely Autodesk-specific.
- **Portable or environment-specific:** Portable content, but large (96 MB
  working tree, dominated by the manifest and raw CSV exports).
- **Recommended action:** **retain** (as a separately managed, Autodesk-
  specific brand pack, kept out of the generic presentation engine). The
  DAM access-identifier handling has been resolved by human confirmation
  and final classification (see above); the unknown overall license/rights
  status for the repository itself remains open and should still be
  confirmed before broader promotion. The full DAM asset library must not
  be copied wholesale into AI_Native_LC — only specific assets required
  for a governed use case, per the "Mandatory DAM handling rules" above.

## 9. presentation-quality-assurance

- **Purpose:** Validation, rendering checks, and regression tests.
- **Supporting paths:** `CLAUDE.md`'s QA Loop section, `scripts/
  check_portability.py`, `scripts/render_qa.ps1`.
- **Dependencies:** LibreOffice + Poppler (portable path); PowerShell +
  PowerPoint COM (Windows-only alternative).
- **Inputs:** A rendered `.pptx`. **Outputs:** Slide images + a pass/fail
  judgment (agent-performed) or a determinism diff (code-level).
- **Tests available:** The determinism and portability self-checks in
  `check_portability.py` (not executed in this phase). **Tests missing:**
  Automated visual/pixel QA beyond agent inspection.
- **Generic or Autodesk-specific:** Generic mechanism; the QA checklist's
  "off-token colors" check is brand-aware but not brand-locked.
- **Portable or environment-specific:** Portable primary path, optional
  Windows-only alternative.
- **Recommended action:** **retain** — genuinely stronger than anything
  found in CursorTemplateDevelopment; verify by execution before
  promotion.

## 10. presentation-tool-adapters

- **Purpose:** Claude Code, Cursor, Copilot, ChatGPT-specific instructions.
- **Supporting paths:** `CLAUDE.md`/`AGENTS.md` (dual-file convention),
  `skill/tools.json`, `skill/README.md`.
- **Dependencies:** None.
- **Inputs/Outputs:** Tool-specific packaging/discovery metadata.
- **Tests available:** `check_portability.py`'s doc-parity and
  manifest-freshness checks. **Tests missing:** An actual Copilot or
  Cursor-specific adapter (neither exists yet).
- **Generic or Autodesk-specific:** Generic packaging mechanics.
- **Portable or environment-specific:** By definition tool-specific.
- **Recommended action:** **adapt** — extend the existing pattern
  (already covers Claude Code and ChatGPT/Codex) with Cursor and Copilot
  equivalents when those integrations are needed.

## 11. presentation-html-preview

- **Purpose:** An HTML preview/lightweight-viewing capability, as found in
  CursorTemplateDevelopment's `deck-builder`.
- **Supporting paths:** **None in BrandPresentationAgent_01** — this
  capability does not exist here at all. If desired, it would need to come
  from CursorTemplateDevelopment or be built new.
- **Dependencies:** N/A.
- **Tests available/missing:** N/A.
- **Generic or Autodesk-specific:** N/A.
- **Portable or environment-specific:** N/A.
- **Recommended action:** **investigate** — decide whether an HTML
  preview capability is wanted at all for the central system; if so,
  source it from CursorTemplateDevelopment's `deck-builder` rather than
  building fresh, since a working implementation already exists there.

## 12. presentation-deck-review

- **Purpose:** Reviewing already-finished decks against storytelling
  principles and rubrics.
- **Supporting paths:** **None in BrandPresentationAgent_01** — this
  capability also does not exist here. CursorTemplateDevelopment's
  `deck-review` skill is the only source found for it across both intakes.
- **Dependencies:** N/A (in this repository).
- **Tests available/missing:** N/A.
- **Generic or Autodesk-specific:** N/A.
- **Portable or environment-specific:** N/A.
- **Recommended action:** **investigate** — source from
  CursorTemplateDevelopment's `deck-review` rather than building fresh; it
  is a reasonably mature, independent capability that could apply equally
  well to decks produced by BrandPresentationAgent_01's renderer.

## Explicitly excluded from this decomposition

- `out/~$bcworkshop.pptx` (Office lock file — housekeeping artifact).
- `data/source/*.csv` and the `.docx` (raw DAM exports, kept upstream for
  provenance only; the distilled `assets/manifest.json` is the artifact
  actually used).
- `out/qa/*` and `out/*.pptx` (generated examples — useful as reference
  during decomposition review, not as source material to copy directly).
