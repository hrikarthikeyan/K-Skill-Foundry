# Test Results — Source Verifier Integration

Date: 2026-08-18

## Observed results

- Integration dry-run: PASS; no drift or missing baseline detected.
- Source-verifier unit tests: PASS, 15/15 on the Cursor surface and 15/15 on the Codex surface.
- Integration safety tests: PASS, 3/3 covering dry-run, apply/idempotence, and drift refusal.
- CCI trigger-boundary tests: PASS, 4/4.
- Capability-catalogue validation tests: PASS.
- Onboarding-sync and capability-discovery tests: PASS; capability slide current and no onboarding content update required for this internal behavior change.
- Structural compilation, cross-surface parity, and production security/dependency scan: PASS.
- Synthetic deterministic smoke check: PASS with `SUPPORTED`, exact quote grounding, numeric match, and quality gate `PASS`.
- Session validation and engineering-restraint validation: PASS.
- Fresh Codex repository-skill discovery: PASS; the `.agents` CCI package and all three Source Verification bundled files were found.

## Controlled public-source UAT

Executed 2026-08-18 using the official NASA article `NASA Confirms DART Mission Impact Changed Asteroid’s Motion in Space` and no customer or confidential data.

- Supported claim: PASS — NASA's reported 32-minute orbital change returned `SUPPORTED`, exact grounded quote, and quality gate `PASS`.
- Partly supported claim: PASS — an overstated claim combining the 32-minute result with universal elimination of future asteroid risk remained `PARTIAL` with quality gate `REVIEW`.
- Inaccessible citation: PASS — a deliberately missing NASA page returned `UNREACHABLE` and `NOT_VERIFIABLE`, not semantic `UNSUPPORTED`.

This UAT confirms the controlled retrieval-to-assessment-to-deterministic-guardrail workflow for the three intended evidence states. It does not claim that one source proves objective truth or that model-based semantic assessment has a general accuracy percentage.

## Known validation limitation

Skill Creator's standalone `quick_validate.py` was attempted but could not start because PyYAML is not installed in the available Python runtimes. No dependency was installed because this integration explicitly prohibits new dependencies. Repository-native skill metadata, onboarding, catalogue, and fresh Codex discovery validations passed.

## Promotion status

Technical testing is complete for the approved internal scope. No commit, push, remote Git action, or external distribution is recorded by this test result.
