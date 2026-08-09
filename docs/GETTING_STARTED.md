# Getting Started — AI_Native_LC

A short guide to the folder layout and how to start using this project.
Written for non-developers. For deeper detail, see `WORKSPACE.md` and
`SESSION_PROTOCOL.md`.

## What is this project?

**AI_Native_LC** is one Git repository that holds:

1. **Ready-to-use AI skills** (PowerPoint generation and lead-consultant work)
2. **A safe process** for inspecting and approving new skills before they go live
3. **Session handoff** so Cursor, Claude Code, GitHub Copilot, and ChatGPT can
   pick up where the last tool left off

Authoritative copy: `https://git.autodesk.com/thirumk/AI_Native_LC.git`

---

## Folder structure (what matters day to day)

```text
AI_Native_LC/
│
├── .cursor/skills/              ← LIVE SKILLS (start here for using capabilities)
│   ├── README.md                ← index of all skills
│   ├── brand-presentation/      ← create / revise Autodesk-branded PowerPoints
│   └── ai-native-lead-consultant/ ← customer discovery, strategy, architecture, value
│
├── docs/                        ← user guides (this file, onboarding docs)
├── scripts/                     ← sign-in, sign-off, environment checks
├── sessions/                    ← session history and handoff archives
│
├── skill-foundry-intake/        ← "loading dock" — inspect new external material
│   └── inbox/                   ← drop ZIPs / candidates here (never in central)
│
├── skill-foundry-central/       ← "trusted warehouse" — policies, decisions, registry
│   ├── decisions/               ← architecture decision records (ADRs)
│   └── policies/                ← promotion, security, provenance rules
│
├── governance/                  ← engineering reviews and audit records
├── tracked-repos/               ← list of external repos we read (never push to)
│
├── START_HERE.md                ← first file any AI tool should read
├── PROJECT_STATUS.md            ← what is done and what is next
├── CURRENT_SESSION.md           ← who is working right now (if anyone)
├── LATEST_HANDOFF.md            ← what the last session finished
├── WORKSPACE.md                 ← plain-language explanation of intake vs central
└── SESSION_PROTOCOL.md          ← how sign-in and sign-off work
```

### Three areas to remember

| Area | Think of it as | You use it when… |
|------|----------------|------------------|
| **`.cursor/skills/`** | The product | You want to create a deck or do consulting work |
| **`skill-foundry-intake/`** | Inspection room | Something new arrives from outside (ZIP, repo) |
| **`skill-foundry-central/`** | Trusted records | You need policies, decisions, or promotion rules |

**Rule:** Never copy raw external repositories straight into
`skill-foundry-central`. Everything external enters through
`skill-foundry-intake/inbox` first.

---

## What you can do today (two skills)

### 1. Brand Presentation (`brand-presentation`)

Generate an **editable, Autodesk-branded PowerPoint** (`.pptx`).

**Example prompts (in Cursor, Claude Code, or Copilot):**

```text
Create a PowerPoint on digital transformation for executives — 8 slides,
focus on outcomes and roadmap.
```

```text
Revise the deck to add a comparison slide for the two options we discussed.
```

**Quick reference:** `.cursor/skills/brand-presentation/QUICKSTART.md`

On this Mac, the presentation engine and Python environment are already set up.
On a new machine, run:

```bash
sh .cursor/skills/brand-presentation/setup.sh
```

### 2. AI-Native Lead Consultant (`ai-native-lead-consultant`)

Customer transformation, discovery, workshops, architecture, value, roadmaps,
and executive narratives — with **context that builds over time**.

**Example prompts:**

```text
Research this customer's industry and draft discovery questions for next
week's workshop.
```

```text
Summarize our open decisions and risks for this engagement.
```

**Start a new customer engagement** (creates a folder of Markdown context files):

```bash
python3 .cursor/skills/ai-native-lead-consultant/scripts/init_engagement_workspace.py \
  --root ./engagements \
  --customer "Acme Corp" \
  --initiative "Digital Transformation"
```

