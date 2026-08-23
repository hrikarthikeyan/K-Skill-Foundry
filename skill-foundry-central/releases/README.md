# SkillFoundry releases

This directory is the canonical home for machine-readable SkillFoundry release
identity and governed component release manifests.

## Platform identity

`skillfoundry.manifest.json` is the single authoritative platform version
record. Validate it with:

```bash
./scripts/sf-version check
```

Onboarding deck filenames and SharePoint modified timestamps are not platform
version identifiers.

## Component releases

Governed component release bundles used by `sf-upgrade` follow
`../contracts/PROJECT_COMPONENT_UPGRADE.md`. Every projected file declares
`central-managed` or `project-owned` ownership and a SHA-256 digest.

Capability contracts are versioned in `../catalog/capabilities.yaml`. Packaged
skills carry their package governance metadata in each skill's `onboarding.yaml`.
The catalogue remains the single implementation registry; skill-local metadata
does not create a second routing registry.

## Health check

Use `./scripts/sf-doctor` for a read-only consultant-facing platform health
summary. The contract and status semantics are defined in
`../contracts/SKILLFOUNDRY_DOCTOR.md`. Central regression validation runs the
Doctor's deterministic test suite, not workstation-specific live prerequisite
checks.

## Project identity and continuity safety

SkillFoundry 0.3.0 adds immutable per-project identity and handoff schema v2.
The governing contract is `../contracts/PROJECT_IDENTITY_AND_HANDOFF_SAFETY.md`.
`Continue` blocks cross-project handoffs and reports stale/unverified handoffs
before their state is trusted.

## Runtime parity and governed documentation facts

SkillFoundry 0.4.0 keeps the 0.3.0 project-identity/handoff contract unchanged
and closes the next two hardening gaps: all five declared AI runtime surfaces
now carry the same continuity-v2 safety semantics, and machine-verifiable
onboarding/current-state facts are checked against canonical sources.

Use `python scripts/sf_docs_guard.py check` for the read-only parity/drift gate.
Central validation runs the guard and its deterministic regression tests.

## Validation-harness portability hotfix

SkillFoundry 0.4.1 is a test-harness-only corrective release. It does not
change production/runtime Document Export behavior or the blockers 7+8 runtime
continuity and documentation-governance design from 0.4.0.

The Document Export setup-wrapper integration test now assigns a temporary
`HOME` while it runs the real wrapper. The shared prerequisite checker validates
governed per-user paths under `~/.ai-native-lc`; isolating `HOME` prevents false
failures when central validation is executed inside a sandbox or CI runner that
cannot write-probe the account's real home directory.

The wrapper, prerequisite manifest, shared Project Start Gate, and production
managed-path behavior are unchanged.

## Central validation assurance hardening

SkillFoundry 0.5.0 closes blockers 9 and 10 in the deterministic assurance
layer without changing consulting capability routing or production artifact
runtimes.

1. **Mandatory checks fail closed.** Every global validator/regression command
   declared by the canonical central runner is required. If one of those files
   is missing, the validation record contains an explicit
   `missing-required-check` failure and overall validation fails. A missing
   validator can no longer disappear from the report and still allow PASS.
2. **Validation commands are bounded and always produce a verdict.** Unit and
   global validation subprocesses use a per-command timeout (300 seconds by
   default, configurable with `--command-timeout-seconds`). Timeout and process
   launch errors are captured as structured FAIL results, including the command,
   reason, timeout value, and available partial output.

These checks implement the existing fail-closed and honest-evidence principles
in `governance/TESTING_STANDARD.md`; they do not add a new approval system and
do not replace required human promotion/release decisions.

## Validation evidence integrity

SkillFoundry 0.6.0 closes blockers 11 and 12 in the release-evidence layer.

1. **A PASS is bound to the exact governed platform snapshot.** Central
   validation records a deterministic SHA-256 repository fingerprint and the
   governed file count. `python3 scripts/sf_validation_evidence.py check`
   recomputes that fingerprint and fails closed if a governed file changed, if
   the last result was not PASS, or if the record predates fingerprint-aware
   evidence. This is a freshness/integrity check only; human promotion approval
   remains mandatory.
2. **History records are append-only by run identity.** Each validation run gets
   a microsecond-resolution + random run ID. History files are created
   exclusively, so a repeated/colliding run ID cannot overwrite an existing
   record. `LAST_VALIDATION.json` and `.md` remain mutable convenience pointers
   to the newest written record.

The fingerprint intentionally excludes validation-history/LAST files, intake
packages, backups, session artifacts, and `governance/reviews/` evidence so
those volatile or post-validation records do not invalidate an unchanged
platform runtime snapshot.

