# SkillFoundry — Architecture & Onboarding Guide

This document explains **what is in the SkillFoundry project**, **how the
pieces fit together**, and **how work is handled** — for onboarding consultants,
new maintainers, and anyone who needs a map of the system.

**Consultants:** you do not need this page for day-to-day work. Start with
**`START_HERE.md`**. Use this guide when you want to understand the bigger
picture.

**Maintainers:** treat the paths and policies cited here as canonical. When
the system changes, update this document during onboarding-impact review.

**Questions:** karthikeyan.thirumaran@autodesk.com — see **`docs/CONTACT.md`**.

---

## 1. What SkillFoundry is

**SkillFoundry** is one holistic AI-native consulting workspace. Consultants
describe outcomes in plain language — research, workshops, strategy,
roadmaps, documents, presentations, and project continuity — and SkillFoundry
routes the request to the right capability.

Technically, the project lives in one Git repository named **`AI_Native_LC`**
(local folder: `SkillFoundry/`). Consultants should think in terms of
**SkillFoundry**, not repository folder names or internal skill packages.

| Layer | Who it is for | What it describes |
|-------|---------------|-------------------|
| **Consultant experience** | End users | Outcomes, projects, handoffs, deliverables |
| **Platform workspace** | Maintainers | Skills, catalogue, policies, scripts, intake |
| **Customer work area** | Consultants | Projects under **My Work** (outside Git) |

---

## 2. High-level system map

```mermaid
flowchart TB
  subgraph consultants["Consultants"]
    C[Natural-language requests]
  end

  subgraph tools["AI tools (same phrases everywhere)"]
    Cursor[Cursor]
    Claude[Claude Code]
    Copilot[GitHub Copilot]
    ChatGPT[ChatGPT / M365 Copilot]
  end

  subgraph platform["SkillFoundry platform (Git repo)"]
    SH[START_HERE.md · CAPABILITIES.md]
    Cat[(Capability catalogue)]
    Skills[.cursor/skills implementations]
    Rules[.cursor/rules · AGENTS.md · CLAUDE.md]
    Scripts[scripts/ — continuity · projects · artifacts]
    Central[skill-foundry-central]
    Intake[skill-foundry-intake]
  end

  subgraph work["My Work (outside Git)"]
    Proj[Projects / Inbox / Sources / Context]
    Del[Deliverables / Working/handoffs]
  end

  subgraph external["Governed external connections"]
    BPA[BrandPresentationAgent managed checkout]
    Assets[~/.ai-native-lc/ assets & work-context]
  end

  C --> tools
  tools --> SH
  tools --> Cat
  tools --> Skills
  tools --> Rules
  Skills --> Scripts
  Scripts --> work
  Skills --> BPA
  Scripts --> Assets
  Assets --> work
  Intake --> Central
  Central --> Cat
```

**Reading the diagram**

- Consultants talk to **any supported AI tool** using the same vocabulary.
- The **platform** holds instructions, capabilities, implementations, and
  maintainer tooling — not customer-confidential content.
- **My Work** holds customer projects, sources, context, handoffs, and
  deliverables.
- New external components enter through **intake**, are approved, then appear
  in **central** and the **capability catalogue**.

---

## 3. Workspace layout (what you see in Cursor)

Open **`SkillFoundry.code-workspace`**. The sidebar shows two roots:

```mermaid
flowchart LR
  subgraph ws["SkillFoundry.code-workspace"]
    MW["My Work\n(../Work)"]
    SF["SkillFoundry\n(.)"]
  end

  MW --> P["Projects/<Customer>--<Initiative>/"]
  P --> I[Inbox]
  P --> S[Sources]
  P --> Ctx[Context]
  P --> W[Working/handoffs]
  P --> D[Deliverables/]

  SF --> Docs[docs/ · START_HERE.md]
  SF --> Skills[.cursor/skills/]
  SF --> Central[skill-foundry-central/]
  SF --> Intake[skill-foundry-intake/]
```