**Full guide:** `docs/AI_NATIVE_LEAD_CONSULTANT_ONBOARDING.md`

**ChatGPT:** install the packaged skill from
`~/Documents/AI_Native_LC_Output/ai-native-lead-consultant/skill.zip` (manual
upload in ChatGPT's Skills library).

---

## New laptop? Run this first

On a **new machine** (before sign-in or creating decks), run the workspace
onboarding check from the repository root:

**Windows**

```powershell
powershell -File scripts/project-start.ps1 --check
```

**macOS / Linux**

```bash
./scripts/project-start.sh --check
```

This checks Git, Python, and the **Autodesk 2025 corporate PPT template**
(`2025-PPT-Template.potx`). The template is stored outside Git at:

`~/.ai-native-lc/assets/corporate-ppt/2025-PPT-Template.potx`

If the check says the template is missing:

1. Obtain `2025-PPT-Template.potx` from Autodesk brand resources (or copy from
   an approved internal folder such as Desktop/PPT).
2. Install it:

```bash
python scripts/install_corporate_ppt_template.py --approve-copy
```

3. Re-run the project-start check until it passes.

Cursor rule: `.cursor/rules/new-laptop-setup.mdc`

---

## How to start a work session

### Step 1 — Open the project

Open this folder in **Cursor** (recommended), **Claude Code**, or your usual
editor with **GitHub Copilot** enabled.

### Step 2 — Sign in (recommended)

Tell the AI tool:

```text
Sign me in. My objective is: [what you want to accomplish today].
```

The tool runs `./scripts/sign-in`, reads the latest handoff, and records who
is working. Only **one tool** should own an active session at a time — check
`CURRENT_SESSION.md` first.

### Step 3 — Ask for what you need

Use natural language. The tool should discover the right skill from
`.cursor/skills/` automatically in Cursor, or from `CLAUDE.md` / `AGENTS.md` /
`.github/copilot-instructions.md` in other tools.

### Step 4 — Sign off when finished

```text
Sign me off and prepare the handoff.
```

This updates `LATEST_HANDOFF.md` locally. It does **not** commit or push to
Git — you approve that separately.

**More detail:** `SESSION_PROTOCOL.md`

---

## Which AI tool reads what?

| Tool | How it finds skills |
|------|---------------------|
| **Cursor** | Automatically reads `.cursor/skills/<name>/SKILL.md` |
| **Claude Code** | `CLAUDE.md` points to each skill's `SKILL.md` |
| **GitHub Copilot** | `.github/copilot-instructions.md` (merged instructions) |
| **ChatGPT** | Upload `skill.zip` for lead-consultant (see onboarding doc) |

---

## Files outside this repository (normal)

Some runtime pieces live in your home folder, not in Git:

```text
~/.ai-native-lc/
├── managed-sources/brand-presentation-agent/   ← pinned copy of presentation engine
├── managed-envs/brand-presentation-agent-.../  ← isolated Python environment
└── reports/                                    ← setup check reports
```

This keeps the Git repository small and the upstream engine unchanged.

---

## Important rules (short)

1. **Do not push** to reference repositories (`CursorTemplateDevelopment`,
   `BrandPresentationAgent_01`, etc.). Only push to **your own** repos
   (`thirumk`, `hrikarthikeyan`).
2. **Do not** place raw upstream content in `skill-foundry-central`.
3. **Do not** start a second session while another tool owns one — sign off first.
4. **VPN:** `git.autodesk.com` needs VPN; some Python installs work better with
   VPN disconnected (corporate proxy).

---

## Where to go next

| Question | Read |
|----------|------|
| How is the workspace organized? | `WORKSPACE.md` |
| What is the current project status? | `PROJECT_STATUS.md` |
| How do sessions hand off? | `SESSION_PROTOCOL.md` |
| Lead consultant in depth | `docs/AI_NATIVE_LEAD_CONSULTANT_ONBOARDING.md` |
| PowerPoint quick start | `.cursor/skills/brand-presentation/QUICKSTART.md` |
| All skills index | `.cursor/skills/README.md` |
