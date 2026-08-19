# Governance Review Packet — Runtime Mirror Scope Follow-up (Architecture Assurance)

## Change

- **Proposed change:** Add scope governance for previously excluded runtime-mirror assets after the Architecture Assurance Patch v1.5.0:
  - `.agents/skills/architecture-diagramming/**`
  - `governance/GOVERNANCE_MODEL.md`
- **Scope class:** follow-on governed scope change (no implementation in this action).
- **Current status:** proposed — not yet in Git candidate.

## Background

This packet exists to complete **Topic 6** from the prior open-topic list:

- `.agents/skills/architecture-diagramming/**` and `governance/GOVERNANCE_MODEL.md` were kept out of the v1.5.0 atomic patch because they are pre-existing untracked baselines with proven runtime parity in separate validation.
- Trust/audit consistency requires the decision to include these assets in tracked scope to be controlled by its own governance packet.

## Required decision

1. Whether to run a separate governed change for each of:
   - runtime mirror inclusion (`.agents/...`),
   - governance model inclusion (`governance/GOVERNANCE_MODEL.md`),
   - and the exact change sequence for any associated reviews/capability metadata.
2. Whether this follow-on change is:
   - `NOT_REQUIRED` for current release,
   - or a blocked-in-practice follow-up to be scheduled after release.

## Suggested minimum scope for follow-up

- This should be a separate change candidate from Architecture Assurance v1.5.0.
- It must include a dedicated owner/Governance decision before committing any baseline-in-scope files.
- `.agents/...` and `governance/GOVERNANCE_MODEL.md` should be reviewed as trusted-boundary decisions, not as silent default scope expansion.

## Immediate next action

- Record this packet in the next owner-governed routing decision and route required SFT reviewers as dictated by `governance/sft-routing.json` for the scope chosen by the owner.

## Owner decision (current execution)

- **Decision:** `NOT_REQUIRED`
- **Date:** 2026-08-19
- **Owner:** Karthikeyan Thirumaran
- **Rationale:** `.agents/skills/architecture-diagramming/**` and `governance/GOVERNANCE_MODEL.md` remain intentionally out of the current candidate scope to avoid untracked baseline expansion in this release line.
- **Scope state:** No merge or commit action is authorized at this time for those assets.
- **Next step:** Open a separate governed change only if/when the owner explicitly requests mirror/GOVERNANCE_MODEL inclusion under a new routing decision.
