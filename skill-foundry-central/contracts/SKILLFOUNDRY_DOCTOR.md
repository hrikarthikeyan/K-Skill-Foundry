# SkillFoundry Doctor Contract

## Purpose

`sf-doctor` is a **read-only health summary** for consultants and maintainers.
It composes existing SkillFoundry checks into one user-facing answer: what is
healthy, what is limited, and what must be fixed before work continues.

The Doctor never installs, repairs, updates, stages, commits, pushes, or edits
project files.

## Authoritative inputs

The Doctor reuses existing sources rather than creating parallel truth:

1. Platform identity — `skill-foundry-central/releases/skillfoundry.manifest.json`
   through `scripts/sf_version.py`.
2. Capability and packaged-skill governance —
   `scripts/validate_capability_catalogue.py` against the canonical catalogue
   and skill `onboarding.yaml` manifests.
3. Project/workstation prerequisites — `scripts/project_start.py` and the
   project's `.project-start/prerequisites.json`.
4. Security hygiene — tracked filenames only, via `git ls-files`. The Doctor
   does not read or print secret values.

## Sections

| Section | Meaning |
|---|---|
| Platform | Canonical platform version manifest is present and valid |
| Capabilities | Canonical capability catalogue passes structural/governance validation |
| Skills | Packaged skills have governed version/owner/status metadata linked to catalogue implementations |
| Project | Repository and governed-source prerequisites |
| Environment | Computer, required tools/runtimes, environment variables, optional tools |
| Deliverables | Governed local assets, managed environments, and direct dependencies used for deliverable workflows |
| Security | Basic tracked secret-like filename hygiene |

## Status semantics

- **PASS** — check is healthy.
- **INFO** — informational or intentionally skipped; does not reduce safety.
- **WARNING** — usable, but attention is recommended.
- **LIMITED** — platform/project work can continue, but one or more deliverable
  workflows are unavailable or degraded.
- **BLOCKED** — a core prerequisite or governance check failed; do not treat the
  environment as ready until resolved.

A Project Start Gate `BLOCKED` result in `local_assets`,
`managed_environments`, or `dependencies` is surfaced as Doctor `LIMITED` so a
missing presentation/template dependency does not incorrectly imply that all
SkillFoundry consulting work is unusable. Core repository/tool/runtime blockers
remain `BLOCKED`.

## Overall verdict and exit code

| Worst status | Verdict | Exit code |
|---|---|---:|
| PASS / INFO | `SAFE TO USE` | 0 |
| WARNING / LIMITED | `SAFE TO USE WITH LIMITATIONS` | 0 |
| BLOCKED | `NOT SAFE TO USE UNTIL BLOCKERS ARE RESOLVED` | 1 |

Unexpected command-line or Python failures follow normal interpreter/argument
error behavior; health integrations convert operational failures into visible
Doctor findings rather than silently succeeding.

## Invocation

```bash
./scripts/sf-doctor
./scripts/sf-doctor --json
./scripts/sf-doctor --no-environment
```

PowerShell:

```powershell
powershell -File scripts/sf-doctor.ps1
```

`--no-environment` is intended for CI/regression validation. It still checks
platform identity, capability/skill governance, and tracked-file security, but
skips workstation-specific Project Start checks.

## Boundaries

Doctor is a health/status surface, not a replacement for:

- full central regression validation;
- skill-specific semantic tests;
- visual inspection of presentations/documents/diagrams;
- security scanning of file contents or credentials;
- human promotion/approval gates;
- customer-specific acceptance testing.

A `SAFE TO USE` verdict means the checks represented by this contract pass; it
does not assert that every external service or every possible consultant task
has been exercised end-to-end.
