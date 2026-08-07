# Project Skills

Cursor Agent Skills for this repository. Skills teach the agent specialized
workflows beyond what workspace rules provide. This is the promoted-skill
backbone for AI_Native_LC: every approved, ready-to-use capability lives
here, in Cursor's native project-skill format, so Cursor discovers it
automatically and every other supported tool (Claude Code, GitHub Copilot,
ChatGPT) can reach it through a small adapter.

## Layout

```text
.cursor/skills/
├── README.md                      ← you are here
├── brand-presentation/            ← Autodesk-branded, editable PowerPoint generation
└── ai-native-lead-consultant/     ← customer transformation, discovery, and advisory work
```

## Skills

| Skill | Use when |
|-------|----------|
| **brand-presentation** | Creating, revising, or validating an Autodesk-branded, editable PowerPoint |
| **ai-native-lead-consultant** | Customer research, discovery, transformation strategy, solution architecture, opportunity shaping, value definition, delivery leadership, or executive narratives |

## Example prompts

**Build a presentation**

```text
Create a PowerPoint on our AI-native transformation for an executive audience — 8 slides, focus on outcomes and roadmap.
```

**Lead consultant work**

```text
Research this customer's industry and business model, and turn that into tailored discovery questions for next week's workshop.
```

## Adding new skills

Follow Cursor skill conventions:

1. Create a folder under `.cursor/skills/<skill-name>/`.
2. Add `SKILL.md` with `name` and `description` frontmatter.
3. Keep `SKILL.md` under ~500 lines; link supporting files for detail.
4. Write the description in third person with both **what** the skill does
   and **when** to use it.
5. Add a short pointer to the skill in `CLAUDE.md` and `AGENTS.md` (for
   tools that don't read `.cursor/skills/` natively), and merge a compact,
   self-contained version into `.github/copilot-instructions.md` for GitHub
   Copilot.
6. Where the skill needs to work from ChatGPT too, keep a `skill.zip`-ready
   copy of the same `SKILL.md` and supporting files, packaged outside this
   Git repository (see each skill's own notes).

## Origin of this convention

This layout and its authoring conventions are adopted from
`CursorTemplateDevelopment` (`https://git.autodesk.com/isaace/CursorTemplateDevelopment`),
which is treated as a read-only reference: only its `.cursor/skills/`
structure and authoring conventions were reused here, never its file
contents. Nothing has been copied from or pushed to that repository.
