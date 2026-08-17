# Presentation narrative review — internal implementation module

This is **not** a separate user-facing Skill. It is an internal review layer used by the existing `brand-presentation` capability when a user asks to review, improve, validate, or strengthen a presentation narrative.

## Why it exists

SkillFoundry already owns presentation generation. The upstream candidate contained useful presentation-review methodology but also a competing HTML deck generator. Under YAGNI, Ponytail, capability ownership, and the no-silent-default-change rule, only the review methodology is reused.

## Review sequence

1. Read the actual presentation/deck source before judging it.
2. Select exactly one primary review track from `tracks/` based on the presentation's job.
3. Use `rubrics/common-review-dimensions.md` for every review.
4. Load a storytelling framework from `frameworks/` only when it helps diagnose the narrative; do not force a framework onto a deck that already works.
5. Produce an auditable report with:
   - Review configuration
   - Review track
   - Executive assessment: Pass / Pass with fixes / Fail
   - Dimension results
   - Findings with slide/location, severity, evidence and recommendation
   - Priority actions
   - Storytelling assessment
   - Limitations
6. Validate the report with `../../scripts/validate_review_report.py narrative <report.md>`.

## Guardrails

- Do not invent customer facts, metrics, decisions, or evidence.
- Distinguish content defects from design/rendering defects.
- Do not rewrite the entire deck when a small targeted correction is sufficient.
- Narrative review does not replace existing template-native rendering or technical deck QA.
- Preserve the existing `brand-presentation` implementation as the only default presentation generator.
