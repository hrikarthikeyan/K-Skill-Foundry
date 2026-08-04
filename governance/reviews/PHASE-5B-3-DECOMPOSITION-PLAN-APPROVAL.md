# Engineering Change Review — Phase 5B-3 Decomposition Plan (BrandPresentationAgent_01)

Based on `governance/templates/ENGINEERING_CHANGE_REVIEW.md`. This review
covers a governed planning document rather than a code change — see "Note
on template use" below.

## Review outcome

**Approved.**

- Approved planning document:
  `skill-foundry-intake/decomposition/PHASE-5B-3-BRAND-PRESENTATION-AGENT-PLAN.md`
  on branch `plan/phase-5b-3-decomposition-prep`.
- Approved commit (verified via Git, confirmed as a valid 40-character
  hexadecimal ID, matching both local and remote
  `plan/phase-5b-3-decomposition-prep`):
  `99ddba587dfe8fc62abe8648fa2ca2610e75dd1a`.
- Final independent review verdict: **`APPROVE`**.
- **This approval covers the decomposition plan document only.**
  **Decomposition execution is not authorized** by this approval.
- **Update:** license and rights for controlled Autodesk-internal
  decomposition and modification are now confirmed — see "Internal
  source-reuse authorization" below. This clears the source-copying and
  modification gate for Phase 5B-3 execution. It does not authorize
  execution to begin (a separate governed step), and it does not approve
  public/external distribution, unrestricted DAM asset redistribution, or
  promotion/production use.
- ADR-0005 (`separate-presentation-engine-from-brand-pack`) remains
  `Status: Proposed`. It was never accepted, exists only on the unmerged
  `intake/brand-presentation-agent-5ed17a3b` branch, and carries no
  binding governance authority anywhere.
- The already-**Accepted** ADR-0004, together with the intake branch's
  own recorded `INTAKE_DECISION.md`, remain the current authority for
  keeping the presentation engine separate from the Autodesk-specific
  brand pack.
- REG-007 (`governance/ENGINEERING_RESTRAINT_REGISTER.md` —
  `session_manager.py` `core_sign_off` reusing a stale sign-in-time branch
  value) remains **status: proposed, not implemented**. This approval does
  not authorize its implementation.
- REG-003 remains unimplemented and deferred under YAGNI; unrelated to
  this plan.
- Any future merge of `plan/phase-5b-3-decomposition-prep` into `main`
  requires a separately authorized governed step — not performed by this
  approval.
- Any future Phase 5B-3 decomposition execution requires a separately
  authorized governed step — not performed by this approval.
- No BrandPresentationAgent_01 source file, no presentation candidate, and
  no `intake/brand-presentation-agent-5ed17a3b` content was copied, moved,
  decomposed, promoted, or executed in the course of reaching or recording
  this approval.
- No dependency, framework, interface, production-behavior, or
  file-format change. `scripts/session_manager.py` is unchanged.

## Review history

1. First independent review of commit
   `e787aba1eae2c733e9596abd835962305e94a315`: verdict `APPROVE WITH
   CONDITIONS` — required fixing six broken `§14`→`§16` cross-references,
   correcting the open-decisions count from three to five, strengthening
   the license and provenance gate so it blocks all copying, extraction,
   normalization, adaptation, decomposition, or movement of source files
   (not only promotion), and clarifying ADR-0005's unaccepted status.
2. Correction pass at commit `99ddba587dfe8fc62abe8648fa2ca2610e75dd1a`
   applied all required changes and registered REG-007 for the
   session-tooling defect discovered during the first review.
3. Second independent review of commit
   `99ddba587dfe8fc62abe8648fa2ca2610e75dd1a`: verdict `APPROVE`. All ten
   review conditions confirmed satisfied against the full document text;
   no new critical or material findings.
4. Internal source-reuse authorization recorded by the AI_Native_LC
   project owner on 2026-08-04 — see "Internal source-reuse
   authorization" below.

## Internal source-reuse authorization

- **Confirmation date:** 2026-08-04
- **Confirmation source:** AI_Native_LC project owner
- **Repository:** https://git.autodesk.com/consulting/BrandPresentationAgent_01.git
- **Reviewed commit:** `5ed17a3bde60dab4700aa1051f7724cd14abfb87`
- **Owner:** Autodesk Consulting

**Human confirmations recorded:**

