# ADR-0004: Use BrandPresentationAgent_01 as the authoritative presentation-source candidate

Status: Accepted

## Context

The CursorTemplateDevelopment intake showed that it did not contain the
previously reviewed native Brand Presentation Agent. The authoritative source
has now been identified separately.

## Decision

- Register
  https://git.autodesk.com/consulting/BrandPresentationAgent_01.git
  as the authoritative source candidate for the Brand Presentation Agent.
- Treat CursorTemplateDevelopment and BrandPresentationAgent_01 as separate
  upstream repositories.
- Do not infer that presentation capabilities found in one exist in the other.
- Perform a separate governed intake of BrandPresentationAgent_01.
- Compare the inspected ZIP commit with the current Git commit.
- Do not approve or promote the PowerPoint capability until the separate intake,
  decomposition, testing, licensing review, security review, and human approval
  are complete.

## Consequences

### Positive

- The correct source is traceable.
- The HTML presentation capability and native PowerPoint capability are no
  longer confused.
- Future updates can be tracked independently.
- Provenance and ownership are explicit.

### Trade-offs

- A separate intake is required.
- The ZIP commit and current repository commit may need comparison.
- Duplicate or overlapping presentation components will require evaluation.