| Sidebar | Path | Purpose |
|---------|------|---------|
| **My Work** | `../Work/` (sibling of `SkillFoundry/`) | Customer projects — **not** in the SkillFoundry Git repo |
| **SkillFoundry** | Repository root | Platform, documentation, governed implementations |

**Project folder** (default layout):

```text
Work/Projects/<Customer>--<Initiative>/
├── Inbox/              ← drop new material; classify later
├── Sources/            ← reviewed evidence
├── Context/            ← durable engagement memory (charter, decisions, risks…)
├── Working/            ← drafts; portable handoffs in Working/handoffs/
└── Deliverables/
    ├── Presentations/
    ├── Documents/
    ├── PDFs/
    ├── Diagrams/
    └── Other/
```

Canonical detail: **`docs/WORK_AREA.md`**.

---

## 4. Capabilities vs skill packages

SkillFoundry separates **what you can accomplish** from **how it is built**.

```mermaid
flowchart TB
  Q["Consultant: \"What can you help me with?\""]
  Q --> CD[Capability discovery]
  CD --> Cat["skill-foundry-central/catalog/capabilities.yaml"]
  Cat --> Out["Outcome-oriented answer\n(Research, Strategy, Presentations…)"]
  Cat --> Impl[Approved implementations]
  Impl --> SK[".cursor/skills/ai-native-lead-consultant"]
  Impl --> CCI[".cursor/skills/customer-context-intelligence"]
  Impl --> BP[".cursor/skills/brand-presentation"]
  Impl --> WF[Workflows · scripts · rules]

  SK -.->|"many capabilities"| Cat
  CCI -.->|"evidence-led context capabilities"| Cat
  BP -.->|"presentation capabilities"| Cat
```

| Concept | Meaning | Canonical source |
|---------|---------|------------------|
| **Capability** | A consultant outcome (e.g. evidence synthesis, branded presentation) | `skill-foundry-central/catalog/capabilities.yaml` |
| **Implementation** | Approved path that delivers a capability (skill, workflow, connector) | `implementations:` under each capability |
| **Skill package** | One implementation type — folder under `.cursor/skills/<name>/` | `.cursor/skills/README.md` (maintainers) |

**Rules**

- One skill may provide **many** capabilities.
- One capability may have **many** implementations.
- Consultants ask for **outcomes**, not skill folder names.
- Only capabilities with availability **available** or **limited** are advertised.

**Current skill packages (implementations)**

| Skill package | Primary role |
|---------------|--------------|
| `customer-context-intelligence` | Evidence-led context, progressive research, discovery validation, current-state assessment, opportunity reframing |
| `ai-native-lead-consultant` | Broader advisory, transformation design, strategy, architecture, delivery leadership |
| `brand-presentation` | Governed Autodesk-branded PowerPoint generation |

Consultant guide for evidence-led work: **`docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md`**.  
Consultant catalogue: **`docs/CAPABILITIES.md`**.

---

## 5. How a consulting request is handled

```mermaid
sequenceDiagram
  participant U as Consultant
  participant AI as AI tool
  participant R as Rules & SKILL.md
  participant P as Project context
  participant A as Artifact resolver
  participant O as Output folder

  U->>AI: Natural-language request
  AI->>R: Load capability / skill guidance
  AI->>P: Read active project & Context/ (if exists)
  AI->>AI: Produce analysis or narrative
  alt Customer deliverable
    AI->>A: artifact-output resolve
    A->>P: Read ~/.ai-native-lc/work-context.json
    A->>O: Deliverables/<type>/
    AI->>U: Path to .pptx / document / etc.
  else Context update
    AI->>P: Write back decisions, risks, actions
  end
```

