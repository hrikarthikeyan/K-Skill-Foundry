# Platform context — maintainer rolling summary

**Audience:** AI agents and maintainers working on SkillFoundry platform code,
skills, onboarding, and governance — not consultants on customer projects.

**Purpose:** Give every **new agent session** compressed continuity for what
happened before this chat. Update this file at the end of substantive platform
work (especially **Do handoff** and **I'm done**).

**Last updated:** 2026-08-11 (platform maintainer session)

---

## How agents use this file

Every new Cursor agent or chat in this repository must read this file **after**
`START_HERE.md`, `PROJECT_STATUS.md`, `CURRENT_SESSION.md`, and
`LATEST_HANDOFF.md`. See `.cursor/rules/new-agent-onboarding.mdc`.

When you finish platform work, append or revise the sections below so the next
agent does not rediscover the same state.

---

## Current working mode

| Item | State |
|------|--------|
| **Mode** | Platform maintainer — improve skills, capabilities, onboarding, Python tooling |
| **Not in scope** | Sample customer project under My Work unless explicitly requested |
| **Active session** | See `CURRENT_SESSION.md` |
| **Published Git baseline** | Commit `0a478ac` on `main` (CCI skill integration, pushed) |
| **Local tree** | Substantial uncommitted work since `0a478ac` — do not commit/push unless owner asks |

---

## Recent platform events (compressed)

### Onboarding deck v1.21

- **File:** `SkillFoundry-Onboarding-v1.21.pptx` (37 slides: 19 main + backup appendix)
- **Governed JSON:** `skill-foundry-central/onboarding/ppt/deck-onboarding.json`,
  `deck-chrome-spec.json` (`title_slide_lock`, `backup_section`, owner-approved slides 1, 2, 20)
- **Scripts:** `scripts/onboarding_sync.py`, `scripts/enhance_onboarding_pptx.py`
- **Owner locks:** Slide 1 hero layout, slide 2 portal screenshot, slide 20 backup divider;
  slides 21–37 hidden backup catalogue (42 capabilities after Wave1)
- **Risk:** Regenerating PPTX without a valid owner-approved reference for slide 1
  breaks `test_title_slide_lock_validates_approved_deck`

### Wave1 integration pack (partial)

- **Source:** `skill-foundry-intake/inbox/SkillFoundry_CursorTemplate_Wave1_Integration_Pack/`
- **INTEGRATION:** PASS (`apply_integration.py`)
- **TESTS / ONBOARDING SYNC:** FAIL at time of integration (owner asked: do not fix on failure)
- **Known failures:**
  - `test_capability_discovery_rule.py` — Q7/Q8 intent classifier mismatch
  - `test_onboarding_sync.py` — title slide lock validation after PPTX regen overwrote owner slide 1
- **Added capabilities:** e.g. `process-mapping`, `architecture-diagramming` skills; catalogue ~42 items

### Work continuity (Universal v1)

- **Protocol:** `docs/AI_WORK_CONTINUITY.md`
- **Script:** `./scripts/work-continuity` (Continue / Do handoff / I'm done)
- **Portable handoffs:** `Working/handoffs/` (consultant projects) plus `LATEST_HANDOFF.md` (repo root)

---

## Python platform surface

Primary Python work lives under:

| Area | Path | Notes |
|------|------|--------|
| Platform scripts | `scripts/` | Onboarding sync, deck enhance, work continuity, tests |
| Skill scripts | `.cursor/skills/*/scripts/` | Engagement init, Draw.io validators |
| Tests | `scripts/test_*.py` | Run with `python3 scripts/<test>.py` |
| Engineering check | `scripts/check_engineering_restraint.py` | Governance gate |

**Workspace:** Open `SkillFoundry-Python.code-workspace` for Python-focused sessions.
See `scripts/README.md` and `.cursor/rules/python-platform-work.mdc`.

**Python version:** Repository tooling targets Python 3.13–3.14.x; Brand Presentation
managed env still requires 3.13 on some platforms (see `PROJECT_STATUS.md`).

---

## Open issues / do not repeat

1. **Do not regenerate onboarding PPTX** without preserving owner slides 1, 2, 20
   and a valid `title_slide_lock` reference — or restore approved PPTX first.
2. **Wave1 verify failures** are known; fix only when owner approves.
3. **`LATEST_HANDOFF.md`** may lag behind v1.21 / maintainer mode — prefer this file
   and `CURRENT_SESSION.md` for platform state.
4. **Never** place raw upstream files in `skill-foundry-central`; intake via
   `skill-foundry-intake/inbox/` only.
5. **Never** claim tests passed unless executed in this session.

---

## Maintainer read order (new agent)

1. `START_HERE.md` (consultant entry; skim maintainer section at bottom)
2. `PROJECT_STATUS.md`
3. `CURRENT_SESSION.md`
4. `LATEST_HANDOFF.md`
5. **This file** — `docs/PLATFORM_CONTEXT.md`
6. `ENGINEERING_RESTRAINT.md`
7. Task-specific: `scripts/README.md`, `skill-foundry-central/onboarding/README.md`,
   relevant skill `SKILL.md`

---

## Update log

| Date | Summary |
|------|---------|
| 2026-08-11 | Initial rolling context; agent onboarding rule; Python workspace added |
