# Brand and Asset Review — BrandPresentationAgent_01 @ 5ed17a3b

## Human confirmation and final DAM classification

The repository creator confirmed the internal Autodesk Git repository was
shared with Autodesk colleagues with the explicit statement that
colleagues could use it to create their own presentations — confirming
**intended internal Autodesk reuse**. This does not establish approval for
public distribution, external customer distribution, a formal open-source
license, unrestricted redistribution of DAM assets, or formal legal
approval.

**Final DAM classification:** Internal Autodesk DAM asset catalogue with
scoped, read-only delivery references. No conventional secret, personal
credential, authenticated API mechanism, signed URL, or expiring
credential mechanism was found through static inspection. The upstream
`README.md`'s original phrase, "asset-delivery tokens," is the upstream
author's own terminology and is preserved, not silently renamed — see
`SECURITY_STATIC_REVIEW.md` for full detail.

**Practical risk level:** Low credential risk for controlled
Autodesk-internal use, subject to normal asset-rights and internal-access
governance. These are Autodesk-internal DAM delivery references, **not
public URLs**.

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

## Brand configuration files

- `brand.json` — the single, authoritative token source (colors, fonts,
  type scale, spacing, grid, logo, imagery, motif, confidentiality
  footers, chart styling, image-gen configuration).
- `design-system.md` — soft rules layered on top of the hard tokens
  (composition principles, narrative library, native diagram catalog).

## Brand tokens

`brand.json` top-level keys: `_meta`, `slide`, `colors`, `color_roles`,
`surfaces`, `text_colors`, `fonts`, `type_scale`, `spacing`, `grid`,
`logo`, `imagery`, `motif`, `confidentiality`, `charts`, `image_gen`. This
is a comprehensive, well-structured token system — noticeably more
complete than CursorTemplateDevelopment's brand rules, which existed only
as prose inside a single skill's `create.md` file.

## Autodesk-specific rules

Palette (black/white base, Hello Yellow `#FFFF00` as dark-ground-only
emphasis, Warm Slate/Slate neutrals, a fixed 4-color Dawn/Dusk/Twilight/
Morning chart-series order), Bone (`#F5F5F0`) as the light-slide background
instead of pure white, Artifakt Element typography with an Arial fallback,
and per-deck-type confidentiality footer text — all Autodesk-specific and
documented in `README.md`/`brand.json`.

## Logo handling

- `assets/logo.png` and the full Autodesk logo library under
  `assets/logos/` (primary, alternate, "Design & Make Platform" lockups)
  in EPS (print), PNG (raster), and SVG (vector) formats.
- `work/log.md` records a real QA finding: an early `assets/logo.png` was
  discovered to be a font-specimen card, not the actual Autodesk logomark,
  and was flagged/fixed — evidence the brand-asset pipeline has already
  been exercised and self-corrected once.

## Image retrieval

`scripts/find_asset.py` (read-only search) and `scripts/fetch_assets.py`
(on-demand download) operate against `assets/manifest.json`. Per
`README.md`, "nothing in the on-demand collections is bulk-downloaded" —
search is metadata-only, and a fetch happens only when a specific asset is
actually needed.

## Product-logo retrieval

`scripts/fetch_product_logo.py` downloads and extracts a product-logo
`.zip` archive on demand from the `product-logos` collection (505 entries
per `README.md`), letting the agent pick the right variant after
extraction.

## Asset indexing

`assets/manifest.json` — 13.0 MB, three collections (`brand-abstract`:
pre-downloaded local backdrops; `photography`: ~6,300 on-demand entries;
`product-logos`: 505 on-demand entries), built from raw DAM CSV exports via
`scripts/build_manifest.py`. Verified field structure per-entry includes:
`id`, `file`, `type`, `asset_kind`, `collection`, `tags`, `subject`,
`mood`, `motif`, `industry`, `industry_segment`, `product`, `aspect`,
`aspect_ratio`, `width`, `height`, `ground`, `local`, `on_demand`,
`download_url`, `preview_url`, `embed_id`, `source`, `credit_line`,
`credit_required`, `rights`, `permitted_users`, `description`.

