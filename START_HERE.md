# AI_Native_LC - Start Here

## Current state

- Repository foundation: Complete
- Autodesk Git connection: Complete
- Upstream repositories registered: Four (ta-marketplace, skills, CursorTemplateDevelopment, BrandPresentationAgent_01 — see TRACKED_REPOSITORIES.md)
- Upstream content imported: No
- Approved central components: None
- Automated ChatGPT monitoring: Not active
- Cross-tool session workflow: Complete after Phase 4
- Active session: None
- Latest handoff: None yet
- Current phase: Authoritative Brand Presentation Agent source identified
- Current governance status: System-wide YAGNI and Ponytail engineering
  governance accepted and active (ADR-0006)
- Current implementation state: No mass refactoring performed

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

Improve the session-manager self-test under REG-002 through a separate,
minimal, evidence-based change. Begin Phase 5B-3 only after that targeted
change is reviewed and completed.
