# Onboarding synchronization

Consultant onboarding is maintained by `scripts/onboarding-sync`.

**Questions or help:** karthikeyan.thirumaran@autodesk.com (`docs/CONTACT.md`)

SkillFoundry is **one holistic system**. Onboarding must never present advisory
work and presentations as separate products — they are capabilities within the
same workspace.

## System capability

**Onboarding impact review** is a governed SkillFoundry capability (catalogue
id: `onboarding-impact-review`). When skills or capabilities change, the system
can:

1. Evaluate whether consultant onboarding is affected (from skill metadata and
   content).
2. Record **Onboarding impact: none** for internal-only changes.
3. Synchronize `START_HERE.md`, the capability slide, and capability documentation when the end-user experience is affected.

Trigger it in conversation (*"Review whether onboarding needs updating"*) or run
`./scripts/onboarding-sync` directly. Cursor applies
`.cursor/rules/onboarding-maintenance.mdc` automatically when skills are
created, updated, promoted, or removed.

## Skill metadata

Each skill under `.cursor/skills/<name>/` may include `onboarding.yaml`:

| Field | Purpose |
|-------|---------|
| `visibility` | `user-facing` or `internal` |
| `friendly_name` | Consultant-facing label (not the skill folder name) |
| `outcome` | What the consultant can accomplish |
| `example_requests` | Natural-language prompts that should activate it |
| `include_in_onboarding` | Whether examples may appear in `START_HERE.md` |
| `include_in_capability_discovery` | Whether it must map to the capability catalogue |
| `catalogue_implementation_ids` | Implementation ids in `catalog/capabilities.yaml` |

Internal skills set `visibility: internal` and record **Onboarding impact: none**
when changed.

## Commands

```bash
./scripts/onboarding-sync
./scripts/onboarding-sync --check
./scripts/onboarding-sync --dry-run
```

Maintainers: see `.cursor/rules/onboarding-maintenance.mdc`.

## Onboarding PowerPoint

The consultant onboarding deck lives in the **repository root**:

- `SkillFoundry-Onboarding-v<version>.pptx` (see `ONBOARDING_PPT.md` for version and creation date)
- `skill-foundry-central/onboarding/ppt/deck-chrome-spec.json` — governed footer, page-number, title-author, contrast, and layout rules (no text overlap) for deck JSON
- `skill-foundry-central/onboarding/ppt/capability-slide-manifest.yaml` — ordered capability examples for the deck slide (validated by `./scripts/onboarding-sync`)

Regenerate from `skill-foundry-central/onboarding/ppt/deck-onboarding.json` when
onboarding content materially changes.

**Customer Context Intelligence** (evidence-led context and opportunity
validation) is documented in `docs/CUSTOMER_CONTEXT_INTELLIGENCE_ONBOARDING.md`
and reflected on the onboarding deck from v1.16 onward.

**Slide density:** prefer multiple slides over crowded content. Capability tables
split when a group exceeds `max_capability_table_rows_per_slide` (5) in
`deck-chrome-spec.json`. Topics such as CCI may use two or more slides.

### Deck quality gate (before every PPT render)

Rules live in `deck-chrome-spec.json` (`contrast`, `layout_rules`, `table_layout`).
The pre-render audit checks:

1. **Contrast** — readable text on every background (including dark panels).
2. **No text overlap** — text boxes must not collide; footer zone is reserved.
3. **Footer clearance** — tables and body copy stay above `content_bottom_max_in`.
4. **Table vertical centering** — cell text uses element-level `anchor: "middle"`.
5. **Chrome** — custom footer and page number on every slide.

```bash
./scripts/deck-quality --require
./scripts/onboarding-sync          # also audits before regenerating the onboarding PPT
```

`generate_presentation.py` runs the audit automatically for onboarding decks.

Architecture overview for onboarding: **`docs/SKILLFOUNDRY_ARCHITECTURE.md`**.
