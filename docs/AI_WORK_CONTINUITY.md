# AI Work Continuity — Universal Protocol (v2)

SkillFoundry uses **one continuity protocol** across Cursor, Claude Code,
ChatGPT, Microsoft 365 Copilot, and GitHub Copilot. Consultants normally need
only three phrases.

| Phrase | Purpose |
|--------|---------|
| **Continue** | Pick up the current project from the latest reliable state |
| **Do handoff** | Create a portable handoff so work can continue in any other AI system |
| **I'm done** | Safely finish the current working period |

Natural-language variants (for example *"Continue my work"*, *"Pick up where
I left off"*, *"Prepare a handoff"*, *"Finish for today"*) map to the same
behavior.

---

## Universal concepts (consultant-facing)

Use only these terms in normal conversation:

| Term | Meaning |
|------|---------|
| **Project** | The customer initiative you are working on |
| **Sources** | Reference material for the project |
| **Working** | Drafts, notes, and work in progress |
| **Deliverables** | Finished outputs for the customer |
| **Handoff** | A portable summary so another AI can continue |
| **Continue** | Resume from the latest reliable project state |

Do **not** expose Git, repositories, scripts, session-manager internals,
central/intake architecture, `.cursor`, `.claude`, Python, or other
engineering concepts during normal consultant use.

---

## Continue

**User intent:** Resume the current project from the latest reliable state.

**Behavior:**

1. Identify the active **Project** (or the most recent project if none is active).
2. Resolve the project's immutable `project_id` from `.skillfoundry/project.json`.
3. Read the latest **Handoff** in `Working/handoffs/` when present.
4. **Block** the handoff if its `project_id` does not match the active project.
5. Compare the handoff project-state digest with the current project files.
   - **CURRENT** — the snapshot still matches; continue normally.
   - **STALE** — project files changed after the handoff; reconcile before relying on it.
   - **UNVERIFIED** — an external AI could not provide a digest; reconcile before relying on it.
6. Read the files listed under **Files the next AI should read** only after the
   project-identity check succeeds.
7. Reconcile **Current objective**, **Current state**, open questions, and
   recommended next actions with the user.
8. Distinguish **USER DECISION**, **SOURCE-BACKED FINDING**, and
   **AI RECOMMENDATION** — do not treat AI suggestions as authoritative
   source evidence.

**Local systems (Cursor, Claude Code):** may internally use existing project
context and session resume mechanisms. **Do not** create competing session
state.

**External systems (ChatGPT, Microsoft 365 Copilot, GitHub Copilot):** read
accessible project files when available; use the latest handoff file when present.

---

## Do handoff

**User intent:** Create a portable handoff so work can continue in another AI
system.

**Behavior:**

1. Create **one Markdown handoff** using schema v2 below.
2. Preserve the project's immutable `project_id`; never infer or invent a new ID.
3. Local systems record a content digest of the current project state before
   writing the handoff. External systems that cannot calculate the same digest
   write `project_state_digest: unavailable`.
4. Save to `Working/handoffs/` when the local project folder is writable.
5. **Do not** end the SkillFoundry session (no sign-off).
6. Tell the user where the handoff was saved, or provide a downloadable
   Markdown file when the system cannot write to the project folder.

**External systems (ChatGPT, Microsoft 365 Copilot, GitHub Copilot):** produce
a Markdown handoff using the same schema. **Do not** claim it was saved into
SkillFoundry when write access is unavailable. Tell the user to place the file
in `Working/handoffs/`.

---

## I'm done

**User intent:** Safely finish the current working period.

**Behavior:**

1. Create a **final portable handoff** (same schema; mark `handoff_kind: final`
   in frontmatter).
2. On systems that control SkillFoundry locally (Cursor, Claude Code), also run
   the **existing sign-off mechanism** for repository session continuity.
3. Confirm what was saved and where.

**Do handoff** and **I'm done** both create portable handoffs. Only **I'm
done** also signs off the local SkillFoundry session when applicable.

---

## Portable handoff format

One Markdown format for all systems. Filename:

`HANDOFF_<project>_<YYYY-MM-DD_HHMM>.md`

Example: `HANDOFF_acme-corp--digital-transformation_2026-08-09_1430.md`

Preferred location: `Working/handoffs/` inside the project.

### Frontmatter (required)

```yaml
---
handoff_schema_version: 2
handoff_kind: portable   # portable | final
project_id: <immutable sfp-UUID from .skillfoundry/project.json>
project_slug: <project folder slug>
project: <human-readable project name>
created_at: <ISO-8601 timestamp>
created_by: <tool name, e.g. cursor, claude-code, chatgpt, copilot>
project_state_digest: <sha256:... or unavailable>
project_state_files: <integer or unknown>
project_state_scope: project-files-except-handoffs-skillfoundry-and-vcs-metadata
---
```

### Project identity and freshness safety

Each project has one immutable metadata file at `.skillfoundry/project.json`.
Creating a project writes the ID once; repeated initialization and `--force`
must never replace it. If two sibling project folders carry the same ID,
SkillFoundry blocks activation rather than guessing which copy is authoritative.

Local handoffs hash project file content before the handoff is written. The
handoff folder and `.skillfoundry/` metadata are excluded so creating the
handoff does not make it stale immediately. A later content change produces a
**STALE** result on Continue. External AI systems may use `unavailable` when
they cannot compute the local digest; Continue then reports **UNVERIFIED** and
requires reconciliation.

Schema-v1 handoffs remain readable as files, but are not trusted for automatic
cross-AI Continue because they have no immutable project identity. Create a new
v2 handoff to restore verified continuity.

### Body sections (required, in this order)

1. **Project**
2. **Current objective**
3. **Current state**
4. **Important work completed**
5. **Decisions made**
6. **Important sources/files**
7. **Open questions**
8. **Important constraints**
9. **Recommended next actions**
10. **Files the next AI should read**

Use `(none)` when a section has nothing to record yet.

### Provenance (required discipline)

Clearly label items where relevant:

| Label | Meaning |
|-------|---------|
| **USER DECISION** | Explicit choice by the consultant or customer |
| **SOURCE-BACKED FINDING** | Supported by a named source file or meeting |
| **AI RECOMMENDATION** | Suggested by AI — not yet adopted or verified |

AI-generated material must **not** silently become authoritative source
evidence. When transferring work, preserve these distinctions.

### Example excerpt

```markdown
## Decisions made

- **USER DECISION:** Proceed with a phased discovery before architecture deep-dive.
- **SOURCE-BACKED FINDING:** CIO stated integration timeline is Q1 2027 (steering committee transcript, 2026-08-07).
- **AI RECOMMENDATION:** Consider a value-realization workshop after discovery — not yet agreed.
```

---

## Session and sign-off relationship (implementation)

These mechanisms exist for maintainers and local SkillFoundry control. They
are **not** the normal consultant vocabulary.

| Internal mechanism | Relationship to universal phrases |
|--------------------|-----------------------------------|
| Sign-in / resume | **Continue** may use this locally |
| Sign-off | **I'm done** uses this locally; **Do handoff** does **not** |
| `LATEST_HANDOFF.md` | Repository session handoff (maintainer/repo work) — separate from portable project handoffs |
| Project context | **Continue** uses this to find the active project |
| `.skillfoundry/project.json` | Immutable customer-project identity used to block cross-project state/handoff reuse |
| Project-state digest | Detects files changed since a local handoff; never contains customer content itself |

Explicit sign-in, sign-off, and related commands remain available for
backwards compatibility.

---

## Local commands (maintainers)

```bash
./scripts/work-continuity continue
./scripts/work-continuity handoff --objective "..." ...
./scripts/work-continuity done --objective "..." ...
```

Windows: `powershell -File scripts/work-continuity.ps1 ...`

---

## External configuration

- ChatGPT: `docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md`
- Microsoft 365 Copilot: `docs/external/COPILOT_M365_INSTRUCTIONS.md`
- GitHub Copilot: `.github/copilot-instructions.md`

All use the same three phrases and the same handoff schema.

---

## Questions or help

Contact **Karthikeyan Thirumaran** at **karthikeyan.thirumaran@autodesk.com**.

---

## Onboarding impact

Changes to this protocol, the handoff schema, or consultant-facing continuity
wording require an **onboarding-impact review** (`./scripts/onboarding-sync`).
