# Source Provenance — BrandPresentationAgent_01

- **Repository URL:** https://git.autodesk.com/consulting/BrandPresentationAgent_01.git
- **Owner:** consulting
- **Branch:** main
- **Exact inspected commit:** `5ed17a3bde60dab4700aa1051f7724cd14abfb87`
- **Inspection date and time:** 2026-08-04, starting 18:50 CEST
- **Authentication:** Succeeded using the already-verified Autodesk Git credential (account `thirumk`). No credential values were displayed, recorded, or written to any file.

## Confirmation: matches the previously inspected ZIP

The exact commit `5ed17a3bde60dab4700aa1051f7724cd14abfb87` was independently
re-verified via `git ls-remote` immediately before this intake (Phase 5B-1
and again at the start of Phase 5B-2), and both times matched the
previously supplied ZIP file's commit exactly. There is no drift between
the ZIP, the Phase 5B-1 registration, and this intake.

## Temporary-clone method

`git clone --depth 1 --single-branch --branch main --no-tags` into a
directory created by `mktemp -d`, entirely outside the AI_Native_LC
repository (under the macOS system temporary folder).

## Confirmations

- The upstream repository was **not modified** — only read-only Git
  commands and read-only file inspection were used.
- **No upstream script, installer, build command, or renderer was
  executed.** Every finding in this candidate's reports comes from reading
  file contents and Git metadata only.
- **No raw upstream source was committed into AI_Native_LC.** Only these
  generated reports, `git-tree.tsv`, and the candidate manifest were
  written into `skill-foundry-intake/candidates/`.
- **The temporary clone was removed** after all inspection reports were
  completed (confirmed in this phase's final report).

## Human confirmation of intended reuse

The repository creator (an Autodesk colleague) shared the internal Autodesk
Git repository with Autodesk colleagues and explicitly stated that
colleagues could use it to create their own presentations. This confirms
**intended internal Autodesk reuse** of the repository at the reviewed
commit (`5ed17a3bde60dab4700aa1051f7724cd14abfb87`).

This confirmation does **not** establish:

- approval for public distribution,
- approval for external customer distribution,
- a formal open-source license,
- unrestricted redistribution of DAM assets, or
- formal legal approval.

License status remains otherwise unknown (see below); this human
confirmation addresses intended internal reuse only, not licensing or
legal clearance for use outside Autodesk.

## License and version findings

- No `LICENSE`, `LICENSE.md`, `LICENCE`, or equivalent file was found
  anywhere in the repository.
- No license statement was found in `README.md`, `CLAUDE.md`, or
  `AGENTS.md`.
- **License status: unknown.** This must be resolved with the repository
  owner before any component is promoted.
- No version tags exist on the upstream repository (`git ls-remote --tags`
  returned no results).

## Submodule and Git LFS findings

- No `.gitmodules` file — no Git submodules are used.
- No `.gitattributes` file and no LFS filters — no Git LFS is used. All
  assets (images, logos, `.pptx` files) are stored as regular Git blobs.

## Limitations of this inspection

- This was a **shallow, single-branch clone** (`--depth 1`, `main` only).
  Historical commits, other branches, and tags were not part of this
  inspection.
- This is a **static inspection only**. No script was executed, so runtime
  behavior (e.g. whether `render_deck.py` actually produces a correct,
  on-brand `.pptx`, or whether `check_portability.py`'s determinism test
  actually passes) was **not verified** by this phase.
- Pattern-based static scanning for secrets and personal paths was
  performed, but this does not prove the complete absence of secrets — see
  `SECURITY_STATIC_REVIEW.md`.
- Image, PDF, and `.pptx` contents were inventoried by file listing and
  size only; their visual contents were not manually opened or reviewed.
- The 13 MB `assets/manifest.json` was inspected programmatically (parsed
  as JSON, field names and structure examined) rather than read in full as
  text, to avoid loading an unnecessary amount of data and to avoid any
  risk of displaying embedded access-URL values.
