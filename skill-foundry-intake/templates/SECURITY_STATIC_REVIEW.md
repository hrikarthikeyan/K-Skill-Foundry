# Static Security Review Template
# Copy into candidates/<candidate-id>/SECURITY_STATIC_REVIEW.md and fill it in.
# This is a static, pattern-based review only. Do not execute any upstream
# script. Never print, copy, or record any discovered secret or credential
# value anywhere in this report - only the finding category, file path,
# severity, and recommended handling.

# Static Security Review — [Candidate Name] @ [short commit]

This is a **static, pattern-based review only**. No upstream script was
executed. No discovered secret or access-identifier value is printed
anywhere in this report or was displayed during inspection.

## Important limitation, stated up front

**Pattern-based static scanning does not prove the absence of secrets.** It
can only report what a fixed set of patterns matched or did not match in
the text it could read.

## Embedded secrets / access identifiers

| Finding category | File path | Severity | Recommended handling |
|---|---|---|---|
| [category, not the value] | [path] | [Low/Medium/High] | [what must happen before this can be promoted] |

[If nothing was found, state that plainly - do not leave this implied.]

## Personal absolute paths

[Any hardcoded personal usernames/paths found? Where?]

## Hardcoded credentials, connection strings, or API keys

[Findings by category only - never reproduce the value.]

## Unreviewed executable scripts / unknown binaries

[List anything that would need a human read-through before being trusted.]

## Human review still required

[State explicitly what remains open: e.g. "a human security or
repository-owner review is required before X can be copied into the
governed decomposition workspace," and what must stay excluded until then.]

## Current promotion status

[Restate plainly: this candidate remains inventoried and not approved, not
promoted, not integrated, and not production ready, pending the open items
above.]
