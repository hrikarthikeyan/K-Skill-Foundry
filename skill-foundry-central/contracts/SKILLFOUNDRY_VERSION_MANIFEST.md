# SkillFoundry Canonical Version Manifest Contract

Status: candidate platform contract for governed review.

## Purpose

SkillFoundry must have one machine-readable answer to **"what platform version
is this checkout?"**. File names, onboarding deck labels, SharePoint modified
dates, and Git commit dates are useful provenance but are not platform version
identifiers.

The canonical record is:

`skill-foundry-central/releases/skillfoundry.manifest.json`

The first canonical platform record uses independent semantic versioning. This
intentionally does not reuse the existing onboarding deck's `v1.21` label.

## Required fields

- `schema_version` — manifest schema, currently `1`.
- `product` — exactly `SkillFoundry`.
- `version_scheme` — `independent-semver`.
- `platform_version` — semantic version.
- `release_id` — stable release identifier.
- `release_date` — ISO `YYYY-MM-DD` date.
- `status` — `pilot`, `preview`, `supported`, or `deprecated`.
- `authority.managed_by` — responsible platform owner/team.
- `authority.canonical_path` — must point back to the canonical manifest path.
- `compatibility_contracts` — schema versions required by the safe component
  update mechanism.
- `documented_runtime_surfaces` — surfaces currently documented by SkillFoundry;
  this list does not claim that every external product behaviour was runtime
  tested in the current checkout.

## Validation

```bash
./scripts/sf-version check
./scripts/sf-version show --json
```

The central validation runner includes the manifest check and its deterministic
unit test. A malformed, missing, or non-canonical manifest fails validation.

## Version change rule

Do not infer a new version from mtimes. Change `platform_version`, `release_id`,
`release_date`, and release notes deliberately when a governed SkillFoundry
platform release is made. Capability/package versions may be introduced later
as their own registry and are not silently invented by this contract.
