# Project Component Upgrade Contract

Status: candidate platform contract for governed review.

## Purpose

Define the minimum safe mechanism for projecting a centrally managed
SkillFoundry component into an existing consultant project without overwriting
project-owned work.

The contract deliberately generalizes the repository's proven patch safety
pattern (hash verification, dry run, targeted backup, rollback, fail-closed
conflict handling) instead of using timestamp/robocopy-style synchronization.

## Ownership classes

Every release file has exactly one ownership class:

- `central-managed` — SkillFoundry may update the file only when its current
  hash still equals the hash last installed by SkillFoundry, or when it already
  equals the incoming release.
- `project-owned` — SkillFoundry may seed the file only when absent. Once a
  project has a file at the target path it is never overwritten by an upgrade.

There is no implicit shared/merge ownership in schema v1. A file that needs a
three-way semantic merge is a conflict and requires explicit future design.

## Release bundle

A release directory contains `release.json` and its referenced payload files.
The manifest is JSON to keep the executable path stdlib-only.

```json
{
  "schema_version": 1,
  "release_id": "architecture-diagramming-2.4.0",
  "component_id": "architecture-diagramming",
  "version": "2.4.0",
  "files": [
    {
      "source": "payload/.cursor/skills/architecture-diagramming/SKILL.md",
      "target": ".cursor/skills/architecture-diagramming/SKILL.md",
      "ownership": "central-managed",
      "sha256": "<64 hex characters>"
    },
    {
      "source": "payload/project/PROJECT_CONTEXT.md",
      "target": "project/PROJECT_CONTEXT.md",
      "ownership": "project-owned",
      "sha256": "<64 hex characters>"
    }
  ]
}
```

All payload SHA-256 values are verified before planning or applying.

## Installed state

After a successful apply, project-local technical state is written to:

`<project>/.skillfoundry/components/<component_id>.json`

It records the installed release and the observed hash for each declared target.
This is technical provenance, not customer knowledge.

## Plan semantics

`sf-upgrade plan` classifies every target as one of:

- `create`
- `update`
- `no-change`
- `seed-project-owned`
- `preserve-project-owned`
- `conflict-unmanaged-existing`
- `conflict-project-modified`
- `conflict-non-file`

Any conflict makes plan return non-zero and blocks apply.

## Backup and rollback

Before writes, changed targets plus the component state file are copied to:

`<project>/.sf-upgrade-backup/<component_id>-<UTC timestamp>/`

If apply fails after backup, rollback runs immediately. Operators can also run
rollback explicitly with the backup path.

## Safety boundaries

- absolute paths, `..`, `.git` targets, and symlink traversal are rejected;
- mtimes are never used for ownership or freshness decisions;
- project-owned content is never overwritten;
- central-managed local edits are conflicts, not force-overwritten;
- schema v1 has no delete semantics; a new release may not silently omit a
  previously installed central-managed path;
- the tool never stages, commits, pushes, promotes, or releases Git content.

## Commands

```bash
./scripts/sf-upgrade plan --bundle <release-dir> --project <project-dir>
./scripts/sf-upgrade apply --bundle <release-dir> --project <project-dir> --dry-run
./scripts/sf-upgrade apply --bundle <release-dir> --project <project-dir>
./scripts/sf-upgrade rollback --project <project-dir> --backup <backup-dir>
```

## Deferred under YAGNI

Not implemented in schema v1: automatic deletion, three-way content merge,
semantic merge of project overrides, remote distribution, release signing, or
background update scheduling. They require separate verified requirements and
security/governance design.
