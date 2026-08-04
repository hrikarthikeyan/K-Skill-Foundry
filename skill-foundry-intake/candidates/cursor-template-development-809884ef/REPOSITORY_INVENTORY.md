# Repository Inventory — CursorTemplateDevelopment @ 809884ef

Full per-file listing (mode, Git object type, object ID, size, path) is in
`git-tree.tsv`, generated directly from `git ls-tree -r -l` at the inspected
commit. This file summarizes it.

## Totals

- **Total tracked files:** 799
- **Total working-tree size (excluding `.git`):** approximately 148 MB (total
  clone including a shallow `.git` was 276 MB, of which `.git` itself is
  about 128 MB)
- **Symlinks:** none found
- **Git submodules:** none (`no .gitmodules` file)
- **Git LFS pointer files:** none (no `.gitattributes`, no LFS filters)
- **Hidden files/folders at top level:** `.cursor/`, `.vscode/`, `.gitignore`

## Top-level folders

| Folder | Contents |
|---|---|
| `.cursor/` | Cursor rules (`.mdc`), commands, and skills (including `deck-builder` and `deck-review`) |
| `.vscode/` | Editor settings |
| `Development Rules&References/` | The bulk of the repository: architecture/diagramming reference material, Autodesk brand guidelines and logos, BPMN/Archimate/UML references, platform API documentation, LaTeX/Pandoc document templates (Word, PowerPoint, PDF) |
| `Documentation/` | Mostly empty; contains an `Archive/` placeholder and two no-extension `test` files |
| `Outputs/` | Empty except for a placeholder `README.MD` |
| `scripts/` | PowerShell and Python utility scripts (doc-building, deployment, template-copying) |
| `tmp/` | Leftover scratch/extraction data — not an intentional deliverable (see below) |
| `README.md`, `TODO.md`, `git-history-consolidated.md`, `.gitignore` | Root-level documentation and history notes |

## File types (from `git-tree.tsv` / extension histogram)

| Type | Count | Notes |
|---|---|---|
| PNG images | 425 | Mostly Autodesk brand logo rasters and extracted `.docx`/`.dotx` media in `tmp/` |
| Markdown (`.md`) | 134 | Documentation, rules, skill instructions, reference material |
| XML (`.xml`) | 65 | Mostly Office Open XML fragments extracted into `tmp/` (scratch), plus PowerPoint theme/layout snippets |
| Draw.io diagrams (`.drawio`) | 30 | Architecture/BPMN/UML diagrams |
| EPS vector images | 28 | Autodesk logo vector files (print) |
| SVG vector images | 19 | Autodesk logo vector files (screen), including the `deck-builder` skill's own logo copy |
| `.rels` (Office relationship files) | 18 | Part of extracted Office XML in `tmp/` |
| Cursor rule files (`.mdc`) | 9 | `.cursor/rules/` |
| Python (`.py`) | 8 | 2 in `scripts/`, 3 in `Development Rules&References/...`, 3 scratch scripts in `tmp/` |
| PowerShell (`.ps1`) | 7 | All in `scripts/` and `scripts/docs/` |
| PDF | 7 | Specification/reference documents (BPMN, ArchiMate, BIM) |
| Jupyter notebooks (`.ipynb`) | 7 | Neo4j and Airtable reference notebooks — unrelated to presentation capability |
| Cypher (`.cypher`) | 6 | Neo4j seed scripts — unrelated to presentation capability |
| Plain text (`.txt`) | 5 | Requirements files and extracted text |
| JSON (`.json`) | 5 | Plugin manifest, Postman collection, config files |
| `.gitkeep` | 5 | Empty-folder placeholders |
| JPEG | 4 | Extracted Office media in `tmp/` |
| LaTeX (`.tex`) | 3 | Pandoc/LaTeX templates and macros |
| PowerPoint template (`.potx`) | 2 | Autodesk PowerPoint reference templates |
| Word template (`.dotx`) | 2 | Autodesk Word reference templates |
| **PowerPoint presentation (`.pptx`)** | **1** | `autodesk-reference.pptx` — the Pandoc reference doc, not a real presentation |
| Word document (`.docx`) | 1 | `autodesk-reference.docx` |
| ZIP archive | 1 | `OneDrive_1_3-23-2026.zip`, 40.2 MB, unrelated architecture reference material |
| TSV | 1 | PowerPoint layout-name mapping snippet |
| Compiled Python bytecode (`.pyc`) | 1 | `scripts/__pycache__/...cpython-311.pyc` — a generated file that should not have been committed |
| HTML | 1 | A brand-color reference page saved under `tmp/` |
| No extension | 2 | `Documentation/Architecture Diagram/test` and `Documentation/Roadmap/test` — appear to be accidental empty placeholder files |
| YAML / JSON Schema / TOML | 0 | None found |
| Fonts | 0 | None found (typography relies on system fonts — see `ASSET_AND_SIZE_REVIEW.md`) |
| Executable-bit files | 0 | No file in the tree has the executable bit set |
| Test files (in the software-testing sense) | 0 | No automated test suite was found for any capability |

## Markdown and instruction files

134 Markdown files in total. The presentation-relevant subset is: `.cursor/skills/deck-builder/{README,SKILL,create,update}.md`, `.cursor/skills/deck-review/{README,SKILL}.md` plus its `knowledge/` subtree, `.cursor/skills/select-review-track/SKILL.md`, and `Development Rules&References/Storytelling/{README,Storytelling-Reference}.md`. The remainder documents unrelated architecture/API/reference material.

## Large files

The 6 largest tracked files (all outside the presentation-capability path except the `.potx`):

1. 40.2 MB — `Development Rules&References/Architecture Diagrams/TOGAF/OneDrive_1_3-23-2026.zip`
2. 24.3 MB — `Development Rules&References/Archimate/i260.pdf`
3. 11.1 MB — `Development Rules&References/LaTeX/PowerPoint/Autodesk PowerPoint Reference Template/2025 - Autodesk PPT - Arial.potx`
4. 8.7 MB — `Development Rules&References/Archimate/C226P_2 - ArchiMate 3.2 Specification .pdf`
5. 7.0 MB — `Development Rules&References/BPMN/Reference/BPMN 2.0 Standards.pdf`
6. 6.8 MB — `Development Rules&References/BPMN/OMG BPMN - Specification.pdf`

## Generated / non-deliverable files

- `tmp/` (13 subfolders/files) contains expanded Office XML from `.docx`/`.dotx` extraction, extracted media, and one-off Python scratch scripts. This is clearly leftover working data, not an intentional deliverable, and includes hardcoded personal paths (see `SECURITY_STATIC_REVIEW.md` and `PORTABILITY_REVIEW.md`).
- `scripts/__pycache__/fill_word_template_from_field_pack.cpython-311.pyc` is a compiled artifact that should not have been committed.
- `Documentation/Architecture Diagram/test` and `Documentation/Roadmap/test` appear to be accidental empty placeholders (the `.gitignore` actually excludes `Documentation/` entirely, so these were likely force-added).

## Limitation

Image, PDF, and Office-document contents were **not manually opened**. This
inventory is based on file listing, extension, and size only. Representative
presentation-related outputs (the `.pptx`/`.potx`/`.dotx` templates and the
`deck-builder` resource SVG) were identified by path and size, but their
visual/rendered content was not reviewed — this would require executing a
renderer, which this static-inspection phase does not permit.
