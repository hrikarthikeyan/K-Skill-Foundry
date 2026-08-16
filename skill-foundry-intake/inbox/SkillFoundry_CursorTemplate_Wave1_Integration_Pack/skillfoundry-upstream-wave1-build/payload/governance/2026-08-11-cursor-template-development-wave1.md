# Engineering / Governance Review — CursorTemplateDevelopment Wave 1

Date: 2026-08-11
Status: prepared for local apply + validation
Owner approval: recorded in intake `OWNER_DECISION.md`

## Change

Add two user-facing specialist artifact skills (`architecture-diagramming`, `process-mapping`), update the existing architecture-diagram capability from limited to available, add BPMN process-map capability, and add a non-HR Lead Consultant role/method-selection reference.

## Why now

The latest upstream snapshot contains substantive Draw.io architecture and BPMN methods that close known SkillFoundry artifact gaps without requiring a new project architecture.

## Restraint / non-goals

- no wholesale upstream merge;
- no replacement of Brand Presentation;
- no new Git/project/session framework;
- no copied `tmp/`, large standards PDFs, TOGAF archive, or incomplete pattern placeholders;
- no presentation review/brand review/Word/PDF work in Wave 1.

## Safety

- customer evidence remains project-owned; central methodology remains SkillFoundry-owned;
- output routes through existing diagram artifact path;
- no secret/credential content;
- Draw.io validator uses Python stdlib only;
- upstream commit and source ZIP SHA are recorded for provenance.

## Required tests

- new Wave 1 integration contract test;
- capability discovery;
- CCI trigger boundaries;
- work continuity;
- onboarding sync tests;
- onboarding sync + deck quality;
- engineering-restraint checker.
