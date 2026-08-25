# Task Cockpit WP3 Phase C final benchmark and test evidence

This is local acceptance evidence, not a production performance, scale, tenant,
or live-integration certification.

## Independent automated counts

- Task Cockpit component tests: 56 passed, 0 failed, 1.510 seconds.
- Original WP3 tool tests: 7 passed, 0 failed, 0.844 seconds.
- WP3B+C tool tests: 12 passed, 0 failed, 1.280 seconds.
- Combined component/package tests: 75 passed, 0 failed, 3.634 seconds.
- Engineering-restraint checks: 42 passed, 0 failed.
- Capability catalogue: 47/47 canonical records structurally valid.
- Onboarding source synchronization: PASS.
- Python compile: PASS.
- JavaScript syntax: PASS.
- Git tracked and cached diff checks: PASS.
- Untracked Task Cockpit trailing-whitespace scan: PASS.
- Security/credential/path scans: PASS with no secret, key, credential value,
  product symlink, or personal absolute-path finding.

## Commands executed

```sh
python3 skill-foundry-central/components/task-cockpit/tests/run_tests.py
python3 <original-wp3-package>/tests/240826-2330-test_wp3_tools.py
python3 <wp3bc-package>/tests/250826-0650-test_wp3bc_tools.py
python3 scripts/check_engineering_restraint.py
python3 scripts/validate_capability_catalogue.py
python3 scripts/onboarding_sync.py --check
node --check skill-foundry-central/components/task-cockpit/web/app.js
python3 -m py_compile skill-foundry-central/components/task-cockpit/app.py \
  skill-foundry-central/components/task-cockpit/task_cockpit/*.py \
  skill-foundry-central/components/task-cockpit/tests/*.py
git diff --check
git diff --cached --check
python3 skill-foundry-central/tests/validation/run_validation.py \
  --repo-root "$(pwd)" --no-write
```

## Landscape and state-boundary probes

- Original landscape probe: one review finding,
  `global-project-state-needs-boundary-check`.
- Original overlap probe against the Task Cockpit component: possible parallel
  project Work Intelligence path; manual architecture review required.
- WP3B+C landscape contract: PASS.
- No-state source probe: `A_OR_REVIEW`.
- Reference-only fixture: Scenario A.
- Project semantic-content fixture: Scenario C.
- Ambiguous project-label fixture: Scenario C.
- No operational Task Cockpit state was present or created.

## Direct high-risk behavior probes

A disposable state and synthetic project fixtures produced these observed results:

- Personal title, finish line, evidence, scheduling, and partial completion:
  preserved.
- Malformed project ID: rejected.
- Project label without ID: rejected.
- Unresolved but syntactically valid project ID: accepted.
- Project ID mutation after creation: accepted.
- Project label/ID mismatch after mutation: persisted.
- Semantic text used as `source_ref`: accepted.
- Nonexistent project reference during association: accepted.
- Candidate title/summary during that association: cleared.
- Same source identity in two projects: second collapsed to first project.
- Safe schema-v2 reference with empty default evidence: blocked as governed
  migration.

## Governed validation

The exact in-place read-only command returned FAIL with one environmental error:
a test attempted a temporary manifest write and the review sandbox denied it.
The observed summary was 411 governed files, fingerprint
`fe0468c4e88d977eecc04956ccf47d289779864dad1afcd040831876edc3b7ae`, and
`failure_count=1`.

The sole failed script passed 4/4 through the validator's disposable-mirror helper.
A complete single-run PASS is not claimed. Full governed validation is recorded as
BLOCKED for this product-read-only Phase C environment.

## Integrity evidence

- Product manifest hash before/after tests:
  `21cae081c2c9f3ec5a35027e2cfbfc503fd89b531433b0daa390f612fbc6c485`.
- Tracked diff hash before/after tests:
  `b570edb77cc0677f87b4619c4a58f8bbf8e1ea9468a698fe3245a3fbf7291a68`.
- Staged count before/after tests: 0.

## Not benchmarked

- Live Outlook, Teams, or Miro latency/reliability.
- Browser/OS notification delivery.
- Large-state, concurrent-writer, multi-owner, tenant, or production load.
- Screen-reader, keyboard-only, or visual contrast behavior.
