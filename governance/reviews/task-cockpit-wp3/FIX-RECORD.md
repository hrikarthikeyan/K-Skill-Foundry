# WP3 Phase B fix record

## Finding 1: project semantic duplication

Requirement: project/customer systems own what work means; Task Cockpit owns how
and when the owner executes it.

Smallest implementation: schema-v3 validation requires immutable project identity
and a stable work/source reference, rejects project semantic fields, and exposes
only a derived work-item display label. Personal tasks retain full records.

Focused tests: project reference positive fixture; project task/candidate/signal
semantic negatives; project-label-without-ID negative.

Regression: integrated suite 56/56 PASS.

Independent-review need: Phase C must re-run model/store/service fixtures and
inspect cross-project UI behavior.

## Finding 2: default state path inside Git worktree

Requirement: customer/owner Work state belongs in sibling `../Work`, outside the
SkillFoundry platform Git repository.

Smallest implementation: change only the default path parent; preserve both
existing environment overrides.

Focused test: `test_default_state_uses_sibling_work_area` PASS.

Regression: launch/path behavior covered without creating operational state.

Independent-review need: Phase C should inspect the path calculation and confirm
no repository-local state artifact exists.

## Finding 3: unsafe automatic legacy normalization

Requirement: real project semantic data must not be destructively or silently
migrated.

Smallest implementation: detect project semantic/ambiguous legacy state before
normalization, raise a governed-migration error, and leave the file untouched.
Safe personal/reference-only upgrades retain the existing backup-on-first-save
mechanism.

Focused test: exact pre/post SHA-256 equality on blocked legacy state PASS;
personal v1-to-v3 backup regression PASS.

Regression: persistence, retry, corruption, signal, and WP1 task/block tests PASS.

Independent-review need: Phase C should reproduce both safe and blocked legacy
paths. No migration plan is present because Scenario C did not exist.

## YAGNI/Ponytail decisions

- No Work Intelligence activation was forced.
- No adapter framework or project-task service was created.
- No migration tool was created without real data to migrate.
- No OAuth, token store, daemon, queue, webhook, database, or event bus was added.
- No speculative WP3 capability or collaboration feature was implemented.
- Existing calendar, capacity, partial completion, reflow, and Progress Watcher
  behavior was preserved.
