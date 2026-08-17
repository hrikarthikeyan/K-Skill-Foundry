# ADR-0011: Brand Presentation controlled key-user pilot (3 months)

Status: Accepted (project pilot decision only — see Scope of this decision)

Date: 2026-08-16

## Scope of this decision

This ADR records a **project-level pilot decision** only. It does not
constitute, claim, or substitute for:

- Autodesk Legal approval;
- open-source/license disposition;
- software-acquisition approval;
- security review;
- enterprise or general-production approval.

It does not modify, weaken, or reinterpret `ADR-0008` (quarantine of the
license-blocked environment, which remains active) or `ADR-0010`
(template-native architecture decision, which remains the recorded
architecture). It does not designate any existing technical template as
enterprise-canonical. It does not install packages, create an environment,
bypass Project Start, populate an approval reference, modify
`generate_presentation.py`, activate production, or change renderer code or
`prerequisites.json`. Those remain exactly as they were before this ADR.

## Context

`ADR-0010` recorded the target template-native architecture and proved it
technically (Recovery Slices 1–5): a real Autodesk template, real named
layouts, real placeholders, and kpi_grid/quadrant/hub_spoke/chart_frame
freeform capability, all without `pymupdf`/`svglib`/`reportlab`. That proof
was built and verified using a disclosed, non-governed development
interpreter — never a governed Project Start environment, and nothing was
installed by it.

Three distinct things are easy to conflate and must stay separate:

- **(A) Production-quality slide output** — the deck.json/PowerPoint content
  itself is editable, template-native, and visually correct.
- **(B) Controlled pilot capability** — a time-bounded, scoped, internal
  key-user test of that capability.
- **(C) Enterprise/general-production approval** — a full governance
  decision (package installation approval, template approval, and any
  further review) authorizing unrestricted or customer-facing use.

(A) has been technically demonstrated. (B) is what this ADR decides. (C) has
**not** happened and is not authorized by this ADR.

## Decision

A controlled Autodesk-internal key-user pilot of the Brand Presentation
capability is accepted for the following window:

- **Start:** 2026-08-16
- **End:** 2026-11-16
- **Duration:** three-month controlled pilot

### Purpose

The objective is to test the real target experience, not a reduced
prototype. During the pilot, generated PowerPoint files are expected to be
**production-quality**:

- editable `.pptx`;
- Autodesk template-native;
- using real PowerPoint layouts;
- supporting PowerPoint's own Home → Layout switching;
- populated via standard content placeholders;
- supporting KPI/quadrant/hub-spoke/chart capabilities where the template
  and freeform connector support them;
- passing appropriate visual and functional QA before being treated as a
  usable pilot output.

**Clarification:** "production-quality output" describes the *quality bar
for generated slides during the pilot*. It does **not** mean the Brand
Presentation capability has received enterprise/general-production
approval. Those are independent facts — a pilot can (and here, is intended
to) produce production-quality artifacts while the capability itself
remains unapproved for general production.

### Pilot audience and permitted use

Use is scoped to a **designated Autodesk-internal key-user cohort**. Within
that cohort, the pilot may be used for:

- key-user evaluation;
- realistic consulting workflow testing;
- quality validation;
- usability testing;
- layout/template testing;
- creation of representative production-quality decks.

This ADR does **not** authorize:

- broad or team-wide rollout beyond the designated cohort;
- external/customer-facing production use, merely because this pilot
  exists. A specific customer-facing test, if ever required, would need its
  own separate, explicit approval — no such approval is created or implied
  here.

### Package/runtime position

The target runtime for the pilot consists of exactly these four packages:

- `python-pptx==1.0.2`
- `matplotlib==3.11.0`
- `numpy==2.5.0`
- `Pillow==12.2.0`

Explicitly, for the pilot runtime:

- `pymupdf`/`fitz` is **not** part of the target runtime;
- `svglib` is **not** part of the target runtime;
- `reportlab` is **not** part of the target runtime.

**This pilot decision is not, and must not be represented as, the missing
package-governance approval.** `installation_approval.project_package_approval_reference`
in `prerequisites.json` remains governed and is left untouched by this ADR —
still `null`. A real approval/reference is still required before Project
Start is permitted to provision or install the clean environment.

That said, a legitimate path exists: that approval reference **may** take
the form of a time-bounded controlled-pilot approval covering exactly the
four package versions above, if and when granted by a person or process
actually authorized to grant it. This ADR does not populate that reference
and does not simulate, assume, or pre-empt that authorization.

### Approval target and expiry behavior

The outstanding package/governance approval should be obtained **no later
than 2026-11-16**. The controlled pilot exists specifically to:

- validate the capability with key users;
- collect production-quality evidence;
- resolve defects found during pilot use;
- provide evidence supporting the final approval decision.

If the necessary approval is not obtained by the pilot expiry date:

- the pilot is **not** silently extended;
- Project Start is **not** bypassed;
- new controlled-pilot generation must **stop** until an explicit extension
  or approval is recorded.

Existing PPTX files already generated during the pilot are **not** deleted
by expiry — expiry stops new generation, it does not retract prior output.

### Template position

During the controlled pilot, a specifically configured Autodesk template
may be used as the pilot generation base. That template must be identified
as a **pilot template** and does not automatically become the
enterprise-canonical template merely by pilot use. There is no automatic
fallback to the existing Forma technical template (the one used during
Recovery Slices 1–5) or to any other technical template. The final
production capability must eventually use an explicitly approved Autodesk
generation-base template — a separate decision, not made here.

### Key-user success criteria

The pilot should demonstrate:

1. production-quality editable PPTX generation;
2. real Autodesk PowerPoint layout retention;
3. a user's ability to change a slide via PowerPoint's own Home → Layout;
4. usable standard slides;
5. usable KPI/quadrant/hub-spoke/chart slides;
6. acceptable Autodesk visual quality;
7. reliable generation for representative decks;
8. positive usability feedback from the nominated key-user cohort;
9. no dependency on `pymupdf`/`svglib`/`reportlab`;
10. evidence sufficient to make the final approval decision.

No metrics framework or telemetry platform is created for this pilot.

## Consequences

### Positive

- Gives the project a named, time-bounded, low-risk way to validate real
  usage and collect evidence, without prematurely claiming enterprise
  approval or bypassing any governance gate.
- Keeps the three concepts — production-quality output, controlled pilot,
  and enterprise approval — explicitly distinct, reducing the risk of any
  of them being mistaken for the others later.

### Trade-offs / not yet done

- No package installation, environment creation, or generation is unblocked
  by this ADR. `installation_approval.project_package_approval_reference`
  remains `null`; Project Start remains blocked exactly as before.
- No pilot template has been designated by this ADR — that remains a
  separate, explicit action, to be clearly marked as pilot-only when taken.
- General/enterprise production approval remains a future, separate
  decision, informed by pilot evidence but not granted here.

## References

- `skill-foundry-central/decisions/ADR-0008-quarantine-brand-presentation-environment-license-gap.md`
- `skill-foundry-central/decisions/ADR-0010-brand-presentation-template-native-recovery.md`
- `.cursor/skills/brand-presentation/SKILL.md`
- `.cursor/skills/brand-presentation/prerequisites.json`
- `.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`
