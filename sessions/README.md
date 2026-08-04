# Sessions — Plain-Language Guide

This folder holds the machine-readable and archived records behind the
cross-tool session system described in `../SESSION_PROTOCOL.md`. You
normally don't need to open these files directly — the sign-in,
session-status, and sign-off commands manage them for you.

## What's in here

- **`current-session.json`** — the live record of whether a session is
  active right now, and if so, which tool owns it and what its objective
  is. This is the machine-readable twin of `../CURRENT_SESSION.md`.
- **`SESSION_LOG.md`** — a simple, append-only table listing every session
  that has ever been signed off: who worked, when, on what, and where its
  full archived record lives.
- **`archive/`** — the permanent record of every completed session, one
  Markdown handoff and one JSON record per session, organized by year and
  date (`archive/YYYY/YYYY-MM-DD/<session-id>.md` and `.json`).
- **`templates/`** — the blank templates that a completed session record
  and handoff are built from (`session-record.template.json` and
  `handoff.template.md`).
- **`.tmp/`** — a throwaway scratch folder used only by the session
  manager's built-in self-test. It is excluded from Git and is deleted
  again after the self-test finishes. It never holds real session data.

## Why two different kinds of file (JSON and Markdown)?

Every completed session gets both a JSON record and a Markdown handoff,
because they serve different readers:

- The **JSON** file is for tools and scripts — precise, structured data
  that another script (or another AI tool) can read reliably.
- The **Markdown** file is for people — the same information, written so a
  person can read it directly and understand what happened.

## The one rule that never changes

Nothing in this folder is created or changed automatically by a Git commit
or push. Signing off only writes these files locally. Publishing a handoff
(committing and pushing it) always requires the project owner's explicit
approval — see `../SESSION_PROTOCOL.md`.
