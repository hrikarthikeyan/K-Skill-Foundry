# Project State

This file tracks the current, up-to-date status of the central repository.
Read this before doing any further work here.

- **Current Phase 5B-3 status:** Planning approved and internal
  source-reuse authorization confirmed.
- **Execution status:** Authorized for a separately governed decomposition
  task, but not yet started.
- **Approved components:** None
- **Active integrations:** None
- **Active intake candidates:** CursorTemplateDevelopment was inventoried on
  a separate branch and did not contain the authoritative Brand
  Presentation Agent. BrandPresentationAgent_01 has completed its own
  intake (provenance, inventory, static security/license/portability
  review, and an intake decision of "ready for decomposition review") on
  its own separate branch (`intake/brand-presentation-agent-5ed17a3b`),
  which predates current `main`'s engineering-restraint governance and has
  not been rebased or merged. Intake candidate status is unchanged
  (`intake_status: inventoried`, `promotion_status: not-approved`). The
  Phase 5B-3 governed decomposition plan building on that intake work is
  **approved**, and internal source-reuse for controlled Autodesk-internal
  decomposition and modification is now confirmed — see
  `skill-foundry-intake/decomposition/PHASE-5B-3-BRAND-PRESENTATION-AGENT-PLAN.md`
  and `governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`.
  **No decomposition execution has begun** and no component is promoted or
  production ready.
- **Known limitation:** ChatGPT automated upstream monitoring is not active
- **Current governance status:** System-wide YAGNI and Ponytail engineering
  governance accepted and active.
- **Canonical policy:** ENGINEERING_RESTRAINT.md
- **Current implementation status:** REG-002 approved and merged into main
  (commit `bd57ece02500e998833fe62154db6dbe7aae038e`); self-test
  strengthened from 13 to 19 checks. No mass refactoring performed.
  REG-003 remains unimplemented and deferred until there is a current
  need. REG-007 (session_manager.py branch-metadata defect) remains
  proposed and unimplemented.
- **Next targeted activity:** Create a dedicated Phase 5B-3 execution
  branch and perform the first minimal decomposition slice under
  `ENGINEERING_RESTRAINT.md`, as its own separately authorized governed
  step. Whether to formally propose and accept a new ADR equivalent to the
  intake branch's unaccepted `ADR-0005` remains a separate, non-blocking
  open question — no new ADR was created or accepted as part of this
  authorization.
- **Later activity:** Begin Phase 5B-3 execution per the approved plan's
  sequencing, once the execution branch is created.
- **Last sign-off:** Not created yet
