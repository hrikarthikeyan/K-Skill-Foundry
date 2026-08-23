# SkillFoundry Open Items Register

Status date: 2026-08-23
Authority: governed project backlog for unresolved SkillFoundry work
Source basis: recent SkillFoundry project-chat review plus live SharePoint/OneDrive recheck

This register exists so important decisions and unfinished work do not remain only in ChatGPT, Copilot, or other transient conversation history. An item is closed only when the stated closure evidence exists in the governed workspace. Conversation text alone is not closure evidence.

## Baseline now established

- SkillFoundry platform baseline: 0.7.3 / pilot.
- Three deliberate baseline commits were completed and pushed: platform baseline, generated onboarding, and validation evidence.
- Current canonical health evidence reports 43 governed capabilities, 6 governed skill packages, 349 governed files, canonical validation PASS, and Doctor SAFE TO USE.
- Personalized Consulting Companion canonical runtime is detached. Its candidate/quarantine remains blocked pending provenance/rights resolution.

## Closed by the 0.7.4 project-state/evidence-governance package

| ID | Item | Closure evidence |
|---|---|---|
| GOV-01 | Create a governed open-items register so ChatGPT-only work is not lost. | `governance/OPEN_ITEMS.md` |
| GOV-02 | Decide repository/evidence retention classes for platform, governance, candidate, package, session, and validation material. | `skill-foundry-central/policies/EVIDENCE_RETENTION_POLICY.md` |
| GOV-03 | Define validation-history handling and prevent new history/package/session archive noise from being mistaken for platform source. | policy above + `.gitignore` managed block + `scripts/sf_retention_audit.py` |

## Open items

| ID | Priority | Status | Open item | Closure criterion / next governed action |
|---|---:|---|---|---|
| AUD-01 | P0 | OPEN | Formal post-0.7.3 full-system health audit (Blocker 15). | Run the governed full-system audit against the committed 0.7.3+ baseline, retain evidence, and record an explicit disposition. |
| CTX-01 | P1 | OPEN | Automated ingestion of project context from Teams, email, meetings/calls, and other approved sources. | Approved capture architecture with source provenance, project routing, deduplication, conflict handling, and human gate; then a pilot workflow. |
| CTX-02 | P1 | OPEN | Project Context Manager / project-memory orchestration. | Governed contract defining authoritative vs transient context, write authority, freshness, conflict behavior, project isolation, and retrieval/update flow. |
| CTX-03 | P1 | OPEN | Recover and formally register the recent “Task 001” research scope. | A governed task/research record with scope, status, owner, evidence links, and next action. |
| PCC-01 | P1 | BLOCKED | Personalized Consulting Companion provenance/rights resolution. | Complete source inventory and rights/provenance review, independent human disposition, and explicit approve/reject record before any canonical resurrection. |
| PCC-02 | P1 | OPEN | Persist the PCC methodology/IP resemblance research as governance evidence. | Dated memo separating generic-methodology similarity from actual wording/code/UI provenance evidence, linked to the PCC candidate. |
| BRD-01 | P1 | BLOCKED | Brand Presentation runtime/legal readiness (Blocker 16). | Autodesk disposition for `pymupdf` and `svglib`, approved Python 3.13 acquisition method, deterministic runtime QA, then explicit LIMITED→AVAILABLE decision if justified. |
| UPD-01 | P2 | OPEN | Automated upstream/version-change monitoring for SkillFoundry skills/capabilities. | Governed watcher design and pilot: upstream version/commit → changed capability → impact classification → review → optional governed upgrade. |
| PER-01 | P2 | OPEN | Define the requested SFT persona. | Decide whether it is a persona definition, Skill, onboarding role, or documentation-only concept; then create the governed artifact. |
| STR-01 | P2 | BACKLOG | Enterprise knowledge/agent architecture (OKF, RAG, compiled wiki, reasoning memory, MCP/Skills). | Architecture decision/roadmap aligned to the hardened SkillFoundry baseline. |
| SPX-01 | P2 | BACKLOG | SkillFoundry SharePoint/SPFx portal experience. | Resolve deployment path/support dependency, then publish governed IA/pages/branding. |
| BUS-01 | P2 | BACKLOG | Director funding/pitch package. | Refresh the director-level pitch using current governed baseline proof points and publish the approved source/output. |

## Planned solution packages

1. **0.7.4 — Project State & Evidence Governance**: GOV-01, GOV-02, GOV-03.
2. **Context Automation Foundation**: CTX-01, CTX-02, CTX-03.
3. **Assurance & Runtime Readiness**: AUD-01 plus the deterministic engineering portion of BRD-01; legal/approval decisions remain human-owned.
4. **Provenance & Update Governance**: PCC-01/PCC-02 governance tooling and UPD-01 upstream monitoring, without unblocking PCC automatically.

## Operating rule

Before starting an item, recheck the governed workspace and current validation evidence. If the closure criterion is already satisfied, update this register rather than rebuilding the solution. No item may be marked closed solely because it was discussed in chat.
