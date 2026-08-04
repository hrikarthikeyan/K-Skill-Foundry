# ADR-0001: Upstream repositories remain untrusted until promotion

Status: Accepted

## Context

AI_Native_LC follows multiple repositories maintained by different owners. Their latest content may be useful, but it has not necessarily been tested against the central system.

## Decision

- Upstream repositories are registered as read-only sources.
- Raw upstream content enters only through skill-foundry-intake.
- The central repository receives only selected, normalized, tested, documented, and approved components.
- An upstream update never automatically becomes a central update.
- The preferred implementation of a capability must be explicitly recorded.
- CursorTemplateDevelopment is currently the preferred candidate source for native PowerPoint creation, but it is not yet approved or promoted.

## Consequences

### Positive

- Central stability is protected.
- Changes remain traceable.
- Rollback is possible.
- Different repositories can be compared safely.
- Claude Code, Cursor, Copilot, and ChatGPT can share the same source of truth.

### Trade-offs

- Integration takes additional time.
- New updates require review.
- Duplicate capabilities must be evaluated rather than automatically combined.