## Release-readiness onboarding and test coverage

SkillFoundry 0.7.2 closes blockers 13 and 14 exposed by the post-0.6 full
health audit.

1. **Onboarding consistency is a mandatory release check.** Canonical central
   validation runs `python scripts/onboarding_sync.py --check`. The check now
   compares the actual generated onboarding source artifacts with current
   capability and runtime-surface facts. Platform SemVer/release metadata that
   is not rendered into onboarding no longer produces false drift. Binary PPTX
   regeneration remains an environment-dependent deliverable step and is not a
   prerequisite for this source-consistency gate.
2. **Governed regression tests cannot silently sit outside the canonical gate.**
   The previously uncovered CCI boundary, onboarding synchronization, and
   Wave-1 integration regressions are mandatory global checks. The onboarding
   synchronization regression is executed in a disposable repository mirror
   because it deliberately tests apply/idempotency paths. A meta-regression
   fails if any `scripts/test_*.py` file exists without a canonical central
   validation entry.
3. **CCI trigger evidence is governed without patching managed runtime mirrors.**
   The trigger-boundary contract formerly referenced from an intake integration
   pack is now stored under the governed Cursor CCI reference surface. The
   existing Codex/agents runtime surface remains read-only to this installer;
   canonical validation continues to verify its existing CCI skill/script parity.

SkillFoundry 0.7.2 supersedes the rolled-back 0.7.1 installer attempt. The
0.7.1 package exposed a macOS `/var`-to-`/private` temporary-path alias while
building an isolated validation mirror; 0.7.2 normalizes the comparison root
before deriving mirror-relative paths.

These changes strengthen release assurance only. They do not change customer
project ownership, consulting methodology, capability availability, or human
promotion authority.

## 0.7.3 — Baseline reconciliation / blocked-candidate quarantine

- Detaches the Personalized Consulting Companion from canonical SkillFoundry runtime discovery, capability routing, validation registration, shared AI instructions, operational wrappers/workflows, and centrally managed component/policy paths.
- Preserves the exact detached candidate material under `skill-foundry-intake/candidates/personalized-consulting-companion-v0.1.1/quarantine/runtime-detached-v0.7.3/` with SHA-256 evidence.
- Keeps the candidate BLOCKED pending provenance/rights resolution. Detachment is not approval, promotion, activation, or release.
- Adds a fail-closed canonical regression preventing blocked Companion material from silently re-entering approved platform surfaces.
- Regenerates onboarding source state and validation evidence only after the detached platform passes canonical validation.
- Leaves historical governance/session/validation evidence unchanged, including the promoted-record ambiguity that still requires a separate human decision.

## 0.7.4 — Project state and evidence governance

- Adds a governed `governance/OPEN_ITEMS.md` register so unresolved work discovered in ChatGPT/Copilot conversations has an explicit project backlog and closure criterion.
- Adds `EVIDENCE_RETENTION_POLICY.md` to separate platform source, generated onboarding, current validation pointers, append-only validation history, governance evidence, candidate/quarantine material, package archives, session archives, and upstream mirrors.
- Adds a narrow managed `.gitignore` block only for validation-history JSON, intake ZIP/PYZ packages, and session archives that remain retained in SharePoint/OneDrive but are not canonical platform source.
- Adds `sf_retention_audit.py` plus deterministic regression coverage and makes both mandatory central-validation checks.
- Does not delete evidence, alter candidate/quarantine state, touch `LATEST_HANDOFF.md`, or grant any promotion/release approval.

## 0.7.5 — Context automation foundation

- Adds a governed Project Context Manager contract and JSON envelope schema that extend existing project identity and Universal Work Continuity controls rather than replacing them.
- Adds `sf_context_manager.py` with deterministic validate, ingest, approve, status, and governance-check commands. Automated adapters stage only in project `Inbox`; project `Context` changes require explicit human approval.
- Enforces immutable project-ID routing, source-system/source-ID provenance, occurred/captured timestamps, SHA-256 deduplication, fail-closed conflicting source identities, and tamper detection before approval.
- Adds `governance/TASK_REGISTER.json` and formally registers `TASK-001` as the Context Manager research/pilot task recovered from the 2026-08-20 project discussion.
- Retains the v0.7.4 full-system audit as governed evidence, closes Blocker 15, and narrows CTX-01 to an external Power Automate/Copilot Studio adapter pilot.
- Does not deploy source-system credentials/connectors, auto-approve captured context, alter `LATEST_HANDOFF.md`, change PCC state, or grant promotion/release approval.
