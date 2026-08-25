# Task Cockpit WP3 Final Independent Re-review

Reviewed: 2026-08-25T10:17:12Z
Branch: `codex/task-cockpit-owner-pilot-wp1`
HEAD: `342060fe97a4aecbe78fea6d96d08b5df1947344`

## Verdict

**NOT READY — FIX REQUIRED**

The remediation fixes important parts of the original Phase C findings: governed create/accept boundaries now validate approved Work Intelligence records, project-linked models reject semantic content, deduplication distinguishes different valid project IDs, association validates before clearing content, and default empty evidence no longer falsely blocks v2 migration.

Design freeze is still unsafe. Independent adversarial review reproduced seven material defects, including three that bypass the intended SkillFoundry authority boundary. A valid project candidate also cannot be accepted through the actual owner UI.

## Answer to the governing question

**No.** Task Cockpit is structurally closer to an owner execution layer, but it does not yet cleanly extend SkillFoundry without competing with or bypassing project authority. Schema-v3 state can assert arbitrary project references without a canonical root, copied roots sharing one project ID are accepted and collapsed by deduplication, and execution mutations continue after canonical identity disappears. The UI-to-authority connection is incomplete because project acceptance requires a `project_root` that the UI cannot provide.

## Findings

### RR-01 — HIGH — Duplicate immutable project identities are accepted

Affected: `task_cockpit/projects.py:21`, `task_cockpit/service.py:126`, `task_cockpit/models.py:182`.

Evidence: an independently created project root was copied to a sibling root with the same `.skillfoundry/project.json` and approved record. Both roots passed `validate_project_binding`; the second candidate was silently reported as a duplicate and only one candidate remained. Canonical `scripts/project_context.py:258` already fails closed with `find_duplicate_project_id`, but Task Cockpit does not use that guard.

Impact: copied or ambiguous project roots collapse into one deduplication namespace and can mix execution signals across distinct folders.

Smallest correction: reuse the existing canonical duplicate-ID check at every Task Cockpit project binding boundary and reject ambiguity before deduplication or state mutation.

### RR-02 — HIGH — Persisted schema-v3 state bypasses canonical project authority

Affected: `task_cockpit/store.py:120`, `task_cockpit/models.py:69`.

Evidence: a schema-v3 state containing a formatted `project_id`, arbitrary project label, and nonexistent `work_item_id` loaded successfully. Store validation calls model validation only; it cannot prove a canonical root or approved Work Intelligence record.

Impact: file ingestion, migration, manual recovery, or corruption can establish project-linked state that no governed service ingress would accept.

Smallest correction: resolve project IDs through the existing canonical project context/identity mechanism during load and migration, validate the approved record, and fail closed on missing, duplicated, or stale authority.

### RR-03 — HIGH — Stale project references do not fail closed during execution mutations

Affected: `task_cockpit/service.py:103`, `task_cockpit/service.py:324`, `task_cockpit/service.py:380`.

Evidence: after valid task creation, deleting the temporary project identity file did not prevent `update_task(status=doing)` or `create_block`; both mutations persisted. Equivalent block completion and reflow paths also lack project authority revalidation.

Impact: Task Cockpit can continue scheduling and changing project execution state after the canonical identity/reference is missing, moved, duplicated, or invalid.

Smallest correction: resolve and revalidate existing canonical authority before every project-linked mutation, using existing project identity and approved Work Intelligence APIs rather than a new store.

### RR-04 — HIGH — Valid project candidates cannot be accepted through the owner UI

Affected: `web/app.js:159`, `web/app.js:274`, `app.py:66`, `task_cockpit/service.py:191`.

Evidence: a valid project candidate displayed in Candidate Inbox. Clicking **Accept** issued an empty override payload and returned HTTP 400: `project-linked mutation requires project_root for canonical binding`. No HTTP association endpoint exists, and the edit flow also omits `project_root`.

Impact: the primary remediated project-candidate workflow is not usable by the owner pilot.

Smallest correction: connect the server to the existing canonical project registry so it resolves the root from immutable project ID; do not expose an arbitrary filesystem-root field to the browser.

### RR-05 — HIGH — Concurrent requests can silently lose state

Affected: `app.py:10`, `task_cockpit/service.py:71`, `task_cockpit/store.py:48`.

Evidence: two synchronized `add_task` calls both completed without error, but only one task remained. `ThreadingHTTPServer` permits concurrency while the store lock covers each `load` and `save` separately, not the read-modify-write transaction.

Impact: tasks, candidates, blocks, processed signals, or notification cooldowns can be overwritten under ordinary concurrent UI/background activity.

Smallest correction: add one store transaction primitive that holds the existing lock across load, mutation, validation, and atomic save; migrate mutating service methods to it.

### RR-06 — HIGH — Outlook creation can become orphaned after local save failure

Affected: `task_cockpit/service.py:324`.

Evidence: a recording Outlook adapter successfully created one event; simulated `store.save` failure left zero local blocks and one remote event.

Impact: retries can create duplicate calendar blocks and local/Outlook reconciliation loses ownership evidence.

Smallest correction: use an idempotency/recovery key already present in block metadata and compensate by deleting the newly created event when local persistence fails.

### RR-07 — MEDIUM — Project association can irreversibly lose source provenance

Affected: `task_cockpit/service.py:239`.

Evidence: a personal candidate with a source URL and blank `provenance_ref` was associated to a project. Association replaced `source_ref` with the approved record and cleared title/summary; the original URL was no longer present. The supplied regression fixture always populated `provenance_ref` and did not exercise this case.

Impact: source traceability depends on optional upstream duplication of the locator.

Smallest correction: before replacing `source_ref`, preserve it in `provenance_ref` when the latter is blank.

### RR-08 — MEDIUM — Duplicate block IDs are accepted

Affected: `task_cockpit/service.py:324`, `task_cockpit/store.py:126`.

Evidence: two blocks with ID `B-DUP` were created and loaded successfully. ID-based update/release/progress operations select the first match.

Impact: the wrong local block or Outlook event can be mutated.

Smallest correction: reject duplicate block and external-event IDs during creation and state validation.

## Positive assurance

- Complete Task Cockpit suite: 67 passed, 0 failed.
- WP3 landscape tools: 7 passed, 0 failed.
- WP3B+C convergence tools: 12 passed, 0 failed.
- Governed validation in a disposable byte mirror: PASS, `failure_count=0`, 413 governed files.
- Engineering restraint: 42 checks passed.
- Capability catalogue: PASS, 47 canonical records and 6 governed skill packages.
- Onboarding sync: PASS.
- `git diff --check` and cached diff check: PASS; staged count remained 0.
- Security/credential/absolute-path scan over Task Cockpit runtime and launchers: no matches.
- Responsive local UAT at 390×844: no page-level horizontal overflow.
- Representative contrast ratios: body 17.76:1, muted text 9.80:1, primary action 5.90:1, sync badge 12.01:1.

## Unverified boundaries

- Live Autodesk Outlook/Graph connectivity: NOT TESTED; local deterministic adapters are not live proof.
- Screen-reader workflow: NOT TESTED.
- Owner keyboard/focus sign-off: INCONCLUSIVE; pointer flow worked, but automated Enter/Space activation did not open the dialog and a real assistive-technology session was not available.
- Owner acceptance: NOT PERFORMED.

## Freeze recommendation

Do not freeze schema v3 or promote the Task Cockpit owner pilot. One focused, connection-first remediation package is justified for RR-01 through RR-08, followed by a fresh independent re-review and owner UAT. No architecture expansion, new service, database, or OAuth infrastructure is justified.
