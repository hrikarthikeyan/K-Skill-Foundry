# SkillFoundry Evidence and Repository Retention Policy

Status: pilot
Effective baseline: SkillFoundry 0.7.4
Purpose: keep platform source, governance evidence, project continuity, validation evidence, and intake artifacts distinct so Git commits remain reviewable without losing SharePoint/OneDrive evidence.

## Core rule

**Retention is not promotion. Ignoring a path in Git is not deletion, approval, activation, or release.** SharePoint/OneDrive may retain evidence that is intentionally excluded from the canonical platform Git baseline.

## Retention classes

| Class | Examples | Authoritative retention | Git treatment | Platform fingerprint |
|---|---|---|---|---|
| PLATFORM_BASELINE | `scripts/`, governed `.cursor/skills/`, contracts, policies, catalogues | Git + SharePoint/OneDrive | Commit in controlled platform changes | Included when in governed fingerprint scope |
| GENERATED_ONBOARDING | `skill-foundry-central/onboarding/**` generated source state | Git + SharePoint/OneDrive | Commit separately when regenerated | Included |
| CURRENT_VALIDATION_POINTER | `LAST_VALIDATION.json`, `LAST_VALIDATION.md` | Git + SharePoint/OneDrive | Commit as validation-evidence change after writing validation | Explicitly excluded from fingerprint to avoid self-reference |
| VALIDATION_HISTORY | `skill-foundry-central/tests/validation/history/*.json` | SharePoint/OneDrive append-only evidence | New records are not required in Git and are ignored by the managed rule | Excluded |
| GOVERNANCE_EVIDENCE | `governance/reviews/**`, promoted records, decisions | Git + SharePoint/OneDrive when the record is an authoritative decision | Dedicated governance/evidence commit; never mix into a platform implementation commit without a stated reason | Reviews are excluded; other governed locations follow fingerprint scope |
| CANDIDATE_OR_QUARANTINE | `skill-foundry-intake/candidates/**` | SharePoint/OneDrive; Git only by explicit governance decision | Never treated as canonical platform source merely because it exists | Excluded from platform fingerprint |
| PACKAGE_ARCHIVE | `skill-foundry-intake/inbox/*.zip`, `*.pyz` | SharePoint/OneDrive package archive | Ignored by managed rule; source may be retained separately when needed for audit | Excluded |
| SESSION_ARCHIVE | `sessions/archive/**` | SharePoint/OneDrive project continuity record | Ignored by managed rule; not a platform source commit | Excluded |
| PROJECT_CONTINUITY | `LATEST_HANDOFF.md`, current session/project status | Git + SharePoint/OneDrive when intentionally updated | Commit separately from central platform changes when project-specific | Depends on governed fingerprint scope; root handoff is currently outside it |
| UPSTREAM_MIRROR | `skill-foundry-intake/upstream-mirrors/**` | SharePoint/OneDrive cache/evidence unless separately approved | Do not mix into platform commit; disposition remains reviewable | Excluded |

## Managed Git-ignore scope

The 0.7.4 package manages only these low-risk, already-non-platform archive classes:

- `skill-foundry-central/tests/validation/history/*.json`
- `skill-foundry-intake/inbox/*.zip`
- `skill-foundry-intake/inbox/*.pyz`
- `sessions/archive/`

No candidate, quarantine, governance-review, promoted-record, or upstream-mirror path is automatically hidden by this package. Those remain visible for deliberate governance disposition.

## Validation-history rules

1. Central validation remains responsible for append-only unique history creation and mutable `LAST_VALIDATION.*` pointers.
2. A current `LAST_VALIDATION.json` that names a `validation_run_id` should have a corresponding history JSON in the workspace when history retention is enabled.
3. New history records are SharePoint/OneDrive evidence and do not need to be staged merely to make `git status` clean.
4. Historical records already tracked in Git are grandfathered; this package does not rewrite history or remove them.
5. Validation history is evidence only. It cannot grant promotion/release approval.

## Governance evidence rules

- Authoritative review/decision records should not remain indefinitely as ambiguous untracked files. They should receive an explicit disposition: commit as governance evidence, supersede with a new record, or document why SharePoint-only retention is required.
- Candidate/quarantine material may remain SharePoint-only while blocked. Its presence does not make it an approved platform component.
- Package archives and session archives are retained for traceability but are not platform implementation source.

## Safety rules

- Never delete retained evidence merely to clean Git status.
- Never use `git clean`, `git reset --hard`, or equivalent destructive cleanup as a retention workflow.
- Never move candidate/quarantine material into canonical runtime paths without the applicable governance gate.
- Re-run `python3 scripts/sf_retention_audit.py check` after changing retention rules.
- The policy may report review-needed material without failing canonical validation; unresolved governance disposition is not silently converted into approval.
