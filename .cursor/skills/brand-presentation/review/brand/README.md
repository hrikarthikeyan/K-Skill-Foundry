# Autodesk brand compliance review — internal implementation module

This is **not** a separate user-facing Skill. It is an internal QA layer used by `brand-presentation`.

## Authority rule

Do not treat copied or historical brand guidance as authoritative merely because it is detailed. A review must name the approved/current Autodesk brand source used. If the authoritative source cannot be established, mark brand QA **Limited** and state the limitation rather than asserting compliance.

## Review dimensions

Review only dimensions supported by the authoritative source available to the agent:

- Autodesk logo use and clear space
- Color and contrast
- Typography
- Layout and imagery
- Co-branding / partner marks
- Trademark, legal, or attribution requirements
- Accessibility where the governing source specifies it

## Output contract

Every review report contains:

- Review configuration
- Source deck/file
- Brand source, version/date or retrieval reference
- Executive assessment: Pass / Partial / Fail
- Dimension results
- Findings with location, severity, source reference, and fix
- Priority actions
- Limitations

Validate the report with `../../scripts/validate_review_report.py brand <report.md>`.

## Guardrails

- Never silently substitute local copied guidance for current corporate guidance.
- Never change factual content to make a slide appear brand compliant.
- Keep brand QA separate from narrative QA and technical/render QA.
- Prefer targeted fixes over deck-wide restyling when the requirement can be satisfied safely.
