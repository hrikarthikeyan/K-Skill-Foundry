# Handoff — SkillFoundry demo ready (2026-08-09)

## Session identity

- Tool: cursor
- Session ID: 20260809-194137-cursor (signed off)
- Published baseline: **commit `0a478ac`** on **`main`** (pushed to origin)

## Objective for tomorrow

**Demo SkillFoundry** to consultants — one holistic workspace with Customer Context Intelligence now in the baseline.

## Completed work (published)

- **Customer Context Intelligence** skill promoted (`.cursor/skills/customer-context-intelligence/`)
- Catalogue updated (`skill-foundry-central/catalog/capabilities.yaml`) — 41 capabilities
- Onboarding deck **v1.20** (19 slides) — `SkillFoundry-Onboarding-v1.20.pptx`
- Workspace renamed for beginners: **`SkillFoundry.code-workspace`**
- Docs: `docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md`, updated `START_HERE.md`, `docs/CAPABILITIES.md`, `docs/GETTING_STARTED.md`
- Tests passed: `test_onboarding_sync`, `test_cci_trigger_boundaries`, `test_capability_discovery_rule`, `test_work_continuity`, `deck_quality --require`

## Capability model to show (USER DECISION)

| Layer | Role |
|-------|------|
| **Customer Context Intelligence** | Understand and validate the customer/opportunity |
| **AI-Native Lead Consultant** | Advise, design, and shape the response |
| **Brand Presentation** | Communicate the outcome professionally |

One SkillFoundry — not three separate products.

## Suggested demo flow (AI RECOMMENDATION)

1. **Open** `SkillFoundry.code-workspace` in Cursor (File → Open Workspace from File…).
2. **Show deck** `SkillFoundry-Onboarding-v1.20.pptx`:
   - Slide 1 — title (owner-approved layout)
   - **Slide 2 — Autodesk AI Skill Foundry portal preview (WIP screenshot; owner-added)**
   - Slides 6–7 (CCI), 8–9 (what to ask), 18 (tools), 19 (start now + contact)
3. **In chat, say:** `I'm new. Help me get started.`
4. **Show capability discovery:** `What can you help me with?`
5. **CCI example:** `Help me understand what this customer really needs before we scope the work.`
6. **Optional:** `Separate facts, assumptions, unknowns, and contradictions in these files.`
7. **Close with continuity:** Continue / Do handoff / I'm done (slide 15).

## Important files for demo

| File | Purpose |
|------|---------|
| `SkillFoundry-Onboarding-v1.20.pptx` | Consultant onboarding deck |
| `SkillFoundry.code-workspace` | Open this to start |
| `START_HERE.md` | Two-minute entry point |
| `docs/CAPABILITIES.md` | Full capability catalogue |
| `docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md` | CCI depth |

## Local-only (not in Git — intentional)

- `skill-foundry-intake/inbox/SkillFoundry_CCI_Integration_Pack.zip` — intake receipt; provenance in `skill-foundry-intake/candidates/customer-context-intelligence/intake-record/SOURCE_EXTRACTION_MAP.md`

## Tests run

- `python3 scripts/test_onboarding_sync.py` — PASS
- `python3 scripts/test_cci_trigger_boundaries.py` — PASS
- `python3 scripts/test_capability_discovery_rule.py` — PASS
- `python3 scripts/test_work_continuity.py` — PASS
- `python3 scripts/deck_quality.py --require` — PASS

## Exact next action

1. Open `SkillFoundry.code-workspace` and skim `SkillFoundry-Onboarding-v1.20.pptx` once before the demo.
2. On demo day: say **Continue** in Cursor to resume this context.

## Git state

- Branch: `main` (up to date with `origin/main`)
- Latest commit: `0a478ac` — feat: add customer context intelligence skill

## Notes for the next tool

CCI is officially part of the SkillFoundry baseline. Onboarding-sync proved the skill-addition path is repeatable.

**Owner edit (2026-08-09):** Slide 2 of `SkillFoundry-Onboarding-v1.20.pptx` was manually replaced with a full-bleed **Autodesk AI Skill Foundry portal** screenshot and WIP labels (`*WIP` / `*Yet to be published`). Do not regenerate over this slide — `scripts/enhance_onboarding_pptx.py` locks slides 1–2 from v1.20. Image asset: `skill-foundry-central/onboarding/ppt/assets/images/onboarding-slide2-wip.png`.
