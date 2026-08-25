# Task Cockpit WP3 Phase C final independent review

Date: 2026-08-25
Review mode: independent assurance only
Branch reviewed: `codex/task-cockpit-owner-pilot-wp1`
HEAD reviewed: `342060fe97a4aecbe78fea6d96d08b5df1947344`

## Executive conclusion

The Phase B classification as architectural overlap without material runtime
customer data is supported: no Task Cockpit state exists at the repository-local,
feature-worktree sibling Work, canonical sibling Work, or configured override
locations. No migration was required or performed.

The implemented direction is also sound in part. Schema v3 rejects project title,
summary, finish-line, and evidence fields; personal tasks retain their complete
WP1/WP2 model; Today and Board are derived execution views; and task/block,
Outlook-adapter, capacity, EOD, persistence, retry, security, and owner-gating
regressions pass.

The project boundary is not safe enough to freeze. Direct independent probes found
that syntactically valid but unresolved project IDs are accepted, project IDs are
mutable, project labels can remain bound to a different ID, cross-project signal
deduplication omits project identity, and free-form/nonexistent references can be
used while candidate meaning is erased. Those behaviors allow wrong-project
execution attribution and make the reference-only boundary structurally apparent
but not authoritatively bound.

**Does Task Cockpit now cleanly extend SkillFoundry as the owner's execution layer
without becoming a competing project/customer source of truth?**

No. It cleanly extends personal execution and most scheduling behavior, but the
project-linked path can still misbind or collapse project state. A small boundary
correction package is required before owner UAT with project/customer data.

## Findings

### F-01 - HIGH - Project identity is format-checked, not canonically bound or immutable

Affected code: `task_cockpit/models.py:72`, `task_cockpit/service.py:60`,
`task_cockpit/service.py:82`, and `task_cockpit/signals.py:39`.

Observable evidence: a disposable probe supplied a syntactically valid
`sfp-<uuid>` that had no canonical `.skillfoundry/project.json`; `add_task`
accepted it. A subsequent `update_task` changed that task from project ID A to
project ID B while the stored project label remained project A. Malformed IDs and
labels without an ID were correctly rejected, proving that only syntax and
presence are enforced.

Impact: execution state, Today/Board attribution, and Outlook projection can be
attached to the wrong or nonexistent project. This fails the immutable identity
and fail-closed mismatch contract.

Smallest recommended correction: reuse `read_project_identity` for every
project-binding entry point, persist one verified ID/slug binding, and make
`project_id`, project label, and authoritative reference immutable after creation.
Reject direct or mismatched bindings instead of accepting format-valid values.

### F-02 - HIGH - Cross-project candidate deduplication omits project identity

Affected code: `task_cockpit/models.py:182`, `task_cockpit/service.py:131`,
`task_cockpit/service.py:241`, and `task_cockpit/signals.py:86`.

Observable evidence: two synthetic project candidates used the same
`source_type` and `source_id` but different canonical-format project IDs and work
items. The second was reported as a duplicate of the first, only one candidate was
retained, and the returned record belonged to project A. The current key is only
`source_type:source_id`; the Project Context Manager contract requires project
identity in the source identity.

Impact: a project B signal can be suppressed by or resolved to project A. This is
a cross-project isolation and provenance failure and can contaminate the derived
execution view.

Smallest recommended correction: namespace project-linked candidate and processed
signal identities by verified `project_id`, then add a fail-closed collision test
for identical source IDs across projects. Keep personal signals in an explicit
personal namespace.

### F-03 - HIGH - A free-form value satisfies the stable-reference boundary

Affected code: `task_cockpit/models.py:76`, `task_cockpit/models.py:153`,
`task_cockpit/service.py:211`, and `task_cockpit/signals.py:42`.

Observable evidence: a project task accepted a sentence containing synthetic
customer requirement text as `source_ref`. Project association also accepted a
project-local-looking path that did not exist. No check establishes that the
reference is a locator, resolves inside the bound project, or identifies an
approved Context/Work Intelligence record.

Impact: project semantics can be smuggled into the consultant-global store through
a field labelled as a reference, or a project task can point nowhere. The claimed
reference-only boundary therefore does not prove project authority or traceable
provenance.

Smallest recommended correction: define the smallest accepted locator contract
and verify it against the bound project. Prefer a canonical work-item ID plus a
project-local approved-record locator; reject arbitrary text and nonexistent or
cross-project paths. Do not activate Work Intelligence merely to satisfy this.

### F-04 - HIGH - Project association can erase candidate meaning before authority exists

Affected code: `task_cockpit/service.py:198` through
`task_cockpit/service.py:221`.

Observable evidence: a pending personal candidate with a title and summary was
associated to a valid synthetic project identity and a nonexistent work-item
reference. The operation succeeded and persisted empty title and summary fields.
No project-authority record, backup, or retained source snapshot existed.

Impact: owner-captured meaning can be lost during a nominally safe association,
creating the hidden data-loss condition Phase C was required to exclude.

Smallest recommended correction: make association transactional and fail until
the authoritative project record/reference exists. Retain the pending candidate
unchanged until that check succeeds; then store only the verified reference.

### F-05 - MEDIUM - Empty default evidence falsely blocks a safe legacy reference record

Affected code: `task_cockpit/store.py:149` through
`task_cockpit/store.py:174`.