| Step | What happens |
|------|----------------|
| 1. Request | Consultant describes an outcome in plain language. |
| 2. Routing | AI uses capability catalogue and rules — not a manual skill picker. |
| 3. Context | Active project from `scripts/project-context`; engagement files from `Context/`. |
| 4. Work | Analysis, documents, or presentation briefs are produced in conversation. |
| 5. Deliverables | Finished artifacts go to standard **Deliverables/** paths via `scripts/artifact-output`. |
| 6. Memory | Material evidence and decisions are written back to project context when appropriate. |

**Active project pointer:** `~/.ai-native-lc/work-context.json`  
**Artifact contract:** `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md`

---

## 6. Work continuity (all AI tools)

Three phrases work the same in Cursor, Claude Code, ChatGPT, and Microsoft 365
Copilot:

```mermaid
stateDiagram-v2
  [*] --> Working: Start session
  Working --> Working: Continue
  Working --> HandoffReady: Do handoff
  HandoffReady --> Working: Continue (same or other AI)
  Working --> Done: I'm done
  Done --> [*]

  note right of HandoffReady
    Portable handoff in
    Working/handoffs/
    No sign-off
  end note

  note right of Done
    Final handoff +
    local sign-off when
    session active
  end note
```

| Phrase | Effect |
|--------|--------|
| **Continue** | Resume project; read latest handoff in `Working/handoffs/` |
| **Do handoff** | Write portable Markdown handoff — **does not** end maintainer session |
| **I'm done** | Final handoff + local sign-off when a session is active |

**Portable handoffs** (project work, any AI tool):  
`Working/handoffs/HANDOFF_<project>_<timestamp>.md`

**Repository session handoffs** (maintainer work on SkillFoundry itself):  
`LATEST_HANDOFF.md`, `CURRENT_SESSION.md` — separate from portable handoffs.

Canonical protocol: **`docs/AI_WORK_CONTINUITY.md`**  
Implementation: **`scripts/work-continuity`**

---

## 7. Session management (maintainers)

When maintainers change the SkillFoundry platform itself, sessions are tracked
in the Git repository:

```mermaid
flowchart LR
  SI[sign-in] --> CS[CURRENT_SESSION.md]
  SI --> OBJ[Objective recorded]
  WO[sign-off] --> LH[LATEST_HANDOFF.md]
  WO --> ARC[sessions/archive/]
  WO -->|never automatic| Git[Git commit / push]
```

| Action | Script | Notes |
|--------|--------|-------|
| Sign in | `scripts/sign-in` | One active session per repo; refuses takeover |
| Status | `scripts/session-status` | Read-only |
| Sign off | `scripts/sign-off` | Prepares handoff locally only |

Sign-off **never** auto-commits or pushes. Publishing requires explicit owner
approval.

Canonical guide: **`SESSION_PROTOCOL.md`**

---

## 8. Onboarding system

Onboarding is layered: short entry → extended guide → capability catalogue →
deck.

```mermaid
flowchart TB
  subgraph entry["Consultant entry"]
    ST[START_HERE.md]
    GS[docs/GETTING_STARTED.md]
    CAP[docs/CAPABILITIES.md]
    PPT[SkillFoundry-Onboarding-v*.pptx]
  end

  subgraph meta["Maintained metadata"]
    OY[.cursor/skills/*/onboarding.yaml]
    MAN[capability-slide-manifest.yaml]
    CAT[(capabilities.yaml)]
  end

  subgraph sync["./scripts/onboarding-sync"]
    VAL[Validate skills ↔ catalogue]
    SHS[Sync START_HERE examples]
    SL[Sync capability slide in deck]
    STA[sync-state.json]
  end

  OY --> sync
  MAN --> sync
  CAT --> sync
  sync --> ST
  sync --> CAP
  sync --> PPT
  sync --> STA

  ST --> GS
  ST --> CAP
  ST --> PPT
