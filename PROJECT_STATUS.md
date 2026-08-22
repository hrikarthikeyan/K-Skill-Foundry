# AI_Native_LC Project Status

Last updated: 2026-08-22 15:25 CEST
Current phase: Connection Slice 02 (managed-checkout bootstrap) approved
and active on main
Repository health: Healthy — single Git repository, connected to Autodesk Git
Current branch: main
Authoritative remote: https://git.autodesk.com/thirumk/AI_Native_LC.git
Active session: See CURRENT_SESSION.md for live status
Latest handoff: See LATEST_HANDOFF.md for the most recent completed session

Windows and Python 3.14 (accepted 2026-08-09): Real-machine Windows 11
pilot complete. PowerShell session wrappers added. Repository tooling runs on
Python 3.13–3.14.x. The pinned Brand Presentation stack still requires
Python 3.13 on Windows/macOS because `pymupdf==1.28.0` has no cp314 wheel
there. See ADR-0007 and
`governance/reviews/WINDOWS-PILOT-AND-PYTHON-3-14-OPERATIONAL-DECISION.md`.
Phase 5B-3 Python 3.13 technical selection for the presentation environment
is unchanged.

Current governance status: System-wide YAGNI and Ponytail engineering
governance accepted and active. A permanent connection-first-versus-
restructuring decision gate is now part of `ENGINEERING_RESTRAINT.md` and
`CLAUDE.md` for every future new skill or integration.
Canonical policy: ENGINEERING_RESTRAINT.md
Current implementation status: REG-002 approved and merged into main
(commit `bd57ece02500e998833fe62154db6dbe7aae038e`); self-test strengthened
from 13 to 19 checks. No mass refactoring performed. REG-003: Completed —
nine intake report templates added under `skill-foundry-intake/templates/`.
REG-007: Completed and merged into main (commit
`5e7e43c2d918074981762eae632dff3c73d0a7bc`); self-test now has a dedicated
branch-refresh regression case.
Current PowerPoint direction: Connection-first whole-engine integration
approved — see
`skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
and `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md` (both
approved 2026-08-05).
Connection Slice 01: **Approved** — source lock, managed-checkout rules,
and environment preflight (commit
`9c3439cfddb2e7e47f5ee836246c5b1b1a323dcf`).
Connection Slice 02: **Approved** — managed-checkout bootstrap (commit
`03828a09ee530f452d432b52901ef6148848044c`) — see
`.cursor/skills/brand-presentation/` and
`governance/reviews/PHASE-5B-3-CONNECTION-SLICE-02-BOOTSTRAP.md`.
Managed checkout: Exists, pinned, detached, clean, and unchanged, outside
AI_Native_LC at the governed default path. Pinned commit: `5ed17a3bde60dab4700aa1051f7724cd14abfb87`.
Runtime and dependency plan: Approved as a planning record (commit
`1ec0e2156410718a9b8904b1c167bbf28bbd65a3`) — see
`.cursor/skills/brand-presentation/RUNTIME_AND_DEPENDENCY_PLAN.md`
and `governance/reviews/PHASE-5B-3-RUNTIME-DEPENDENCY-PREPARATION.md`.
License and Python decision packet: **Approved as an evidence and
technical-decision record** (commit
`1cd0ebcda112848b2db07299b4d5b71b365860df`) — see
`.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`
and `governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`.
Python technical selection: **Python 3.13 approved** (not 3.12 — already
in source-only security-fix mode; both equally compatible with all 7
packages). Python acquisition: **Not authorized** — python.org installer
is the project owner's stated preferred candidate (recorded 2026-08-16 in
`.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`), but
no acquisition method is Autodesk-approved by anything in this
repository; internal policy confirmation remains a separate, outstanding
item. Proposed isolated-environment path:
**Approved as a convention only**
(`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`) — not
created. Direct package evidence: Factually documented (`python-pptx`,
matplotlib, numpy [BSD-3-Clause], Pillow [MIT-CMU], and reportlab have no
factual blocker; `pymupdf` [dual AGPL-3.0/commercial] and `svglib`
[LGPL-3.0-or-later] remain **open**, requiring Autodesk disposition).
Internal-policy confirmation: Open. Transitive dependencies: Not
resolved.

**Correction (2026-08-16, see ADR-0008):** this record previously stated
"Installation: Blocked. Environment: Not created. Dependencies: Not
installed. PowerPoint generation: Not performed." That was **factually
wrong**. An environment matching the approved path convention already
existed (created 2026-08-05) with all 7 pinned packages installed,
including `pymupdf` and `svglib` — the two packages this same record lists
as having an open legal disposition. It had also been used to render real
onboarding-deck output. That environment has been **quarantined** (renamed,
not deleted) pending the license disposition below — see
`skill-foundry-central/decisions/ADR-0008-quarantine-brand-presentation-environment-license-gap.md`.
No new legal or installation approval has been granted by this correction.
Upstream execution beyond the onboarding-deck pipeline: Not performed.
Launcher: Not created.
Approved upstream source: BrandPresentationAgent_01 at
`5ed17a3bde60dab4700aa1051f7724cd14abfb87`.
Previous decomposition direction: Superseded before execution — see
`skill-foundry-intake/decomposition/PHASE-5B-3-BRAND-PRESENTATION-AGENT-PLAN.md`
(preserved as historical evidence, not deleted).
Candidate status: Inventoried. Promotion status: Not approved. Production
integration: None.
Next governed action: Obtain and record the required Autodesk
package-license dispositions (`pymupdf`, `svglib`) and internal-policy
confirmation, and approve a Python 3.13 acquisition method, before
restoring the quarantined environment or authorizing any new environment
or dependency installation. Restructuring remains not approved. REG-003
and REG-007 are completed (see above).

## Completed

- Governed workspace created
- Nested repositories safely consolidated
- Parent repository connected to Autodesk Git
- Repository-local Autodesk email configured
- Four upstream repositories registered
- Cross-tool sign-in and sign-off workflow created
- Session-continuity bug fixes verified during the CursorTemplateDevelopment
  intake and brought into main
- Authoritative Brand Presentation Agent source (BrandPresentationAgent_01)
  identified
- System-wide engineering-restraint (YAGNI and Ponytail) policy accepted
  (ADR-0006) and made mandatory and active across AI_Native_LC
- CursorTemplateDevelopment Wave 2 (2026-08-16): architecture diagram review
  added to the `architecture-diagramming` skill (`review/` subfolder),
  adapted from upstream `review/review-architecture-diagram/` (upstream
  HEAD unchanged since Wave 1, commit `1ee6bf3105e76c420d015108652a3a77ddb26ac4`).
  Brand compliance review and BPMN process-map review remain deferred — see
  `.cursor/skills/architecture-diagramming/references/source-provenance.md`.

## Tracked upstream repositories

- ta-marketplace — https://git.autodesk.com/consulting/ta-marketplace
- skills — https://git.autodesk.com/westere/skills
- CursorTemplateDevelopment — https://git.autodesk.com/isaace/CursorTemplateDevelopment
- BrandPresentationAgent_01 — https://git.autodesk.com/consulting/BrandPresentationAgent_01.git

## Approved central components

None.

## Active integrations

None.

## Active intake candidates

The CursorTemplateDevelopment intake remains on its own separate review
branch (`intake/cursor-template-development-809884ef`) and has not been
merged into `main`. It was found not to contain the authoritative Brand
Presentation Agent.

The BrandPresentationAgent_01 intake remains on its own separate review
branch (`intake/brand-presentation-agent-5ed17a3b`) and has not been
merged into `main`. That branch completed source provenance, repository
inventory, static security/license/portability review, and a recorded
intake decision ("ready for decomposition review"). That branch predates
current `main`'s system-wide engineering-restraint governance (ADR-0006)
and has not been rebased.

The Phase 5B-3 decomposition plan built on that intake work is now
**superseded before execution** — see
`skill-foundry-intake/decomposition/PHASE-5B-3-BRAND-PRESENTATION-AGENT-PLAN.md`
(preserved as historical evidence) and
`governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`. The
project owner **approved connection-first whole-engine integration**
instead (2026-08-05) — see
`skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
and `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md`.
Implementation has not started. The internal source-reuse authorization
remains valid for this new direction.
**No decomposition execution occurred and none remains**: one attempted
execution slice (story contract) was stopped before commit or push, and
its files, the temporary upstream clone, and its abandoned branch were
all removed. No BrandPresentationAgent_01 source file is stored in this
repository. No merge of either the intake branch or any planning branch
into `main` has occurred. The intake candidate's own status is unchanged
(`intake_status: inventoried`, `promotion_status: not-approved`, on
`intake/brand-presentation-agent-5ed17a3b`).

No presentation component is approved or production ready.

## Known limitations

ChatGPT automated repository monitoring is not currently active because the required repository connector is unavailable in the workspace.

## Next action

The package-license and Python-runtime decision packet is **approved as
an evidence and technical-decision record**, and **Python 3.13 is
approved as the technical runtime selection** — see
`.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`.
Python acquisition, environment creation, and dependency installation
remain blocked and not authorized. Next governed action: obtain the
appropriate Autodesk dispositions for `pymupdf` (dual
AGPL-3.0/commercial) and `svglib` (LGPL-3.0-or-later), confirm internal
source-code policy compliance, and approve a Python 3.13 acquisition
method, before authorizing environment creation. No launcher or
PowerPoint execution is approved yet. REG-003 and REG-007 are completed; see the engineering restraint
register.

## Questions or help

For SkillFoundry questions, contact **Karthikeyan Thirumaran** at
**karthikeyan.thirumaran@autodesk.com** — see **`docs/CONTACT.md`**.
