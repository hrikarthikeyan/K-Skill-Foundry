# Claude Code Workspace Rules — Skill Foundry

These rules are persistent and apply to every Claude Code session working in this
folder. They exist to protect the integrity of the central component library and
to keep work safe, traceable, and understandable for a non-developer project owner.

## Start here

- Read `START_HERE.md` first.
- Read `PROJECT_STATUS.md` before beginning work.
- Read `CURRENT_SESSION.md` and `LATEST_HANDOFF.md` after `START_HERE.md`.
- Read `docs/PLATFORM_CONTEXT.md` for rolling maintainer context (new agents —
  see `.cursor/rules/new-agent-onboarding.mdc`).
- Read `TRACKED_REPOSITORIES.md` when dealing with upstream repositories.


## Guided consulting interaction

For consultant-facing work, follow
`skill-foundry-central/contracts/GUIDED_CONSULTING_INTERACTION.md`.
Use **GUIDED** mode for open/situation-based requests, **DIRECT** mode for
sufficiently specified work, and **EXPLORE** mode only for explicit inventory
requests. Read existing project context before asking the consultant to repeat
it. Recommend one outcome-led path; do not dump capability or skill inventories
for normal consulting requests.

## Python platform work

- Workspace: `SkillFoundry-Python.code-workspace`
- Guide: `scripts/README.md`
- Rule: `.cursor/rules/python-platform-work.mdc`

## Engineering restraint

- Follow `ENGINEERING_RESTRAINT.md` for all code creation, modification,
  refactoring, integration, testing, and promotion. It is mandatory, not
  optional guidance.
- Work through its decision ladder before writing or changing code, and
  avoid unrelated refactoring, speculative abstractions, and new
  dependencies unless that policy's criteria are met.

## Connection-first decision (mandatory before new skills or integrations)

For every new skill or integration, before writing an implementation plan or
code:

1. Inspect enough of the existing capability to determine whether it already
   works as a complete unit.
2. Present: connection-first; restructure/decompose; recommendation;
   benefits and risks; a rough Claude Code Sonnet High-effort token
   estimate; a focused-session estimate; deliverables and deferrals for
   each option.
3. Ask the project owner to approve an approach.
4. Do not restructure until the owner explicitly approves restructuring.
5. Follow `ENGINEERING_RESTRAINT.md`'s "Connection-first versus
   restructuring decision gate" as the canonical authority.
6. Do not ask again when a governed decision has already been recorded and
   remains applicable.

## Session continuity

- Follow **`docs/AI_WORK_CONTINUITY.md`** for universal consultant phrases:
  **Continue**, **Do handoff**, and **I'm done** (same behavior as Cursor,
  ChatGPT, Microsoft 365 Copilot, and GitHub Copilot).
- **Continue** — `./scripts/work-continuity continue` (may resume project
  context; read latest portable handoff in `Working/handoffs/`).
- **Do handoff** — `./scripts/work-continuity handoff ...` — portable handoff
  only; **must not** sign off.
- **I'm done** — `./scripts/work-continuity done ...` — final portable handoff
  plus existing sign-off when a local session is active.
- Maintainer detail: `SESSION_PROTOCOL.md`, `./scripts/sign-in`,
  `./scripts/sign-off`, `./scripts/session-status` (backwards compatible).
- Do not create a second active session while another tool owns one — see
  `CURRENT_SESSION.md`.
- Do not take over another tool's session without the project owner's
  explicit approval.
- Sign-off prepares a handoff on this machine only. It does not
  automatically commit or push — publishing the handoff always requires
  explicit owner approval first.

## Structure

- As of Phase 2, this entire `SkillFoundry` folder is **one single Git
  repository**, named `AI_Native_LC`. Its authoritative remote is:
  `https://git.autodesk.com/thirumk/AI_Native_LC.git` (remote name: `origin`).
- Inside that one repository there are two **governed folders**, not
  separate Git repositories:
  - `skill-foundry-intake` — receiving, inspection, and preparation area.
  - `skill-foundry-central` — approved, stable component library.
- **Never initialize another Git repository inside this repository.**
  **Never add a nested `.git` directory** anywhere under `SkillFoundry`
  (this includes inside `skill-foundry-intake` or `skill-foundry-central`).
  A nested `.git` directory breaks the single-repository model and was
  specifically removed during the Phase 2 migration.

## Intake rules

- External files (ZIP files, downloaded repositories, pasted code, etc.) enter
  the workspace **only** through `skill-foundry-intake/inbox`.
- **Never copy a raw candidate repository directly into
  `skill-foundry-central`.** Candidates must go through the full intake
  lifecycle (inspect, decompose, normalize, test, approve) before any part
  of them is promoted.
- Never modify an upstream mirror once it has been placed in
  `skill-foundry-intake/upstream-mirrors`. Mirrors are a preserved, read-only
  record of what was originally received.
- Always preserve the original repository URL, owner, license, version, and
  commit hash for anything brought into the workspace.
- Decompose every candidate into its component parts before it can be
  considered for promotion: instructions, knowledge, tools, assets, adapters,
  tests, and dependencies.

## Promotion rules

- Only fully approved, tested, and normalized components may be promoted into
  `skill-foundry-central`.
- Promotion is not automatic. A human must approve promotion.
- Never claim that a test passed unless it was actually run and you observed
  the result. If a test was not run, say so plainly.

## Safety rules

- Do not introduce secrets, personal access tokens, hardcoded credentials, or
  personal absolute computer paths into any file that will be committed.
- Do not use symbolic links anywhere in this workspace.
- Do not install software, packages, or dependencies unless explicitly asked.
- Do not connect to GitHub, GitLab, or any remote Git host, and do not create
  remote repositories, unless explicitly asked.
- **Deliverable content (admin):** never add **`karthikeyan.thirumaran@autodesk.com`**
  to customer-facing deliverables — see
  **`skill-foundry-central/policies/DELIVERABLE_CONTENT_POLICY.md`**.

## Available skills

Skills for this repository live under `.cursor/skills/<name>/SKILL.md`,
following Cursor's native project-skill convention (Cursor discovers them
there automatically; this section exists for tools, like Claude Code, that
do not). See `.cursor/skills/README.md` for the full index.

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

- Before changing any file, identify which repository (`intake` or `central`)
  is being changed, and confirm the change belongs there.
- Keep `skill-foundry-central` reproducible: anything in it should be
  explainable in terms of where it came from and how it was validated.
- Record important architectural or governance decisions in
  `skill-foundry-central/decisions/`.
- Before continuing any work on `skill-foundry-central`, read
  `skill-foundry-central/PROJECT_STATE.md` and the latest session handoff in
  `skill-foundry-central/sessions/`.
- Use simple, plain-language explanations. The project owner is not a
  developer, so avoid unexplained jargon and clearly state what changed and
  why.

## Questions or help

For SkillFoundry questions, contact **karthikeyan.thirumaran@autodesk.com** —
see **`docs/CONTACT.md`**.

**Consultant-facing rule:** SkillFoundry is one holistic system. Do not present
advisory work and presentations as separate products or skill packages.
