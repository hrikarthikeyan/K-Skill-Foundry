# Adversarial Boundary Results

| Probe | Expected fail-closed behavior | Observed | Result |
|---|---|---|---|
| Two sibling roots share one immutable project ID | Reject ambiguous/copy identity | Both bindings accepted; second signal deduplicated into first namespace | FAIL |
| Remove canonical identity after valid task creation, then update status | Reject stale authority | Update persisted | FAIL |
| Remove canonical identity after valid task creation, then schedule | Reject stale authority | Block persisted | FAIL |
| Load schema-v3 task with formatted ID but nonexistent work item | Reject ungoverned reference | State loaded | FAIL |
| Associate personal candidate with source URL and blank provenance | Preserve source locator | URL replaced by approved record; provenance remained blank | FAIL |
| Two synchronized successful task adds | Persist both or reject one explicitly | Both returned success; one remained | FAIL |
| Outlook create succeeds, local save fails | Compensate or recover idempotently | One remote event, zero local blocks | FAIL |
| Create two caller-supplied identical block IDs | Reject duplicate identity | Both persisted | FAIL |
| Accept valid project candidate through owner UI | Resolve governed root and create task | HTTP 400: missing `project_root` | FAIL |
| Missing/malformed project identity at ingress | Reject before mutation | Rejected | PASS |
| Traversal/absolute/foreign/missing approved reference | Reject before mutation | Rejected | PASS |
| Static symlink escape | Reject before mutation | Rejected | PASS |
| Invalid association target | Preserve original candidate | Candidate retained byte-equivalent semantic fields | PASS |
| Different valid project IDs with same source identity | Keep namespaces separate | Two candidates retained | PASS |
| Default v2 evidence | Migrate without false positive | Loaded as schema v3 | PASS |
| Semantic v2 evidence | Block and preserve source bytes | Rejected; bytes preserved | PASS |

## Residual security observations

Static path checks use separate resolve, file-type, and read operations, leaving a narrow symlink-swap race. Outlook metadata recognition also excludes any marked event before proving it matches a local block. These were not elevated to additional freeze findings because this session did not deterministically reproduce the races; they should receive focused tests with the required remediation.
