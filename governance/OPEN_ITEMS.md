# SkillFoundry Open Items Register

Status date: 2026-08-23
Authority: governed project backlog for unresolved SkillFoundry work
Source basis: recent SkillFoundry project-chat review plus live SharePoint/OneDrive recheck

This register exists so important decisions and unfinished work do not remain only in ChatGPT, Copilot, or other transient conversation history. An item is closed only when the stated closure evidence exists in the governed workspace. Conversation text alone is not closure evidence.

## Baseline now established

- SkillFoundry platform baseline: 0.7.5 / pilot after application of the Context Automation Foundation package.
- The v0.7.4 source and validation-evidence commits were pushed to governed `autodesk/main` before this package was prepared.
- The 2026-08-23 full-system health audit of committed v0.7.4 concluded **HEALTHY WITH EXPECTED LIMITATIONS**, with canonical validation passing twice, Doctor SAFE TO USE, 43 governed capabilities, 6/6 governed skills, 353 governed files, and no new P0/P1 blocker.
- Blocker 15 is closed by `governance/audits/2026-08-23-skillfoundry-v0.7.4-full-system-health-audit.md`.
- Personalized Consulting Companion canonical runtime remains detached. Its candidate/quarantine remains blocked pending provenance/rights resolution.

## Closed by the 0.7.4 project-state/evidence-governance package

| ID | Item | Closure evidence |
|---|---|---|
| GOV-01 | Create a governed open-items register so ChatGPT-only work is not lost. | `governance/OPEN_ITEMS.md` |
| GOV-02 | Decide repository/evidence retention classes for platform, governance, candidate, package, session, and validation material. | `skill-foundry-central/policies/EVIDENCE_RETENTION_POLICY.md` |
| GOV-03 | Define validation-history handling and prevent new history/package/session archive noise from being mistaken for platform source. | policy above + `.gitignore` managed block + `scripts/sf_retention_audit.py` |

## Closed by the 0.7.5 Context Automation Foundation package

| ID | Item | Closure evidence |
|---|---|---|
| CTX-02 | Define Project Context Manager / project-memory orchestration boundaries. | `skill-foundry-central/contracts/PROJECT_CONTEXT_MANAGER.md` + `scripts/sf_context_manager.py` + canonical regression coverage. |
| CTX-03 | Recover and formally register the recent “Task 001” research scope. | `governance/TASK_REGISTER.json` contains `TASK-001` with scope, status, source, related open items, closure criteria, and next action. |

## Open items

| ID | Priority | Status | Open item | Closure criterion / next governed action |
|---|---:|---|---|---|
| CTX-01 | P1 | PILOT PENDING | Automated ingestion of project context from Teams, email, meetings/calls, and other approved sources. The 0.7.5 foundation now provides the governed envelope, project routing, provenance, duplicate/conflict behavior, pending Inbox, and explicit human approval gate. | Execute at least one approved Power Automate/Copilot Studio source adapter end to end against the v0.7.5 contract, retain pilot evidence, and approve the operational pattern before adding more sources. |
| PCC-01 | P1 | BLOCKED | Personalized Consulting Companion provenance/rights resolution. | Complete source inventory and rights/provenance review, independent human disposition, and explicit approve/reject record before any canonical resurrection. |
| PCC-02 | P1 | OPEN | Persist the PCC methodology/IP resemblance research as governance evidence. | Dated memo separating generic-methodology similarity from actual wording/code/UI provenance evidence, linked to the PCC candidate. |
| BRD-01 | P1 | BLOCKED | Brand Presentation runtime/legal readiness (Blocker 16). | Autodesk disposition for `pymupdf` and `svglib`, approved Python 3.13 acquisition method, deterministic runtime QA, then explicit LIMITED→AVAILABLE decision if justified. |
| UPD-01 | P2 | OPEN | Automated upstream/version-change monitoring for SkillFoundry skills/capabilities. | Governed watcher design and pilot: upstream version/commit → changed capability → impact classification → review → optional governed upgrade. |
| PER-01 | P2 | OPEN | Define the requested SFT persona. | Decide whether it is a persona definition, Skill, onboarding role, or documentation-only concept; then create the governed artifact. |
| STR-01 | P2 | BACKLOG | Enterprise knowledge/agent architecture (OKF, RAG, compiled wiki, reasoning memory, MCP/Skills). | Architecture decision/roadmap aligned to the hardened SkillFoundry baseline. |
| SPX-01 | P2 | BACKLOG | SkillFoundry SharePoint/SPFx portal experience. | Resolve deployment path/support dependency, then publish governed IA/pages/branding. |
| BUS-01 | P2 | BACKLOG | Director funding/pitch package. | Refresh the director-level pitch using current governed baseline proof points and publish the approved source/output. |

## Governed research/task register

The canonical research/task register is `governance/TASK_REGISTER.json`. `TASK-001` is the Context Manager research/pilot task recovered from the 2026-08-20 ChatGPT project discussion. It remains `IN_PROGRESS` until the CTX-01 external-source pilot is completed; creating the contract alone does not falsely close the adapter/pilot work.

## Planned solution packages

1. **0.7.4 — Project State & Evidence Governance**: GOV-01, GOV-02, GOV-03 — completed and evidence-bound.
2. **0.7.5 — Context Automation Foundation**: CTX-02 and CTX-03 closed; CTX-01 narrowed to the external-adapter pilot.
3. **Enterprise Context Adapter Pilot**: complete CTX-01 with one approved Power Automate/Copilot Studio source before scaling.
4. **Assurance & Runtime Readiness**: deterministic engineering portion of BRD-01; legal/approval decisions remain human-owned.
5. **Provenance & Update Governance**: PCC-01/PCC-02 governance tooling and UPD-01 upstream monitoring, without unblocking PCC automatically.

## Operating rule

Before starting an item, recheck the governed workspace and current validation evidence. If the closure criterion is already satisfied, update this register rather than rebuilding the solution. No item may be marked closed solely because it was discussed in chat.
