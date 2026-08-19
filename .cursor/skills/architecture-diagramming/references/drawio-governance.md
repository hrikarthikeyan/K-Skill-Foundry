# Draw.io Architecture Governance

## Purpose

Use architecture diagrams to capture requirements, context, relationships, and early-stage design for consulting decisions and Solution Architect handover.

## Viewpoint-first rule

Do not open Draw.io as the first design step for a new governed architecture view or major redesign. Follow `ARCHITECTURE_VIEWPOINT_WORKFLOW.md`:

1. recover known project/audience context;
2. interview the consultant only for missing viewpoint inputs;
3. confirm a Viewpoint Contract;
4. compare Light/Medium/Detailed text-first candidates (or recommended + alternative in explicit fast mode);
5. select notation and only then build the Draw.io view.

Audience depth, notation familiarity, presentation time and the decision the view must support are architectural communication inputs, not cosmetic choices.

## Rules

- Use Draw.io (`.drawio`) for governed architecture artifacts.
- Edit the Draw.io XML directly; scripts may validate but must not generate the diagram.
- Resolve final output through `./scripts/artifact-output resolve diagram -f "<filename>.drawio"` when an active project exists.
- Keep central stencils, examples, and methodology in this skill; never copy them into a customer project unless they are intentionally part of the deliverable.
- Label relationships with the relationship/flow type when meaning is not self-evident.
- Include title, scope, architecture status/state, owner/maintainer role, the mandatory top-right **DIAGRAM CONTROL** segment, and a **visible legend** on every governed architecture diagram.
- The legend is standard practice, not optional. It should contain two sections whenever the view uses both notation and semantic color: **RELATIONSHIP / NOTATION LEGEND** and **COLOR KEY / COLOR LEGEND**.
- Every semantically meaningful color must be represented by a swatch or line sample plus a short meaning. If color is decorative only, state that explicitly in the color key.
- Color may support ownership/operating zone, state, trust/risk, or governance emphasis, but must not be the only carrier of meaning. Pair it with labels, shapes/stereotypes, icons, boundary labels, or line patterns.
- In ArchiMate views, formal meaning comes from the ArchiMate element/relationship type; color is a presentation convention unless an approved viewpoint explicitly says otherwise.
- Use one primary meaning per semantic color within a view. Avoid reusing the same color for unrelated meanings and avoid decorative rainbow coloring.
- Custom boundaries/connectors must be included in the legend with both line pattern and color.
- Do not rely on red versus green alone for approval/risk/status. Always pair status color with text or a symbol.
- In architecture **subject content**, prefer role/group names instead of personal names unless a named-person view is explicitly needed. This does not apply to artifact provenance: the mandatory `DIAGRAM CONTROL` uses the actual consultant/creator and actual reviewer name when reviewed.
- Split crowded concerns into multiple views rather than shrinking content until it is unreadable.
- Treat unknown customer facts as assumptions/open questions, not diagram facts.


## Diagram control and version metadata

Every governed Draw.io diagram must reserve a compact **top-right DIAGRAM CONTROL** segment with these fields:

```text
DIAGRAM CONTROL
View: <name of the view>
Prepared for: <customer / viewer / company>
Created by: <consultant name>
Reviewed by: <reviewer name or No Name>
Created at: <DDMMYY - HH>
Reviewed at: <DDMMYY - HH or 000000 - 00>
Version: <V0.00>
```

New diagrams require a confirmed `View` name and `Prepared for` audience from the Viewpoint Contract/engagement context, default to the active consultant as creator, `No Name` / `000000 - 00` for review, the local creation hour for `Created at`, and `V0.00`. If the view, prepared-for audience, or active consultant identity is not resolvable, ask/pass it rather than inventing it.

The visible control block is not the source of truth by itself. The Draw.io `<mxfile>` must also contain the embedded metadata contract in `DIAGRAM_CONTROL_METADATA_STANDARD.md`; validator release checks require exact visible/embedded parity. The version is backed by an integer sequence and increments once per **material content revision**, not per open/export/render/validation/review stamp.

Use `scripts/manage_diagram_metadata.py` to initialize, bump, review, and check the metadata. Creation templates must reserve the top-right area so the block never overlaps the title or architecture content.

## SkillFoundry executive-view color convention

Use this as the default for SkillFoundry solution-context/executive views unless another palette is more appropriate and explicitly legend-defined:

| Visual | Meaning |
|---|---|
| Dark navy | SkillFoundry governed operating layer / orchestration boundary |
| Light blue | AI/application execution, services, integration or execution surfaces |
| Grey | Centrally governed reusable platform/control content; no customer/project-owned data |
| Green | Customer/project-owned work area and engagement context/persistence |
| Yellow/gold | Human/governance attention, approval, review, or decision-sensitive touchpoint |
| Orange dashed line/boundary | Trust/ownership boundary; custom notation unless formally modeled otherwise |
| White/neutral | Internal detail with no extra ownership/state meaning |

The color convention is a **SkillFoundry presentation convention**, not an ArchiMate element taxonomy. The diagram's legend remains authoritative for that specific view.

## Consultant-friendly selection

If the user named the diagram type, treat that as a strong preference, but still establish the viewer/concern/purpose/depth/time contract. If the requested notation would materially reduce comprehension or misrepresent the architecture, explain the concern and propose a better representation.

If the user did not name a type, choose it only after the Viewpoint Contract. ArchiMate is not the default merely because this skill supports ArchiMate. Prefer the representation that lets the intended viewer understand the required answer with the least unnecessary notation.

Do not confuse audience zoom with artifact versioning: Light/Medium/Detailed variants are separate candidate views, while `V0.00`, `V0.01`, etc. represent revisions of the same logical view.

## Update rule

Read the existing `.drawio` fully before updating it. Preserve unrelated elements and existing conventions unless the user asks for a redesign. Preserve `sfArtifactId`, original creator/creation timestamp, and existing version lineage. For every material content edit, bump the version exactly once using the metadata manager. Preserve the existing legend/color semantics unless a deliberate semantic change is part of the request; if a new semantic color or line style is introduced, update the legend in the same change.

## Geometry, routing, and beginner-readable flow

A governed diagram must be readable **without manual repair after opening it**. Before release:

- unrelated text boxes, labels, shapes, and images must not overlap or cover one another;
- text must remain inside its intended box with enough space for normal Draw.io/export wrapping; if it does not fit, enlarge/reflow the element or shorten the content rather than simply shrinking the font;
- relationship lines must not run through text blocks; create explicit routing corridors/waypoints instead of accepting an auto-route that obscures content;
- use orthogonal connectors for governed solution-architecture views unless the chosen notation explicitly requires otherwise;
- define entry/exit sides for important connectors. The arrow's final segment must be perpendicular to the target side, never visually parallel/tangential to the target boundary; the first source segment follows the same rule;
- avoid connector/arrow labels sitting on top of object labels. Keep relationship labels short and use the `HOW TO READ` guide for narrative explanation;
- after XML/geometric validation, render/export at the intended viewing size and visually inspect the result. XML checks are a prerequisite, not proof of rendered readability.

When numbered steps are present, add a visible block with id `sf-how-to-read` titled **HOW TO READ**. It must explain at minimum:

1. where to start;
2. how to follow the sequence (for example `1 → 9`);
3. that the numbers represent the normal narrative/journey sequence and are **not** ArchiMate relationship semantics;
4. that named relationship labels/legend carry the formal notation meaning;
5. how solid/dashed/custom lines should be interpreted if those conventions are used.

Use `scripts/validate_drawio.py --require-visual-layout ...` for the deterministic geometry contract, then perform rendered visual QA.
