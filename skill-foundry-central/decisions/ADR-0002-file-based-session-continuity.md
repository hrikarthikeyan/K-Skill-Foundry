# ADR-0002: Use file-based cross-tool session continuity

Status: Accepted

## Context

Work will move between Claude Code, Cursor, Copilot, ChatGPT-assisted workflows, and manual work. Chat history and AI memory cannot be treated as a reliable shared source of truth.

## Decision

- Store active session state in tracked repository files.
- Store the latest handoff in a prominent top-level file.
- Archive completed sessions in Markdown and JSON.
- Use one shared protocol across tools.
- Prevent accidental simultaneous ownership.
- Require explicit approval for takeover.
- Do not automatically commit or push during sign-in or sign-off.
- Use Git to publish durable handoffs.

## Consequences

### Positive

- Work can resume in another tool.
- Decisions and tests remain traceable.
- Handoffs survive chat resets.
- Session ownership is visible.
- The project owner can quickly see current status.

### Trade-offs

- Users and tools must remember to sign in and sign off.
- A handoff is not available on another machine until it is committed and pushed.
- Concurrent work requires explicit coordination.
