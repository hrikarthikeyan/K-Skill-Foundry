# SkillFoundry Testing and Verification Standard

**Status:** Proposed governed baseline  
**Scope:** SkillFoundry platform, skills, rules, validators, orchestration, governance, connectors, and governed artifact generation  
**Principle:** Tests provide evidence. They do not grant approval and they must never be fabricated.

## 1. Classify before testing

Before implementation, record:

- scope: `platform`, `consulting`, or `candidate-reuse`;
- change class: `documentation`, `behavior`, `implementation`, `governance`, or `release`;
- risk: `R0`–`R4` using `governance/CHANGE_CLASSIFICATION.md`;
- intended behavior/invariants and what must not change;
- authoritative requirements/evidence for the change.

The test plan is proportional to risk, but critical invariants are never skipped because a change is small.

## 2. Mandatory testing principles

### TST-001 — Deterministic facts first
Run deterministic validators before model/persona review whenever a machine can establish the fact objectively: syntax, schema, file structure, references, IDs, paths, required metadata, checksums, relationship endpoints, or policy locks.

### TST-002 — Requirements traceability
Every material change must be traceable to a verified requirement, defect, owner decision, or approved standard. Tests must cover the changed behavior and the invariants it could break.

### TST-003 — Positive and negative behavior
For critical behavior, test both the allowed path and at least one denied/invalid path. Security, trust, standards provenance, customer-data boundaries, promotion gates, and authority checks must **fail closed**.

### TST-004 — Regression for every defect
A defect fix is incomplete until a regression test reproduces the failure condition and passes after the fix. Do not rely only on a manual rerun.

### TST-005 — Boundary invariants
Tests must prove that centrally managed content does not absorb or overwrite customer/project-owned content, and that project data cannot become platform instructions or reusable knowledge without the governed intake/sanitization path.

### TST-006 — Authority invariants
No AI persona, skill, script, validator, or test may self-approve promotion, governance exceptions, owner decisions, dependency approval, or release. Tests should assert these boundaries where automation touches them.

### TST-007 — Provenance and standards locks
Named external standards, policies, templates, and critical reference material must have authoritative provenance and a current approved baseline. A newer but unverified claim must block standards-conformant output rather than silently replacing the approved baseline.

### TST-008 — Tool and platform portability
Canonical behavior must not depend on one AI front end unless explicitly classified as tool-specific. Where the same skill is mirrored across `.cursor`, `.agents`, Claude, or other adapters, tests must detect semantic drift in governed files.

### TST-009 — Determinism and idempotence where promised
Scripts that normalize, validate, synchronize, upgrade, or patch the workspace must be safe to rerun. A second run should produce no unintended changes. Stable inputs should yield stable machine-verifiable structure where deterministic behavior is promised.

### TST-010 — Generated AI output is contract-tested, not string-tested
For LLM-generated work, do not require exact prose. Verify the contract: required sections/fields, evidence/citations, forbidden claims, boundaries, semantic invariants, output location, file validity, and explicit assumptions. Use domain/human review for judgment that cannot be made deterministically.

### TST-011 — No invented test evidence
Every reported test result must include the actual command/check, exit status or verdict, and enough output/path evidence to reproduce it. If a required tool or reviewer is unavailable, record `BLOCK`, `PASS_WITH_CONDITIONS`, or `NOT_APPLICABLE` with reason; never claim it ran.

### TST-012 — Smallest justified test surface
Do not run the whole repository blindly when a targeted suite proves the change safely. Conversely, do not use a tiny local test to justify a high-risk platform or standards change. Select tests from impact, not convenience.

### TST-013 — Reuse central assurance; do not duplicate it
Before adding a skill-specific test, check the central validation catalogue and existing integrated checks. Do not re-test frontmatter, catalogue linkage, generic package structure, or another centrally enforced contract inside every skill. Add local tests only for a distinct failure mode or executable contract owned by that skill.

### TST-014 — Visual-language and legend contracts
For governed visual artifacts (architecture diagrams, process maps, branded visual models), test the visual contract as well as file validity. Require a visible legend/notation key and an explicit color key when color is used. Verify that semantic colors are defined, consistent within the view, and backed by non-color cues such as labels, shapes, line patterns, or icons. Do not use pixel-perfect or exact-position tests as a substitute for semantic/readability review.

### TST-015 — Diagram identity, control-block, and version-lineage contract
For every governed `.drawio` visual artifact, test that the visible top-right `DIAGRAM CONTROL` block exists and matches embedded machine-readable metadata for `View`, `Prepared for`, creator, reviewer, creation/review timestamps, and version. New artifacts start at `V0.00`; material revisions increment the integer-backed version sequence by exactly one; validation/render/export/review stamping without content change does not increment it. Test rollover (`V0.99 → V1.00`), visible/embedded mismatch, unresolved View/Prepared-for audience, unresolved creator, invalid review-default combinations, legacy version normalization, and same-artifact lineage preservation. Missing or inconsistent diagram-control metadata blocks release.

