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
