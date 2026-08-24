# What You Can Accomplish

**SkillFoundry** is one holistic consulting workspace. Capabilities describe
**what you can accomplish** inside it — research, strategy, documents,
presentations, engagement continuity, and more. They are outcomes in a single
system, not separate products.

This guide is organised by outcomes. The canonical catalogue lives at
`skill-foundry-central/catalog/capabilities.yaml`.

**How to use this environment:** open your AI tool (Cursor is recommended),
describe what you need in plain language, and provide relevant customer
material. You do not need to know which skill or workflow runs underneath.

For open or loosely defined requests, SkillFoundry should guide the consulting path rather than return a catalogue: it will interpret the intended outcome, use available project context, recommend a next step, and begin. Ask for the **full capability catalogue** only when you want to browse it explicitly.

If you ask **"what skills are available?"** or **"what is installed?"**, you will
usually get an answer about **what you can accomplish** (capabilities) first.
That is not the same as listing technical skill packages — ask explicitly for
the **technical implementation inventory** if you need maintainer detail.

See `START_HERE.md` for your first session in Cursor.

---

## At a glance

| Status | Meaning |
|--------|---------|
| **Available** | Ready to use now with normal consultant inputs |
| **Limited** | Supported with constraints — setup, format, or machine dependency |
| **Experimental** | Opt-in evaluation paths; not part of the normal consultant default |
| **Planned** | Recognised need; no approved implementation connected yet |

| Status | Count |
|--------|------:|
| Available | 38 |
| Limited | 4 |
| Experimental | 3 |
| Planned | 1 |

---

## What kinds of material can you give it?

