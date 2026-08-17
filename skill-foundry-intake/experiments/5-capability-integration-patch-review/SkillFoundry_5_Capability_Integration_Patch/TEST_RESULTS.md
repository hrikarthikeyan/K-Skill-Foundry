# Test Results

Executed locally on 2026-08-17.

```text
test_bad_strict_architecture_baseline (test_validate_architecture_qa.Tests.test_bad_strict_architecture_baseline) ... ok
test_existing_default_behavior_is_preserved (test_validate_architecture_qa.Tests.test_existing_default_behavior_is_preserved) ... ok
test_good_strict_architecture_baseline (test_validate_architecture_qa.Tests.test_good_strict_architecture_baseline) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
test_bad (test_validate_bpmn_semantics.Tests.test_bad) ... ok
test_good (test_validate_bpmn_semantics.Tests.test_good) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.001s

OK
test_brand_good (test_validate_review_report.Tests.test_brand_good) ... ok
test_missing_contract (test_validate_review_report.Tests.test_missing_contract) ... ok
test_narrative_good (test_validate_review_report.Tests.test_narrative_good) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
```

Additional checks:

- Python compilation: PASS for all three validator scripts.
- Candidate Logical Data Model Draw.io strict baseline QA: PASS.
- No new third-party Python dependency introduced.
- No new user-facing Skill package introduced; existing SkillFoundry owners remain authoritative.
- Stale candidate deck-builder/deck-review path references removed from adapted narrative knowledge.

Important limitation:

- The candidate BPMN stencil library is not a process instance and contains disconnected reference connectors, so it is intentionally not used as a positive process-validation fixture. The BPMN validator is tested against controlled valid and invalid process fixtures instead.
