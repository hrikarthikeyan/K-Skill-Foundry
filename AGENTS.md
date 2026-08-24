# AGENTS.md — Shared Instructions for AI Coding Tools

This file is for Cursor, GitHub Copilot, ChatGPT-assisted coding workflows,
and any other AI development tool working in this repository. Follow these
rules in every session.

## Before doing anything

- Read `START_HERE.md` first.
- Read `PROJECT_STATUS.md` before beginning work.
- Read `CURRENT_SESSION.md` and `LATEST_HANDOFF.md` to see who is working
  and what was last completed.
- Read **`docs/PLATFORM_CONTEXT.md`** — rolling maintainer summary so new
  agents inherit prior platform work (see `.cursor/rules/new-agent-onboarding.mdc`).
- Read `TRACKED_REPOSITORIES.md` when working with upstream sources.
- Follow `SESSION_PROTOCOL.md` for how to sign in, check status, and sign
  off.

## New agent onboarding

Every new Cursor agent or chat must follow `.cursor/rules/new-agent-onboarding.mdc`
before substantive work. On **Do handoff** or **I'm done** after platform work,
update `docs/PLATFORM_CONTEXT.md` with material changes and open issues.


## Guided consulting interaction

For consultant-facing work, follow
`skill-foundry-central/contracts/GUIDED_CONSULTING_INTERACTION.md`.
Use **GUIDED** mode for open/situation-based requests, **DIRECT** mode for
sufficiently specified work, and **EXPLORE** mode only for explicit inventory
requests. Read existing project context before asking the consultant to repeat
it. Recommend one outcome-led path; do not dump capability or skill inventories
for normal consulting requests.

## Python platform work

- Workspace: **`SkillFoundry-Python.code-workspace`**
- Guide: **`scripts/README.md`**
- Rule: `.cursor/rules/python-platform-work.mdc`

## Engineering restraint

- `ENGINEERING_RESTRAINT.md` is the mandatory, canonical engineering-restraint
  policy (YAGNI and Ponytail) for every tool listed above. Follow its
  decision ladder before writing or changing code, and avoid unrelated
  refactoring, speculative abstractions, and new dependencies unless that
  policy's criteria are met.

## Session continuity

- Follow **`docs/AI_WORK_CONTINUITY.md`** for **Continue**, **Do handoff**, and
  **I'm done** (universal across Cursor, Claude Code, ChatGPT, and Copilot).
- Use `./scripts/work-continuity` for those phrases; use `./scripts/sign-in`,
  `./scripts/session-status`, and `./scripts/sign-off` for explicit maintainer
  session control (backwards compatible).
- Do not start a second active session while another tool owns one — see
  `CURRENT_SESSION.md`.
- Do not take over another tool's session without the project owner's
  explicit approval.
- Sign-off only prepares a handoff locally; it never automatically commits
  or pushes. Publishing a handoff to Git always requires explicit owner
  approval first.

## Repository structure rules

- This workspace is **one Git repository**.
- Never initialize a nested Git repository.
- Never add a nested `.git` directory anywhere inside this workspace.
- Never place raw upstream content directly in `skill-foundry-central`.

## Working with upstream sources

- External repositories (see `TRACKED_REPOSITORIES.md`) are **read-only
  sources**. Never modify them.
- All external content must enter through `skill-foundry-intake`, and go
  through inspection, decomposition, normalization, testing, and human
  approval before anything is promoted.
- Never execute unknown external scripts before inspection.
- Upstream latest does not mean centrally approved.

## Safety rules

- Never introduce credentials, access tokens, or personal absolute computer
  paths into any file.
- Never claim that a test passed unless it was actually run and you
  observed the result.
- **Deliverable content (admin):** never add **`karthikeyan.thirumaran@autodesk.com`**
  to customer-facing deliverables — see
  **`skill-foundry-central/policies/DELIVERABLE_CONTENT_POLICY.md`**.

## Available skills

Skills for this repository live under `.cursor/skills/<name>/SKILL.md`,
following Cursor's native project-skill convention (Cursor discovers them
there automatically; this section exists for other agents that do not). See
`.cursor/skills/README.md` for the full index.

When a consultant asks what skills or capabilities are available, what is
installed, what they can use, or what this environment can do, read and follow
`.cursor/rules/capability-discovery.mdc` before answering. Do not answer using
the number of folders under `.cursor/skills` unless the user explicitly asks
for the technical implementation or package inventory.

The packages below are the **implementation inventory** (execution routing for
maintainers), not the consultant-facing capability catalogue:

- Brand Presentation (`brand-presentation`) — PowerPoint generation. When a
  user asks to create a PowerPoint, generate an Autodesk-branded
  presentation, convert content into slides, create an editable PPTX,
  revise a generated presentation, or validate a presentation, read and
  follow `.cursor/skills/brand-presentation/SKILL.md`.
- AI-Native Lead Consultant (`ai-native-lead-consultant`) — customer
  transformation, discovery, architecture, value, and consulting-continuity
  work. When a user asks for customer research, discovery, workshop or
  meeting analysis, transformation strategy, solution architecture,
  opportunity shaping, value definition, delivery leadership, executive
  narratives, or roadmaps, read and follow
  `.cursor/skills/ai-native-lead-consultant/SKILL.md`.
  See `docs/AI_NATIVE_LEAD_CONSULTANT_ONBOARDING.md` for how this fits with
  the rest of SkillFoundry.
- Customer Context Intelligence (`customer-context-intelligence`) — evidence-led
  customer context, progressive research, discovery validation, current-state
  assessment, opportunity reframing, and scope correction. When evidence quality,
  contradictions, or opportunity hypothesis validation matter more than solution
  design, read and follow `.cursor/skills/customer-context-intelligence/SKILL.md`.
- Architecture Diagramming (`architecture-diagramming`) — governed editable Draw.io
  business/data architecture, ArchiMate, UML, and approved pattern diagrams, plus
  review of existing diagrams against standards. Use it when the user asks for a
  diagram artifact or a diagram review; architecture reasoning without an artifact
  remains with AI-Native Lead Consultant.
- Process Mapping (`process-mapping`) — governed editable BPMN 2.0 process maps for
  workflows, handoffs, decisions, pools/lanes, and Level 1/Level 2 process views.
- Document Export (`document-export`) — converts Markdown content into an
  Autodesk-branded, editable Word (.docx) document via Pandoc. Independent of
  the Brand Presentation PowerPoint pipeline. DOCX only; no PDF or PPTX yet.

## Working practices

- Record important architectural decisions (see
  `skill-foundry-central/decisions/`).
- Explain changes in simple language for the project owner — they are not
  a developer.

## Questions or help

For SkillFoundry questions, contact **karthikeyan.thirumaran@autodesk.com** —
see **`docs/CONTACT.md`**.

**Consultant-facing rule:** SkillFoundry is one holistic system. Do not present
advisory work and presentations as separate products or skill packages.