## Asset rights / permitted-use metadata

**Present and structured** — `rights`, `permitted_users`, `credit_required`,
and `credit_line` are explicit per-entry fields in `assets/manifest.json`.
This is a meaningful finding: unlike CursorTemplateDevelopment (which had
no rights metadata anywhere), this manifest is *structurally designed* to
carry usage-rights information per asset. Whether every entry's rights
field is actually populated and correct was **not verified** — this would
require sampling/opening actual entries at a level beyond this static
structural review, and is a fair question for the repository owner.

## Font references

No font files are bundled (confirmed: zero `.ttf`/`.otf`/`.woff` files in
the tree). The brand font (Artifakt Element) is referenced by name only,
with an explicit `font_mode: custom | fallback` in `brand.json` and an
Arial fallback path documented for environments where it is not installed.
No font file was extracted, copied, or redistributed during this
inspection, consistent with the safety rule against sharing font files.

## Number and size of assets

871 PNGs, 55 JPGs, 26 EPS, 16 SVG tracked directly in the repository (not
counting the ~6,850 entries indexed but not locally stored in
`assets/manifest.json`). Total working-tree size is approximately 96 MB,
dominated by `assets/manifest.json` (13.0 MB) and `data/source/
Brandpictures.csv` (10.05 MB) — see `REPOSITORY_INVENTORY.md` for the full
large-file list.

## Large files

`assets/manifest.json` (13.0 MB) and `data/source/Brandpictures.csv`
(10.05 MB) are the two largest tracked files, followed by individual logo
EPS files (~1.3–1.9 MB each) and a handful of campaign PNGs (~1.6–1.8 MB
each). No file approaches CursorTemplateDevelopment's 40 MB unrelated ZIP.

## Should assets be packaged inside a skill?

No, not wholesale. The manifest alone (13.0 MB) plus the locally-cached
icon/logo library would make any skill package unnecessarily large. The
repository's own design already reflects this: only a small "always
needed" subset (icons, primary logos, `brand-abstract` backdrops) is
stored locally, while the large `photography` and `product-logos`
collections are deliberately on-demand rather than bundled.

## A small core brand pack plus a separately managed large asset library?

Yes, and the repository's own architecture already models this split
almost exactly: a lean, always-available core (tokens, icons, primary
logos, `brand-abstract` backdrops) versus a large, on-demand-only asset
index (photography, product logos) that should be treated as a separately
governed brand-asset service rather than bundled inline.

## Which assets should be excluded from central Git?

- `data/source/*.csv` and the `.docx` in `data/source/` — raw DAM exports
  kept upstream "for provenance/re-indexing" per `README.md`; the
  repository's own stated intent is that the distilled `assets/
  manifest.json` is the artifact actually queried, not these raw exports.
- The Office lock file `out/~$bcworkshop.pptx`.
- Any bulk-fetched `photography`/`product-logos` content, consistent with
  the upstream repository's own on-demand-only design for those
  collections.

## Which assets require legal or licensing review?

- The overall repository license is unknown (see `SOURCE_PROVENANCE.md`),
  which by extension makes the legal status of redistributing *any* of its
  assets outside Autodesk unconfirmed.
- `assets/manifest.json`'s `rights`/`permitted_users`/`credit_required`
  fields should be reviewed by someone with authority over Autodesk's DAM
  licensing before any asset is used outside the context this repository
  already operates in, especially for externally-facing decks.
- The embedded Widen CDN access identifiers in `download_url`/
  `preview_url` (see `SECURITY_STATIC_REVIEW.md`) are an access-control
  matter as much as a security one — whether they should be treated as
  shareable within AI_Native_LC or require rotation/scoping before wider
  use is a licensing/IT decision, not one this static review can make.
