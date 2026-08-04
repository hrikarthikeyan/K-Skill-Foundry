# GitHub Copilot Instructions — AI_Native_LC

Before doing any work in this repository, read, in order:

1. `START_HERE.md`
2. `PROJECT_STATUS.md`
3. `CURRENT_SESSION.md`
4. `LATEST_HANDOFF.md`
5. `SESSION_PROTOCOL.md`
6. `AGENTS.md`
7. `ENGINEERING_RESTRAINT.md`

Those files are the canonical source of truth for how this workspace works
and how sessions hand off between tools. This file does not repeat their
content — follow them directly.

`ENGINEERING_RESTRAINT.md` is mandatory for any code Copilot writes or
changes here: follow its decision ladder, avoid unrelated refactoring and
speculative abstractions, and never weaken security, rights, or provenance
protections.

## Essential workflow

- When the project owner says "sign me in", run
  `./scripts/sign-in --tool copilot --objective "..."` as described in
  `SESSION_PROTOCOL.md`.
- When the project owner says "sign me off", run `./scripts/sign-off` as
  described in `SESSION_PROTOCOL.md`.
- Do not start a second session while another tool owns an active session
  (see `CURRENT_SESSION.md`).
- Do not take over another tool's session without explicit approval.
- Do not automatically commit or push during sign-in or sign-off.
- Never claim a test passed unless it actually ran.
- Never place raw upstream repository content directly in
  `skill-foundry-central` — see `AGENTS.md` for the full intake rules.
