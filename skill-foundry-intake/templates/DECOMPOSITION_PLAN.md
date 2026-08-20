# Decomposition Plan Template
# Copy into candidates/<candidate-id>/DECOMPOSITION_PLAN.md and fill it in.
# This is a proposal for human review, based only on verified source content
# from static inspection. No files are copied as part of writing this plan.
# Nothing in this document is approved by virtue of existing.

# Decomposition Plan — [Candidate Name] @ [short commit]

This is a **proposal for human review**, based only on verified source
content from static inspection. No files have been copied yet. Nothing
here is approved.

## Human confirmation and classification (if applicable)

[Restate any human confirmation of intended reuse and any data/asset
classification finding, matching SOURCE_PROVENANCE.md /
SECURITY_STATIC_REVIEW.md. State plainly what it does and does not
establish.]

## Permitted decomposition scope

Following the findings above, the following may proceed to **controlled
internal decomposition review**:

- [component]
- [component]

[If any part must remain separate/restricted - e.g. an organization-specific
adapter that must not be folded into a generic component - say so explicitly
and name exactly which components it must stay out of.]

## Mandatory handling rules

[Any rules that apply to anyone touching this candidate's sensitive areas,
now or in a future phase.]

## Proposed components

| Component | Source path(s) | Generic or organization-specific | Notes |
|---|---|---|---|
| [name] | [path] | [generic / org-specific] | [dependencies, risks, open questions] |

## Deliberately deferred

[What is out of scope for this decomposition pass, and why.]

## Open questions for the human reviewer

[Anything this plan cannot resolve on its own.]
