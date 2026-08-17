# What this package does

Adds a central SkillFoundry validation framework and documented test catalogue. It is intentionally separate from the skill implementations.

The central record is:

- `skill-foundry-central/tests/validation/LAST_VALIDATION.json` — machine-readable latest result
- `skill-foundry-central/tests/validation/LAST_VALIDATION.md` — human-readable latest result
- `skill-foundry-central/tests/validation/history/` — timestamped validation history

Run `python3 skill-foundry-central/tests/validation/run_validation.py` after meaningful SkillFoundry changes or before a release/pilot checkpoint.