You can supply material in conversation or — for ongoing customer work — in
an **engagement project folder** (see [Project workspace](#project-workspace)).

Common inputs across many capabilities:

- Customer and industry context, account notes, public research
- Meeting notes, transcripts, workshop outputs
- RFPs, briefs, strategies, process descriptions, architecture notes
- Stakeholder lists, org hints, decision and risk registers
- Business goals, pain points, constraints, cost and value assumptions
- Presentation briefs and approved storyline content (for decks)

**Tip:** For active engagements, keeping context in a project workspace
helps the assistant build on prior work instead of starting from scratch.

---

## What kinds of outputs can it create?

| Output type | Status |
|-------------|--------|
| Structured consulting documents (Markdown/text) | **Available** |
| Official Word / branded document files | **Planned** |
| Executive narratives and one-pagers | **Available** |
| Proposals and advisory scopes | **Available** |
| Value frameworks and ROI tables (structured text/Markdown) | **Available** |
| Roadmaps, architecture views, operating-model outlines | **Available** |
| Editable Autodesk-branded PowerPoint (`.pptx`) | **Limited** |
| Presentation QA before customer delivery | **Limited** |
| Architecture or process diagrams (text/Mermaid in documents) | **Limited** |
| Native spreadsheet files (Excel) | **Limited** — structured tables in Markdown only |
| Customer-ready PDF files | **Planned** |

---

## Research & Discovery

- **Research a customer, market, or industry** — translate public and
  account information into implications, not a fact dump. `[Available]`
- **Prepare for a discovery conversation** — objectives, stakeholder
  questions, information gaps, validation plans. `[Available]`
- **Progressive research** — decision-led research waves on customer,
  industry, operating practice, and value as understanding deepens.
  `[Available]`

*Example:* “Research this industry so I can ask better discovery questions.”

---

## Meetings & Workshops

- **Prepare meeting briefs and agendas** — objectives, key messages,
  participant context, tailored questions, desired next commitment.
  `[Available]`
- **Prepare workshops** — purpose, agenda, facilitation approach, expected
  outputs. `[Available]`
- **Analyse transcripts and conversation notes** — decisions, actions,
  risks, stakeholder signals, contradictions, implications. `[Available]`
- **Produce meeting minutes and follow-up** — minutes, action lists,
  decision log updates. `[Available]`

*Example:* “Analyse this workshop transcript and tell me what changed in
stakeholder positions.”

---

## Analysis & Synthesis

- **Govern evidence and confidence** — separate facts, customer claims,
  observations, inference, assumptions, unknowns, and contradictions with
  source traceability. `[Available]`
- **Synthesise evidence from multiple sources** — separate facts,
  interpretation, hypotheses, and recommendations with traceability.
  `[Available]`
- **Map and analyse stakeholders** — influence, interests, concerns,
  engagement approach. `[Available]`
- **Analyse requirements** — business needs, pain points, constraints,
  must-haves vs nice-to-haves. `[Available]`
- **Analyse root causes** — symptoms vs underlying causes and
  organisational barriers. `[Available]`
- **Evidence-backed current-state assessment** — integrated view across
  process, organisation, data, technology, governance, and value leakage.
  `[Available]`

*Example:* “Review these files and tell me what is fact, assumption, unknown, or contradictory.”

---

## Strategy & Value

- **Shape transformation strategy** — North Star, outcome maps, future-state
  direction, transformation principles. `[Available]`
- **Develop value hypotheses and models** — KPIs, baselines, benefit
  hypotheses, ROI logic (forecast clearly separated from realised value).
  `[Available]`
- **Shape opportunities** — qualify maturity, advisory scope, effort view,
  pursue/nurture/stop recommendation. `[Available]`
- **Reframe opportunities from evidence** — narrow, broaden, redirect, or
  defer scope when the real constraint differs from the original brief.
  `[Available]`
- **Develop business cases** — investment, benefits, risks, assumptions,
  decision gates for executive approval. `[Available]`

*Example:* “Build a value framework with KPIs and benefit hypotheses for
this initiative.”

---

## Architecture & Roadmaps

- **Reason about architecture** — solution concepts, capability maps,
  conceptual architecture, dependencies, architecture decisions (without
  inventing product capabilities). `[Available]`
- **Develop roadmaps** — phased plans, dependencies, decision gates,
  ownership, value milestones. `[Available]`
- **Design operating models** — people, process, data, technology,
  governance, and change linked to outcomes. `[Available]`

*Example:* “Create a phased roadmap for the next 18 months with decision
gates.”

---

## Customer & Engagement Management

- **Support decisions** — frame options, trade-offs, evidence, and
  recommendations. `[Available]`
- **Manage risks, actions, and decisions** — maintain registers with
  owners, status, and links to decisions. `[Available]`
- **Provide delivery leadership** — team briefing, quality review, strategic
  risk escalation (not detailed project administration unless you assign
  it). `[Available]`

*Example:* “What are the trade-offs between option A and option B for the
steering committee?”

---

## Communication

- **Develop executive narratives** — storylines, one-pagers, steering
  narratives with evidence discipline. `[Available]`
- **Prepare for trusted-advisor conversations** — difficult discussions,
  alignment, influence, follow-through. `[Available]`

*Example:* “Draft an executive one-pager on the transformation case for
the COO.”

---

## Deliverables

- **Create documents** — structured consulting documents as Markdown or text
  in chat or your project workspace. `[Available]` — this is the approved
  default today. A request such as "Create a Word document from these notes"
  uses this path until an official Word implementation is connected and
  approved as the new default.
- **Develop proposals** — scope, assumptions, exclusions, dependencies,
  value logic. `[Available]`
- **Create presentations** — editable, Autodesk-branded PowerPoint.
  `[Limited]` — may need a one-time machine setup (corporate template). Ask
  SkillFoundry: *"Create an Autodesk-branded PowerPoint on …"*
- **Create branded customer deliverables** — on-brand PowerPoint through
  SkillFoundry. `[Limited]` — other branded formats not yet connected.
- **Run deliverable QA** — governed QA for generated presentations.
  `[Limited]` — presentations only.
- **Create diagrams** — diagram descriptions or Mermaid/text in documents.
  `[Limited]` — no formal diagram tool (e.g. Miro) connected yet.
- **Create spreadsheet models** — structured ROI/value tables in Markdown.
  `[Limited]` — native Excel files not yet supported.
- **Create PDFs** — customer-ready PDF export. `[Planned]`

*Example (available):* “Draft a customer context brief from the sources in
the project folder.”

*Example (limited):* “Create an 8-slide executive PowerPoint on our
transformation roadmap.”

---

## Project workspace

For ongoing customer work, use a **project folder** in the **Work area**
outside this Git repository (`../Work/Projects/` beside SkillFoundry).
Customer-confidential material must not live in SkillFoundry itself.

- **Set up an engagement workspace** — Inbox, Sources, Context, Working,
  and Deliverables under `Work/Projects/<Customer>--<Initiative>/`.
  `[Available]`
- **Maintain engagement context over time** — read and update Context files
  after substantive work. `[Available]` — requires an existing project folder.
- **Save skill outputs to standard deliverable folders** — presentations,
  documents, PDFs, diagrams, and other artifacts go under
  `Deliverables/Presentations`, `Documents`, `PDFs`, `Diagrams`, or `Other`
  when a project is active. `[Available]` — see
  `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md`.

To create a new project, ask your AI tool — for example:

> "Set up a new project for Customer Name — Initiative Name."

Only the customer and initiative names are required. You can drop files in
**Inbox** without classifying them first.

Maintainers: `python3 .cursor/skills/ai-native-lead-consultant/scripts/init_engagement_workspace.py --customer "…" --initiative "…"`

More detail: `docs/WORK_AREA.md`

---

## Platform & onboarding

SkillFoundry can **keep consultant onboarding current** as capabilities evolve.
This is a governed platform capability — not customer delivery work, but part
of how the environment maintains itself.

- **Onboarding impact review** — when skills are added, updated, promoted, or
  removed, evaluate whether `START_HERE.md` or `docs/CAPABILITIES.md` need
  updating, then synchronize them when the end-user experience changes.
  `[Available]`

## Work continuity (all AI systems)

Use the **same three phrases** in Cursor, Claude Code, ChatGPT, and Microsoft
365 Copilot. Canonical protocol: `docs/AI_WORK_CONTINUITY.md`.

- **Continue** — resume the current project from the latest reliable state.
  `[Available]`
- **Do handoff** — create a portable handoff for another AI; does **not** end
  your session. `[Available]`
- **I'm done** — finish safely; creates a final handoff and closes the local
  session when applicable. `[Available]`

*Example:* “Continue.”

*Example:* “Do handoff — I need to pick this up in ChatGPT.”

*Example:* “I'm done for today.”

External setup: `docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md`,
`docs/external/COPILOT_M365_INSTRUCTIONS.md`

Maintainers: `./scripts/work-continuity` and `.cursor/rules/work-continuity.mdc`

---

## Limited and planned capabilities

These are listed so you know what is **not** fully operational today.

### Limited

| Capability | Constraint |
|------------|------------|
| Presentation creation | One-time SkillFoundry machine setup may be required |
| Branded deliverable generation | SkillFoundry presentation capability — machine setup may be required |
| Deliverable QA | Presentations only |
| Spreadsheet / model creation | Markdown tables — not native Excel |

### Planned

| Capability | Notes |
|------------|-------|
| PDF creation | No governed PDF implementation connected yet |

### Experimental

| Capability | Notes |
|------------|-------|
| Governed output assurance | Opt-in evidence-bound evaluation with project-local Trust Receipts |
| Governed work intelligence | Opt-in atomic work extraction and deterministic current engagement state from approved Context |
| Trusted project workbench | Opt-in disposable semantic projection of approved Context and work state |

---

## Questions or help

Contact **Karthikeyan Thirumaran** at **karthikeyan.thirumaran@autodesk.com**.

See **`docs/CONTACT.md`**.

---

## Canonical catalogue

For the full machine-readable registry (IDs, input/output types, implementation
mapping, governance status, default selection), see:

`skill-foundry-central/catalog/capabilities.yaml`

Implementation governance and promotion rules:
`skill-foundry-central/policies/CAPABILITY_REGISTRATION_POLICY.md`

For technical skill packages (implementations), see `.cursor/skills/README.md`.

<!-- skillfoundry-onboarding-sync:start:footer -->
_Onboarding alignment note (maintained by `./scripts/onboarding-sync`): 42 capabilities across 11 outcome areas. Capabilities describe what you can accomplish — not skill folder counts._
<!-- skillfoundry-onboarding-sync:end:footer -->
