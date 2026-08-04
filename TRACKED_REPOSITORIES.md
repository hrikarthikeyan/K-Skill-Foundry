# Tracked Upstream Repositories

## Purpose

This page lists the external repositories followed by AI_Native_LC. Changes in these repositories must never automatically enter the approved central library. Every update must first pass through intake, decomposition, validation, integration testing, and human approval.

| Repository | Owner | Purpose | URL | Default branch | Last observed commit | Last checked | Access status | Monitoring status | Next action |
|---|---|---|---|---|---|---|---|---|---|
| ta-marketplace | consulting | Source of reusable workflows, plugin patterns, governance approaches, dependency tooling, and supporting capabilities. | https://git.autodesk.com/consulting/ta-marketplace | main | `115ba8a182b679c847d5357f169d005bf54dc1ae` | 2026-08-04 15:56:00 CEST | Reachable, authenticated | Manual tracking registered. ChatGPT automated monitoring is not currently active because the required repository connector is unavailable in the workspace. | Awaiting decision on which capability to bring into intake first. |
| skills | westere | Source of role-based skills, personas, domain guidance, orchestrators, and shared consulting knowledge. | https://git.autodesk.com/westere/skills | main | `6b3f574f11b6390c84bc54448c9afc6df6bd0f0e` | 2026-08-04 15:56:00 CEST | Reachable, authenticated | Manual tracking registered. ChatGPT automated monitoring is not currently active because the required repository connector is unavailable in the workspace. | Awaiting decision on which capability to bring into intake first. |
| CursorTemplateDevelopment | isaace | Primary candidate source for the Brand Presentation Agent and the preferred PowerPoint creation capability, including presentation planning, branding, rendering, assets, and quality checks. | https://git.autodesk.com/isaace/CursorTemplateDevelopment | main | `809884efc310f74614b352da3201fe2ff8276945` | 2026-08-04 15:56:00 CEST | Reachable, authenticated | Manual tracking registered. ChatGPT automated monitoring is not currently active because the required repository connector is unavailable in the workspace. | Awaiting decision on when to bring the presentation capability into intake for evaluation. |

## Important rule

Upstream latest does not equal centrally approved.

## What happens when an update is found

1. Record the new upstream commit.
2. Create an intake candidate.
3. Compare it with the previously observed or approved version.
4. Decompose the changed capability.
5. Run validation and tests.
6. Review integration effects.
7. Obtain human approval.
8. Promote only the approved components.

## Preferred presentation capability

CursorTemplateDevelopment contains the currently preferred presentation capability.

The Brand Presentation Agent will be evaluated and normalized as the primary native PowerPoint creation capability.

No presentation content has been promoted yet.

## Monitoring limitation

- ChatGPT monitoring was requested.
- It is not currently active.
- The required Git repository connector is unavailable in the current ChatGPT workspace.
- `TRACKED_REPOSITORIES.md` is currently the visible source of truth.
- No automated repository update may directly modify `skill-foundry-central`.
- Future monitoring should detect changes and create an intake review, not automatically integrate them.
