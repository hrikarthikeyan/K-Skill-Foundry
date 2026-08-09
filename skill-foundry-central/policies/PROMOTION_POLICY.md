# Promotion Policy

This policy defines what must happen before any component may enter
`skill-foundry-central`. A component may be promoted **only** after all of
the following have been completed, in this order, and recorded in writing:

1. **Provenance validation** — the component's origin (source repository,
   owner, commit, version, license) is confirmed and recorded.
2. **License review** — the license is confirmed to permit the intended use.
3. **Structural validation** — the component follows the expected structure
   for its category (skill, tool, knowledge, brand pack, or adapter).
4. **Dependency review** — everything the component relies on is identified,
   understood, and considered acceptable.
5. **Security review** — the component has been checked against
   `SECURITY_POLICY.md` and contains no disqualifying material.
6. **Component testing** — the component has been tested on its own, and the
   results are recorded honestly (including failures).
7. **Integration testing** — the component has been tested together with
   the systems it is meant to work with.
8. **Regression testing** — existing approved components are confirmed to
   still work correctly after the new component is added.
9. **Documentation review** — the component is documented clearly enough
   that someone else could understand what it does and how to use it.
10. **Human approval** — a person explicitly reviews and approves the
    promotion. No component is promoted automatically.
11. **Capability registration** — if the component implements one or more
    consultant capabilities, complete the checklist in
    `CAPABILITY_REGISTRATION_POLICY.md`: declare capabilities, owner,
    source, governance status, recommended and default flags; update
    `catalog/capabilities.yaml`; never silently replace an existing default
    implementation.

If any step has not been completed, the component is not ready for
promotion, regardless of how good it appears.

Promotion also requires an engineering-restraint review — see
`../../ENGINEERING_RESTRAINT.md` (mandatory) and
`../../governance/PROMOTION_GATE.md`.
