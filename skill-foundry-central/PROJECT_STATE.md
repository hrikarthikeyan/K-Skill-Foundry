# Project State

This file tracks the current, up-to-date status of the central repository.
Read this before doing any further work here.

- **Current phase:** Phase 5B-3 decomposition plan approved; execution not
  authorized
- **Approved components:** None
- **Active integrations:** None
- **Active intake candidates:** CursorTemplateDevelopment was inventoried on
  a separate branch and did not contain the authoritative Brand
  Presentation Agent. BrandPresentationAgent_01 has completed its own
  intake (provenance, inventory, static security/license/portability
  review, and an intake decision of "ready for decomposition review") on
  its own separate branch (`intake/brand-presentation-agent-5ed17a3b`),
  which predates current `main`'s engineering-restraint governance and has
  not been rebased or merged. The Phase 5B-3 governed decomposition plan
  building on that intake work is **approved** — see
  `skill-foundry-intake/decomposition/PHASE-5B-3-BRAND-PRESENTATION-AGENT-PLAN.md`
  and `governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`.
  Approval covers the plan only: **no decomposition execution has begun**
  and no component is promoted. Execution remains blocked until
  BrandPresentationAgent_01's license/rights status is resolved.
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
- **Next targeted activity:** Resolve BrandPresentationAgent_01's
  license/rights status; separately, decide whether to formally propose
  and accept a new ADR equivalent to the intake branch's unaccepted
  `ADR-0005`. Each is its own separately authorized governed step.
- **Later activity:** Once those gates are resolved and a human explicitly
  authorizes it, open a new decomposition-execution branch from `main` and
  begin Phase 5B-3 execution per the approved plan's sequencing.
- **Last sign-off:** Not created yet
