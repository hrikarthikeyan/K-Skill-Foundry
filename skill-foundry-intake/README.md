# Skill Foundry — Intake Repository

## Purpose

This repository is the **inspection and preparation area** for the Skill
Foundry project. Anything that comes from outside the project — a downloaded
repository, a ZIP file, a shared skill, a snippet of code — passes through
here first. Nothing skips this repository on its way into
`skill-foundry-central`.

## Important warning

**This repository may contain incomplete, incompatible, broken, or untrusted
material at any time.** That is expected and normal. Material here has not
yet been reviewed, tested, or approved. Do not treat anything in this
repository as safe or ready to use just because it exists here.

## The candidate lifecycle

Every external candidate (a repository, package, or skill) moves through the
following stages, in order:

1. **Received** — the raw material is placed in `inbox/`.
2. **Quarantined** — the raw material is copied, unmodified, into
   `upstream-mirrors/` as a preserved original, and a
   `candidate-manifest.yaml` is created for it in `candidates/`.
3. **Inventoried** — the contents are examined and documented in
   `inventory-reports/` (what files exist, what they claim to do, what they
   depend on).
4. **Decomposed** — useful parts are separated out into
   `decomposition/` (instructions, knowledge, tools, assets, adapters,
   tests, dependencies), without altering the original mirror.
5. **Normalized** — the decomposed parts are cleaned up and reshaped to fit
   the standards used by `skill-foundry-central`.
6. **Tested** — the normalized parts are actually tried out, using the
   `experiments/` folder, and results are recorded honestly.
7. **Approved or rejected** — a human reviewer decides whether the candidate
   (or parts of it) is good enough to promote. Rejected material and the
   reason for rejection are recorded in `rejected/`.
8. **Promoted** — approved, normalized, tested components are copied (never
   moved as raw material) into `skill-foundry-central`, and a record of the
   promotion is kept in `promoted-records/`.

## Folder guide

| Folder | Purpose |
|---|---|
| `inbox/` | Drop new external ZIP files or repositories here first. |
| `upstream-mirrors/` | Unmodified, preserved copies of what was received. Never edit these. |
| `candidates/` | One manifest per candidate, tracking its status through the lifecycle. |
| `inventory-reports/` | Written findings about what a candidate actually contains. |
| `decomposition/` | Candidate material broken into component parts, ready for normalization. |
| `experiments/` | Scratch space for trying things out and running tests. |
| `rejected/` | Candidates or parts that did not pass review, with reasons recorded. |
| `promoted-records/` | Record of what was promoted to central, and when. |
| `governance/` | Rules that govern how intake work is done. |
| `templates/` | Reusable templates, such as the candidate manifest. |

## Related documents

- Intake rules: `governance/INTAKE_POLICY.md`
- Manifest template: `templates/candidate-manifest.yaml`
- Workspace-wide rules: `../CLAUDE.md` and `../WORKSPACE.md`
- Engineering restraint (mandatory for any code written during
  decomposition or normalization): `../ENGINEERING_RESTRAINT.md`