### TST-016 — Viewpoint, audience-fit, and progressive-draft contract
For governed architecture creation/major redesign, require evidence that the intended viewer, concern, purpose, primary question, architecture state/scope, audience depth, notation familiarity and available consumption time were established before Draw.io. The default workflow must compare Light/Medium/Detailed text-first candidates from the same evidence, with explicit fast-mode handling. Test deterministically only what can be proven (required workflow/reference files, declared fields, selected profile when persisted, and prevention of treating audience variants as version increments). Audience appropriateness, factual correctness and whether the target viewer can understand the view in the allotted time are behavioral/human review checks; do **not** fake them as unit-test PASS results.

### TST-017 — Diagram geometry, text readability, connector routing, and reading-guide contract
For governed architecture diagrams, validate the **visual geometry contract**, not only XML validity. Unrelated text boxes/objects must not overlap; text must fit its container with reasonable margin; connectors must not pass through readable text areas; governed connectors must use orthogonal routing and attach to a defined side so the first/last segment meets the source/target **perpendicularly**, not tangentially along the object edge. When sequence numbering is used, a visible `HOW TO READ` guide must explain where to start, how to follow the numbers, that numbers represent the narrative/journey sequence rather than formal ArchiMate semantics, and how the legend/relationship labels should be interpreted. Deterministic geometry checks are mandatory, but a rendered visual inspection at intended consumption size remains required because XML heuristics cannot prove font rendering/wrapping across every Draw.io/export environment.

## 3. Required test layers

Use these layers as applicable:

1. **Static/structural** — parse, schema, lint, required files, naming, links, metadata, policy locks.
2. **Unit** — smallest deterministic behavior of scripts/rules/transforms.
3. **Integration** — boundaries between skill + project context + tool/connector + output routing.
4. **Regression** — known-good behavior and every repaired defect.
5. **Security/privacy** — secrets, privilege, write scope, data isolation, unsafe paths, access boundaries.
6. **Trust/provenance** — source identity, authority, freshness, unsupported claims, citations, contradiction handling.
7. **Artifact/domain QA** — format validity plus domain semantics (e.g. ArchiMate, UML, document/brand rules).
8. **Portability/synchronization** — mirrored adapters and canonical logic remain equivalent where required.
9. **Human/specialist review** — only for judgment that deterministic tests cannot establish.

A validator `PASS` is a prerequisite, not proof that the capability is correct or release-ready.

## 4. Minimum test set by risk

| Risk | Minimum verification |
|---|---|
| `R0` | Inspect diff/content; links/format if affected; no unrelated change. |
| `R1` | R0 + relevant deterministic validator/smoke check. |
| `R2` | R1 + unit + affected integration + targeted regression; domain review where applicable. |
| `R3` | R2 + security/privacy + trust/provenance + portability/impact regression + required independent SFT review + owner gate where policy requires. |
| `R4` | R3 + explicit threat/data-boundary analysis + rollback/recovery evidence + broad regression + authenticated owner decision/risk acceptance. Never auto-promote. |

A lower risk class does not waive a mandatory invariant such as customer-data isolation, authority, or provenance when that invariant is touched.

## 5. Required evidence record

For R2+ platform changes, record at minimum:

- requirement / defect / decision ID or source;
- files and behaviors changed;
- risk classification and affected boundaries;
- tests run with commands or named checks;
- PASS/FAIL/WARNING counts and relevant output paths;
- known limitations / tests not run and why;
- rollback/backup location for destructive or broad changes;
- reviewer/verdict and owner gate when required.

Use existing SkillFoundry review/change templates rather than creating duplicate approval systems.

## 6. Release verdict

Use the existing governance verdicts:

- `PASS` — required evidence and tests complete with no material unresolved issue.
- `PASS_WITH_CONDITIONS` — usable for the stated scope with explicit limitations and no hidden critical gap.
- `BLOCK` — material requirement, security, provenance, boundary, semantic, or test failure.
- `NOT_APPLICABLE` — a check genuinely does not apply; reason recorded.

Tests never override `TRUST_STANDARD.md`, `PROMOTION_GATE.md`, owner authority, or required specialist review.

## 7. Promotion rule

Before promotion, the `SFT_Quality_Engineer` should verify **actual evidence**, not a prose claim that testing occurred. A high-risk standards, governance, routing, data-boundary, or authority change must not be promoted on a green unit-test suite alone.
