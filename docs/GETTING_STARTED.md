# Getting Started — SkillFoundry

Welcome. This page extends **`START_HERE.md`** — read that first if you are
brand new (about two to three minutes).

This guide is for **consultants** using **SkillFoundry** in Cursor. SkillFoundry
is **one holistic workspace** — research, strategy, documents, presentations,
and project continuity are all part of the same system. You do not need to
understand Git, Python, or how it is built underneath.

---

## Three ideas (the whole model)

| Concept | What it means for you |
|---------|----------------------|
| **SkillFoundry** | Your complete AI-native consulting workspace — research, discovery, strategy, roadmaps, documents, presentations, and more. One system; describe what you need in plain language. |
| **Project** | The customer and initiative you are working on right now (for example, *Acme Corp — Digital Transformation*). |
| **My Work** | Where your customer material lives and where deliverables are saved — the **My Work** area in your Cursor sidebar. |

Presentations, documents, and advisory work are **capabilities inside
SkillFoundry**, not separate tools. Evidence-led discovery and opportunity
validation are part of the same system — see
**`docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md`**. The full
outcome-oriented catalogue is in **`docs/CAPABILITIES.md`**.

---

## Your first five minutes

### 1. Open the workspace

In **Cursor** or **Claude Code**, open:

**`SkillFoundry.code-workspace`**

(in the SkillFoundry folder — use **File → Open Workspace from File…**).

For **ChatGPT**, **Microsoft 365 Copilot**, or **GitHub Copilot**, see
**`docs/GETTING_STARTED.md`** — the same SkillFoundry folder works in each tool.

You should see two areas in the sidebar:

| Sidebar name | What it is |
|--------------|------------|
| **My Work** | Customer projects, Inbox, Sources, Deliverables |
| **SkillFoundry** | The platform workspace (usually leave this alone unless asked) |

> **Tip:** Opening only a single folder works, but the workspace file is the
> simplest way to see **My Work** and **SkillFoundry** together.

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
anything else in **Inbox**. SkillFoundry can help organise them later into
Sources, Working, Context, or Deliverables.

### 6. See what you can do

Ask:

```text
What can you help me with for this engagement?
```

Or open **`docs/CAPABILITIES.md`** for the full outcome-oriented catalogue.

### 7. Work conversationally

From here, just describe what you need — including presentations. Examples:

```text
Research this customer's industry and draft discovery questions for next week.
```

```text
Create an Autodesk-branded PowerPoint on our transformation roadmap — 8 slides.
```

```text
What project am I working on?
```

---

## ChatGPT and Microsoft 365 Copilot

SkillFoundry uses the **same three phrases** everywhere: **Continue**, **Do
handoff**, **I'm done**. One-time setup per tool:

### ChatGPT

1. Open **`docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md`** in SkillFoundry.
2. Copy everything **below the `---` line**.
3. Paste into your ChatGPT **project instructions**.
4. Connect your project folder via **SharePoint/OneDrive** when available.
5. Use **Continue**, **Do handoff**, and **I'm done** in conversation.
6. Save any handoff file to **`Working/handoffs/`** in your project.

### Microsoft 365 Copilot

1. Open **`docs/external/COPILOT_M365_INSTRUCTIONS.md`** in SkillFoundry.
2. Copy everything **below the `---` line**.
3. Paste into **Copilot instructions** for the engagement.
4. Open your project from **SharePoint/OneDrive**.
5. Use **Continue**, **Do handoff**, and **I'm done**.
6. Save handoffs to **`Working/handoffs/`**.

Full continuity protocol: **`docs/AI_WORK_CONTINUITY.md`**

---

## Working on a project day to day

### Switch or continue a project

```text
Continue
```

```text
Open the AECOM project.
```

```text
What project am I working on?
```

### Where things go in **My Work**

| Area | Use it for |
|------|------------|
| **Inbox** | New material — drop anything here first |
| **Sources** | Reviewed evidence |
| **Context** | Engagement memory (charter, stakeholders, decisions, risks) |
| **Working** | Drafts and work in progress (including `handoffs/`) |
| **Deliverables** | Presentations, documents, PDFs, diagrams — finished outputs |

More detail: **`docs/WORK_AREA.md`**

---

## When you change computer

```text
I'm on a new machine. Check whether I'm ready to work.
```

SkillFoundry will verify setup (including the corporate presentation template
if you need decks).

---

## Questions or help

Contact **Karthikeyan Thirumaran** at **karthikeyan.thirumaran@autodesk.com**.

See **`docs/CONTACT.md`**.

---

## For maintainers

| Topic | Where |
|-------|--------|
| Capability catalogue | `skill-foundry-central/catalog/capabilities.yaml` |
| Consultant capability guide | `docs/CAPABILITIES.md` |
| Work area | `docs/WORK_AREA.md` |
| Work continuity | `docs/AI_WORK_CONTINUITY.md` |
| Architecture map | `docs/SKILLFOUNDRY_ARCHITECTURE.md` |
| Contact | `docs/CONTACT.md` |
| Session sign-in / sign-off | `SESSION_PROTOCOL.md` |
| Implementation inventory (internal) | `.cursor/skills/README.md` |

---

## Quick reference

| I want to… | Say or do… |
|------------|------------|
| Get started | Open `SkillFoundry.code-workspace`, then *"I'm new. Help me get started."* |
| Start a project | *"Set up a new project for [Customer] — [Initiative]."* |
| Continue work | *"Continue"* |
| Hand off to another AI | *"Do handoff"* |
| Finish for today | *"I'm done"* |
| See what I can do | *"What can you help me with?"* |
| Create a presentation | *"Create an Autodesk-branded PowerPoint on …"* (same SkillFoundry system) |
| Get help | Email **karthikeyan.thirumaran@autodesk.com** |
