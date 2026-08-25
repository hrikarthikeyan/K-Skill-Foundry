# Task Cockpit Owner Pilot

Experimental, local-only SkillFoundry owner pilot for managing a specific task
master beside visible calendar capacity. It is non-default and inactive unless
the owner explicitly launches it.

## Launch

```sh
./scripts/task-cockpit
```

The server refuses non-loopback binding. State defaults to the canonical sibling
`../Work/_TaskCockpit/state.json`, outside the SkillFoundry Git repository. Override the
work root with `SKILLFOUNDRY_WORK_ROOT` or the exact state file with
`SKILLFOUNDRY_TASK_COCKPIT_DATA`.

Only one Task Cockpit server may own a given state file. A second launch against the
same file fails closed before serving requests; use a different `--data` file for a
separate local pilot. Ownership is held by an OS-managed sidecar lock and is released
when the server exits, including after an abnormal process termination. The `.lock`
sidecar can remain after exit and is harmless; do not delete it while a server may be
running. If a launch reports the state as owned after confirming no server process is
running, retry the launch rather than editing the state or lock file.

## Optional approved Outlook connection

Set `outlook_mode` to `graph` in the local state only when an existing approved
Microsoft connection can supply `SKILLFOUNDRY_GRAPH_ACCESS_TOKEN`. The cockpit
does not acquire, refresh, or persist credentials. Task blocks are private/busy
and carry stable task/block metadata for move/delete reconciliation.

## Owner Progress Watcher

Progress Watcher is disabled by default. Enabling it also requires equal,
non-empty runtime values for `SKILLFOUNDRY_TASK_COCKPIT_OWNER_IDENTITY` and
`SKILLFOUNDRY_TASK_COCKPIT_CURRENT_IDENTITY`. Local JSON cannot grant owner
access. Browser notification permission is requested only through the explicit
`Enable alerts` action.

## Boundaries

- Personal/internal owner tasks may remain full local records.
- Project-linked records are schema-v3 reference/execution records: immutable
  `project_id`, stable `work_item_id` or source reference, and execution fields.
  Project title, summary, finish-line meaning, and evidence content stay in the
  authoritative project system; the cockpit derives a display label from the
  stable reference.
- Legacy state containing project semantic content fails closed without changing
  the original file and requires a separately governed migration decision.
- No Teams ingestion, add-in, webhook, daemon, background service, or database.
- No credential storage or OAuth implementation.
- File and sent-email progress evidence only; Miro is deferred.
- Local JSON is the task master; deleting an Outlook block never deletes a task.
- Human owner UAT and an independent review are required before acceptance.

## Tests

```sh
python3 skill-foundry-central/components/task-cockpit/tests/run_tests.py
```
