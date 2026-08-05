# AI-Native Lead Consultant — Onboarding

Plain-language guide to the `ai-native-lead-consultant` capability: what it
is, how it works across tools, and how to start using it on a real customer
engagement.

Canonical skill: `skill-foundry-central/integrations/ai-native-lead-consultant/skill/SKILL.md`
(read this for the full operating model — this document only explains how to
use it, it does not repeat or replace it).

## 1. Purpose

This capability turns an AI assistant into a context-aware **Lead
Consultant**: a partner that builds up customer, project, and business
understanding over time (not from a single prompt) and turns it into
transformation strategy, solution architecture, opportunity development,
strategic discovery, value definition, delivery leadership, and
trusted-advisor outputs. It is built from two things only — an AI-native way
of working for a Lead Consultant, and a Lead Consultant capability model — no
other external consulting framework has been added.

It deliberately does **not** try to be a generic content writer, a Project
Manager, or a product pitch generator. It starts from customer outcomes and
business value, and only reaches for a product or solution once the problem
is genuinely understood.

## 2. What work belongs where

**ChatGPT** — research, reasoning, and discovery work that benefits from web
research, long conversational exploration, and the packaged skill: company
and industry research, meeting preparation, hypothesis generation, executive
narratives, workshop design, and first-pass strategy thinking.

**GitHub Copilot, Cursor, and Claude Code** — work that happens inside a
repository or engagement workspace: reading and updating the durable
engagement context files (customer context, decisions, risks, value
framework, architecture, roadmap, etc.), analyzing project artifacts already
in the repo, and producing outputs that need to be version-controlled
alongside other AI_Native_LC work (for example, source material for a Brand
Presentation deck).

In short: ChatGPT is where a consultant *thinks and researches*; Copilot,
Cursor, and Claude Code are where the *engagement record lives and is acted
on*.

## 3. Durable memory: the engagement workspace

Conversations are not durable. The skill's memory model is a plain folder of
Markdown and table files — the **engagement workspace** — that any of the
four tools can read and update. It includes an engagement charter, source
index, customer/project/business context, stakeholders, evidence and
insights, decisions, risks/assumptions/issues, actions and open questions, a
value framework, architecture and operating model, a roadmap, and
`meetings/`, `workshops/`, `sources/`, and `deliverables/` directories. See
`skill-foundry-central/integrations/ai-native-lead-consultant/skill/references/engagement-memory.md`
for the full structure and the read/write-back rules.

Before substantive work, the assistant is expected to read the relevant
context files first; after substantive work, it writes back only what
materially changed (new evidence, decisions, risks, actions, or direction).

## 4. Installing `skill.zip` in ChatGPT

1. Get the packaged archive: `~/Documents/AI_Native_LC_Output/ai-native-lead-consultant/skill.zip`
   (built outside this Git repository — see below).
2. In ChatGPT, open the Skills library and upload `skill.zip`.
3. The skill is then available directly in ChatGPT conversations; no
   repository access is required for this step.

## 5. How `.github/copilot-instructions.md` is used by Copilot

GitHub Copilot reads `.github/copilot-instructions.md` at the repository root
for every session. This repository's copy already merges the existing
AI_Native_LC session/governance instructions with a compact "AI-Native Lead
Consultant Instructions" section, so Copilot picks up both automatically —
no separate installation step is needed inside this repository.

Cursor works the same way through `.cursor/rules/ai-native-lead-consultant.mdc`,
and Claude Code and other repository agents pick up a short discovery pointer
already added to the root `CLAUDE.md` and `AGENTS.md` files, which tell the
tool to read the full canonical `SKILL.md` when relevant work comes up.

## 6. Initializing a customer engagement

Run the standard-library-only initializer script to create a new engagement
workspace on disk (customer-confidential data stays outside Git — see
Section 9):

```bash
python3 \
  skill-foundry-central/integrations/ai-native-lead-consultant/skill/scripts/init_engagement_workspace.py \
  --root /path/to/engagements \
  --customer "Customer Name" \
  --initiative "Initiative Name"
```

This creates a folder named `<customer-slug>--<initiative-slug>` containing
the numbered context files listed in Section 3 plus `meetings/`,
`workshops/`, `sources/`, and `deliverables/` subdirectories. Re-running with
`--force` overwrites previously generated files; without it, existing files
are left untouched and only missing ones are added.

## 7. Example first prompts

**ChatGPT** (with the skill installed):

> "I have a first discovery call with [Customer] next week about
> [initiative]. Research their industry, business model, and likely
> executive priorities, and turn that into a set of tailored discovery
> questions and meeting objectives."

**GitHub Copilot / Cursor / Claude Code** (inside a repository with an
initialized engagement workspace):

> "Read the engagement workspace for [customer-slug]--[initiative-slug] and
> draft an executive brief on the top three transformation risks, using only
> evidence already recorded in the context files."

## 8. How outputs flow into Brand Presentation and other AI_Native_LC skills

The Lead Consultant capability produces analysis and narrative content
(executive briefs, workshop outputs, roadmaps, value cases) — it does not
render slides itself. When a deliverable needs to become a real, editable
PowerPoint, hand the resulting narrative content to the
`brand-presentation` skill (see
`skill-foundry-central/integrations/brand-presentation-agent/skill/SKILL.md`)
as its outline or brief input. The engagement workspace's `deliverables/`
directory is a reasonable place to keep a record of what was produced and
when, alongside the generated `.pptx` (or other artifact) itself.

## 9. Evidence and reasoning labels

The skill requires these labels whenever the distinction matters, and never
silently converts one into another:

- **Evidence** — directly supported by a provided source, verified research,
  observation, or confirmed customer statement.
- **Interpretation** — a reasoned meaning derived from evidence.
- **Hypothesis** — a testable explanation or value proposition still needing
  validation.
- **Assumption** — a temporary condition accepted so work can continue.
- **Recommendation** — a proposed action based on evidence, interpretation,
  and constraints.
- **Decision** — an agreed direction, with owner or date when known.
- **Open question** — information needed to reduce material uncertainty.

## 10. Confidentiality and customer-context separation

- Customer-specific facts must never be embedded in platform instruction
  files (`.github/copilot-instructions.md`, `.cursor/rules/*.mdc`,
  `CLAUDE.md`, `AGENTS.md`, or `SKILL.md`). Those files carry only the
  operating model, which is identical for every customer.
- Keep each customer and initiative's engagement workspace isolated — do not
  mix evidence or context between customers.
- Do not commit customer-confidential engagement workspaces or generated
  deliverables into this Git repository; keep them outside Git (for example,
  under a local `~/Documents/...` folder or a customer-approved storage
  location), the same way generated presentation output is kept outside Git
  today.
- Remove customer-confidential details before turning engagement work into
  reusable assets (templates, frameworks, thought-leadership content).
- Never fabricate customer facts, financial figures, product capabilities,
  commitments, or realized value.
