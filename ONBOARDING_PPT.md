# SkillFoundry onboarding presentation

## Render pipeline paused (2026-08-16)

Regeneration is **paused**: the managed Python environment this pipeline
depends on was quarantined after being found to have `pymupdf` and `svglib`
installed despite their open Autodesk license disposition — see
`skill-foundry-central/decisions/ADR-0008-quarantine-brand-presentation-environment-license-gap.md`.
The `.pptx` below is unaffected (last good render, untouched) but no new
version can be rendered until the environment is restored or rebuilt under
a separate approval.

## Current deliverable

| Field | Value |
|-------|--------|
| **File** | `SkillFoundry-Onboarding-v1.21.pptx` (repository root) |
| **Version** | 1.21 |
| **Created** | 9 August 2026 |
| **Slides** | 38 |

### Version history

| Version | Date | Notes |
|---------|------|-------|
| 1.21 | 9 August 2026 | Larger white email hyperlink on close slide |
| 1.20 | 9 August 2026 | Larger white email hyperlink on close slide |
| 1.19 | 9 August 2026 | SkillFoundry workspace rename; multi-tool start; email hyperlink; slide 1 lock |
| 1.18 | 9 August 2026 | Clearer close-slide steps; separate go-deeper guide slide |
| 1.17 | 9 August 2026 | Split crowded slides; v1.16 title layout; clear close-slide next steps |
| 1.16 | 9 August 2026 | Customer Context Intelligence slide; 40+ capabilities; CCI onboarding docs |
| 1.15 | 9 August 2026 | Customer Context Intelligence capability slide item; 8-row table layout |
| 1.14 | 9 August 2026 | Vertically centered table cell text on capability slides 6–9 |
| 1.13 | 9 August 2026 | Contrast + text-overlap audit before render; capability table footer clearance |
| 1.12 | 9 August 2026 | Fix Riverside example contrast on slide 11; audit before every render |
| 1.11 | 9 August 2026 | Slide 1 layout from author edit; contrast rule enforced on all slides |
| 1.10 | 9 August 2026 | Chrome positions from v1.8 slide 2; title name below subtitle; full contrast audit |
| 1.9 | 9 August 2026 | Governed deck chrome spec; full contrast pass; custom footer and page positions |
| 1.8 | 9 August 2026 | Left-aligned deck footer; title slide author line; callout contrast on slides 5 and 13 |
| 1.7 | 9 August 2026 | Prerequisites check slide; capability examples split by segment; improved table contrast |
| 1.6 | 9 August 2026 | Capability examples slide (self-maintained via onboarding-sync) |
| 1.6 | 9 August 2026 | Capability examples as table layout (2 slides, 7 rows each) |
| 1.5 | 9 August 2026 | Architecture guide slide (`docs/SKILLFOUNDRY_ARCHITECTURE.md`) |
| 1.4 | 9 August 2026 | Capability examples slide (self-maintained via onboarding-sync) |
| 1.3 | 9 August 2026 | One holistic SkillFoundry message; contact email on close slide |
| 1.2 | 9 August 2026 | Capability categories; ChatGPT/Copilot setup slide |
| 1.1 | 9 August 2026 | Universal Work Continuity |
| 1.0 | 9 August 2026 | Initial deck |

**Placement:** repository root as `SkillFoundry-Onboarding-v<version>.pptx`

**Questions:** karthikeyan.thirumaran@autodesk.com — see `docs/CONTACT.md`

## Deck quality checks (mandatory before render)

Canonical rules: `skill-foundry-central/onboarding/ppt/deck-chrome-spec.json`

| Check | Rule |
|-------|------|
| **Contrast** | No light-on-light or dark-on-dark text or fills |
| **Text overlap** | No text colliding with other text; background shapes behind text are OK |
| **Footer clearance** | Content must end at or above `content_bottom_max_in` (6.98 in) |
| **Table cells** | Tabular text uses element-level `anchor: "middle"` for vertical centering |
| **Chrome** | Custom left footer (`x` 0.18, `y` 7.13) and right page number (`x` 12.0, `y` 7.13) on every slide |

Run the audit manually:

```bash
./scripts/deck-quality --require
```

`generate_presentation.py` runs this automatically for decks under
`skill-foundry-central/onboarding/ppt/` (and any deck with
`"quality_profile": "skillfoundry"`). Render is blocked if the audit fails.

## Regenerate

```bash
python3 .cursor/skills/brand-presentation/generate_presentation.py generate \
  skill-foundry-central/onboarding/ppt/deck-onboarding.json \
  -o SkillFoundry-Onboarding-v1.21.pptx
```

Or run `./scripts/onboarding-sync` when capability slide content changes (updates deck JSON and regenerates the PPT).
