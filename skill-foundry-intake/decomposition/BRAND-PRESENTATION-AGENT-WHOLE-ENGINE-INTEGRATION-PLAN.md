# Brand Presentation Agent whole-engine integration plan

## Status

**Approved for governed implementation.**

**Execution status:** Connection Slice 01 (source lock, managed-checkout
rules, environment preflight) **approved** — commit
`9c3439cfddb2e7e47f5ee836246c5b1b1a323dcf`. Connection Slice 02
(managed-checkout bootstrap) **approved** — commit
`03828a09ee530f452d432b52901ef6148848044c` — see
`skill-foundry-central/integrations/brand-presentation-agent/` and
`governance/reviews/PHASE-5B-3-CONNECTION-SLICE-02-BOOTSTRAP.md`. The
managed checkout exists outside `AI_Native_LC` at the governed default
path, READY per preflight, pinned at
`5ed17a3bde60dab4700aa1051f7724cd14abfb87`, confirmed clean and
unchanged. Runtime and dependency plan **approved as a planning record** (commit
`1ec0e2156410718a9b8904b1c167bbf28bbd65a3`) — see
`skill-foundry-central/integrations/brand-presentation-agent/RUNTIME_AND_DEPENDENCY_PLAN.md`
and
`governance/reviews/PHASE-5B-3-RUNTIME-DEPENDENCY-PREPARATION.md`.
**Python acquisition, environment creation, and dependency installation
remain blocked and not authorized**, pending Autodesk disposition of the
recorded license blockers. The package-license and Python-runtime
decision packet is now **approved as an evidence and technical-decision
record** (commit `1cd0ebcda112848b2db07299b4d5b71b365860df`) — see
`skill-foundry-central/integrations/brand-presentation-agent/LICENSE_AND_PYTHON_DECISION.md`
and
`governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`.
**Python 3.13 is approved as the technical runtime selection** (not
3.12, which is already in source-only security-fix mode; not this
machine's default 3.14, which was outside the requested comparison
scope) — a technical decision only; it does not authorize acquiring or
installing anything. `numpy` and `Pillow`'s licenses are now **factually
resolved** (BSD-3-Clause; MIT-CMU); `pymupdf`'s dual AGPL-3.0/commercial
license and `svglib`'s LGPL-3.0-or-later license remain **open,
requiring a documented Autodesk Legal/licensing/compliance disposition**.
Proposed isolated-environment path (**approved as a convention only, not
created**):
`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`.
Dependencies are not installed, no virtual environment exists, upstream
code has not been executed, and the launcher and PowerPoint generation
are not yet implemented. Next governed task: obtain the
`pymupdf`/`svglib` dispositions, internal policy confirmation, and a
Python 3.13 acquisition-method approval, then
(as its own separately governed task) create the isolated environment
and install the pinned dependencies — without creating the launcher or
running the presentation workflow.

## Approval note