1. Selected source files, instructions, tests, and configuration from
   BrandPresentationAgent_01 may be copied into another Autodesk-internal
   repository.
2. Those selected parts may be modified and refactored for internal
   Autodesk use.
3. BrandPresentationAgent_01 is owned by Autodesk Consulting.
4. There are no known third-party code, template, image, or material
   issues that block the planned internal decomposition.
5. There are no additional restrictions beyond these existing controls:
   - Autodesk-internal use only.
   - Preserve and enforce the rights metadata associated with DAM assets.
   - Do not publish Autodesk DAM references outside Autodesk.
   - Do not redistribute font files.

**Source-reuse decision:** Cleared for controlled Autodesk-internal
decomposition and modification.

This is **not**:

- an open-source license;
- approval for public distribution;
- approval for external customer distribution;
- unrestricted redistribution of DAM assets;
- production approval;
- promotion approval; or
- formal legal advice.

**Effect on this plan:**

- This clears the source-copying and modification gate for Phase 5B-3.
- It does not approve public or external distribution.
- It does not approve unrestricted DAM asset redistribution.
- It does not approve promotion or production use.
- Every copied component must preserve exact upstream provenance.
- Asset rights and Autodesk-internal DAM handling controls remain
  mandatory.

## Remaining gates (not resolved by this approval)

- BrandPresentationAgent_01's license and rights status for controlled
  Autodesk-internal decomposition and modification (plan §16 item 1) —
  **cleared**, see "Internal source-reuse authorization" above. Public or
  external distribution, unrestricted DAM asset redistribution, and
  promotion/production use remain unapproved and are not addressed by this
  authorization.
- Whether to formally propose and accept a new ADR equivalent to
  ADR-0005 on `main` (plan §16 item 5) — genuinely open; does not block
  this approval because the plan does not depend on ADR-0005 as current
  authority. **No new ADR was created or accepted as part of this
  authorization.** The existing decisions were reviewed
  (`skill-foundry-central/decisions/ADR-0001` through `ADR-0006`, all on
  `main`); `ADR-0004` (Status: Accepted) already requires the separate
  governed intake/decomposition/testing/licensing/security/approval
  sequence this plan follows, and the intake branch's own
  `INTAKE_DECISION.md`/`DECOMPOSITION_PLAN.md` — themselves produced
  through that governed intake process, not merely proposed — already
  state the mandatory rule keeping the Autodesk DAM adapter and brand pack
  separate from the generic engine. Together these already support the
  approved plan without ADR-0005. `ADR-0005` remains `Status: Proposed` on
  the unmerged intake branch and is deliberately **not** accepted here
  merely for consistency with this authorization.
- REG-007 implementation — separate, proposed engineering correction;
  does not block this approval.
- Merging `plan/phase-5b-3-decomposition-prep` into `main` — a separate,
  future governed step.
- Opening a decomposition-execution branch and beginning Phase 5B-3
  execution — no longer blocked by the license/rights gate, but still
  requires its own separate, future governed step; not started by this
  authorization.

## Supersession note

The decomposition plan approved by this record is **superseded before
execution**. The project owner selected connection-first whole-engine
integration for BrandPresentationAgent_01 instead — see
`skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
and `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md`.

- This approval was, and remains, a valid record of planning-only
  approval. It is not being described as a mistake: it was a properly
  evaluated alternative, later rejected under YAGNI before any
  implementation occurred, once the project owner confirmed the existing
  upstream system already works as a complete unit.
- This approval **does not authorize continuing the old decomposition
  approach.** Any further work on BrandPresentationAgent_01 must follow
  the new whole-engine integration plan, under its own separate approval.
- The **internal source-reuse authorization recorded above remains
  valid** — it is not specific to decomposition, and continues to apply
  to controlled Autodesk-internal use of BrandPresentationAgent_01.
- Connection-first whole-engine integration is now the project-owner
  decision for this candidate. A new execution plan (see above) is
  required before any implementation begins.
- The one attempted execution step under this plan (Slice 01) was stopped
  before commit or push; all its files, the temporary upstream clone, and
  the abandoned branch were removed. No extracted component or execution
  result was retained. No candidate or intake branch was changed.

## Note on template use

This review reuses the review-outcome pattern already established for
REG-002 (`governance/reviews/REG-002-session-manager-self-test.md`)
because it is the existing convention in this repository for recording a
review's outcome, even though this approval covers a decomposition plan
rather than a code change and is not itself a numbered REG finding.
