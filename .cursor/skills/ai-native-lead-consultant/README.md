# AI-Native Lead Consultant

A cross-platform consulting skill based on two user-provided information sets:

1. The AI-native way of working for a Lead Consultant.
2. The Lead Consultant capability, competency, and task model.

No third information set or external consulting framework has been added to the core methodology.

## Package Contents

- `SKILL.md`: ChatGPT skill entrypoint and control workflow.
- `references/`: operating model, capability model, workflows, context model, and output patterns.
- `scripts/init_engagement_workspace.py`: optional workspace initializer.
- `assets/CLAUDE.md`: Claude Code adapter.
- `assets/ai-native-lead-consultant.mdc`: Cursor project-rule adapter.
- `assets/copilot-instructions.md`: GitHub Copilot repository-instructions adapter.
- `assets/AGENTS.md`: generic repository-agent adapter.

## Platform Setup

### ChatGPT

Upload `skill.zip` to the Skills library.

### Claude Code

Copy `assets/CLAUDE.md` to the root of the customer or initiative repository as `CLAUDE.md`. Keep engagement context in the repository using the structure in `references/engagement-memory.md`.

### Cursor

Copy `assets/ai-native-lead-consultant.mdc` to:

```text
.cursor/rules/ai-native-lead-consultant.mdc
```

### GitHub Copilot

Copy `assets/copilot-instructions.md` to:

```text
.github/copilot-instructions.md
```

### Other Repository Agents

Copy `assets/AGENTS.md` to the repository root when the agent supports `AGENTS.md`.

## Initialize an Engagement Workspace

```bash
python scripts/init_engagement_workspace.py \
  --root ./engagements \
  --customer "Example Customer" \
  --initiative "Digital Transformation"
```

The script creates a portable Markdown knowledge base for sources, context, stakeholders, evidence, decisions, risks, value, architecture, roadmap, meetings, workshops, and deliverables.
