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
  `.cursor/skills/brand-presentation/`
  and `governance/reviews/PHASE-5B-3-CONNECTION-SLICE-02-BOOTSTRAP.md`.
  Managed checkout: exists, pinned, detached, clean, and unchanged,
  outside AI_Native_LC at the governed default path, at
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87`. Runtime and dependency
  plan: **approved as a planning record** (commit
  `1ec0e2156410718a9b8904b1c167bbf28bbd65a3`) — see
  `.cursor/skills/brand-presentation/RUNTIME_AND_DEPENDENCY_PLAN.md`
  and `governance/reviews/PHASE-5B-3-RUNTIME-DEPENDENCY-PREPARATION.md`.
  License and Python decision packet: **approved as an evidence and
  technical-decision record** (commit
  `1cd0ebcda112848b2db07299b4d5b71b365860df`) — see
  `.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`
  and
  `governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`.
  Python technical selection: **3.13 approved** for the pinned presentation
  environment (not 3.12 — already in source-only security-fix mode).
  **Operational range for repository tooling:** Python 3.13–3.14.x accepted
  (2026-08-09 Windows pilot — see ADR-0007). Python acquisition: **not
  authorized** — python.org installer remains proposed only. Proposed
  isolated-environment path: **approved as a convention only**, not
  created. Package-license status:
  `python-pptx`/matplotlib/numpy/Pillow/reportlab factually resolved, no
  factual blocker; `pymupdf` (dual AGPL-3.0/commercial) and `svglib`
  (LGPL-3.0-or-later) remain **open**, requiring Autodesk disposition.
  Internal-policy confirmation: open. Transitive dependencies: not
  resolved. Installation: **blocked and not authorized**. Runtime
  environment: not created. Direct dependencies: not installed. Upstream
  execution: not performed. Launcher: not created. PowerPoint generation:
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
  REG-003: Completed — nine intake report templates added under
  `skill-foundry-intake/templates/`. REG-007: Completed and merged into
  main (commit `5e7e43c2d918074981762eae632dff3c73d0a7bc`).
- **Next targeted activity:** Obtain and record the required Autodesk
  license dispositions for `pymupdf` (dual AGPL-3.0/commercial) and
  `svglib` (LGPL-3.0-or-later), confirm internal source-code policy
  compliance, and approve a Python 3.13 acquisition method, before
  authorizing environment creation or dependency installation. Nothing
  has been installed. No launcher or PowerPoint execution is approved
  yet. Restructuring remains not approved.
- **Later activity:** Add the thin launcher and run one small end-to-end
  presentation, once the runtime environment is reviewed and approved.
- **Last sign-off:** Not created yet
