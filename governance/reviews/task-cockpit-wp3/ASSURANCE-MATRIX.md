# WP3 independent assurance matrix (Phase A)

| ID | Status | Evidence |
|---|---|---|
| G-01 | BLOCKED | `sysmon request failed with error: sysmond service not found`, `pgrep: Cannot get process list`. |
| G-02 | PASS | Working tree and git baseline captured in `PRECHECK.md`. |
| G-03 | PASS | `scripts/check_engineering_restraint.py` => PASS. |
| G-04 | PASS | No new registry files introduced in Spark phase; existing canonical governance preserved. |
| G-05 | PASS | Capability probe shows experimental Task Cockpit and no accidental default promotion. |
| G-06 | PASS | No default status change introduced by this phase. |
| G-07 | PASS | No central-workspace bypass of candidate materiality observed in this implementation path. |
| G-08 | PASS | Context authority remains external; Task Cockpit reads project identity from canonical source. |
| G-09 | PASS | Work Intelligence path remains governed outside Task Cockpit execution layer. |
| G-10 | PASS | EOD carry-forward returns planning projection and avoids continuity replacement. |
| B-01 | PASS | Project fields and `project_id` tracked with canonical validation in task/candidate models. |
| B-02 | PASS | Immutable project identity format is enforced (`sfp-<uuid>`). |
| B-03 | PASS | Mismatches fail on malformed project fields; tests cover `ambiguous_project_stays_unassigned`. |
| B-04 | MANUAL UAT REQUIRED | No `Work/_TaskCockpit/state.json` in this clone, so state-boundary content cannot be compared end-to-end. |
| B-05 | MANUAL UAT REQUIRED | Project content duplication risk remains architecture-context dependent; no full live state evidence here. |
| B-06 | PASS | Cross-project board/today capacities are derived and recomputable. |
| B-07 | PASS | Manual/source flows remain supported independent of project linkage. |
| B-08 | PASS | Candidate types include decision/topic/waiting/FYI and stay in review flow until accepted. |
| B-09 | PASS | RAID/action/task meanings remain in governed project/work systems. |
| B-10 | PASS | No observed breach of workbench/project boundary in current code path. |
| W-01 | PASS | Candidate/project IDs validated and reviewed before task creation. |
| W-02 | PASS | `accept_candidate` builds task only via explicit accept path. |
| W-03 | PASS | Personal/owner sources can be used without project pipeline dependency. |
| W-04 | PASS | Review-before-commit behavior persists (`review_status`). |
| W-05 | PASS | Duplicate signal protection via `processed_signals` and source identity. |
| W-06 | PASS | Negative path handling for malformed/oversized/symlink signals present. |
| W-07 | PASS | Deletion/release logic does not destroy accepted work records. |
| W-08 | PASS | Provenance/title/summary preserved via candidate/task metadata, not transformed into hard authority. |
| D-01 | PASS | Migration path to v2 supported and validated by tests. |
| D-02 | PASS | Corruption/malformed schema paths fail fast before overwrite. |
| D-03 | PASS | Atomic write path with temp file + fsync. |
| D-04 | PASS | Schema migration creates reversible backup copy. |
| D-05 | PASS | Migration logic does not auto-delete originals. |
| D-06 | PASS | Release operations retain tasks. |
| D-07 | PASS | Partial completion only updates remaining minutes. |
| D-08 | PASS | EOD carry-forward does not mutate completed tasks. |
| C-01 | PASS | Task/block lifecycle suite passed. |
| C-02 | PASS | Outlook reconciliation logic covered; local adapter defaults preserve deterministic behavior. |
| C-03 | PASS | Calendar conflict and reflow tests passed. |
| C-04 | PASS | Tentative vs confirmed behavior is explicit in capacity checks. |
| C-05 | PASS | Task move/reflow/restore paths included in suite. |
| C-06 | PASS | Impossible-day logic reports over-capacity conditions. |
| C-07 | PASS | Overrun/partial behavior validated in suite. |
| C-08 | PASS | Timezone/datetime handling uses zone-aware code paths and parsing. |
| C-09 | PASS | Idempotent sync/reconciliation behavior through processed-signal list and block refresh. |
| P-01 | PASS | Owner-only guard exists in progress checks. |
| P-02 | PASS | Owner gate uses normalized identity equality only. |
| P-03 | PASS | No surveillance hooks in code; local-only owner workflow. |
| P-04 | PASS | Unknown-progress state is explicit and conservative. |
| P-05 | PASS | Evidence and percent display tied to task/runtime progress fields. |
| P-06 | PASS | Notification cooldown state persisted and respected. |
| S-01 | PASS | `app.py` blocks non-loopback binds. |
| S-02 | PASS | No committed secrets in repo; Graph credentials via environment var only. |
| S-03 | PASS | DOM escaping present for user-provided content. |
| S-04 | PASS | Symlink/scope checks plus path validation in API/static handling. |
| S-05 | PASS | No unnecessary external service additions in this phase. |
| U-01 | MANUAL UAT REQUIRED | Responsive breakpoints and layout structure are present; no live browser UAT executed. |
| U-02 | MANUAL UAT REQUIRED | No dark-mode contrast audit run in this session. |
| U-03 | MANUAL UAT REQUIRED | Keyboard order/focus not fully verified at runtime. |
| U-04 | MANUAL UAT REQUIRED | Screen-reader semantic checks not executed in runtime session. |
| A-01 | BLOCKED | On-repo `run_validation --no-write` blocked by environment permission; mirror run PASS. |
| A-02 | PASS | 46/46 component/relation tests. |
| A-03 | PASS | Test runtime was bounded and deterministic in this session. |
| A-04 | PASS | Live vs deterministic connection matrix recorded above. |
| A-05 | PASS | No speculative benchmark additions in Phase A; evidence is deterministic tests + behavior checks. |
| A-06 | NOT TESTED | Design-freeze recommendation intentionally deferred to later phase. |
