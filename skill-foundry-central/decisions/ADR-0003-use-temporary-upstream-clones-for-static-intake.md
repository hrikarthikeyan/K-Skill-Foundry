# ADR-0003: Use temporary upstream clones for static intake

Status: Accepted

## Context

AI_Native_LC must inspect external repositories without introducing nested Git
repositories, duplicating complete upstream histories, committing untrusted
content, or filling the central repository with large raw assets.

## Decision

- Clone upstream repositories only into an isolated temporary system folder.
- Use the clone for static inspection at an exact commit.
- Do not execute upstream code during static intake.
- Record provenance, inventory, capability mapping, risks, and decomposition
  plans in AI_Native_LC.
- Remove the temporary clone after inspection.
- Do not commit raw upstream repositories into AI_Native_LC.
- Copy only explicitly selected components during a later governed
  decomposition phase.
- Never copy raw candidate material directly into skill-foundry-central.

## Consequences

### Positive

- No nested Git repositories remain in AI_Native_LC.
- Upstream provenance remains clear.
- Large or untrusted source material is not duplicated in central Git history.
- The inspected commit can be reproduced.
- OneDrive does not need to synchronize another active .git folder.

### Trade-offs

- The source may need to be cloned again during later work.
- Static inspection reports must be detailed enough to support review.
- Source files are not available offline after the temporary clone is removed.