```

| Asset | Role |
|-------|------|
| `START_HERE.md` | Canonical 2–3 minute entry |
| `docs/GETTING_STARTED.md` | Extended first-session walkthrough |
| `docs/CAPABILITIES.md` | Full outcome catalogue for consultants |
| `SkillFoundry-Onboarding-v*.pptx` | Visual onboarding deck (repo root) |
| `docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md` | Evidence-led context and opportunity validation (consultants) |
| `onboarding.yaml` per skill | User-facing vs internal; examples; catalogue linkage |
| `capability-slide-manifest.yaml` | Ordered “What can I ask?” examples for the deck |
| `onboarding-maintenance.mdc` | When to run onboarding-impact review |

When user-facing capabilities change, run **`./scripts/onboarding-sync`**. It
reports `Capability slide: current` or `Capability slide: update required`.

Maintainer detail: **`skill-foundry-central/onboarding/README.md`**

---

## 9. Intake and promotion (how the platform grows)

External material never goes straight into the trusted library.

```mermaid
flowchart LR
  EXT[External ZIP / repo / skill]
  EXT --> IN[inbox/]
  IN --> MIR[upstream-mirrors/]
  MIR --> INV[inventory · decomposition]
  INV --> EXP[experiments/]
  EXP --> APR{Human approval}
  APR -->|yes| CENT[skill-foundry-central/]
  APR -->|no| REJ[rejected/]
  CENT --> CAT[(capabilities.yaml)]
  CENT --> SK[.cursor/skills/]
```

| Area | Path | Trust level |
|------|------|-------------|
| Intake | `skill-foundry-intake/` | May contain incomplete or untrusted material |
| Central | `skill-foundry-central/` | Approved, normalized, tested components only |

**Golden rule:** `skill-foundry-central` must never contain raw upstream
repositories.

Policies: `skill-foundry-central/policies/PROMOTION_POLICY.md`,
`skill-foundry-intake/governance/INTAKE_POLICY.md`  
Plain-language overview: **`WORKSPACE.md`**

---

## 10. Brand presentation connection

Presentations use a **connection-first** model: SkillFoundry invokes an
existing upstream engine; it does not reimplement slide rendering.

```mermaid
flowchart TB
  U[Consultant request]
  U --> AI[AI: Narrative + Design passes]
  AI --> DJ[deck.json + story.json]
  DJ --> GP[generate_presentation.py]
  GP --> MC[managed checkout\n~/.ai-native-lc/managed-sources/]
  MC --> REN[upstream render_deck.py]
  REN --> PPTX[Deliverables/Presentations/]
  TPL[Corporate .potx template] --> REN
```

| Element | Location |
|---------|----------|
| Skill connection layer | `.cursor/skills/brand-presentation/` |
| Source lock (pinned commit) | `.cursor/skills/brand-presentation/source-lock.json` |
| Managed checkout | Outside repo under `~/.ai-native-lc/managed-sources/` |
| Corporate template | `~/.ai-native-lc/assets/corporate-ppt/2025-PPT-Template.potx` |
| Output contract | `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md` |

**Availability:** Limited — machine setup, template, and managed checkout
required. See **`docs/CAPABILITIES.md`** (Deliverable Creation).

---

## 11. How each AI tool connects

```mermaid
flowchart TB
  subgraph repo["SkillFoundry repository"]
    AG[AGENTS.md]
    CL[CLAUDE.md]
    COP[.github/copilot-instructions.md]
    SK[.cursor/skills/]
    RL[.cursor/rules/]
    EXT[docs/external/]
  end

  Cursor --> SK
  Cursor --> RL
  Cursor --> AG
  Claude --> CL
  Claude --> SK
  Copilot --> COP
  ChatGPT --> EXT
  M365[M365 Copilot] --> EXT

  EXT --> CHI[CHATGPT_PROJECT_INSTRUCTIONS.md]
  EXT --> COI[COPILOT_M365_INSTRUCTIONS.md]
