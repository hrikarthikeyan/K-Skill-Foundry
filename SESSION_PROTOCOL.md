# Session Protocol — Plain-Language Guide

This page explains how work "hands off" cleanly between Claude Code, Cursor,
GitHub Copilot, ChatGPT-assisted work, and a person working manually — even
though none of those tools share memory with each other. The trick is that
everything important is written down in plain files inside this repository,
not kept in any tool's chat history.

There are four actions: **sign in**, **check status**, **sign off**, and
**publish the handoff**.

Any code written or changed during a session must follow the mandatory
policy in `ENGINEERING_RESTRAINT.md`. Run
`python3 scripts/check_engineering_restraint.py` as a separate check,
alongside `python3 scripts/session_manager.py validate`, when verifying
that governance is intact — the two checkers cover different concerns and
are run independently by design.

## Windows

On Windows, use the PowerShell wrappers in `scripts/` instead of the POSIX
shell scripts:

- Sign in: `powershell -File scripts/sign-in.ps1 --tool <name> --objective "..."`
- Status: `powershell -File scripts/session-status.ps1`
- Sign off: `powershell -File scripts/sign-off.ps1`

The shared Python implementation is `scripts/session_manager.py`. Use
`python` (not only `python3`) if that is what your machine provides.

For project prerequisites, use `powershell -File scripts/project-start.ps1`
with the skill's `prerequisites.json` manifest.

## New laptop / new machine

Before other work on a fresh machine, run the **workspace** project-start check
from the repository root (uses `.project-start/prerequisites.json`):

- **Windows:** `powershell -File scripts/project-start.ps1 --check`
- **macOS/Linux:** `./scripts/project-start.sh --check`

This verifies Git, Python, and the governed **Autodesk 2025 corporate PPT
template** at `~/.ai-native-lc/assets/corporate-ppt/2025-PPT-Template.potx`.
If the template is missing, obtain it from Autodesk brand resources and run:

`python scripts/install_corporate_ppt_template.py --approve-copy`

See `.cursor/rules/new-laptop-setup.mdc` for the mandatory rule.

## Sign in

Say to the active AI tool:

> "Sign me in. My objective is: [objective]."

The active tool must then:

1. Read `START_HERE.md`.
2. Read `PROJECT_STATUS.md`.
3. Read `LATEST_HANDOFF.md`.
4. Check `CURRENT_SESSION.md`.
5. Run the sign-in script (`./scripts/sign-in --tool <name> --objective "..."`).
6. Show you the previous handoff and the open next actions.
7. Confirm the active tool, the objective, the branch, and the starting commit.
8. Warn you if the working tree already has uncommitted changes.
9. Never automatically discard existing changes.
10. Never automatically pull, fetch, commit, or push.

If another tool already owns an active session, sign-in will refuse and
tell you so — you decide whether to sign that session off first, or
explicitly approve a takeover.

## Check status

Say to any tool:

> "Show me the current session status."

The tool runs `./scripts/session-status`, which reports (without changing
anything):

- Whether a session is active or inactive
- Which tool owns it
- The objective
- The start time
- The branch and starting commit
- Any current uncommitted changes
- A summary of the latest handoff

## Sign off

Say to the active tool:

> "Sign me off and prepare the handoff."

The active tool collects and records:

- Work completed
- Files changed
- Decisions made
- Tests actually run, and their results
- Problems or risks
- Unfinished work
- The exact next action for whoever picks this up next
- The branch, starting commit, ending commit, and current Git status

Signing off:

- Updates `LATEST_HANDOFF.md`
- Updates `CURRENT_SESSION.md` to show no active session
- Updates `sessions/current-session.json`
- Adds a row to `sessions/SESSION_LOG.md`
- Creates an archived Markdown handoff and an archived JSON record under
  `sessions/archive/`
- Never claims a test passed unless it actually ran
- Never automatically commits or pushes anything

## Publish the handoff

Signing off only prepares the handoff on your local machine. To make it
available to another machine, another working copy, or another person, it
must be **published** — saved permanently into Git:

1. The tool shows you every file that changed.
2. The tool explains exactly what will be committed.
3. You give explicit approval.
4. Only after approval, the tool creates a normal checkpoint commit.
5. The tool pushes normally to `main` (or the currently approved working
   branch).
6. The tool never force-pushes.

**In short:** sign-off prepares the handoff on this machine; publishing is
the separate, approval-gated step that saves it permanently to Git so
someone else — or you, on a different machine — can pick it up.

## Questions or help

Contact **Karthikeyan Thirumaran** at **karthikeyan.thirumaran@autodesk.com**.
See **`docs/CONTACT.md`**.
