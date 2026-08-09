# Work area — consultant guide

Customer and project work lives **outside** the SkillFoundry platform folder,
in **My Work**. SkillFoundry is **one holistic system** — it reads your
project material and saves deliverables (including presentations) back to your
project folders.

## Where it is

```text
INT_AI_Native_LC/
├── SkillFoundry/          ← this repository (governed system)
└── Work/
    └── Projects/
        └── <Customer>--<Initiative>/
            ├── Inbox/           ← drop anything here first
            ├── Sources/         ← optional: Documents, Presentations, PDFs, …
            ├── Context/         ← durable engagement memory (00–12 files)
            ├── Working/
            └── Deliverables/    ← optional: Presentations, Documents, PDFs, …
```

On this machine the Work area is a sibling of SkillFoundry:

`../Work/Projects/` relative to this repository root.

## The five project areas

| Area | Use it for |
|------|------------|
| **Inbox** | New material for the AI to inspect — uploads, exports, ad-hoc files |
| **Sources** | Material you have reviewed and want treated as engagement evidence |
| **Context** | Durable AI memory — charter, stakeholders, decisions, risks, value, architecture, roadmap |
| **Working** | Drafts, workshop notes, intermediate analyses |
| **Deliverables** | Customer-facing or review-ready outputs |

## Create a project

Ask your AI tool, for example:

> "Set up a new project for Acme Corp — Digital Transformation."

The tool runs the initializer with only the customer and initiative names.
You can drop files in **Inbox** immediately — no classification required.

## Active project

The **active customer project** is tracked outside Git at
`~/.ai-native-lc/work-context.json`. Ask your AI tool:

- "Open the AECOM project"
- "What project am I working on?"
- "Switch to Contoso"
- "Continue yesterday's project"

Maintainers: `./scripts/project-context status|open|switch|continue|list`

This is separate from SkillFoundry **session** sign-in (`./scripts/sign-in`).

Maintainers may also run:

```bash
python3 .cursor/skills/ai-native-lead-consultant/scripts/init_engagement_workspace.py \
  --customer "Acme Corp" \
  --initiative "Digital Transformation"
```

## Legacy engagement folders

Older projects may use a flat layout (numbered Markdown files and
`meetings/`, `workshops/`, `sources/`, `deliverables/` at the project root).
The AI still supports that layout. To create a legacy folder explicitly:

```bash
python3 .cursor/skills/ai-native-lead-consultant/scripts/init_engagement_workspace.py \
  --layout legacy \
  --root /path/to/your/engagements \
  --customer "Acme Corp" \
  --initiative "Digital Transformation"
```

Do not move existing projects unless you choose to — both layouts remain
valid.

## Rules

1. Do not store customer-confidential material inside `SkillFoundry/`.
2. Do not commit `Work/` into the SkillFoundry Git repository — it lives
   outside that repo.
3. OneDrive may sync `Work/` across your devices; Git tracks only SkillFoundry.

See also: `docs/CAPABILITIES.md` (Project workspace) and
`docs/AI_WORK_CONTINUITY.md`.

## Questions or help

Contact **Karthikeyan Thirumaran** at **karthikeyan.thirumaran@autodesk.com**.
