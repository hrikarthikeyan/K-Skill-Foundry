# Start Here — SkillFoundry

**SkillFoundry** is your complete AI-native consulting workspace in Cursor —
one holistic system for research, meetings, strategy, architecture, value,
documents, **presentations**, and engagement continuity. You do not use separate
tools for “advisory work” and “PowerPoint”; you ask SkillFoundry for the
outcome you need.

**Time to read:** about two to three minutes.

---

## How to begin

1. Open **`SkillFoundry.code-workspace`** in Cursor or Claude Code (File → Open Workspace from File…).
2. Talk naturally in the chat. For example:

   ```text
   I'm new. Help me get started.
   ```

3. Follow the conversation. Cursor will help you choose a customer project, add
   material, and produce what you need.

You do not need to know skill names, scripts, or how the system is built
underneath.

---

## What SkillFoundry can help with

Capabilities describe **what you can accomplish** within SkillFoundry —
research, workshops, strategy, roadmaps, documents, presentations, and more.
They are outcomes inside **one system**, not separate products or skill packages.

SkillFoundry automatically discovers the right capability for what you ask.
You describe the outcome; the system routes your request.

<!-- skillfoundry-onboarding-sync:start:examples -->
SkillFoundry supports **many capabilities** organised by outcome — not by technical packages. Examples by area:

- **Research & Discovery** — Customer research, progressive research, discovery preparation
  - *"Research this industry so I can ask better discovery questions."*
- **Meetings & Workshops** — Meeting briefs, workshops, transcripts, minutes
  - *"Prepare me for tomorrow's steering committee with the CIO."*
- **Analysis & Synthesis** — Evidence governance, synthesis, stakeholders, current state
  - *"Review these files and tell me what is fact, assumption, unknown, or contradictory."*
- **Strategy & Value** — Transformation shaping, value, opportunity reframing, narratives
  - *"Are we solving the right problem, based on what we have learned?"*
- **Architecture & Roadmaps** — Solution strategy, architecture, roadmaps
  - *"Propose a conceptual architecture for integrating design and operations data."*
- **Deliverable Creation** — Documents, proposals, presentations, diagrams
  - *"Draft a customer context brief from the sources in the project folder."*

See **`docs/CAPABILITIES.md`** for the full catalogue (42+ capabilities).
<!-- skillfoundry-onboarding-sync:end:examples -->

---

## ChatGPT, Microsoft 365 Copilot, and GitHub Copilot

SkillFoundry uses the **same three phrases** in every governed AI runtime. Each
project also has an immutable identity in **`.skillfoundry/project.json`**; a
handoff whose `project_id` does not match the active project must not be used.
One-time setup per external tool:

### ChatGPT

1. In SkillFoundry, open **`docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md`**.
2. Copy everything **below the `---` line**.
3. Paste into your ChatGPT **project instructions** (or custom instructions).
4. Connect your project folder via **SharePoint/OneDrive** if you have it.
5. Say **Continue**, **Do handoff**, or **I'm done** — same as in Cursor.
6. When ChatGPT gives you a handoff file, save it to your project's
   **`Working/handoffs/`** folder.

### Microsoft 365 Copilot

1. In SkillFoundry, open **`docs/external/COPILOT_M365_INSTRUCTIONS.md`**.
2. Copy everything **below the `---` line**.
3. Paste into **Copilot instructions** for the engagement.
4. Open your project from **SharePoint/OneDrive** so Copilot can read Sources
   and existing handoffs.
5. Say **Continue**, **Do handoff**, or **I'm done**.
6. Save any handoff Copilot provides to **`Working/handoffs/`**.

### GitHub Copilot

1. Open the SkillFoundry repository in **VS Code** with GitHub Copilot enabled.
2. GitHub Copilot reads **`.github/copilot-instructions.md`** and follows the
   same `docs/AI_WORK_CONTINUITY.md` protocol.
3. Say **Continue**, **Do handoff**, or **I'm done**.
4. Before using a handoff, verify its `project_id` matches
   **`.skillfoundry/project.json`**. Treat **STALE** or **UNVERIFIED** handoffs
   as requiring reconciliation, and never apply a **BLOCKED** handoff.

---

## Where your work lives

| Area | What it is |
|------|------------|
| **My Work** | Your customer projects — Inbox for new material, Sources for reference files, Deliverables for finished outputs |
| **Projects** | One folder per customer initiative (for example, *Riverside Health — Patient Experience*) |

Drop files into **Inbox** and ask Cursor to work with them. Finished customer
artifacts are saved under **Deliverables** when you have an active project.

More detail: **`docs/WORK_AREA.md`**.

---

## Useful things to say

| You say | What happens |
|---------|----------------|
| **Continue** | Picks up your current project from the latest reliable state |
| **Do handoff** | Creates a portable handoff so you can continue in another AI |
| **I'm done** | Finishes safely for now (handoff + local session close when applicable) |
| **What can you help me with?** | A capability-oriented answer — what you can accomplish |
| **Set up a new project for [Customer] — [Initiative]** | Creates a project under My Work |

---

## Going deeper (optional)

- **`docs/GETTING_STARTED.md`** — extended first-session walkthrough (includes ChatGPT and Copilot setup)
- **`docs/CAPABILITIES.md`** — complete catalogue of what you can accomplish today
- **`docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md`** — evidence-led customer context and opportunity validation
- **`docs/WORK_AREA.md`** — projects, Inbox, Sources, and Deliverables
- **`docs/AI_WORK_CONTINUITY.md`** — Continue, Do handoff, I'm done (all AI systems)
- **`docs/SKILLFOUNDRY_ARCHITECTURE.md`** — architecture diagrams and how the platform fits together (onboarding / maintainer)

---

## Questions or help

Contact **Karthikeyan Thirumaran** at **karthikeyan.thirumaran@autodesk.com**
for SkillFoundry platform questions.

See also **`docs/CONTACT.md`**. That email must **not** appear in
customer-facing deliverables unless you explicitly ask for it — see
**`skill-foundry-central/policies/DELIVERABLE_CONTENT_POLICY.md`**.

---

## For maintainers

This page is the **canonical consultant onboarding entry point**. Maintainer
and platform detail lives elsewhere:

- `PROJECT_STATUS.md` — current overall project state
- `CURRENT_SESSION.md` / `LATEST_HANDOFF.md` — active and last session
- **`docs/PLATFORM_CONTEXT.md`** — rolling summary for every new agent (prior work,
  open issues, Python surface)
- `SESSION_PROTOCOL.md` — sign-in and sign-off
- `ENGINEERING_RESTRAINT.md` — mandatory engineering policy
- `skill-foundry-central/onboarding/README.md` — onboarding synchronization
- **`scripts/README.md`** — platform Python scripts and tests

**Workspaces**

| File | Use |
|------|-----|
| `SkillFoundry.code-workspace` | Consultants + general platform work |
| `SkillFoundry-Python.code-workspace` | Python scripts, modules, onboarding tooling |

Every new Cursor agent follows `.cursor/rules/new-agent-onboarding.mdc` and reads
`docs/PLATFORM_CONTEXT.md` before changing platform code.

Onboarding examples in the marked region above are maintained by
`./scripts/onboarding-sync` when skills change.

**Onboarding deck:** see `ONBOARDING_PPT.md` for current version and history.
