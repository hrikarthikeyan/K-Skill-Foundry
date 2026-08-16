# CursorTemplateDevelopment Wave 1 — Adoption Decisions

## Source

`https://git.autodesk.com/isaace/CursorTemplateDevelopment` supplied as `CursorTemplateDevelopment-latest.zip` on 2026-08-11. The ZIP contains no reliable current Git metadata; the apply step records the authoritative `origin/main` hash separately.

## Owner decision

**USER DECISION:** proceed with Wave 1 integration while preserving SkillFoundry as the platform owner and treating the upstream repository as read-only candidate material.

## Decisions

| Upstream area | Decision | SkillFoundry treatment |
|---|---|---|
| Architecture diagram creation | ADAPT | New `architecture-diagramming` skill |
| BPMN process-map creation | ADAPT | New `process-mapping` skill |
| Lead Consultant skills/roles matrices | ADAPT | One advisory reference in existing ALC skill |
| Deck builder creation | ALREADY COVERED / IGNORE | Keep existing Brand Presentation PPTX path |
| Presentation review | DEFER Wave 2 | Do not integrate now |
| Brand compliance review | DEFER Wave 2 | Do not integrate now |
| Architecture review | DEFER Wave 2 | Do not integrate now |
| Word/PDF generation | INVESTIGATE later | No promotion now |
| Global Cursor/code/deployment rules | IGNORE | SkillFoundry governance remains authoritative |
| `tmp/`, standards PDFs, TOGAF archive, render PNGs | IGNORE | Do not copy |
| Forma / AI Context pattern placeholders | IGNORE for now | Do not advertise incomplete patterns |
| Empty BPMN QA_QC.md | IGNORE as QA source | Use derived semantic QA from substantive BPMN rules |

## Ownership boundary

Central SkillFoundry owns skill instructions, references, stencils/examples, capability registration, and governance. Customer/project work owns only source evidence, working analysis, and produced diagrams. Central updates must not overwrite project-created diagrams.
