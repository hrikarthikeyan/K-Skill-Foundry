# Review Tracks

**Version:** 1.0

A review track defines the presentation type and selects which storytelling framework(s) and rubric to apply.

Universal storytelling criteria live in `storytelling-frameworks/Storytelling-Reference.md` — the agent loads that before any track.

The agent loads one track file, then follows its framework and rubric references. See `../README.md` for the review workflow.

## Available tracks

| File | Track | Primary frameworks |
|------|-------|-------------------|
| `keynote.md` | Keynote | Three-Act Structure, Hero's Journey |
| `executive-decision.md` | Executive Decision | SCQA, Pyramid Principle |
| `strategy.md` | Strategy | Vision–Strategy–Execution |
| `sales-pitch.md` | Sales Pitch | Problem–Solution–Benefit |
| `product-launch.md` | Product Launch | Why–What–How |
| `project-update.md` | Project Update | What? So What? Now What? |
| `customer-story.md` | Customer Story | STAR, Hero's Journey |
| `technical-review.md` | Technical Review | Scientific Method |
| `data-presentation.md` | Data Presentation | Context–Insight–Implication–Action |
| `change-management.md` | Change Management | Case for Change |

Frameworks marked as primary in a track file may not all have dedicated files yet. Use the closest available framework from `knowledge/storytelling-frameworks/` and note the gap in the review limitations.

## Track document structure

Each track file includes purpose, audience, desired outcome, review priorities, success criteria, and anti-patterns. Keep this structure when adding new tracks.
