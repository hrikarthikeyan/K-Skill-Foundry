# Capability Registration Policy

This policy governs how **implementations** (skills, workflows, connectors)
are registered against **capabilities** in the canonical catalogue:

`skill-foundry-central/catalog/capabilities.yaml`

The catalogue is the single registry. Do not create a separate implementation
registry.

## Purpose

A capability describes what a consultant can accomplish (for example,
**Document creation**). Multiple implementations may provide the same
capability safely when each has a declared governance status, owner, and
default/recommended flags.

Consultants speak in outcomes ("Create a Word document from these notes").
Agents select implementations from the catalogue — not from skill-folder
inventories.

## Capability governance metadata

Every canonical capability record must carry explicit lifecycle metadata in
`capabilities.yaml`:

- `version` — independent Semantic Version for the capability contract.
- `owner` — accountable SkillFoundry owner.
- `last_modified` — ISO date (`YYYY-MM-DD`) for the governed record.
- `modified_by` — accountable maintainer/team for the last governed change.
- `minimum_platform_version` — earliest SkillFoundry platform version known to
  support this capability contract.

The existing `availability` field remains the capability readiness signal
(`available`, `limited`, `experimental`, `planned`). Do not add a second
lifecycle/status field at capability level.

The first governed baseline is `0.1.0`; it records the current contract and
does not imply production maturity. Future capability version changes follow
Semantic Versioning:

- **MAJOR** — breaking contract, routing, input/output, or behavioral change.
- **MINOR** — backward-compatible new behavior, implementation option, or
  material default/recommendation change.
- **PATCH** — backward-compatible clarification, metadata correction, or other
  non-breaking maintenance.

## Packaged skill governance metadata

Each packaged skill under `.cursor/skills/<skill>/` must carry these fields in
its existing `onboarding.yaml`:

- `component_version`
- `owner`
- `component_status`
- `last_modified`
- `modified_by`
- `minimum_platform_version`

`component_status` must agree with the governance status of the skill's
registered `catalogue_implementation_ids`; `operational` is treated as the
legacy alias of `approved`. The component version describes the skill package.
It does **not** create another implementation registry or change routing. The
canonical implementation registration remains `capabilities.yaml`.

## Implementation governance states

| Status | Normal requests | Explicit alternative request | May be default |
|--------|-----------------|------------------------------|----------------|
| **approved** | Yes | Yes | Yes |
| **approved-connection** | Yes (note constraints) | Yes | Yes |
| **operational** | Yes (legacy alias for approved) | Yes | Yes |
| **experimental** | No | Yes, if connected | No |
| **planned** | No | No | No |
| **retired** | No | No | No |

## Selection rules (agents)

1. **Normal request** — use the implementation where `default: true` and
   `governance_status` is `approved`, `approved-connection`, or `operational`.
2. **Explicit alternative** — use the named implementation only when the user
   clearly requests it (by name, owner, or "contributor/experimental path")
   and `governance_status` allows use.
3. **Never** use `planned` or `retired` implementations.
4. **Never** silently replace an existing default implementation.

## Promotion checklist — capability registration

When a skill or connector becomes **operational**, complete this checklist
before or as part of promotion. Record it in the component's engineering
change review or intake manifest.

| # | Requirement | Record in |
|---|-------------|-----------|
| 1 | Declare which capability IDs the implementation provides | `capabilities.yaml` → `implementations[]` |
| 2 | Declare **owner** and **source** (path, repo, commit, or `planned`) | same entry |
| 3 | Declare **governance_status** | same entry |
| 4 | Declare **recommended** (true/false) | same entry |
| 5 | Declare **default** (true/false) | same entry |
| 6 | Update capability **availability** if the capability becomes usable | capability root |
| 7 | Update `docs/CAPABILITIES.md` consultant guide if user-facing scope changed | docs |
| 8 | **Never silently replace default** — changing `default: true` requires explicit human approval and a documented catalogue change | review record |
| 9 | Update capability `version`, `last_modified`, `modified_by`, and `minimum_platform_version` when the governed capability contract changes | capability root |
| 10 | For packaged skills, update `component_version`, `component_status`, owner/modification metadata, and minimum platform version in `onboarding.yaml` | skill package |

### Default implementation changes

Changing which implementation is `default: true` for a capability is a
**governed decision**, not a side effect of adding a skill.

Required before a new default:

1. The candidate implementation has completed promotion testing.
2. `governance_status` is `approved` or `approved-connection`.
3. A human approves the default switch in writing.
4. The catalogue is updated: old default → `default: false`; new default →
   `default: true`; `default_implementation` updated to match.
5. Regression check: existing capabilities still work; consultants are not
   surprised by silent behaviour change.

### Adding a non-default implementation

When adding Implementation B alongside existing default A:

1. Register B with `default: false`.
2. Set `governance_status` appropriately (`experimental` for contributor paths).
3. Leave A as `default: true` unless step "Default implementation changes"
   above is completed.

## Example — Document creation (current and future)

**Today**

| Implementation | Governance | Default | Behaviour |
|----------------|------------|---------|-----------|
| Consulting document creation | approved | yes | Markdown/text via lead-consultant output patterns |
| Official Autodesk Document Creation | planned | no | Not connected |
| Contributor Document Creation | experimental | no | Not connected; future opt-in only |

A request such as "Create a Word document from these notes" uses the
**approved default** (Markdown/text) until Official Autodesk Document
Creation is connected **and** approved as the new default.

**Future** (after governed promotion)

| Implementation | Governance | Default |
|----------------|------------|---------|
| Official Autodesk Document Creation | approved | yes |
| Consulting document creation | approved | no |
| Contributor Document Creation | experimental | no |

Normal Word requests use Official. Contributor path only when explicitly
requested.

## Related policies

- `PROMOTION_POLICY.md` — component promotion prerequisites
- `../../governance/PROMOTION_GATE.md` — engineering-restraint gate
- `PROVENANCE_POLICY.md` — source and license recording
- `../../ENGINEERING_RESTRAINT.md` — connection-first decision gate