Observable evidence: a schema-v2 reference-only project task containing the normal
empty evidence object (`kind=none`, blank value and note) raised the governed
migration error. `_nonempty` treats every nonempty dictionary as semantic content.
The original file was preserved, so this is not destructive.

Impact: a safe reference-only legacy state can be unnecessarily blocked from the
documented v3 normalization path.

Smallest recommended correction: evaluate evidence fields semantically, using the
same content rule as the v3 model, instead of dictionary truthiness.

## Independent verification results

- Complete Task Cockpit suite: PASS, 56/56 in 1.510 seconds.
- Original WP3 landscape tools: PASS, 7/7 in 0.844 seconds.
- WP3B+C convergence tools: PASS, 12/12 in 1.280 seconds.
- Total independently rerun component/package tests: 75/75 PASS.
- Engineering-restraint checks: 42 PASS, 0 FAIL.
- Capability catalogue: PASS, 47 canonical records and one experimental,
  non-default Task Cockpit record.
- Onboarding synchronization: PASS.
- Python compile and JavaScript syntax: PASS.
- Git tracked/cached diff checks and untracked whitespace scan: PASS.
- Loopback refusal: PASS; non-loopback launch returned 2 and created no state.
- Secret, credential-value, product symlink, and personal absolute-path scans:
  PASS with no findings.
- Boundary fixtures: reference-only A, semantic-content C, ambiguous-label C.
- Original overlap probe against the component: review finding,
  `POSSIBLE PARALLEL PROJECT WORK-INTELLIGENCE PATH`.

## Governed validation limitation

The exact in-place `run_validation.py --no-write` run produced
`overall_status=FAIL`, `failure_count=1`, fingerprint
`fe0468c4e88d977eecc04956ccf47d289779864dad1afcd040831876edc3b7ae`,
and 411 governed files. The sole failure was not an assertion: the sandbox denied
`test_onboarding_governed_facts.py` a temporary write to the live feature-worktree
release manifest. Phase C did not grant that prohibited product write.

The same sole check was run through the validator's exact disposable-mirror helper
and passed 4/4. A minimized full mirror retained the identical 411-file fingerprint
but lacked five non-fingerprinted repository runtime inputs, so it is not reported
as a full PASS. The full in-place governed-validation status is therefore
`BLOCKED` for this read-only review, not inferred as PASS.

## Claim disposition

1. Schema-v3 project state is execution/reference-shaped: PARTIAL; semantic fields
   reject, but arbitrary references bypass the intended boundary.
2. Project semantics remain with project authority: FAIL; identity and reference
   binding are not enforced.
3. Personal tasks retain full WP1/WP2 behavior: PASS.
4. No runtime migration was required: PASS; no state exists. Hidden migration/data
   loss conditions: FAIL through F-04 and F-05.
5. Candidate Inbox is not a second project Work Intelligence authority: FAIL until
   project-scoped identity and verified references are enforced.
6. Context Manager, RAID, continuity, and Work Intelligence implementations were
   not duplicated or activated: PASS structurally.
7. Project IDs/references fail closed: FAIL.
8. Today/Board is a derived execution view: PASS structurally, but input attribution
   can be contaminated by F-01 and F-02.
9. Provenance remains traceable: FAIL across cross-project deduplication and
   unvalidated references.
10. WP1 task/block separation, partial completion, scheduling, reflow, and
    deterministic Outlook reconciliation are unchanged: PASS.
11. Owner-only Progress Watcher gating and cooldown remain intact: PASS.
12. Atomic persistence, retry, symlink rejection, and local security remain intact:
    PASS; project deduplication/isolation remains FAIL.
13. No secrets, real customer payload, or new infrastructure were introduced:
    PASS by static inspection and scans.
14. YAGNI/Ponytail was respected in component shape: PASS; the smallest missing
    connection-first reuse is canonical project binding, not new infrastructure.

## BLOCKED and NOT TESTED integrations

- Live Autodesk Outlook calendar and mail: BLOCKED; no approved connection/token.
- Live Teams ingestion: BLOCKED; no approved connection.
- Browser/OS notification delivery: NOT TESTED.
- Miro: NOT TESTED and out of scope.
- Keyboard-only, screen-reader, and final contrast assessment: MANUAL UAT REQUIRED.

Deterministic Outlook adapters are evidence for adapter semantics only and are not
reported as live Autodesk Outlook validation.

## Worktree integrity

- Product manifest hash before and after tests:
  `21cae081c2c9f3ec5a35027e2cfbfc503fd89b531433b0daa390f612fbc6c485`.
- Pre-existing tracked diff hash before and after tests:
  `b570edb77cc0677f87b4619c4a58f8bbf8e1ea9468a698fe3245a3fbf7291a68`.
- Staged paths before and after tests: 0.
- Product code changes by Phase C: none.
- Runtime/customer state changes by Phase C: none.
- Commit, push, merge, or promotion: none.

## Freeze and next engineering decision

Schema v3 and the SkillFoundry project boundary should not be frozen in their
current form. One narrow correction package is justified for F-01 through F-05,
with focused regression tests. No broader architecture, new service, database,
OAuth flow, automatic Work Intelligence activation, or WP4 feature package is
justified.

<!-- freeze-gate-token: NOT READY - FIX REQUIRED -->

**NOT READY — FIX REQUIRED**
