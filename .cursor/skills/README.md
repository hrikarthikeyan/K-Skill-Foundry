# Project Skills — Implementation Inventory

**Maintainers only.** These folders hold governed **implementations inside
SkillFoundry** — not separate products. Consultants should think in terms of
**SkillFoundry capabilities** (`docs/CAPABILITIES.md`), not skill package names.

**New agents:** read `docs/PLATFORM_CONTEXT.md` after session files
(`.cursor/rules/new-agent-onboarding.mdc`). **Python work:** use
`SkillFoundry-Python.code-workspace` and `scripts/README.md`.

**Consultants:** see `docs/CAPABILITIES.md` and `START_HERE.md`. Questions:
**karthikeyan.thirumaran@autodesk.com** (`docs/CONTACT.md`).

**Canonical registry:** `skill-foundry-central/catalog/capabilities.yaml`

---

## Layout

```text
.cursor/skills/
├── README.md                      ← you are here (implementations)
├── brand-presentation/            ← PowerPoint generation connection
├── ai-native-lead-consultant/     ← advisory and engagement workflows
├── customer-context-intelligence/ ← evidence-led context and opportunity validation
├── architecture-diagramming/      ← governed Draw.io architecture diagrams
├── process-mapping/                ← governed BPMN 2.0 process maps
└── document-export/                ← Markdown to Autodesk-branded Word (.docx)
```

## Current skill packages

| Skill | Implements (examples) | Deep dive |
|-------|----------------------|-----------|
| **ai-native-lead-consultant** | Most advisory capabilities — research, discovery, analysis, strategy, architecture, engagement management, documents | `docs/AI_NATIVE_LEAD_CONSULTANT_ONBOARDING.md` |
| **customer-context-intelligence** | Evidence governance, progressive research, discovery validation, current-state assessment, opportunity reframing, and linked analysis capabilities when scope learning matters | `.cursor/skills/customer-context-intelligence/SKILL.md` |
| **architecture-diagramming** | Business/data architecture, ArchiMate, UML, and approved architecture-pattern Draw.io artifacts | `.cursor/skills/architecture-diagramming/SKILL.md` |
| **process-mapping** | BPMN 2.0 current/target process-map creation and updates | `.cursor/skills/process-mapping/SKILL.md` |
| **brand-presentation** | Presentation creation, branded deliverables, presentation QA (limited — machine setup required) | `QUICKSTART.md` in skill folder |
| **document-export** | Markdown to Autodesk-branded Word (.docx) documents | `.cursor/skills/document-export/SKILL.md` |

## Example prompts

**Advisory work**

```text
Research this customer's industry and business model, and turn that into tailored discovery questions for next week's workshop.
```

**Evidence-led context and opportunity validation**

```text
Review these files and separate facts, customer claims, assumptions, unknowns, and contradictions before we scope the work.
```

**Architecture diagram**

```text
Create a stakeholder map from these discovery findings and save it as an editable Draw.io diagram.
```

**Process map**

```text
Create a Level 1 BPMN process map from these workshop notes.
```

**Presentation (limited — see QUICKSTART.md for setup)**

```text
Create a PowerPoint on our AI-native transformation for an executive audience — 8 slides, focus on outcomes and roadmap.
```

## Adding new skills

Follow Cursor skill conventions:

1. Create a folder under `.cursor/skills/<skill-name>/`.
2. Add `SKILL.md` with `name` and `description` frontmatter.
3. Add `onboarding.yaml` — set `visibility` to `user-facing` or `internal`,
   and complete consultant-facing metadata for user-facing skills (see
   `skill-foundry-central/onboarding/README.md`).
4. Keep `SKILL.md` under ~500 lines; link supporting files for detail.
5. Write the description in third person with both **what** the skill does
   and **when** to use it.
6. Register new capabilities served by the skill in
   `skill-foundry-central/catalog/capabilities.yaml`, then run
   `./scripts/onboarding-sync` to align `START_HERE.md` and
   `docs/CAPABILITIES.md`.
7. Add a short pointer to the skill in `CLAUDE.md` and `AGENTS.md` (for
   tools that don't read `.cursor/skills/` natively), and merge a compact,
   self-contained version into `.github/copilot-instructions.md` for GitHub
   Copilot.
8. If the skill produces customer artifacts, follow
   `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md` and use
   `./scripts/artifact-output resolve <type> -f "<filename>"` when the user
   has an active project.
9. Where the skill needs to work from ChatGPT too, keep a `skill.zip`-ready
   copy of the same `SKILL.md` and supporting files, packaged outside this
   Git repository (see each skill's own notes).

## Origin of this convention

This layout and its authoring conventions are adopted from
`CursorTemplateDevelopment` (`https://git.autodesk.com/isaace/CursorTemplateDevelopment`),
which is treated as a read-only reference: only its `.cursor/skills/`
structure and authoring conventions were reused here, never its file
contents. Nothing has been copied from or pushed to that repository.