```

| Tool | How it picks up SkillFoundry behaviour |
|------|----------------------------------------|
| **Cursor** | Workspace file; native `.cursor/skills/` and `.cursor/rules/` |
| **Claude Code** | `CLAUDE.md` + skill assets |
| **GitHub Copilot** | `.github/copilot-instructions.md` |
| **ChatGPT** | Paste `docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md` (below `---`) |
| **Microsoft 365 Copilot** | Paste `docs/external/COPILOT_M365_INSTRUCTIONS.md` |

**Shared everywhere:** Continue · Do handoff · I'm done; same handoff schema;
project folder via OneDrive/SharePoint for external tools.

---

## 12. Governance and safety (summary)

| Topic | Policy / contract |
|-------|-------------------|
| Minimal code change | `ENGINEERING_RESTRAINT.md` |
| Security | `skill-foundry-central/policies/SECURITY_POLICY.md` |
| Provenance | `skill-foundry-central/policies/PROVENANCE_POLICY.md` |
| Capability registration | `skill-foundry-central/policies/CAPABILITY_REGISTRATION_POLICY.md` |
| Customer deliverable content | `skill-foundry-central/policies/DELIVERABLE_CONTENT_POLICY.md` |
| Artifact output paths | `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md` |
| Architectural decisions | `skill-foundry-central/decisions/` (ADRs) |

**Confidentiality:** Customer material stays in **My Work**, not in the
SkillFoundry Git repository. Platform contact email belongs in documentation
only — not in customer deliverables unless explicitly requested.

---

## 13. Component directory (quick reference)

| Path | Purpose |
|------|---------|
| `START_HERE.md` | Consultant onboarding entry |
| `docs/GETTING_STARTED.md` | Extended onboarding |
| `docs/CAPABILITIES.md` | Consultant capability catalogue |
| `docs/WORK_AREA.md` | My Work layout |
| `docs/AI_WORK_CONTINUITY.md` | Continue / Do handoff / I'm done |
| `docs/SKILLFOUNDRY_ARCHITECTURE.md` | This document |
| `docs/CONTACT.md` | Platform support contact |
| `docs/external/` | ChatGPT and Copilot setup instructions |
| `.cursor/skills/` | Skill implementations (maintainer inventory) |
| `.cursor/rules/` | Cursor agent rules |
| `skill-foundry-central/catalog/capabilities.yaml` | Authoritative capability model |
| `skill-foundry-central/onboarding/` | Onboarding sync assets and deck source |
| `skill-foundry-intake/` | External candidate processing |
| `scripts/` | Platform automation (continuity, projects, sessions, sync) |
| `sessions/` | Maintainer session log and archives |
| `governance/` | Reviews and promotion gate |
| `ONBOARDING_PPT.md` | Onboarding deck version history |
| `SkillFoundry-Onboarding-v*.pptx` | Onboarding presentation (repo root) |

---

## 14. Onboarding paths by role

### New consultant

1. Read **`START_HERE.md`**
2. Open **`SkillFoundry.code-workspace`**
3. Say *"I'm new. Help me get started."*
4. Optional: **`SkillFoundry-Onboarding-v1.5.pptx`**, **`docs/GETTING_STARTED.md`**
5. When stuck: **`docs/CAPABILITIES.md`**, **`docs/AI_WORK_CONTINUITY.md`**

### New maintainer

1. Read **`START_HERE.md`**, **`PROJECT_STATUS.md`**, **`WORKSPACE.md`**
2. Read this document and **`REPOSITORY_INFO.md`**
3. Read **`ENGINEERING_RESTRAINT.md`** and **`SESSION_PROTOCOL.md`**
4. Skim **`skill-foundry-central/catalog/capabilities.yaml`** and
   **`.cursor/skills/README.md`**
5. Before changing skills: **`.cursor/rules/onboarding-maintenance.mdc`**

### Changing a user-facing capability

1. Update capability in **`capabilities.yaml`** (and skill **`onboarding.yaml`**)
2. Update **`capability-slide-manifest.yaml`** if the slide should change
3. Run **`./scripts/onboarding-sync`**
4. Run **`python3 scripts/test_onboarding_sync.py`**
5. Record **Onboarding impact** in your session summary

---

## 15. Related diagrams in other docs

| Topic | Where |
|-------|--------|
| Folder mental model | `WORKSPACE.md` |
| Work layout | `docs/WORK_AREA.md` |
| Handoff file schema | `docs/AI_WORK_CONTINUITY.md` |
| Lead consultant operating model | `docs/AI_NATIVE_LEAD_CONSULTANT_ONBOARDING.md` |

---

*Document version: 1.0 · aligned with SkillFoundry onboarding deck v1.6 · August 2026*
