# Platform scripts — maintainer guide

Python scripts that govern SkillFoundry onboarding, continuity, deck quality,
and platform tests. For consultant-facing behaviour, see `START_HERE.md`.

**Workspace:** Open **`SkillFoundry-Python.code-workspace`** for focused Python work.

**Agent onboarding:** Every new agent reads `docs/PLATFORM_CONTEXT.md` after session
files (`.cursor/rules/new-agent-onboarding.mdc`).

---

## Core scripts

| Script | Purpose |
|--------|---------|
| `onboarding_sync.py` | Sync capability catalogue into docs and regenerate onboarding deck |
| `enhance_onboarding_pptx.py` | Apply deck chrome, backup section, title-slide lock validation |
| `deck_quality.py` | Validate deck JSON / quality gates (`--require` for CI-style check) |
| `work_continuity.py` | Continue / Do handoff / I'm done (`./scripts/work-continuity`) |
| `session_manager.py` | Sign-in / sign-off session state |
| `project_context.py` | Project context helpers |
| `project_start.py` | Project Start Gate checks |
| `artifact_output.py` | Resolve deliverable output paths |
| `check_engineering_restraint.py` | Engineering restraint governance check |
| `install_corporate_ppt_template.py` | Install governed Autodesk PPT template locally |

Wrappers without `.py` extension (e.g. `./scripts/work-continuity`) call the modules above.

---

## Tests

Run from repository root:

```bash
python3 scripts/test_onboarding_sync.py
python3 scripts/test_capability_discovery_rule.py
python3 scripts/test_work_continuity.py
python3 scripts/test_cci_trigger_boundaries.py
python3 scripts/test_upstream_wave1_integration.py
```

Report only results you observed. Known failures (as of 2026-08-11): see
`docs/PLATFORM_CONTEXT.md`.

---

## Skill-local Python

| Path | Purpose |
|------|---------|
| `.cursor/skills/ai-native-lead-consultant/scripts/init_engagement_workspace.py` | Engagement workspace scaffold |
| `.cursor/skills/architecture-diagramming/scripts/validate_drawio.py` | Draw.io validation |
| `.cursor/skills/process-mapping/scripts/validate_drawio.py` | BPMN / Draw.io validation |

---

## Onboarding deck cautions

- Owner-approved slides are locked in `skill-foundry-central/onboarding/ppt/deck-chrome-spec.json`.
- Regenerating `SkillFoundry-Onboarding-v1.21.pptx` without a valid reference for slide 1
  breaks title-slide lock tests.
- Read `.cursor/rules/onboarding-maintenance.mdc` before skill or catalogue changes.

---

## Policy

- `ENGINEERING_RESTRAINT.md` — mandatory before new code or dependencies.
- Secure Python rules apply (workspace user rules).
- Do not commit or push unless the project owner explicitly asks.
