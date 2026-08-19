# SkillFoundry Diagram Control & View Metadata Standard

**Status:** Proposed governed baseline  
**Applies to:** every governed SkillFoundry architecture diagram and any other governed `.drawio` visual artifact unless a stricter deliverable-specific control block is mandated.

## 1. Mandatory visible control block

Every governed diagram must reserve a compact **top-right DIAGRAM CONTROL** segment. It is not optional and must remain visible in exported/rendered copies.

Use these fields in this order:

```text
DIAGRAM CONTROL
View: <name of this view>
Prepared for: <customer / viewer / company name>
Created by: <consultant name>
Reviewed by: <reviewer name or No Name>
Created at: <DDMMYY - HH>
Reviewed at: <DDMMYY - HH or 000000 - 00>
Version: <V0.00 format>
```

Defaults and resolution rules for a new diagram:

- **View:** mandatory. Resolve from the confirmed Viewpoint Contract / selected view. Do not invent a name. A short descriptive name such as `Executive Solution Context`, `Security & Trust View`, or `Target Integration View` is preferred.
- **Prepared for:** mandatory. Resolve from trusted engagement context or ask the consultant. It may identify a customer/company, named viewer, audience group, workshop, or internal Autodesk audience, e.g. `Example Customer`, `CIO & Enterprise Architecture`, or `Autodesk EMEA Solution Architecture`.
- **Created by:** active consultant/creator name. Resolve from the active project/session identity; if it cannot be resolved, ask/pass the name rather than inventing one.
- **Reviewed by:** `No Name`.
- **Created at:** local creation date/hour in `DDMMYY - HH` format, e.g. `190826 - 11`.
- **Reviewed at:** `000000 - 00` until a named human review is recorded.
- **Version:** `V0.00`.

The first repeated `Reviewed at` phrase in the originating requirement is interpreted as **Created at** because the requirement separately asks for a zero-valued review timestamp.

### View / Prepared-for relationship to the Viewpoint Contract

`View` and `Prepared for` are not decoration. They are the visible projection of the viewpoint decision:

- `View` answers **which architecture view is this?**
- `Prepared for` answers **who is this particular communication artifact intended for?**

If a diagram already shows equivalent information elsewhere, migrate/reuse it rather than maintaining two conflicting sources. The top-right control block remains the governed visible location. Technical footer metadata may still show notation, state/status, owner/maintainer, evidence freshness, or related-view information, but should not duplicate `View`, `Prepared for`, or `Version` unnecessarily.

## 2. Machine-readable metadata is authoritative

The visible block must mirror embedded metadata on the Draw.io `<mxfile>` element. The required metadata contract is:

| Attribute | Meaning |
|---|---|
| `sfMetadataSchema` | `skillfoundry.diagram-control.v2` |
| `sfArtifactId` | stable UUID/identity for the diagram lineage |
| `sfViewName` | name of the governed architecture view |
| `sfPreparedFor` | customer/viewer/company/audience for which this rendered view was prepared |
| `sfCreatedBy` | creator/consultant name |
| `sfCreatedAt` | immutable original creation stamp `DDMMYY - HH` |
| `sfReviewedBy` | reviewer name or `No Name` |
| `sfReviewedAt` | review stamp or `000000 - 00` |
| `sfVersion` | visible version string, e.g. `V0.07` |
| `sfVersionSequence` | integer sequence backing the displayed version, e.g. `7` |
| `sfPreviousVersion` | immediately preceding content version when known after governed metadata begins |
| `sfVersionMigratedFrom` | optional original legacy version string when prior lineage metadata was unavailable |
| `sfLastModifiedAt` | local hour of latest material diagram change |

The validator must block release if the visible block and embedded metadata disagree.

### Schema migration

Diagrams using `skillfoundry.diagram-control.v1` must be re-initialized with resolved `View` and `Prepared for` values before governed release. Migration changes the metadata schema to v2. If the visible artifact changes to add/move these fields, treat that as a material content revision and bump the diagram version once.

## 3. Version algorithm

Version is a **content revision counter**, not a floating-point number and not a review approval level.

- new artifact: sequence `0` -> `V0.00`;
- each material diagram revision increments the sequence by exactly one;
- `V0.00 -> V0.01 -> ... -> V0.99 -> V1.00 -> V1.01`;
- the sequence is stored as an integer so the version cannot suffer decimal/float ambiguity;
- `sfPreviousVersion` records the immediately prior content version;
- opening, rendering, exporting, validating, or recording a review stamp without content change does **not** increment the version;
- if a human review causes a material diagram change, increment once for that changed revision and then record the review metadata;
- never silently reset an existing diagram to `V0.00`.

### Legacy version migration

When an existing diagram uses a one-digit minor form such as `v1.2`, normalize it deterministically to `V1.02` and record `sfVersionMigratedFrom="v1.2"`. Do **not** invent unknown historical predecessors. If the migration itself also includes a material diagram change, the changed diagram becomes `V1.03` with `sfPreviousVersion="V1.02"`. If a legacy version cannot be interpreted safely, block and require an explicit owner/consultant decision rather than guessing.

## 4. Lineage, copies, and related views

- Editing the **same logical view** preserves `sfArtifactId`, creator, creation timestamp, and version lineage.
- A deliberate **new/forked diagram artifact** receives a new `sfArtifactId` and starts at `V0.00` unless an approved project standard says otherwise.
- “Save As” does not automatically mean “new artifact”; the workflow must know whether the copy continues the same lineage or creates a new one.
- A different stakeholder concern, audience, scope, or abstraction may be a **new view**, not a new version. `sfViewName` must reflect that distinction.
- `sfPreparedFor` may change only when the artifact is deliberately repurposed for a different audience. If that materially changes the content, create a related/new view or bump the same view as appropriate; do not silently relabel an unchanged artifact to imply a different audience validation.

## 5. Review rules

An unreviewed diagram must read:

```text
Reviewed by: No Name
Reviewed at: 000000 - 00
```

When reviewed by a human, both fields must be updated together. A named reviewer with zero review time, or a real review time with `No Name`, is invalid.

Review metadata is evidence of who reviewed and when. It is **not** automatic promotion, approval, or owner authorization unless the relevant governance process explicitly defines that reviewer as the approving authority.

## 6. Placement and rendering

The control block must remain in the top-right segment of the view and must not overlap the title, key architecture content, or page boundary. Creation templates should reserve enough vertical space for all eight lines. The deterministic validator checks approximate top-right placement; human/visual review checks readability and collision.

## 7. Required commands

Initialize a new or migrated diagram:

```bash
python3 <skill>/scripts/manage_diagram_metadata.py init "<diagram.drawio>" \
  --created-by "<consultant name>" \
  --view "<view name>" \
  --prepared-for "<customer/viewer/company>"
```

The workflow may alternatively provide `SKILLFOUNDRY_VIEW_NAME` and `SKILLFOUNDRY_PREPARED_FOR` from confirmed engagement/Viewpoint Contract context.

After **each material diagram edit**:

```bash
python3 <skill>/scripts/manage_diagram_metadata.py bump "<diagram.drawio>"
```

Record a human review without content change:

```bash
python3 <skill>/scripts/manage_diagram_metadata.py review "<diagram.drawio>" --reviewed-by "<reviewer name>"
```

Check metadata/control parity:

```bash
python3 <skill>/scripts/manage_diagram_metadata.py check "<diagram.drawio>"
```

These metadata commands complement, not replace, `validate_drawio.py` and the relevant domain review.
