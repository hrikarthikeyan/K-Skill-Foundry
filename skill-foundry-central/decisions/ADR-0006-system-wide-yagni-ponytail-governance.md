# ADR-0006: Adopt system-wide YAGNI and Ponytail engineering governance

Status: Accepted

## Decision record

The repository owner approved the system-wide YAGNI and Ponytail governance
baseline after reviewing the policy, audit, automated checker, and
recommendations.

This acceptance does not approve mass refactoring and does not
automatically approve the audit recommendations. Register items marked
"approved for targeted change" (REG-002, REG-003) still require their own
separate, targeted, evidence-based change before implementation. Items
marked "deferred under YAGNI" or "no change required" remain deferred.

## Context

AI_Native_LC coordinates multiple tools, candidate repositories, central
components, agents, adapters, tests, and future skills. Without a shared
engineering-restraint policy, code-generation tools may introduce unnecessary
abstractions, dependencies, duplicated logic, unrelated refactoring, and
speculative features.

## Proposed decision

- Adopt ENGINEERING_RESTRAINT.md as the canonical mandatory policy.
- Apply it to all existing and future code changes.
- Use one canonical policy with short references from tool-specific files.
- Audit the complete system before broad refactoring.
- Make evidence-based targeted changes rather than mass rewrites.
- Require engineering-restraint review before component promotion.
- Use a minimal standard-library governance checker.
- Preserve security, asset rights, accessibility, provenance, deterministic
  behavior, and data protection as mandatory exceptions to minimalism.

## Consequences

### Positive

- Smaller and more understandable changes.
- Reduced duplicate and speculative code.
- Fewer unnecessary dependencies.
- Consistent behavior across coding agents.
- Clearer review and promotion decisions.
- Better preservation of working behavior.

### Trade-offs

- Every material code change requires a brief justification.
- Some attractive cleanup work will be deferred.
- System-wide improvements will occur through targeted phases rather than one
  large rewrite.
- Human judgment remains necessary for subjective engineering decisions.