- **Project-owner approval date:** 2026-08-05
- **Approved decision record:** `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md`
- **Selected approach:** Connection-first.
- **Restructuring:** Not approved.
- **Approved upstream repository and commit:**
  `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git` at
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87`.
- Implementation must begin on a separate, dedicated branch — not this
  planning branch and not the intake branch.
- The first implementation task is limited to: source lock,
  managed-checkout rules, and environment preflight (items 1–2 of the
  "Connection architecture" section below). No launcher or PowerPoint
  execution is approved in that first task unless a later explicit
  instruction includes it.
- Later implementation must continue following `ENGINEERING_RESTRAINT.md`.

## Current requirement

Allow Autodesk colleagues and supported AI tools to create native, editable,
Autodesk-branded PowerPoint presentations by invoking the existing
BrandPresentationAgent_01 workflow.

## Project-owner decision

Connection-first whole-engine integration.

Do not restructure unless a demonstrated current requirement is separately
reviewed and approved.

## Why connection-first

Evidence:

- the existing repository already provides the full workflow;
- the workflow components have already been designed to work together;
- internal source reuse is authorized (see
  `governance/reviews/PHASE-5B-3-DECOMPOSITION-PLAN-APPROVAL.md`'s
  "Internal source-reuse authorization", which remains valid and is not
  specific to decomposition);
- no current consumer requires independent story, design, renderer, or DAM
  components;
- separation would add code, tests, maintenance, and regression risk;
- the cancelled Slice 01 (presentation story contract) demonstrated that
  decomposition would create a second schema and validator not present
  upstream, for a component that already works correctly as part of the
  whole engine;
- whole-engine reuse reaches a working presentation sooner.

## Connection architecture

Plan only the minimum connection layer:

1. **Source lock**
   - repository URL: `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git`;
   - exact approved commit: `5ed17a3bde60dab4700aa1051f7724cd14abfb87`;
   - source owner: Autodesk Consulting;
   - internal-use classification: cleared for controlled Autodesk-internal
     decomposition and modification (see the source-reuse authorization
     referenced above) — whole-engine connection use falls within that
     same internal-use clearance.

2. **Managed checkout**
   - located outside the Git-controlled `AI_Native_LC` source tree;
   - exact commit verified (via `git ls-remote`, then `git rev-parse HEAD`
     after checkout) before use;
   - not manually modified;
   - upgrades require a governed source-lock change, not a silent update.

3. **Environment preflight**
   - verify required tools and already-declared dependencies (per
     upstream's `requirements.txt`: `python-pptx==1.0.2`,
     `matplotlib==3.11.0`, `numpy==2.5.0`, `Pillow==12.2.0`,
     `svglib==2.0.2`, `reportlab==5.0.0`, `pymupdf==1.28.0`, plus
     LibreOffice/Poppler for the portable QA render path);
   - produce clear missing-requirement messages;
   - do not silently install software without explicit approval.

4. **Thin launcher**
   - accept the presentation request and output location;
   - invoke the existing upstream workflow (Narrative Pass, Design Pass,
     Asset Pass, Assembly, QA Loop, as documented in upstream `CLAUDE.md`);
   - avoid reimplementing its story, design, rendering, brand, DAM, or QA
     logic.

5. **Execution record**
   - record upstream repository and commit;
   - record request and output locations without secrets;
   - record tests and QA actually run;
   - record success or failure.

6. **Tool instructions**
   - Claude Code, Cursor, Copilot, and future ChatGPT integrations call the
     same governed launcher;
   - do not duplicate the PowerPoint engine.

## Existing engine preserved intact

The complete upstream workflow initially remains intact and is invoked
as a whole, not decomposed:

- narrative planning;
- design planning;
- Autodesk branding;
- Autodesk DAM access;
- native PowerPoint rendering;
- charts and diagrams;
- asset-rights handling;
- QA;
- determinism and portability tests.

## First working milestone

Plan these as separately governed implementation steps (none started by
this plan):

1. Create source lock and environment preflight.
2. Create the smallest thin launcher.
3. Run one small end-to-end presentation.
4. Run relevant existing QA and validation.
5. Add minimal cross-tool instructions.
6. Review before controlled promotion.

Do not combine every step into one uncontrolled task.

## Upgrade approach

- keep the source commit pinned;
- detect upstream drift (compare `git ls-remote` against the pinned
  commit);
- update only through a new intake or governed upgrade review;
- never silently follow upstream `main`.

## DAM and asset handling

Preserve:

- Autodesk-internal use only;
- rights, `permitted_users`, `credit_required`, `credit_line`, `source`
  fields in the asset manifest;
- no external publication of DAM references;
- no copying of the complete DAM library;
- no font redistribution.

## Deferred under YAGNI

- separate story-contract package;
- separate design-contract package;
- renderer replacement;
- generic multi-brand framework;
- independent DAM abstraction;
- plugin architecture;
- HTML preview;
- speaker notes;
- independent deck review;
- public packaging;
- external distribution.

## Current token estimates

Rough planning ranges, not billing or usage guarantees:

**Connection-first whole-engine integration:**

- approximately 265,000–585,000 Claude Code Sonnet High-effort tokens;
- approximately 6–10 focused sessions.

**Full restructuring or decomposition:**

- approximately 700,000–1,500,000 or more Claude Code Sonnet High-effort
  tokens;
- approximately 12–22 focused sessions.

## Acceptance criteria for the plan

- no upstream implementation duplicated;
- exact source commit pinned;
- launcher remains thin;
- missing environment requirements are reported clearly;
- one real editable PowerPoint is generated;
- existing relevant QA is run;
- output provenance is recorded;
- no DAM or asset-rights control is weakened;
- no restructuring occurs without a separate decision.

## Next action

Review and approve this connection-first plan before creating any
integration implementation branch.
