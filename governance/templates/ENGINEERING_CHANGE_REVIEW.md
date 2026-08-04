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
