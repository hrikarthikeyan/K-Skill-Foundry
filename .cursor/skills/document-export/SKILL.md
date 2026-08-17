---
name: document-export
description: Converts Markdown content into an Autodesk-branded editable Word (.docx) document using Pandoc and a reference template. Use when the user asks to create, export, or turn content into a Word document, report, or .docx deliverable. Do not use for PowerPoint (use Brand Presentation) or Draw.io diagrams (use Architecture Diagramming). PDF and PPTX export via this same toolchain are not yet supported here.
---

# Document Export (Markdown to Word)

## Purpose

Turn Markdown content the consultant already has (research notes, a written
report, discovery findings) into an Autodesk-branded, editable `.docx` file,
without any Python dependency and independent of the Brand Presentation
pipeline.

## Boundaries

- Use **Brand Presentation** for PowerPoint (`.pptx`) output.
- Use **Architecture Diagramming** or **Process Mapping** for Draw.io diagrams.
- This skill only produces `.docx`. PDF (needs a LaTeX engine, not installed)
  and PPTX (Pandoc's PPTX conversion is basic — headings/bullets/images only)
  are deferred; ask before assuming either is available.

## Prerequisites

Requires `pandoc` on `PATH`. Check with:

```bash
./scripts/setup.sh --check
```

If missing, `pandoc` is not installed by this skill automatically — ask the
user before installing anything. See `prerequisites.json`.

## Workflow

1. Confirm the source Markdown file (or draft one from the conversation if
   the user hasn't written it yet).
2. Resolve the output path. Follow `.cursor/rules/artifact-output.mdc`:

```bash
./scripts/artifact-output resolve document -f "<filename>.docx"
```

If there is no active project, ask the user for an explicit output path
instead of guessing one.

3. Convert with Pandoc, using the Autodesk reference template in this skill:

```bash
pandoc --from=gfm --to=docx \
  --reference-doc ".cursor/skills/document-export/assets/autodesk-reference.docx" \
  --output "<resolved-output-path>.docx" \
  "<source>.md"
```

4. Tell the user, in plain language: what was converted, the saved path, and
   any Markdown constructs that don't map cleanly to Word (e.g. deeply
   nested lists, complex tables) so they can check those sections.

## Known limitations

- Conversion fidelity follows Pandoc's Markdown-to-DOCX mapping — verify
  complex tables and nested lists in the output.
- No PDF or PPTX path yet (see Boundaries).

## Supporting files

| File | Purpose |
|------|---------|
| `assets/autodesk-reference.docx` | Autodesk-branded Word reference template (styles Pandoc reuses) |
| `prerequisites.json` | Project Start Gate manifest — declares the `pandoc` requirement |
| `scripts/setup.sh` | Thin delegation to `scripts/project_start.py` for this skill |
| `references/source-provenance.md` | Upstream origin and adaptation notes |
