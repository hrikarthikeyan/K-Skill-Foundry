# Promotion Gate — Engineering Restraint

This is an additional, mandatory gate for any component promotion into
`skill-foundry-central`, alongside `skill-foundry-central/policies/
PROMOTION_POLICY.md`. It does not replace that policy — it adds an
engineering-restraint check on top of it.

## Requirement

Before a component is promoted, complete an
`governance/templates/ENGINEERING_CHANGE_REVIEW.md` for the component (or
confirm one already exists and is current), and confirm every item in the
"Promotion gate" section of `../ENGINEERING_RESTRAINT.md`:

- it satisfies a verified current requirement;
- it contains no speculative features;
- unnecessary duplication has been resolved;
- dependencies are minimal and approved;
- critical behavior is tested;
- tool-specific instructions are separated from canonical logic;
- generic and Autodesk-specific behavior are separated where required;
- security, rights, provenance, accessibility, deterministic behavior, and
  portability are preserved.

If the component implements consultant capabilities, also confirm the
capability registration checklist in
`skill-foundry-central/policies/CAPABILITY_REGISTRATION_POLICY.md` is
complete or honestly records outstanding items.

## How to use this

1. Fill in `governance/templates/ENGINEERING_CHANGE_REVIEW.md` for the
   component being promoted.
2. Walk through the checklist above and confirm each item, honestly
   recording anything not yet satisfied.
3. If any item fails, the component is not ready for promotion — return it
   to decomposition/normalization rather than promoting it with a known
   gap.
4. A human must still explicitly approve the promotion, per
   `skill-foundry-central/policies/PROMOTION_POLICY.md`. This gate informs
   that decision; it does not replace human approval.

No separate approval system, form, or tool is required — the completed
Markdown review document itself is the record.

## Onboarding source consistency

Before writing final validation evidence, verify that generated onboarding
source artifacts match the current governed capability and runtime facts:

```bash
python3 scripts/onboarding_sync.py --check
```

This check is fail-closed in canonical central validation. It validates the
source JSON/Markdown used to generate onboarding; it does **not** require a
workstation-specific PowerPoint render. Presentation rendering/readiness remains
separately governed by the deliverable runtime and may honestly be LIMITED on a
machine without the managed presentation environment.

## Validation evidence freshness

After the final governed platform/component files are in place and before the
human promotion decision, run the canonical validation **with evidence writing**
and then verify that the recorded PASS still matches the exact governed
repository content:

```bash
python3 skill-foundry-central/tests/validation/run_validation.py
python3 scripts/sf_validation_evidence.py check
```

`sf_validation_evidence.py` is read-only. A PASS means only that the latest
fingerprint-aware central-validation record is itself a PASS and is bound to
the current governed platform file set. If any governed file changes after
validation, if the record is from the legacy unbound schema, or if the record
is a FAIL, this gate fails closed and central validation must be rerun.

This freshness gate **does not approve promotion**. The explicit human approval
required by `skill-foundry-central/policies/PROMOTION_POLICY.md` remains
mandatory. Review records under `governance/reviews/` are intentionally outside
the platform fingerprint so a human approval artifact can be recorded after
technical validation without changing the validated runtime/platform snapshot.

## Blocked candidate quarantine gate

A candidate with an unresolved BLOCK review must not be exposed through canonical skill discovery, capability routing, validation registration, shared runtime instructions, activation wrappers/workflows, or centrally managed component/policy locations. Candidate source/evidence may remain in intake quarantine. Canonical validation must include and pass the blocked-candidate detachment regression before a platform baseline is eligible for human promotion review. Quarantine does not resolve provenance/rights and does not grant approval.
