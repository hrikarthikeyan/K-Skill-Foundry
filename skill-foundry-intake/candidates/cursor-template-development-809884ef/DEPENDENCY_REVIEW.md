# Dependency Review — CursorTemplateDevelopment @ 809884ef

No dependency was installed, upgraded, or executed during this review. All
findings are from reading script contents and file listings only.

## Runtime languages

- **PowerShell** — used by `scripts/deploy.ps1`, `scripts/smoke-test.ps1`,
  and all of `scripts/docs/*.ps1`. Scripts use `pwsh`-style syntax
  (cross-platform PowerShell), but this was not verified by execution.
  **Required** for the Pandoc-based document build path.
- **Python 3** — used by `scripts/copy_template_folders.py`,
  `scripts/export_field_pack_to_docx.py`, and three scratch scripts under
  `tmp/`. No specific minimum version is declared anywhere.

## Required Python version

Not specified anywhere in the repository (no `pyproject.toml`, `setup.py`,
or version pin in any script). **Unknown.**

## Required Node.js version

Not applicable — no Node.js code, `package.json`, or JavaScript build
tooling was found (the JavaScript in `deck-builder`'s HTML output is
inline, browser-executed script, not a Node project).

## Package manifests found

- `Development Rules&References/Platform API Documentation/Neo4J/requirements-notebook.txt`
  — `pypdf>=4.0.0`, `pandas>=2.0.0`, `python-dotenv>=1.0.0`, `neo4j>=5.0.0`.
  Unrelated to the presentation capability.
- `Development Rules&References/Platform API Documentation/Miro/requirements-miro.txt`
  — `requests>=2.28.0`. Unrelated to the presentation capability.
- **No manifest exists for `scripts/export_field_pack_to_docx.py`**, which
  imports `docx` (the `python-docx` package) — this dependency is
  undeclared anywhere in the repository.
- No `package.json`, `pyproject.toml`, `Pipfile`, or `environment.yml` was
  found.

## Lock files

None found.

## External command-line tools

- **Pandoc** — required by `build-pdf.ps1`, `build-docx.ps1`, and
  `build-pptx.ps1` (`Assert-ToolOnPath 'pandoc'` in `_common.ps1`). Not
  bundled; must be separately installed.
- **A LaTeX engine** (TeX Live or MiKTeX) — required only by
  `build-pdf.ps1`, per `scripts/docs/README.md` and
  `scripts/docs/check-latex-toolchain.ps1`. Not bundled.

## Python packages referenced in source

| Package | Used by | Status |
|---|---|---|
| `python-docx` (`docx`) | `scripts/export_field_pack_to_docx.py` | Required, **undeclared** (no manifest) |
| `pypdf` | Neo4j notebooks | Optional / unrelated to presentation capability |
| `pandas` | Neo4j notebooks | Optional / unrelated |
| `python-dotenv` | Neo4j notebooks | Optional / unrelated |
| `neo4j` | Neo4j notebooks | Optional / unrelated |
| `requests` | Miro export script | Optional / unrelated |

## Node packages

None (no Node.js code found).

## Native or system dependencies

None beyond the external CLI tools listed above (Pandoc, a LaTeX engine,
PowerShell).

## Environment variables

- `MIRO_ACCESS_TOKEN` — referenced by name (not a value) in
  `export_board_to_markdown.py` as an alternative to a JSON OAuth config
  file. Unrelated to the presentation capability.
- No environment variables were found referenced by `deck-builder`,
  `deck-review`, or `build-pptx.ps1`.

## Network services / APIs

- `tmp/parse_brand_colors.py` uses `urllib.request` to fetch a saved HTML
  page (scratch script, not part of any skill's documented workflow).
- `deck-builder/update.md` documents using `Invoke-WebRequest` to fetch a
  remote image URL for base64 embedding — a legitimate, user-directed
  network call, not a hidden/automatic one.
- `export_board_to_markdown.py` calls the Miro REST API — unrelated to the
  presentation capability.
- No network calls were found in `build-pptx.ps1` or its helpers.

## MCP servers

None found.

## External asset services

None beyond the ad hoc "fetch this URL the user gave me" pattern in
`deck-builder/update.md`.

## Build steps

- Pandoc invocation (`build-pptx.ps1` / `build-docx.ps1` / `build-pdf.ps1`)
  is the only build step for document generation. `deck-builder` has no
  build step — it writes final HTML files directly.

## Render steps

Covered under "How PowerPoint is rendered" in
`POWERPOINT_CAPABILITY_ASSESSMENT.md`.

## Test commands

None found — no test runner, test script, or CI configuration exists for
either presentation-related path.

## Scripts marked executable

None. `git ls-files -s` showed no file in the tree with the executable bit
set (mode `100755`); every file is mode `100644`.

## Dependency classification summary

| Dependency | Classification |
|---|---|
| PowerShell / `pwsh` | Required (for `build-pptx.ps1`/`build-docx.ps1`/`build-pdf.ps1`, `deploy.ps1`, `smoke-test.ps1`, and the `deck-builder update.md` image-embedding procedure) |
| Pandoc | Required (for native `.pptx`/`.docx`/`.pdf` generation) |
| LaTeX engine | Required, but only for PDF generation |
| Python 3 | Required (for `scripts/*.py`) |
| `python-docx` | Required, undeclared |
| `pypdf`, `pandas`, `python-dotenv`, `neo4j`, `requests` | Optional / unrelated to the presentation capability |
| Version pins | Missing for Pandoc, the LaTeX engine, PowerShell, and Python itself; only the two unrelated `requirements-*.txt` files pin minimum versions |

## Version pinning

Only `requirements-notebook.txt` and `requirements-miro.txt` (both
unrelated to presentations) pin minimum versions, using `>=` (no upper
bound). No other dependency in the repository has any version constraint
recorded anywhere.
