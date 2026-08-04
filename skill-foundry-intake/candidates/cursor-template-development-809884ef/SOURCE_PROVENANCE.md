# Source Provenance — CursorTemplateDevelopment

- **Repository URL:** https://git.autodesk.com/isaace/CursorTemplateDevelopment
- **Repository owner:** isaace
- **Default branch:** main
- **Exact inspected commit:** `809884efc310f74614b352da3201fe2ff8276945`
- **Inspection date and time:** 2026-08-04, starting 16:24 CEST
- **Authentication status:** Authenticated successfully using the already-verified Autodesk Git credential (account `thirumk`, i.e. `karthikeyan.thirumaran@autodesk.com`). No credential values were displayed, recorded, or written to any file during this inspection.
- **Temporary-clone method:** `git clone --depth 1 --single-branch --branch main --no-tags` into a directory created by `mktemp -d`, entirely outside the AI_Native_LC repository (under the macOS system temporary folder).

## Confirmations

- The upstream repository was **not modified**. Only read-only Git commands and read-only file inspection were used.
- **No upstream script, installer, build command, renderer, or macro was executed.** All findings come from reading file contents and Git metadata only.
- **No raw upstream source was committed into AI_Native_LC.** Only these generated reports, `git-tree.tsv`, and the candidate manifest were written into `skill-foundry-intake/candidates/`.
- **The temporary clone was removed** after all inspection reports were completed (see Part 21 of the intake process; removal is confirmed in `INTAKE_DECISION.md` and the Phase 5A final report).

## License and version information

- No `LICENSE`, `LICENSE.md`, `LICENCE`, or equivalent file was found anywhere in the repository.
- No license statement was found in the root `README.md`, the `deck-builder` skill's `README.md`, or its `.claude-plugin/plugin.json`.
- **License status: unknown.** This must be resolved with the repository owner before any component from this candidate is promoted.
- No version tags exist on the upstream repository (`git ls-remote --tags` returned no results in Phase 3 or during this inspection).

## Submodule and Git LFS observations

- No `.gitmodules` file is present — the repository does not use Git submodules.
- No Git LFS filters are declared in `.gitattributes`, and no `.gitattributes` file exists at all — the repository does not use Git LFS. All binary assets (images, PDFs, Office templates) are stored as regular Git blobs.

## Limitations of this inspection

- This was a **shallow, single-branch clone** (`--depth 1`, `main` only). Historical commits, other branches, and any tags are not part of this inspection and were not reviewed.
- This is a **static inspection only**. No script, macro, renderer, or dependency was executed, so runtime behavior (e.g. whether `build-pptx.ps1` actually produces a correct `.pptx` file, or whether the `deck-builder` HTML output renders correctly in a browser) was **not verified**.
- Pattern-based static scanning for secrets and personal paths was performed, but this does not prove the complete absence of secrets — see `SECURITY_STATIC_REVIEW.md`.
- Images, PDFs, and Office documents were inventoried by file listing and size only; their visual contents were not manually opened or reviewed (see `ASSET_AND_SIZE_REVIEW.md`).
