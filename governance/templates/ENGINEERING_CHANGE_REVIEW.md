# Engineering Change Review

Copy this template and fill it in for any material code change. See
`../../ENGINEERING_RESTRAINT.md` (mandatory canonical policy) for the
reasoning behind each field.

- **Component / files changed:**

- **Verified current requirement:**
  (What actual, present need does this satisfy? Not a hypothetical future
  need.)

- **Existing implementation inspected:**
  (What did you read/understand before changing anything?)

- **Implementation reused:**
  (What existing code, configuration, or contract did you reuse instead of
  writing something new?)

- **Smallest justified change:**
  (Describe the change. Explain why it is the smallest one that satisfies
  the requirement.)

- **Alternative requiring no code:**
  (Could configuration, an existing contract, or the native platform have
  solved this instead? If yes, why wasn't that used? If no, why not?)

- **New abstraction introduced:**
  (None, or describe it and justify why it is required now — not for a
  hypothetical future case.)

- **New dependency introduced:**
  (None, or name it and justify per the dependency rules in
  `ENGINEERING_RESTRAINT.md`.)

- **Behavior preserved:**
  (What observable behavior stayed the same? What changed, and why was
  that change required?)

- **Tests executed:**
  (List only tests actually run and their actual results. Do not list a
  test you did not run.)

- **Security and rights controls preserved:**

- **Accessibility preserved:**

- **Provenance preserved:**
  (For reused/adapted code: where did it come from, and is that recorded?)

- **Deliberately deferred items (YAGNI):**
  (What related work did you consciously decide not to do now, and why?)

- **Unrelated changes excluded:**
  (Confirm no unrelated cleanup, renaming, or refactoring was bundled into
  this change.)

## New skill or integration — connection-first versus restructuring

Fill in this section only if this change creates a new skill or
integration. See `../../ENGINEERING_RESTRAINT.md`'s "Connection-first
versus restructuring decision gate" (mandatory).

- **Does this change create a new skill or integration?**

- **Was connection-first considered?**

- **Was restructuring considered?**

- **Recommended approach:**

- **Project-owner decision:**

- **Connection-first Sonnet High token estimate:**
  (Rough planning range, not a billing or usage guarantee.)

- **Restructuring Sonnet High token estimate:**
  (Rough planning range, not a billing or usage guarantee.)

- **Estimated focused sessions:**
  (For each option.)

- **Evidence justifying restructuring, when selected:**
  (Pick from the demonstrated reasons in `../../ENGINEERING_RESTRAINT.md`'s
  "Refactoring rules" section. "A potentially cleaner architecture" is not
  sufficient.)

## Capability registration — when a skill becomes operational

Fill in this section when the change connects a skill, workflow, or connector
to one or more consultant capabilities. See
`skill-foundry-central/policies/CAPABILITY_REGISTRATION_POLICY.md`.

- **Capability IDs implemented:**

- **Owner and source recorded:**

- **Governance status declared** (approved / approved-connection /
  experimental / planned):

- **Recommended:** (true / false)

- **Default implementation:** (true / false — if true, confirm explicit
  human approval to set or replace default)

- **`catalog/capabilities.yaml` updated:** (yes / no)

- **Existing default silently replaced:** (must be **no** — if replacing,
  link to approval record)
