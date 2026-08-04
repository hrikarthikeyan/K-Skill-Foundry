# Engineering Restraint Policy

## Status

Mandatory across the complete AI_Native_LC system.

Applies to all code creation, modification, decomposition, refactoring,
integration, testing, review, adaptation, and promotion.

## Core principle

Use YAGNI and Ponytail engineering restraint.

Create the smallest understandable and maintainable solution that satisfies a
verified current requirement.

Minimal means focused and justified, not careless.

## Decision ladder

Before creating or changing code, answer these questions in order:

1. Is there a verified requirement for this now?
   - If not, do not implement it.

2. Does the capability already exist?
   - Reuse or adapt it.

3. Can configuration, an existing contract, or the native platform satisfy the
   requirement?
   - Prefer that over new code.

4. Can the language standard library satisfy it?
   - Prefer that over a new dependency.

5. Can an already approved dependency satisfy it?
   - Reuse it rather than adding another dependency.

6. Can a small change to an existing component satisfy it?
   - Prefer that over a new component or framework.

7. Only then create the minimum new code required.

## Connection-first versus restructuring decision gate

Before implementing any new skill, candidate integration, external-tool
integration, agent integration, or major capability integration, evaluate:

1. Connection-first reuse of the complete existing capability.
2. Restructuring, decomposition, normalization, copying, or refactoring.

Connection-first is the default when the existing capability satisfies the
verified current requirement.

Before implementation, present:

- the verified current requirement;
- the current complete capability;
- the connection-first approach;
- the restructuring approach;
- benefits and risks of both;
- the recommended approach;
- rough Claude Code Sonnet High-effort token estimates for both;
- estimated focused sessions for both;
- deliverables for both;
- deliberately deferred work for both.

Ask the project owner for an explicit decision.

Do not begin restructuring without explicit project-owner approval.

If the project owner has already clearly chosen an approach in the current
conversation or a governed decision record, record that decision and do not
ask the same question repeatedly.

This gate applies before implementation planning becomes detailed enough to
assume a component architecture. It does not need to interrupt a small bug
fix, a documentation correction, routine validation, or an already approved
implementation approach, unless the work expands into a new skill or
integration architecture.

## Required engineering behavior

- Understand existing behavior before editing.
- Preserve observable behavior unless the requirement changes it.
- Avoid unrelated cleanup.
- Avoid speculative abstractions.
- Avoid frameworks for one current use case.
- Avoid duplicate helpers and contracts.
- Keep interfaces stable unless a change is necessary.
- Prefer direct readable code over clever generic code.
- Delete code only with evidence.
- Preserve exact provenance for reused code.
- Keep tool-specific instructions separate from canonical logic.
- Keep generic behavior separate from Autodesk-specific behavior when a real
  governance or reuse boundary requires it.
- Do not create compatibility layers without a current compatibility
  requirement.
- Do not add configuration options for hypothetical future needs.

## Refactoring rules

Refactoring requires one or more demonstrated reasons:

- verified defect;
- required separation of responsibilities;
- demonstrated duplication;
- security or rights risk;
- portability defect;
- maintainability problem affecting current work;
- required testability;
- obsolete code proven unused;
- current performance or reliability requirement.

Refactoring is not justified merely because code could look cleaner.

## Dependency rules

A new dependency requires documented evidence that:

- the requirement exists now;
- native features or the standard library are insufficient;
- no approved existing dependency satisfies the requirement;
- licensing and security are acceptable;
- maintenance cost is justified.

Do not add a dependency simply to replace a small amount of straightforward
code.

## Testing rules

- Preserve existing tests.
- Add or update tests for changed behavior.
- Test important contracts, trust boundaries, and failure modes.
- Do not create speculative test infrastructure.
- Do not claim tests passed unless they were actually executed.
- Preserve deterministic-output and portability testing where applicable.
- Test the smallest relevant scope first.
- Run broader regression tests only where the change could affect broader
  behavior.

## Mandatory safety exceptions

YAGNI and minimalism must never be used to remove or weaken:

- security controls;
- authentication or authorization;
- secret handling;
- asset-rights enforcement;
- input validation at trust boundaries;
- protection against destructive operations;
- data-loss prevention;
- accessibility requirements;
- required error handling;
- deterministic-output guarantees;
- auditability;
- provenance;
- organizational or legal controls.

## Agent-generated code

Claude Code, Cursor, Copilot, ChatGPT, and other coding agents must:

- inspect the relevant implementation before writing code;
- identify the verified current requirement;
- identify existing code being reused;
- explain why new code is necessary;
- avoid unrelated modifications;
- identify any new dependency;
- state what was deliberately deferred under YAGNI;
- report tests actually executed;
- report preserved safety and governance controls.

## Required review questions

Every material code change must answer:

1. What verified current requirement does this satisfy?
2. Could it be completed without new code?
3. What existing implementation is reused?
4. What is the smallest change that works?
5. Was a new abstraction introduced?
6. Why is that abstraction required now?
7. Was a dependency introduced?
8. Why were existing options insufficient?
9. What observable behavior is preserved?
10. What tests were executed?
11. What was deliberately deferred under YAGNI?
12. Were security, rights, accessibility, provenance, and data protections
    preserved?

## Promotion gate

A component cannot be promoted merely because it works.

Before promotion, confirm:

- it satisfies a verified current requirement;
- it contains no speculative features;
- unnecessary duplication has been resolved;
- dependencies are minimal and approved;
- critical behavior is tested;
- tool-specific instructions are separated from canonical logic;
- generic and Autodesk-specific behavior are separated where required;
- security, rights, provenance, accessibility, deterministic behavior, and
  portability are preserved.
