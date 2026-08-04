# Phase 5B-3 — Governed Decomposition Plan: BrandPresentationAgent_01

Status: **Superseded before execution.**

Supersession note (added after the status above): the project owner
selected connection-first whole-engine integration after confirming that
BrandPresentationAgent_01 already functions as a complete presentation
system, rather than pursuing this decomposition approach. See
`skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
and `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md` for the
replacement plan and decision record. This document remains as historical
evidence of the previously considered and approved-for-execution
alternative; its substantive content below is preserved unchanged.

What actually happened under this plan before supersession: a single
attempted execution slice (Slice 01, presentation story contract) was
started on a dedicated branch, but was stopped before any commit or push.
All uncommitted Slice 01 files were removed, the temporary upstream clone
was removed, and the abandoned branch was deleted. No extracted component
remains anywhere in this repository, and no decomposition execution
result was retained. No candidate or intake branch was changed at any
point — `intake/brand-presentation-agent-5ed17a3b` was read-only
throughout.

Revision note: this document was independently reviewed at commit
`e787aba1eae2c733e9596abd835962305e94a315` (verdict: APPROVE WITH
CONDITIONS). A correction pass at commit
`99ddba587dfe8fc62abe8648fa2ca2610e75dd1a` applied the required
corrections from that review (broken section cross-references, the
open-decisions count, strengthening the license and provenance gate, and
clarifying ADR-0005's status).

Approval record: a second independent review of commit
`99ddba587dfe8fc62abe8648fa2ca2610e75dd1a` returned verdict **`APPROVE`**.
This planning document is approved. See
`governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md` for the
full approval record.

Internal source-reuse authorization: on 2026-08-04 the AI_Native_LC
project owner confirmed that selected BrandPresentationAgent_01 source
files, instructions, tests, and configuration may be copied into another
Autodesk-internal repository and modified/refactored for internal
Autodesk use — classification: **Cleared for controlled Autodesk-internal
decomposition and modification.** This clears the license and
provenance gate in §9 and open question 1 in §16 for controlled internal
decomposition specifically. Full detail in
`governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`.

Current authorization state:

- Planning approval is complete.
- Internal source reuse and modification are confirmed.
- The license/rights gate for controlled internal decomposition is
  cleared.
- Execution must occur on a new dedicated branch, created in a later,
  separately authorized task — not this one.
- No decomposition execution occurred during this authorization task: no
  BrandPresentationAgent_01 source file was copied, no upstream code was
  executed, and no decomposition-execution branch was created.
- Promotion and production use remain unapproved; the candidate remains
  not promoted and not production ready. This authorization does not
  approve public or external distribution, unrestricted DAM asset
  redistribution, or promotion/production use — it authorizes only
  controlled Autodesk-internal decomposition and modification, subject to
  the existing controls in §9 (DAM handling, provenance,
  Autodesk-internal-only use, no font redistribution).
- REG-003 and REG-007 remain unimplemented; unrelated to this
  authorization.

This document is a plan for a future, separately authorized task. It does
not decompose, copy, or move any BrandPresentationAgent_01 content. It does
not touch the `intake/brand-presentation-agent-5ed17a3b` branch, and it does
not merge anything into `main`. Human review and explicit approval of this
plan is required before any decomposition execution begins.

## 1. Objective

Define, at the process level, how the already-completed intake and
inventory of BrandPresentationAgent_01 (Phase 5B-1 registration, Phase 5B-2
inspection and intake decision) will be carried forward into a controlled,
governed decomposition — producing normalized, provenance-tracked
components ready for separate testing and separate promotion review — while
keeping the generic presentation engine strictly separate from the
Autodesk-specific brand and DAM (Digital Asset Management) adapter, per
ADR-0004 and the DAM handling rules already recorded on the intake branch.

This plan does not decide whether any component is approved. It decides how
the decomposition work would proceed, in what order, on what branch, and
against what acceptance criteria, if and when a human approves it.

## 2. Current-state problem

- BrandPresentationAgent_01 was registered as the authoritative Brand
  Presentation Agent source (ADR-0004, Phase 5B-1) and then inspected and
  inventoried (Phase 5B-2) on a dedicated branch,
  `intake/brand-presentation-agent-5ed17a3b`.
- That branch produced a complete set of intake reports (source provenance,
  repository inventory, dependency review, static security review,
  portability review, capability map, brand/asset review, design- and
  story-contract assessments, PPTX renderer assessment, presentation
  workflow notes, a Cursor-template comparison, and a candidate-side
  `DECOMPOSITION_PLAN.md`) and a recorded `INTAKE_DECISION.md` of **"ready
  for decomposition review."**
- That branch's own recorded "exact next action" is: *"Begin a governed
  internal decomposition of BrandPresentationAgent_01, keeping the generic
  presentation engine separate from the Autodesk-specific brand and DAM
  adapter, while preserving asset-rights controls."* This plan exists to
  answer how that happens, without yet doing it.
- `main`'s own status files (`PROJECT_STATUS.md`,
  `skill-foundry-central/PROJECT_STATE.md`, `START_HERE.md`) referred to
  this pending work only indirectly, as "Phase 5B-3," gated behind the
  unrelated REG-002 self-test change, without ever stating what Phase 5B-3
  actually is. That gap is corrected by this document and by the status-file
  updates made alongside it in this same task.
- The `intake/brand-presentation-agent-5ed17a3b` branch predates `main`'s
  system-wide engineering-restraint governance (ADR-0006): it lacks
  `ENGINEERING_RESTRAINT.md`, `governance/ENGINEERING_RESTRAINT_REGISTER.md`,
  `governance/PROMOTION_GATE.md`, and `scripts/check_engineering_restraint.py`
  entirely, and its `PROJECT_STATUS.md`/`TRACKED_REPOSITORIES.md` have
  otherwise diverged from `main`. It has not been rebased. This plan treats
  that branch as a **read-only source of already-completed intake findings**
  to build on, not as a branch to merge, rebase, or continue committing to
  directly (see §12).
- `main` is also missing `skill-foundry-central/decisions/ADR-0005-separate-presentation-engine-from-brand-pack.md`,
  which exists only on that intake branch. Its own header reads
  `Status: Proposed` — it was never accepted, even on that branch, and it
  carries no binding governance authority anywhere. This plan does not rely
  on ADR-0005 as an approved constraint. The current authoritative basis for
  keeping the presentation engine separate from the Autodesk-specific brand
  pack is the already-**Accepted** ADR-0004 plus the intake branch's own
  recorded `INTAKE_DECISION.md`, both of which independently establish that
  separation. Whether the ADR-0005 proposal should itself be formally
  reproposed and accepted on `main` is noted as open question 5 in §16, but
  nothing in this plan depends on that being resolved first.

## 3. Proposed decomposition

The candidate-side `DECOMPOSITION_PLAN.md` (on the intake branch, read-only
input to this plan) already identifies 12 candidate components with
recommended actions (retain / split / adapt / investigate). This plan maps
those 12 components onto `skill-foundry-central`'s five existing component
categories (`components/{adapters,brand-packs,knowledge,skills,tools}/`),
so that decomposition work has a concrete destination shape without
inventing new categories (per REG-005, which explicitly leaves that
categorization to be proven by the first real promoted component — this
would be that first proof).

| Candidate component | Recommended action (from intake) | Proposed central category | Generic or Autodesk-specific |
|---|---|---|---|
| presentation-authoring | normalize | `skills/` | Generic |
| presentation-story-contract | retain | `knowledge/` | Generic |
| presentation-design-contract | retain | `knowledge/` | Generic (brand-token resolution) |
| pptx-renderer | retain | `tools/` | Generic |
| presentation-chart-tools | retain | `tools/` | Generic (Autodesk-specific styling via tokens) |
| presentation-diagram-tools | split (D8–D10 generic mechanism vs. D1–D7 Autodesk-derived patterns) | `tools/` (mechanism) + `brand-packs/` (patterns) | Split |
| presentation-asset-tools | investigate/adapt | `tools/` (generic mechanism) + `adapters/` (Autodesk DAM adapter) | Split |
| autodesk-brand-pack | retain, kept separate | `brand-packs/` | Autodesk-specific |
| presentation-quality-assurance | retain | `tools/` | Generic |
| presentation-tool-adapters | adapt | `adapters/` | Tool-specific by definition |
| presentation-html-preview | investigate (does not exist here; source from CursorTemplateDevelopment if wanted) | Not applicable yet | N/A |
| presentation-deck-review | investigate (does not exist here; source from CursorTemplateDevelopment if wanted) | Not applicable yet | N/A |

The two "investigate" items (`presentation-html-preview`,
`presentation-deck-review`) are explicitly out of scope for BrandPresentationAgent_01
decomposition — they would, if ever pursued, come from the separate
CursorTemplateDevelopment intake branch, which is unrelated to this plan and
is not touched by it.

## 4. Module or file boundaries

- Each of the 10 in-scope components (12 minus the 2 "investigate" items)
  becomes its own directory under the relevant `skill-foundry-central/components/<category>/`
  path, named after the component (e.g. `components/tools/pptx-renderer/`).
- The `presentation-diagram-tools` split keeps the parametric native-diagram
  mechanism (D8–D10) in `components/tools/presentation-diagram-tools/` and
  the Autodesk-derived composition patterns (D1–D7) in a separate
  `components/brand-packs/autodesk-diagram-patterns/` directory, so the
  mechanism can later be reused with a different pattern library without
  code changes.
- The `presentation-asset-tools` split keeps the generic
  discovery/retrieval mechanism in `components/tools/presentation-asset-tools/`
  and the Autodesk DAM-specific adapter (credentials, Widen CDN access,
  manifest handling) in `components/adapters/autodesk-dam-adapter/`, which
  must never be imported by, or merged into, any generic component.
- No file boundary in this plan implies any file has been created, moved,
  or copied. This section defines target shape only.

## 5. Responsibilities of each component

Responsibilities are as already documented per-component in the intake
branch's `DECOMPOSITION_PLAN.md` (purpose, inputs, outputs — not repeated
here to avoid duplicating already-approved-for-review source material).
This plan adds one responsibility split not present in the source document:
the DAM adapter (`components/adapters/autodesk-dam-adapter/`) is
responsible for enforcing the "Mandatory DAM handling rules" already
recorded in `INTAKE_DECISION.md` / `DECOMPOSITION_PLAN.md` (preserve
provenance, preserve and enforce `rights`/`permitted_users`/`credit_required`/
`credit_line`/`source` fields, never copy the full asset library, never
package DAM references into an externally distributed skill) — no other
component may re-implement or bypass that enforcement.

## 6. Dependencies

Unchanged from the intake branch's `candidate-manifest.yaml`, carried
forward unmodified for planning purposes:

- Required: `python-pptx==1.0.2`, `matplotlib==3.11.0`, `numpy==2.5.0`,
  `Pillow==12.2.0`, `svglib==2.0.2`, `reportlab==5.0.0`, `pymupdf==1.28.0`,
  plus LibreOffice (`soffice`) and Poppler (`pdftoppm`) for the portable QA
  render path.
- Optional: PowerShell + PowerPoint COM (Windows-only QA alternative).

Per ENGINEERING_RESTRAINT.md's dependency rules, no dependency is approved
by this plan. Each dependency must be independently re-verified (still
pinned, still available, still license-compatible) at decomposition-execution
time, not assumed from this plan or from the original intake date.

## 7. Sequencing

Proposed execution order, if approved, by ascending risk and ascending
dependency on unresolved questions (§16):

1. `presentation-story-contract` and `presentation-design-contract`
   (no dependencies, already identified as the strongest, most reusable
   artifacts; formalize as JSON Schema).
2. `presentation-authoring` (orchestration; depends conceptually on 1).
3. `pptx-renderer` (depends on 1 and 2's output shape).
4. `presentation-chart-tools` and `presentation-diagram-tools`
   (independent of each other; diagram-tools requires the split in §4).
5. `presentation-quality-assurance` (depends on 3 producing renderable
   output to validate against).
6. `presentation-tool-adapters` (packaging; depends on 1–5 existing).
7. `autodesk-brand-pack` and `presentation-asset-tools`/`autodesk-dam-adapter`
   (deliberately sequenced last — these are the Autodesk-specific
   brand/DAM components, subject to the mandatory DAM handling rules in
   §9; nothing in 1–6 depends on them being sequenced first, since
   brand-token resolution can be developed against placeholder tokens).

Each step is independently reviewable and independently rejectable; nothing
in this sequencing requires all 10 components to be decomposed before any
one of them can be reviewed. This sequencing governs review order only.
Per the license and provenance gate in §9, the license question in §16
item 1 is now resolved for controlled Autodesk-internal decomposition and
modification, so steps above are no longer blocked on that question —
opening a decomposition-execution branch and beginning execution still
requires its own separate, future governed step, not performed as part of
this planning document.

## 8. Migration approach

- Per the license and provenance gate in §9, internal source reuse is
  cleared (§16 item 1). This section describes the intended mechanics for
  a future decomposition-execution task — it does not itself authorize
  starting them; that requires its own separate, future governed step,
  including creating the dedicated execution branch referenced below.
- No upstream content is copied directly into `skill-foundry-central` at
  any point (per CLAUDE.md's intake rules and ADR-0001).
- For each component, decomposition execution would: (a) work from a fresh,
  temporary, read-only clone of BrandPresentationAgent_01 at the
  already-verified commit `5ed17a3bde60dab4700aa1051f7724cd14abfb87`
  (re-verified via `git ls-remote` at execution time, not assumed from this
  plan), consistent with the inspection method already used in Phase 5B-2;
  (b) normalize the relevant files into the target component directory
  under a new intake-decomposition branch; (c) record exact upstream
  provenance (repository, commit, file paths) in that component's own
  manifest; (d) leave `skill-foundry-central`'s existing empty category
  folders otherwise untouched until each component is individually ready.
- The `intake/brand-presentation-agent-5ed17a3b` branch itself is not
  migrated, rebased, or merged as part of this approach — its reports are
  read as reference material only (see §12).

## 9. Compatibility constraints

- No component may be promoted into `skill-foundry-central` until it has
  passed the existing `governance/PROMOTION_GATE.md` criteria.
- **License and provenance gate.** BrandPresentationAgent_01 has no
  `LICENSE` file. The AI_Native_LC project owner has confirmed internal
  source reuse (§16 item 1; full record in
  `governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`):
  **cleared for controlled Autodesk-internal decomposition and
  modification.** This authorizes copying, extracting, normalizing,
  adapting, decomposing, or moving BrandPresentationAgent_01 files into
  another Autodesk-internal branch or component, for every component in
  §3/§7 — but it does **not** approve public or external distribution,
  unrestricted DAM asset redistribution, or promotion/production use;
  those remain separately gated by `governance/PROMOTION_GATE.md` and this
  section's other constraints. Exact upstream provenance must still be
  preserved for every copied file.
- The Autodesk DAM adapter and Autodesk brand pack must never be merged
  into, or made a hard dependency of, any component intended to be
  brand-agnostic (`pptx-renderer`, the story/design contracts, or the
  chart/diagram-tool mechanisms) — this is a hard constraint carried
  forward from the intake decision, not a new one introduced here.
- No DAM asset, manifest, or access identifier may be copied into
  `skill-foundry-central` until the human decisions in §16 are resolved.
- No production session-management or governance behavior (REG-002,
  ADR-0006) is affected by, or a dependency of, this plan.

## 10. Risks

- **License unknown for promotion purposes** (carried forward from
  intake): no `LICENSE` file exists in BrandPresentationAgent_01. Per the
  license and provenance gate in §9, internal source reuse for controlled
  Autodesk-internal decomposition is now cleared (§16 item 1), but
  promotion, production use, and any public or external distribution
  remain unapproved and are not resolved by that clearance.
- **No execution verification yet**: neither `render_deck.py` nor
  `check_portability.py` has been run on the reviewed commit. Decomposition
  execution must not assume they currently work. Per §16 item 4, both must
  be executed only in an isolated, disposable clone or sandbox, never
  against production data, before either is used as evidence for promotion.
- **DAM access identifiers**: `assets/manifest.json` contains Widen CDN
  access identifiers, already classified (not resolved for promotion
  purposes) as low-risk, internal, scoped, read-only references — see
  §16 for what remains open.
- **Stale intake branch**: continued governance drift between
  `intake/brand-presentation-agent-5ed17a3b` and `main` increases the cost
  of eventually reconciling that branch's findings with current governance
  the longer it goes unaddressed.
- **Scope-creep risk**: the two "investigate" components
  (`presentation-html-preview`, `presentation-deck-review`) could tempt
  pulling in CursorTemplateDevelopment content as part of this work; this
  plan explicitly excludes that (§3).

## 11. Acceptance criteria

This plan is ready for approval when a human confirms:

1. The component-to-category mapping in §3 is correct.
2. The sequencing in §7 is acceptable (or a human specifies a different
   order).
3. The five open human decisions in §16 are either resolved now or
   explicitly deferred with a stated reason.
4. No execution of this plan will begin until that approval is recorded in
   this file or in a governance review record, per the existing REG-002
   review precedent.

Decomposition execution (a future, separate task) will itself need its own
acceptance criteria per component, to be defined when that task begins —
not fixed prematurely here, per YAGNI.

## 12. Validation and test strategy

- This planning task's own validation is limited to the standard session
  and governance checks (`session_manager.py validate`, `session_manager.py
  self-test`, `check_engineering_restraint.py`) — confirming this plan did
  not disturb any existing governance or session-continuity behavior.
- No BrandPresentationAgent_01 code was, or will be, executed as part of
  producing this plan.
- For future decomposition execution: each retained component
  (`pptx-renderer`, `presentation-quality-assurance` in particular) should
  be verified by actual execution of `render_deck.py` and
  `check_portability.py` only in an isolated, disposable clone or
  sandbox — never against production data — before promotion, per the
  "Missing evidence" items already recorded in `INTAKE_DECISION.md` and per
  §16 item 4 — repeated here as a forward requirement, not performed now.
- The `intake/brand-presentation-agent-5ed17a3b` branch is read via
  `git show`/`git ls-tree` only for this plan (no checkout, no merge, no
  write) — consistent with the constraint not to touch that branch.

## 13. Rollback considerations

- Nothing in this plan is executed, so nothing needs to be rolled back.
- For future decomposition execution: all work happens on a new,
  dedicated branch (not `main`, and not the existing intake branch);
  rollback is simply not merging, or reverting the branch, with no effect
  on `main` or on the existing intake branch's own history.
- No `skill-foundry-central` category folder is populated until a specific
  component is individually approved, so partial decomposition work never
  leaves `skill-foundry-central` in a half-promoted state.

## 14. Branch and commit strategy

- This plan itself lives on `plan/phase-5b-3-decomposition-prep`, branched
  from `main` at `bd57ece02500e998833fe62154db6dbe7aae038e`, alongside the
  stale next-action corrections made in the same task. It will not be
  merged into `main` as part of this task.
- If approved, decomposition execution should happen on a **new** branch
  (e.g. `decompose/brand-presentation-agent-5ed17a3b`), branched from
  current `main` — not from, and not merged with,
  `intake/brand-presentation-agent-5ed17a3b`. That existing branch remains
  a read-only reference; nothing in this plan requires reconciling or
  rebasing it.
- Each of the 10 in-scope components in §7's sequence should be its own
  commit (or small group of commits), reviewable independently, following
  the same review-then-approve-then-merge pattern already established and
  proven for REG-002.

## 15. Relationship to REG-003

REG-003 ("Shared templates for common intake report types," status:
approved for targeted change, not implemented) is **not a prerequisite**
for this plan or for Phase 5B-3 decomposition execution. Reasoning:

- Both real intakes to date (CursorTemplateDevelopment and
  BrandPresentationAgent_01) already produced complete, working report sets
  without templates existing. Phase 5B-3 does not need to produce a *new*
  intake-report type — the intake side of BrandPresentationAgent_01's
  review is already complete.
- Decomposition execution may eventually produce a new, repeated report
  shape (e.g. a per-component "normalization record" or "promotion
  review") — if and when that repetition is actually observed across two or
  more components, it would be a second, independent, demonstrated need,
  consistent with REG-003's own evidence-based recommendation. That is not
  yet demonstrated and is not assumed here.
- Conclusion: REG-003 is **unrelated to this plan** and should remain
  deferred under YAGNI, exactly as currently recorded in
  `governance/ENGINEERING_RESTRAINT_REGISTER.md`, until a concrete,
  demonstrated need for shared report templates actually arises during
  decomposition execution.

## 16. Open questions requiring a human decision

These are carried forward from `INTAKE_DECISION.md` (items 1, 3, 4, 5 of
its "Required human decisions" — item 2, the DAM classification, is already
resolved there) plus one new item found while preparing this plan:

1. **License status.** No `LICENSE` file exists in BrandPresentationAgent_01.
   **Resolved for controlled Autodesk-internal decomposition and
   modification** — on 2026-08-04 the AI_Native_LC project owner confirmed
   internal source reuse; full record in
   `governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`. This
   authorizes copying, extracting, normalizing, adapting, decomposing, or
   moving BrandPresentationAgent_01 source files into another
   Autodesk-internal branch or governed component, for every component in
   §7's sequence. It does **not** resolve licensing for promotion, public
   or external distribution, or unrestricted DAM asset redistribution —
   those remain separate, still-open questions, gated by
   `governance/PROMOTION_GATE.md`.
2. **Speaker notes and update-existing-deck (save/modify existing deck)
   workflow.** Neither exists in BrandPresentationAgent_01. **Recommended
   decision: defer under YAGNI** — do not build either capability until a
   real, demonstrated use case exists. Revisit only if that need actually
   arises during or after decomposition.
3. **HTML preview and deck-review capabilities.** Neither exists in
   BrandPresentationAgent_01. **Recommended decision: omit from this
   decomposition.** If either capability is wanted later, treat sourcing it
   from CursorTemplateDevelopment as a separate, independently-scoped future
   intake decision — not part of Phase 5B-3. Explicitly out of scope for
   this plan either way (§3).
4. **Execution verification (portability and rendering scripts).**
   `render_deck.py` and `check_portability.py` have not been run on the
   reviewed commit. **Recommended decision: execute both only in an
   isolated, disposable clone or sandbox — never against production
   data — before either is used as evidence to promote `pptx-renderer` or
   `presentation-quality-assurance`.** Results must be recorded in a
   dedicated execution-verification report before promotion of those two
   components.
5. **ADR-0005 status.** `skill-foundry-central/decisions/` on `main` does
   not contain an ADR equivalent to the intake branch's
   `ADR-0005-separate-presentation-engine-from-brand-pack.md`. That file's
   own header reads `Status: Proposed` — it was never accepted, exists only
   on the unmerged, pre-governance intake branch, and **carries no binding
   governance authority anywhere**. This plan does not rely on it as an
   approved constraint (see §2); the current authoritative basis for the
   engine/brand-pack separation is the already-Accepted ADR-0004 plus the
   intake branch's `INTAKE_DECISION.md`. **Genuinely open — no recommended
   decision here:** decide whether the ADR-0005 proposal should itself be
   formally reproposed and accepted on `main`, and if so, whether before or
   alongside Phase 5B-3 execution. Not resolved or actioned in this task.

Items 2, 3, and 4 above now carry a recommended decision from this plan
(defer, omit, sandbox-only-execution respectively); a human still needs to
confirm or override each. Item 1 (license, for controlled Autodesk-internal
decomposition and modification) is now resolved — see above. Item 5
remains genuinely open. Copying, extraction, normalization, adaptation,
decomposition, or movement of BrandPresentationAgent_01 source files for
controlled Autodesk-internal decomposition is no longer blocked by item 1;
opening a decomposition-execution branch and beginning that execution
still requires its own separate, future governed step (not performed by
this authorization). No component may be promoted until all five items
are each either resolved, confirmed, or explicitly, consciously deferred
by a human with a stated reason, and until licensing for promotion,
public/external distribution, and unrestricted DAM asset redistribution is
separately resolved.
