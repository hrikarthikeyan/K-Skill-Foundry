# Claude Code application instructions

This package adds a central validation harness and test catalogue. It does not change any skill implementation, capability routing, capability status, onboarding, release state, or customer/project content.

1. Treat this package as intake material until compared with the repository.
2. Read `ENGINEERING_RESTRAINT.md`, `AGENTS.md`, `CLAUDE.md`, intake policy, promotion policy, provenance policy, and existing central test structure.
3. Compare the package only against `skill-foundry-central/tests/validation/`. If that directory already exists, merge carefully; do not overwrite newer work.
4. Apply only:
   - `skill-foundry-central/tests/validation/README.md`
   - `TEST_CASES.md`
   - `validation_catalogue.json`
   - `run_validation.py`
5. Do not copy any pre-generated `LAST_VALIDATION.*` from outside. Generate them locally by running the runner against the real checkout.
6. Run:

```bash
python3 skill-foundry-central/tests/validation/run_validation.py
```

7. Then show:
   - runner exit code and summary;
   - `skill-foundry-central/tests/validation/LAST_VALIDATION.md`;
   - `git diff --check`;
   - `git status --short`;
   - list of files created/modified under `skill-foundry-central/tests/validation/`;
   - confirmation no `.cursor/skills/*` implementation file, capability catalogue/default, onboarding, release state, or customer content was modified by this validation-package application.
8. Do not commit or push until reviewed.
