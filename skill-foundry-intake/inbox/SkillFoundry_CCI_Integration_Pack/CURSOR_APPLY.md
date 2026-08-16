# Cursor Apply — Customer Context Intelligence

The owner has already approved the **connection-first new-skill approach** in `OWNER_DECISION.md`. Do not repeat a broad architecture redesign or ask whether to restructure existing skills.

## Goal

Integrate the prepared `customer-context-intelligence` candidate into the current SkillFoundry repository with the smallest safe set of repository-specific changes.

## Do this

1. Confirm the repository starts clean and current after the owner's recent commit/push.
2. Place the prepared candidate under `skill-foundry-intake/candidates/customer-context-intelligence/` for review. Preserve the original uploaded portable ZIP/mirror separately according to existing intake rules if it is already present.
3. Review the candidate against current `ENGINEERING_RESTRAINT.md`, `PROMOTION_GATE.md`, capability-registration policy, existing skill conventions, and current tests. **Do not redesign the methodology unless a genuine incompatibility is found.**
4. Validate the skill structure and references. Check that it does not create a second project initializer, session system, work-continuity system, artifact router, Cursor rule set, Claude rule set, Copilot rule set, or numbered `00_ADMIN`–`09_DECISIONS` project layout.
5. Run the trigger-boundary cases in `TRIGGER_TESTS.md` against the current capability-discovery behavior. Fix only real routing conflicts.
6. If the Promotion Gate passes and the owner approves promotion, promote the skill to `.cursor/skills/customer-context-intelligence/` using the repository's existing promotion process.
7. Update the consultant capability catalogue using `CAPABILITY_INTEGRATION.yaml`:
   - add `cci-skill` as a **non-default** implementation to the listed existing capabilities;
   - add the four genuinely new capabilities after promotion;
   - do not replace any existing default implementation without explicit human approval.
8. Update `.cursor/skills/README.md` implementation inventory.
9. Update the short implementation inventory in root `CLAUDE.md` so Claude Code can discover the new skill. Keep this addition concise and point Claude to the skill's `SKILL.md`; do not duplicate the skill instructions.
10. Run the existing onboarding-impact/onboarding-sync mechanism. Because this is user-facing, update `docs/CAPABILITIES.md` and the current onboarding PowerPoint capability slide as required. Update `START_HERE.md` only if the first-time workflow materially changes; adding this skill should not by itself make onboarding more complicated.
11. Run the current high-value regression checks: capability discovery, onboarding sync, Engineering Restraint, work continuity, and any promotion/skill validation tests required by the repository.
12. Stop before commit/push and show the owner a concise summary of changed files, tests, catalogue changes, onboarding impact, and any unresolved issue.

## Do not do this

- Do not restructure `ai-native-lead-consultant`.
- Do not restructure `brand-presentation`.
- Do not copy the portable kit's platform adapter files into the repository.
- Do not add a CCI-specific project initializer.
- Do not add new dependencies unless a current test proves they are required.
- Do not change existing capability defaults automatically.
- Do not create a new onboarding system.
- Do not create a new handoff/session system.

## Expected end state

```text
.cursor/skills/customer-context-intelligence/
    SKILL.md
    onboarding.yaml
    agents/openai.yaml
    references/...
```

with `cci-skill` registered in the existing capability catalogue, discoverable by Cursor and Claude Code, represented in onboarding, and governed by the same SkillFoundry promotion and continuity mechanisms as the current skills.

## Completion response

Return only:

- `INTEGRATION READY: YES/NO`
- files changed
- tests and result
- capability catalogue changes
- onboarding changes
- unresolved blockers, if any
- `READY FOR OWNER PROMOTION/COMMIT APPROVAL: YES/NO`
