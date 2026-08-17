# SkillFoundry Validation Framework

Purpose: maintain one central, auditable view of SkillFoundry skill validation without creating another runtime or capability framework.

## Design

- **Deterministic tests** validate objective repository, code, file, and contract behaviour.
- **Scenario tests** document what each skill is expected to handle and what it must refuse or route elsewhere.
- **Last validation** is written to `LAST_VALIDATION.json` and `LAST_VALIDATION.md`.
- **History** is append-only under `history/` so a later run does not erase prior evidence.
- The runner is Python standard-library only. It does not install packages, access the network, change capability defaults, or promote capabilities.

Run from the SkillFoundry repository root:

```bash
python3 skill-foundry-central/tests/validation/run_validation.py
```

The runner discovers `.cursor/skills/*/SKILL.md`, performs structural checks for every skill, executes known deterministic test suites when present, verifies the five recently integrated feature areas, and records the timestamp and results centrally.

A PASS means the automated baseline passed. It is not a substitute for human/agent semantic review where the skill itself requires judgment (for example architecture correctness, executive storytelling quality, or authoritative Autodesk brand interpretation).
