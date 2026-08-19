# Review ArchiMate Diagram

Use after `review-architecture-diagram.md` routes here.

## Load before reviewing

1. `references/standards-lock.json`
2. `references/ARCHIMATE_STANDARD_BASELINE.md`
3. `references/ARCHITECTURE_VIEWPOINT_WORKFLOW.md`
4. `references/VIEWPOINT_CONTRACT_TEMPLATE.md`
5. `references/ARCHITECTURE_DIAGRAM_ASSURANCE_STANDARD.md`
6. `references/archimate-guide.md`
7. `references/drawio-governance.md`

First run `scripts/validate_architecture_standards.py`. A standards-lock conflict blocks a standards-conformant review until resolved.

## Confirm viewpoint and review scope first

Before checking ArchiMate syntax, verify that a Viewpoint Contract exists or can be reconstructed from the engagement context. At minimum identify the primary viewer, concern, purpose (`INFORM`/`DECIDE`/`DESIGN`), primary question, architecture state/scope, technical depth, notation familiarity and available explanation/consumption time.

If these are missing and different answers would change the view materially, return `PASS_WITH_CONDITIONS` or `BLOCK` rather than reviewing an unspecified audience as though notation correctness were sufficient.

Also declare which review is being performed:

- **Architecture/notation review** - semantic and representation correctness;
- **Factual/domain validation** - customer/project facts, ownership, flows, current/target truth;
- **Governance/release approval** - authorization for intended use/publication.

This procedure primarily performs architecture/notation review. Do not claim factual validation or release approval unless that evidence and authority actually exist.

## Determine conformance mode

Read the diagram metadata and classify it as:

- `STRICT — ArchiMate 3.2`
- `INFORMED — ArchiMate 3.2-informed`
- `CUSTOM`

If the diagram uses ArchiMate stereotypes/shapes but has no conformance declaration, record a High finding and require clarification before claiming compliance.

## Review dimensions

| Dimension | Key checks |
|---|---|
| **Purpose/viewpoint fit** | confirmed viewer, concern, INFORM/DECIDE/DESIGN purpose, primary question, scope/state, technical depth, notation familiarity and available time are explicit; the view answers one main question |
| **Standards provenance** | ArchiMate baseline is the approved version; no unverified newer-version claim is used |
| **Element semantics** | each typed element represents the concept it claims to represent; tool ≠ interface; service ≠ output list; grouping ≠ runtime component |
| **Relationship semantics** | relationship type, valid source/target and direction are correct; passive data is accessed, not treated as executing Flow/Triggering |
| **Cross-layer intent** | cross-layer links are deliberate and understandable; custom links are declared custom |
| **Boundary/trust** | material customer/platform/security/trust boundaries and crossing interactions are clear and not misleading |
| **Evidence/status** | source-backed facts vs assumptions; current vs target/reference state are not silently mixed |
| **Readability** | concept count, label size, crossings, alignment, whitespace, mandatory relationship/notation legend, mandatory color key, grayscale/color independence |
| **Metadata** | title, scope, conformance mode, status, maintainer/owner role, relationship/notation legend, color key, mandatory top-right Diagram Control block, and embedded/visible metadata parity |
| **Progressive disclosure** | selected Light/Medium/Detailed direction is justified; detail matches audience/time; audience zoom is not misused as content versioning; related drill-down views are used instead of overloading one picture |
| **Geometry/readability** | no text/object overlap or clipping; connectors do not cross text; arrowheads approach target sides perpendicularly; relationship labels are readable at intended size |
| **Numbered reading guide** | if steps are numbered, a visible HOW TO READ block explains start, 1→N sequence, narrative meaning, and where formal notation semantics come from |
| **Audience acceptance** | target viewer can identify the main message, architecture state and next decision/action within the stated time without needing every symbol translated |
| **Cross-view consistency** | systems, boundaries, responsibilities and key terms do not contradict related views; intentional abstraction/renaming is documented |

## Legend and color review

A governed diagram should be self-decoding without relying on institutional memory. Check that:

- the **RELATIONSHIP / NOTATION LEGEND** explains formal relationships and every custom line/boundary;
- the **COLOR KEY / COLOR LEGEND** defines every semantic color used in the main view;
- one color does not carry multiple unrelated meanings;
- color is supported by labels/shapes/patterns and the story remains understandable without color;
- ArchiMate type/relationship semantics are not replaced by color coding;
- any deviation from the default SkillFoundry palette is intentional and explicitly described in the diagram itself.

Missing legend or color key is at least **High** for a governed/released architecture view. A misleading color key that changes architectural interpretation can be **Critical / BLOCK**.


## Diagram-control review

Treat diagram identity/version traceability as a release contract, not cosmetic footer text. Check that:

- the top-right `DIAGRAM CONTROL` segment is visible, readable, and non-overlapping;
- `Created by` is the consultant/creator identity, not an invented placeholder;
- `Created at` uses `DDMMYY - HH` and remains the original creation hour;
- unreviewed diagrams use `Reviewed by: No Name` with `Reviewed at: 000000 - 00`; named reviewer and real review time change together;
- the visible version uses `V<major>.<two digits>` and exactly matches embedded `sfVersion` / `sfVersionSequence`;
- same-artifact revisions preserve `sfArtifactId` and increment once per material content change;
- review stamping alone does not bump the content version;
- `scripts/manage_diagram_metadata.py check` passes before release.

Missing or inconsistent diagram-control/version metadata is **High / BLOCK for governed release** because it breaks artifact traceability. Fabricated creator/reviewer identity is **Critical / BLOCK**.

## Severity

- **Critical / BLOCK:** false standard/version claim; materially invalid semantics that change the architecture meaning; fabricated evidence; customer/platform boundary violation.
- **High:** misleading element/relationship type, undeclared custom notation in a claimed strict view, missing state/status, important cross-boundary flow missing, or no usable viewpoint contract for a released/customer-facing view.
- **Medium:** clutter, weak labeling, minor relationship ambiguity, view contains too many concerns.
- **Low:** cosmetic consistency issue that does not change interpretation.

## Required deterministic commands

```bash
python3 .cursor/skills/architecture-diagramming/scripts/validate_architecture_standards.py .cursor/skills/architecture-diagramming
python3 .cursor/skills/architecture-diagramming/scripts/manage_diagram_metadata.py check "<diagram.drawio>"
python3 .cursor/skills/architecture-diagramming/scripts/validate_drawio.py \
  --require-edges --require-labeled-edges --require-scope-label --require-metadata \
  --profile archimate-informed \
  "<diagram.drawio>"
```

Use `--profile archimate-strict` when the artifact claims strict conformance.

## Review output

Return `PASS`, `PASS_WITH_CONDITIONS`, `BLOCK`, or `NOT_APPLICABLE` and list findings with: ID, severity, element/relationship, issue, evidence/rationale, and smallest recommended correction.
