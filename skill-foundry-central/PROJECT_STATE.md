# Project State

This file tracks the current, up-to-date status of the central repository.
Read this before doing any further work here.

- **Current PowerPoint direction:** Connection-first whole-engine
  integration approved (2026-08-05) — see
  `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md`.
- **Previous decomposition direction:** Superseded before execution —
  preserved as historical evidence, not deleted.
- **Current implementation status:** Connection Slice 01 **approved**
  (commit `9c3439cfddb2e7e47f5ee836246c5b1b1a323dcf`). Connection Slice 02
  **approved** (commit `03828a09ee530f452d432b52901ef6148848044c`) — see
  `skill-foundry-central/integrations/brand-presentation-agent/`
  and `governance/reviews/PHASE-5B-3-CONNECTION-SLICE-02-BOOTSTRAP.md`.
  Managed checkout: created outside AI_Native_LC at the governed default
  path, READY per preflight, pinned at
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87`, confirmed clean and
  unchanged. Runtime and dependency review: **completed, awaiting
  approval** — see
  `skill-foundry-central/integrations/brand-presentation-agent/RUNTIME_AND_DEPENDENCY_PLAN.md`
  and `governance/reviews/PHASE-5B-3-RUNTIME-DEPENDENCY-PREPARATION.md`.
  Dependencies: not installed. Virtual environment: not created. Upstream
  execution: not performed. Launcher: not created. PowerPoint execution:
  not performed.
- **Approved upstream source:** BrandPresentationAgent_01 at
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87`.
- **Candidate status:** Inventoried.
- **Promotion status:** Not approved.
- **Production integration:** None.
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
  Phase 5B-3 decomposition plan built on that intake work is now
  **superseded before execution** — see
  `skill-foundry-intake/decomposition/PHASE-5B-3-BRAND-PRESENTATION-AGENT-PLAN.md`
  (preserved as historical evidence) and
  `governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`. The
  project owner **approved connection-first whole-engine integration**
  instead — see
  `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
  and `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md`.
  Implementation has not started. The internal source-reuse authorization
  remains valid for this new direction. **No decomposition execution
  occurred and none remains** —
  one attempted execution slice was stopped before commit or push and
  fully removed, along with its temporary upstream clone and abandoned
  branch. No component is promoted or production ready.
- **Known limitation:** ChatGPT automated upstream monitoring is not active
- **Current governance status:** System-wide YAGNI and Ponytail engineering
  governance accepted and active. A permanent connection-first-versus-
  restructuring decision gate now applies to every future new skill or
  integration (`ENGINEERING_RESTRAINT.md`, `CLAUDE.md`).
- **Canonical policy:** ENGINEERING_RESTRAINT.md
- **Current implementation status:** REG-002 approved and merged into main
  (commit `bd57ece02500e998833fe62154db6dbe7aae038e`); self-test
  strengthened from 13 to 19 checks. No mass refactoring performed.
  REG-003: Unimplemented. REG-007: Unimplemented.
- **Next targeted activity:** Review and approve the runtime and
  dependency plan (recommended Python 3.12/3.13, proposed isolated-
  environment path, proposed install commands, and flagged license
  questions — most notably `pymupdf`'s dual AGPL-3.0/commercial license)
  before authorizing environment creation or dependency installation.
  Nothing has been installed. No launcher or PowerPoint execution is
  approved yet. Restructuring remains not approved.
- **Later activity:** Add the thin launcher and run one small end-to-end
  presentation, once the runtime environment is reviewed and approved.
- **Last sign-off:** Not created yet
