# Refactor Decision

Copy this template and fill it in before refactoring anything. Refactoring
requires a demonstrated reason — see the "Refactoring rules" section of
`../../ENGINEERING_RESTRAINT.md` (mandatory). "It could look cleaner" is not
a valid reason on its own.

- **Component:**

- **Demonstrated reason for refactoring:**
  (Pick from: verified defect; required separation of responsibilities;
  demonstrated duplication; security or rights risk; portability defect;
  maintainability problem affecting current work; required testability;
  obsolete code proven unused; current performance or reliability
  requirement.)

- **Current problem:**
  (What is actually going wrong or blocking current work right now?)

- **Evidence:**
  (How do you know this is a real problem, not a hypothetical one?)

- **Smallest proposed change:**

- **Affected behavior:**
  (What observable behavior could change as a result?)

- **Tests required:**

- **Dependencies affected:**

- **Risks:**

- **What will not be changed:**
  (Explicitly scope out anything adjacent that will NOT be touched.)

- **Decision:**
  - [ ] Proceed
  - [ ] Simplify proposal
  - [ ] Defer
  - [ ] Reject under YAGNI
