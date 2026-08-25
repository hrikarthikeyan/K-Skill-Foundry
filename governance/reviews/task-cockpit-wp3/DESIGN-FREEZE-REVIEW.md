# Task Cockpit WP3 Phase C design-freeze review

## Freeze decision

Do not freeze schema v3 or the SkillFoundry project boundary in the reviewed form.
The personal execution model, task/block separation, scheduling/reflow behavior,
local persistence shape, Outlook projection seam, and owner-only Progress Watcher
are stable enough to preserve. The project-binding portion is not.

## Criteria that pass

- Personal tasks retain complete WP1/WP2 semantics and workflows.
- Project semantic fields are rejected in their named fields.
- Today/Board is a derived cross-project execution view.
- Context Manager, Work Intelligence, RAID, continuity, and Trusted Workbench code
  were not copied, replaced, activated, or made default.
- Task/block, partial completion, reflow, EOD, deterministic Outlook, persistence,
  retry, loopback, XSS, and owner-gate regressions pass.
- No runtime/customer state exists, so no data migration is currently required.
- No new infrastructure or dependency was introduced.

## Criteria that block freeze

- Canonical project identity is not required on every project-linked entry point.
- Project identity is mutable and can diverge from the project label.
- Candidate/source deduplication is not project-scoped.
- A free-form or nonexistent reference satisfies the authority boundary.
- Candidate association can erase meaning before a project authority record exists.
- Empty default evidence falsely classifies a safe legacy reference as semantic.

## Required correction package

One narrowly scoped package is justified.

1. Reuse canonical project-identity resolution at every project-binding entry point.
2. Make project identity and its authoritative reference immutable.
3. Namespace deduplication by verified project identity.
4. Validate locators against the bound project and reject arbitrary/nonexistent
   references.
5. Make candidate association non-destructive until the authority record exists.
6. Correct empty-evidence legacy classification.
7. Add focused positive/negative/cross-project regression tests for these defects.

No database, service, queue, OAuth flow, adapter framework, automatic Work
Intelligence activation, generalized migration framework, or speculative feature is
justified. After the narrow correction, rerun Phase C boundary assurance and owner
UAT; only then reconsider freeze.
