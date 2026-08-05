# Connection-First Decision Record — BrandPresentationAgent_01 (Phase 5B-3)

## Review outcome

**Approved.**

- **Approval date:** 2026-08-05
- **Approved by:** AI_Native_LC project owner
- **Selected approach:** Connection-first whole-engine integration.
- **Restructuring status:** Not approved.
- **Implementation status:** Not started.
- **Approved source:** https://git.autodesk.com/consulting/BrandPresentationAgent_01.git
- **Approved source commit:** `5ed17a3bde60dab4700aa1051f7724cd14abfb87`

This approval covers the plan only. Implementation requires a separate
governed branch and task. This approval does not authorize restructuring.
This approval does not approve production promotion. This approval does
not approve public or external distribution. The permanent
connection-versus-restructuring gate (`ENGINEERING_RESTRAINT.md`,
`CLAUDE.md`) applies to any later scope change. A governed decision now
exists for this PowerPoint integration, so Claude Code should not
repeatedly ask the same architectural question for this candidate unless
new evidence materially changes the situation.

**What could reopen the restructuring question:** any of the demonstrated
reasons already listed in `ENGINEERING_RESTRAINT.md`'s "Refactoring
rules" (e.g. a verified defect, a portability defect, a security or
rights risk, a confirmed current requirement for independent reuse of one
piece) — not a preference for a cleaner architecture on its own.

## Original decision reasoning

- **Current requirement:** Allow Autodesk colleagues and supported AI
  tools to create native, editable, Autodesk-branded PowerPoint
  presentations by invoking the existing BrandPresentationAgent_01
  workflow.

- **Connection-first option:** Connect to the complete existing
  BrandPresentationAgent_01 workflow via a pinned source lock, a managed
  checkout, an environment preflight, and a thin launcher — invoking the
  existing narrative/design/asset/rendering/QA pipeline as a whole,
  without duplicating its implementation. Full detail:
  `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`.

- **Restructuring option:** Decompose the workflow into separate central
  components (story contract, design contract, renderer, chart/diagram
  tools, brand pack, DAM adapter, QA, tool adapters), each independently
  normalized, tested, and promoted — the approach previously approved in
  `skill-foundry-intake/decomposition/PHASE-5B-3-BRAND-PRESENTATION-AGENT-PLAN.md`
  (now superseded before execution).

- **Benefits and risks:**
  - Connection-first: faster to a working presentation; less new code,
    fewer new tests, lower regression risk; keeps the upstream system's
    already-working internal coherence intact. Risk: less independent
    reuse of individual pieces (e.g. the story contract alone) if that is
    ever needed later.
  - Restructuring: cleaner long-term separation of generic vs.
    Autodesk-specific logic, independently reusable components. Risk:
    materially larger scope, new schemas/validators for parts that had no
    formal ones upstream (demonstrated directly by the cancelled Slice 01,
    which would have introduced a new schema and validator not present in
    the working upstream system), more surface area for defects, no
    demonstrated current consumer needs the pieces separately yet.

- **Token estimates** (rough planning ranges, not billing or usage
  guarantees):
  - Connection-first: ~265,000–585,000 Claude Code Sonnet High-effort
    tokens.
  - Restructuring: ~700,000–1,500,000+ Claude Code Sonnet High-effort
    tokens.

- **Focused-session estimates:**
  - Connection-first: ~6–10 focused sessions.
  - Restructuring: ~12–22 focused sessions.

- **Project-owner decision:** Connection-first whole-engine integration.

- **Reason for the decision:** BrandPresentationAgent_01 already
  functions as a complete, coherent presentation system. No current
  consumer requires its pieces independently. Restructuring now would add
  cost, code, and risk without a demonstrated current need — restructuring
  under `ENGINEERING_RESTRAINT.md` requires demonstrated evidence, which
  does not yet exist here.

- **Status of the cancelled Slice 01:** Stopped before any commit or
  push. All uncommitted files, the temporary upstream clone, and the
  abandoned branch (`decompose/phase-5b-3-slice-01-story-contract`) were
  removed. No extracted component or execution result was retained. No
  candidate or intake branch was changed.

- **Implementation status:** Not started. This record is planning and
  governance only.

- **Next approval required:** Review and approval of
  `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
  before any integration implementation branch is created.

## Relationship to existing governance

No new ADR was created for this decision — see
`governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`'s
"Remaining gates" section, which already recorded that the existing
Accepted `ADR-0004` plus the intake branch's own `INTAKE_DECISION.md`
support the presentation-engine work without needing a new or accepted
ADR. That reasoning is unaffected by this decision: connection-first does
not change the architecture-decision basis, only the near-term execution
approach.

This decision is recorded here, and in the permanent
"Connection-first versus restructuring decision gate" now added to
`ENGINEERING_RESTRAINT.md` and `CLAUDE.md`, so this exact question is not
asked again for this candidate unless the current requirement changes.
