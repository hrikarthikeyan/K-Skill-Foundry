# AI_Native_LC - Start Here

## Current state

- Repository foundation: Complete
- Autodesk Git connection: Complete
- Upstream repositories registered: Four (ta-marketplace, skills, CursorTemplateDevelopment, BrandPresentationAgent_01 — see TRACKED_REPOSITORIES.md)
- Upstream content imported: No
- Approved central components: None
- Automated ChatGPT monitoring: Not active
- Cross-tool session workflow: Complete after Phase 4
- Active session: See CURRENT_SESSION.md for live status
- Latest handoff: See LATEST_HANDOFF.md for the most recent completed session
- Current phase: Current Phase 5B-3 status: Planning approved and internal
  source-reuse authorization confirmed. Execution status: Authorized for a
  separately governed decomposition task, but not yet started.
- Current governance status: System-wide YAGNI and Ponytail engineering
  governance accepted and active (ADR-0006)
- Current implementation state: REG-002 approved and merged into main.
  No mass refactoring performed.

## Important files

- ENGINEERING_RESTRAINT.md - mandatory YAGNI and Ponytail engineering-restraint policy for all code changes
- governance/SYSTEM_WIDE_ENGINEERING_AUDIT.md - full-system audit against that policy
- governance/ENGINEERING_RESTRAINT_REGISTER.md - tracked findings from the audit
- CURRENT_SESSION.md - who is currently working and on what
- LATEST_HANDOFF.md - what the previous tool completed
- SESSION_PROTOCOL.md - how to sign in and sign off
- sessions/SESSION_LOG.md - historical session index
- TRACKED_REPOSITORIES.md - repositories being followed
- PROJECT_STATUS.md - current overall project state
- WORKSPACE.md - explanation of the repository model
- CLAUDE.md - operating rules for Claude Code
- AGENTS.md - shared instructions for Cursor and other AI coding tools
- skill-foundry-central/PROJECT_STATE.md - state of approved central components
- tracked-repos/repositories.yaml - machine-readable source registry
- tracked-repos/current-state.yaml - latest observed upstream state
- Latest session handoff - see LATEST_HANDOFF.md

## Critical rule

Never place raw upstream repository content directly into skill-foundry-central.

All code changes must follow ENGINEERING_RESTRAINT.md — build the smallest
justified solution, avoid unrelated refactoring, and never weaken security,
rights, or provenance protections.

## Next planned activity

Next action: Create a dedicated Phase 5B-3 execution branch and perform
the first minimal decomposition slice under `ENGINEERING_RESTRAINT.md`, as
its own separately authorized governed step — see
`skill-foundry-intake/decomposition/PHASE-5B-3-BRAND-PRESENTATION-AGENT-PLAN.md`
and `governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`.
REG-003 and REG-007 remain unimplemented.
