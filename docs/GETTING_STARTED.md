# Getting Started — AI_Native_LC

Welcome. This page is for **consultants** starting with AI_Native_LC in Cursor.

You do not need to understand Git, Python, or how the system is built underneath.
Just open the workspace, say hello, and work in plain language.

---

## Four ideas (the whole model)

| Concept | What it means for you |
|---------|----------------------|
| **Capabilities** | Things AI_Native_LC can help you accomplish — research, discovery, strategy, roadmaps, presentations, documents, and more. |
| **Project** | The customer and initiative you are working on right now (for example, *Acme Corp — Digital Transformation*). |
| **My Work** | Where your customer material lives and where deliverables are saved — in the **My Work** area of your Cursor window. |
| **SkillFoundry** | The governed system underneath (in the **AI System** area). Most consultants never need to browse it. |

**Capabilities** are not the same as technical packages or folder counts. One
capability might use several parts of the system; some parts exist only for
maintainers. See **`docs/CAPABILITIES.md`** for what you can ask for today.

---

## Your first five minutes

### 1. Open the workspace

In Cursor, open:

**`AI_NATIVE_LC.code-workspace`**

(in the SkillFoundry folder — use **File → Open Workspace from File…**).

You should see two areas in the sidebar:

| Sidebar name | What it is |
|--------------|------------|
| **My Work** | Customer projects, Inbox, Sources, Deliverables |
| **AI System** | SkillFoundry — the governed environment (usually leave this alone) |

> **Tip:** Opening only a single folder works, but the workspace file is the
> simplest way to see **My Work** and **AI System** together.

### 2. Say this

```text
I'm new. Help me get started.
```

Cursor will check that the environment is ready (templates, setup, and so on).
If something is missing, it will tell you what to do — you do not need to run
technical commands yourself unless it asks you to.

### 3. Choose what to do next

Cursor should offer something like:

- **Start a new project**
- **Open an existing project**
- **Show me what I can do**

Pick one. There is no wrong answer.

### 4. Starting a new project

Cursor needs only two things:

1. **Customer** — who the client is  
2. **Initiative** — what you are working on together  

Example:

```text
Set up a new project for Riverside Health — Patient Experience Programme.
```

That creates a project folder under **My Work → Projects**.

### 5. Drop material in Inbox

```text
Drop any project material into Inbox.
```

You do not need to sort files first. Put exports, PDFs, notes, decks, or
anything else in **Inbox**. The AI can help organise them later into Sources,
Working, Context, or Deliverables.

### 6. See what you can do

Ask:

```text
What can you help me with for this engagement?
```

Or open **`docs/CAPABILITIES.md`** for a full outcome-oriented list (research,
workshops, strategy, architecture, value, roadmaps, presentations, and more).

### 7. Work conversationally

From here, just describe what you need. Examples:

```text
Research this customer's industry and draft discovery questions for next week.
```

```text
Summarise our open decisions and risks for this project.
```

```text
Create an Autodesk-branded PowerPoint on our transformation roadmap — 8 slides.
```

```text
What project am I working on?
```

```text
Open the Contoso project.
```

---

## Working on a project day to day

### Switch or continue a project

```text
Open the AECOM project.
```

```text
Continue yesterday's project.
```

```text
What project am I working on?
```

### Where things go in **My Work**

Each project has five areas:

| Area | Use it for |
|------|------------|
| **Inbox** | New material — drop anything here first |
| **Sources** | Material you have reviewed and want treated as evidence |
| **Context** | Durable engagement memory (charter, stakeholders, decisions, risks, value) |
| **Working** | Drafts and work in progress |
| **Deliverables** | Presentations, documents, PDFs, diagrams — finished or review-ready outputs |

When you create a presentation, document, PDF, or diagram with an active project,
outputs go to the matching folder under **Deliverables** (for example
**Deliverables/Presentations/** for decks).

More detail: **`docs/WORK_AREA.md`**

---

## Example first-session script

You can copy this into Cursor as a single message:

```text
I'm new. Help me get started.

I want to start a new project:
- Customer: [your customer name]
- Initiative: [your initiative name]

Then show me what capabilities are available for this kind of engagement.
I'll drop project files into Inbox as we go.
```

---

## When you change computer

Tell Cursor:

```text
I'm on a new machine. Check whether I'm ready to work.
```

It will verify setup (including the corporate PowerPoint template if you need
decks). Follow any instructions it gives you.

Maintainers: see **New laptop setup** under [For maintainers](#for-maintainers).

---

## Other AI tools

Cursor with **`AI_NATIVE_LC.code-workspace`** is the recommended experience.

Other tools (Claude Code, GitHub Copilot, ChatGPT) can use parts of this
environment with extra setup. Ask a maintainer if you need that path.

---

## For maintainers

Technical documentation is kept on purpose — it is just not part of the
consultant onboarding path above.

| Topic | Where |
|-------|--------|
| Capability catalogue (canonical) | `skill-foundry-central/catalog/capabilities.yaml` |
| Consultant capability guide | `docs/CAPABILITIES.md` |
| Work area and project layout | `docs/WORK_AREA.md` |
| Active project commands | `scripts/project-context`, `.cursor/rules/active-project.mdc` |
| Artifact output contract | `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md` |
| Session sign-in / sign-off | `SESSION_PROTOCOL.md`, `scripts/sign-in`, `scripts/sign-off` |
| Workspace model (intake vs central) | `WORKSPACE.md` |
| Engineering restraint | `ENGINEERING_RESTRAINT.md` |
| Project status | `PROJECT_STATUS.md` |
| AI tool operating rules | `CLAUDE.md`, `AGENTS.md` |
| Presentation engine setup | `.cursor/skills/brand-presentation/QUICKSTART.md` |
| Lead consultant depth | `docs/AI_NATIVE_LEAD_CONSULTANT_ONBOARDING.md` |
| New-machine checks | `scripts/project-start.sh`, `.cursor/rules/new-laptop-setup.mdc` |
| Implementation inventory | `.cursor/skills/README.md` |

---

## Quick reference

| I want to… | Say or do… |
|------------|------------|
| Get started | Open `AI_NATIVE_LC.code-workspace`, then *"I'm new. Help me get started."* |
| Start a project | *"Set up a new project for [Customer] — [Initiative]."* |
| Add files | Drop them in **My Work → Projects → … → Inbox** |
| Switch project | *"Open the [name] project"* or *"Switch to [name]"* |
| See what I can do | *"What can you help me with?"* or read `docs/CAPABILITIES.md` |
| Create a deck | *"Create an Autodesk-branded PowerPoint on …"* |
| Know my active project | *"What project am I working on?"* |
