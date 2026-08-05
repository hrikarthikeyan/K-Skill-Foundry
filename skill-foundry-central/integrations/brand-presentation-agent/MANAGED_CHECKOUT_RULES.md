# Managed-Checkout Rules — BrandPresentationAgent_01

These rules govern the future managed checkout of the approved upstream
engine (see `source-lock.json`). **This document does not create the
checkout.** Creating it is a separate, later, governed task.

## Location

1. The managed checkout must live **outside** the `AI_Native_LC`
   Git-controlled repository.
2. The recommended default location is:
   `~/.ai-native-lc/managed-sources/brand-presentation-agent`
   (a user-home path, outside any project folder).
3. A user may override the location explicitly when necessary (for
   example, via a command-line argument to the future bootstrap step or
   preflight tool).
4. The location must never be:
   - inside `SkillFoundry`;
   - inside `skill-foundry-central`;
   - inside `skill-foundry-intake`;
   - committed to `AI_Native_LC`.

## Commit discipline

5. The checkout must use the exact commit recorded in `source-lock.json`.
6. A managed checkout must not silently track upstream `main`.
7. A managed checkout must not be manually modified.
8. A dirty working tree must fail preflight.
9. A wrong remote or wrong commit must fail preflight.

## Upgrades

10. Upgrading the pinned commit requires, in order: a new intake or
    drift review; a `source-lock.json` update; validation; project-owner
    approval. Never upgrade silently.

## Credentials and assets

11. Credentials must remain in approved credential storage (e.g. the
    system's Git credential manager). They must never be written into
    `source-lock.json`, logs, or any file committed to this repository.
12. Downloaded DAM assets and generated presentations are not part of
    the managed source checkout, and must not be committed to
    `AI_Native_LC`.
13. No complete DAM asset library or font package may be copied into
    `AI_Native_LC`.

## Process

14. The future bootstrap step (not part of this slice) must ask before
    cloning or installing anything — it must never clone or install
    silently.
15. This slice (Connection Slice 01) does not create the checkout. It
    only pins the source and checks readiness.
