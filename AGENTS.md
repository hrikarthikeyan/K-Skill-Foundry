# AGENTS.md — Shared Instructions for AI Coding Tools

This file is for Cursor, GitHub Copilot, ChatGPT-assisted coding workflows,
and any other AI development tool working in this repository. Follow these
rules in every session.

## Before doing anything

- Read `START_HERE.md` first.
- Read `PROJECT_STATUS.md` before beginning work.
- Read `TRACKED_REPOSITORIES.md` when working with upstream sources.
- Read the latest session handoff when the sign-in and sign-off system
  becomes available (it does not exist yet).

## Repository structure rules

- This workspace is **one Git repository**.
- Never initialize a nested Git repository.
- Never add a nested `.git` directory anywhere inside this workspace.
- Never place raw upstream content directly in `skill-foundry-central`.

## Working with upstream sources

- External repositories (see `TRACKED_REPOSITORIES.md`) are **read-only
  sources**. Never modify them.
- All external content must enter through `skill-foundry-intake`, and go
  through inspection, decomposition, normalization, testing, and human
  approval before anything is promoted.
- Never execute unknown external scripts before inspection.
- Upstream latest does not mean centrally approved.

## Safety rules

- Never introduce credentials, access tokens, or personal absolute computer
  paths into any file.
- Never claim that a test passed unless it was actually run and you
  observed the result.

## Working practices

- Record important architectural decisions (see
  `skill-foundry-central/decisions/`).
- Explain changes in simple language for the project owner — they are not
  a developer.
