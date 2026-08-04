# Portability Review — CursorTemplateDevelopment @ 809884ef

## Across AI tools

| Tool | Portability |
|---|---|
| **Cursor** | Native fit. `.cursor/skills/*/SKILL.md` and `.cursor/rules/*.mdc` are Cursor's own conventions; this is where the repository is designed to run. |
| **Claude Code** | Partial. `deck-builder` alone ships `.claude-plugin/plugin.json` for marketplace installation. `deck-review`, `select-review-track`, and the diagramming skills have no Claude-specific packaging. `SKILL.md` files use a frontmatter style that is broadly compatible, but the `.cursor/` directory location itself is not a Claude Code convention. |
| **GitHub Copilot** | No adapter found. No `copilot-instructions.md`-style file or equivalent exists in this repository for any capability. |
| **ChatGPT skill packaging** | No adapter found. Nothing in the repository targets ChatGPT-style skill/plugin packaging. |

## Across operating systems

| OS | Assessment |
|---|---|
| **Windows** | The repository's native environment. All `.ps1` scripts and the `deck-builder update.md` image-embedding snippet use Windows-style PowerShell syntax and path separators; two scratch scripts hardcode `c:\Users\isaace\...` paths. |
| **macOS** | Not verified. PowerShell (`pwsh`) is cross-platform and can run on macOS, but this was not tested (no execution was performed in this static-inspection phase), and no macOS-specific instructions exist. |
| **Linux** | Not verified, same caveats as macOS. Pandoc and a LaTeX engine are both available on Linux, but nothing in the repository confirms this path has ever been run there. |

## Hardcoded personal paths

Confirmed in `tmp/parse_brand_colors.py`, `tmp/postprocess_mdm_user_guide_md.py`,
and `scripts/copy_template_folders.json` (7 occurrences) — see
`SECURITY_STATIC_REVIEW.md` for the full list. All are Windows-style
(`c:\Users\isaace\...`) and all are outside the presentation-capability
files themselves (none appear in `deck-builder`, `deck-review`, or
`build-pptx.ps1`/`_common.ps1`).

## Tool-specific assumptions

- `deck-builder/SKILL.md`'s Step 0 explicitly instructs running
  `Get-ChildItem *-deck.html` — a PowerShell-only command — to detect
  create vs. update mode. An agent running in a non-PowerShell shell would
  need to translate this.
- `deck-review/SKILL.md` requires the `select-review-track` skill to run
  first — a Cursor-skill-chaining assumption that presumes both skills are
  installed together in the same tool.

## Environment-specific commands / shell incompatibilities

- `deck-builder/update.md`'s image-to-base64 procedure is written
  exclusively in PowerShell (`[IO.File]::ReadAllBytes`,
  `[Convert]::ToBase64String`, `Invoke-WebRequest`). There is no POSIX
  shell, Python, or Node equivalent documented anywhere in the repository.
- `scripts/docs/_common.ps1` and all `build-*.ps1` scripts are PowerShell
  only; there is no shell-script or Python equivalent.
- `scripts/deploy.ps1` and `scripts/smoke-test.ps1` are also PowerShell
  only and are unrelated to the presentation capability.

## Operating-system dependencies

- Pandoc and (for PDF only) a LaTeX engine must be separately installed on
  whatever OS runs the document-build scripts; neither is bundled.
- No OS-specific dependency exists inside `deck-builder`'s own logic beyond
  the PowerShell requirement above (its actual output is plain HTML/CSS/JS,
  which is OS-independent once produced).

## Bundled assets too large for portable skill packages

The broader `Autodesk Brand Guidelines/Logos/` library and the
`autodesk-reference.pptx`/`.potx` templates (11.1 MB for the `.potx` alone)
are too large to bundle inside an individually portable skill package — see
`ASSET_AND_SIZE_REVIEW.md`'s recommendation for a separately managed brand
pack.

## Missing metadata

- No license metadata (see `SOURCE_PROVENANCE.md`).
- No version/tag metadata on the upstream repository itself.
- `deck-review`, `select-review-track`, and the diagramming skills have no
  plugin/marketplace metadata (`deck-builder` is the only skill with a
  `.claude-plugin/plugin.json`).

## Nonstandard skill layouts

All skills follow the same reasonably standard `SKILL.md` + supporting
`.md` files + `resources/`/`knowledge/` subfolder pattern. No structurally
nonstandard skill layout was found.

## Files that should become adapters rather than canonical instructions

- The Windows-PowerShell-specific portions of `deck-builder/update.md`
  (image embedding) and all of `scripts/docs/*.ps1` should become
  platform/tool **adapters**, with the canonical brand rules, slide
  templates, and QA checklist kept separate and platform-neutral. This
  maps directly to the `presentation-tool-adapters` component proposed in
  `DECOMPOSITION_PLAN.md`.
