# Project Skills — Implementation Inventory

This folder holds **skill packages** — governed implementations that Cursor
discovers automatically. It is **not** the consultant-facing capability
catalogue.

**Capabilities** describe what a consultant can accomplish (customer research,
roadmaps, presentations, and so on). **Skills** are the technical packages
used underneath. One skill may provide many capabilities; one capability may
eventually be served by more than one skill or connector.

**Consultants:** see `docs/CAPABILITIES.md` for what you can accomplish,
availability status, and example requests.

**Canonical registry:** `skill-foundry-central/catalog/capabilities.yaml`

---

## Layout

```text
.cursor/skills/
├── README.md                      ← you are here (implementations)
├── brand-presentation/            ← PowerPoint generation connection
└── ai-native-lead-consultant/     ← advisory and engagement workflows
```

## Current skill packages

| Skill | Implements (examples) | Deep dive |
|-------|----------------------|-----------|
| **ai-native-lead-consultant** | Most advisory capabilities — research, discovery, analysis, strategy, architecture, engagement management, documents | `docs/AI_NATIVE_LEAD_CONSULTANT_ONBOARDING.md` |
| **brand-presentation** | Presentation creation, branded deliverables, presentation QA (limited — machine setup required) | `QUICKSTART.md` in skill folder |

## Example prompts

**Advisory work**

```text
Research this customer's industry and business model, and turn that into tailored discovery questions for next week's workshop.
```

**Presentation (limited — see QUICKSTART.md for setup)**

```text
Create a PowerPoint on our AI-native transformation for an executive audience — 8 slides, focus on outcomes and roadmap.
```

## Adding new skills

Follow Cursor skill conventions:

1. Create a folder under `.cursor/skills/<skill-name>/`.
2. Add `SKILL.md` with `name` and `description` frontmatter.
3. Keep `SKILL.md` under ~500 lines; link supporting files for detail.
4. Write the description in third person with both **what** the skill does
   and **when** to use it.
5. Register new capabilities served by the skill in
   `skill-foundry-central/catalog/capabilities.yaml`, then update
   `docs/CAPABILITIES.md`.
6. Add a short pointer to the skill in `CLAUDE.md` and `AGENTS.md` (for
   tools that don't read `.cursor/skills/` natively), and merge a compact,
   self-contained version into `.github/copilot-instructions.md` for GitHub
   Copilot.
7. If the skill produces customer artifacts, follow
   `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md` and use
   `./scripts/artifact-output resolve <type> -f "<filename>"` when the user
   has an active project.
8. Where the skill needs to work from ChatGPT too, keep a `skill.zip`-ready
   copy of the same `SKILL.md` and supporting files, packaged outside this
   Git repository (see each skill's own notes).

## Origin of this convention

This layout and its authoring conventions are adopted from
`CursorTemplateDevelopment` (`https://git.autodesk.com/isaace/CursorTemplateDevelopment`),
which is treated as a read-only reference: only its `.cursor/skills/`
structure and authoring conventions were reused here, never its file
contents. Nothing has been copied from or pushed to that repository.
