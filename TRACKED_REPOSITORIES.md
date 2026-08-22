# Tracked Upstream Repositories

## Purpose

This page lists the external repositories followed by AI_Native_LC. Changes in these repositories must never automatically enter the approved central library. Every update must first pass through intake, decomposition, validation, integration testing, and human approval.

## Monitoring cadence

**Decision (2026-08-20, owner-approved):** ChatGPT/Copilot automated repository
monitoring remains unavailable (no repository connector in the workspace — see
"Monitoring limitation" below). Rather than build automation for a connector
that doesn't exist, the owner approved a **manual weekly check** cadence
instead: check each tracked repository's default-branch HEAD at least once
every 7 days, and update that repository's "Last observed commit" and "Last
checked" cells below. "Next check due" is "Last checked" + 7 days; a repository
past that date is overdue for its weekly check.

| Repository | Owner | Purpose | URL | Default branch | Last observed commit | Last checked | Next check due | Access status | Monitoring status | Next action |
|---|---|---|---|---|---|---|---|---|---|---|
| ta-marketplace | consulting | Source of reusable workflows, plugin patterns, governance approaches, dependency tooling, and supporting capabilities. | https://git.autodesk.com/consulting/ta-marketplace | main | `115ba8a182b679c847d5357f169d005bf54dc1ae` | 2026-08-04 15:56:00 CEST | 2026-08-11 (overdue) | Reachable, authenticated | Manual weekly check registered. ChatGPT automated monitoring is not currently active because the required repository connector is unavailable in the workspace. | Awaiting decision on which capability to bring into intake first. |
| skills | westere | Source of role-based skills, personas, domain guidance, orchestrators, and shared consulting knowledge. | https://git.autodesk.com/westere/skills | main | `6b3f574f11b6390c84bc54448c9afc6df6bd0f0e` | 2026-08-04 15:56:00 CEST | 2026-08-11 (overdue) | Reachable, authenticated | Manual weekly check registered. ChatGPT automated monitoring is not currently active because the required repository connector is unavailable in the workspace. | Awaiting decision on which capability to bring into intake first. |
| CursorTemplateDevelopment | isaace | Primary candidate source for the Brand Presentation Agent and the preferred PowerPoint creation capability, including presentation planning, branding, rendering, assets, and quality checks. Also the Wave 1 source for architecture diagramming, BPMN process mapping, and Lead Consultant role/method-selection reference. | https://git.autodesk.com/isaace/CursorTemplateDevelopment | main | `1ee6bf3105e76c420d015108652a3a77ddb26ac4` | 2026-08-16 (this session) | 2026-08-23 | Reachable, authenticated | Manual weekly check registered. ChatGPT automated monitoring is not currently active because the required repository connector is unavailable in the workspace. | No new upstream commits since the 2026-08-11 Wave 1 snapshot (`skill-foundry-intake/candidates/cursor-template-development-wave1/`) — HEAD is unchanged. Wave 2 (deferred): presentation review, brand compliance review, architecture review, Word/PDF generation — see `skill-foundry-intake/candidates/cursor-template-development-wave1/intake-record/ADOPTION_DECISIONS.md`. Did not contain the authoritative Brand Presentation Agent — see BrandPresentationAgent_01 below. |
| BrandPresentationAgent_01 | consulting | Authoritative source for the Brand Presentation Agent and the preferred candidate for native, editable PowerPoint creation, including story planning, design contracts, Autodesk branding, rendering tools, asset selection, and quality assurance. | https://git.autodesk.com/consulting/BrandPresentationAgent_01.git | main | `5ed17a3bde60dab4700aa1051f7724cd14abfb87` | 2026-08-04 18:40:54 CEST | 2026-08-11 (overdue) | Reachable, authenticated | Manual weekly check registered. ChatGPT automated monitoring is not currently active because the required repository connector is unavailable in the workspace. | Perform a separate governed intake of the verified BrandPresentationAgent_01 commit. |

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

BrandPresentationAgent_01 is the authoritative source that was missing
during the CursorTemplateDevelopment intake. CursorTemplateDevelopment was
inventoried and found to contain only an HTML deck builder, a
presentation-review capability, and a Pandoc-based PowerPoint conversion
script — not the native, editable PowerPoint capability being sought.

BrandPresentationAgent_01 is still only a candidate. It has not been
approved, promoted, integrated, or declared production ready. It will be
evaluated and normalized through a separate governed intake before any
component becomes the primary native PowerPoint creation capability.

No presentation content has been promoted yet.

## Monitoring limitation

- ChatGPT monitoring was requested.
- It is not currently active.
- The required Git repository connector is unavailable in the current ChatGPT workspace.
- Interim substitute (2026-08-20, owner-approved): manual weekly checks, per
  "Monitoring cadence" above, instead of building automation for an
  unavailable connector.
- `TRACKED_REPOSITORIES.md` is currently the visible source of truth.
- No automated repository update may directly modify `skill-foundry-central`.
- Future monitoring should detect changes and create an intake review, not automatically integrate them.
