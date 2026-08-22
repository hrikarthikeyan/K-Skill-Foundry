# BrandPresentationAgent_01 — Connection-First Integration

**Active runtime note:** this file records the original connection-first integration
scope and upstream planning context. The currently active branded runtime path for
SkillFoundry uses the 4-package `brand-presentation` manifest after ADR-0010
template-native recovery (ADR-0010 replaced the earlier vector path).

This directory holds the governed connection layer for the approved
whole-engine integration with BrandPresentationAgent_01 (Phase 5B-3). This
directory itself never contains any BrandPresentationAgent_01 source
code — the managed checkout (created by Connection Slice 02) lives outside
this repository entirely, at the governed default path.

Governing records: `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
and `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md` (both
approved), plus `governance/reviews/PHASE-5B-3-CONNECTION-SLICE-01-PREFLIGHT.md`
and `governance/reviews/PHASE-5B-3-CONNECTION-SLICE-02-BOOTSTRAP.md`
(these slices' engineering reviews).

## Files

- **`source-lock.json`** — the single source of truth for which upstream
  repository, branch, and exact commit are approved, and the internal-use
  classification. This is also the provenance record for this integration.
- **`MANAGED_CHECKOUT_RULES.md`** — mandatory rules for the managed
  checkout.
- **`preflight.py`** — a small, read-only, standard-library-only command
  that checks whether the environment is ready to connect to the engine.
  It never clones, fetches, installs, or executes anything.
- **`bootstrap_managed_checkout.py`** — a small, standard-library-only,
  explicit-approval-only command that creates the managed checkout. It
  never installs a dependency, creates a virtual environment, initializes
  a submodule, downloads Git LFS content, or executes any upstream script
  or test.

## Using the bootstrap command

```
python3 bootstrap_managed_checkout.py --approve-clone   # the one authorized clone-only operation
python3 bootstrap_managed_checkout.py --self-test        # run its own self-test (no network)
python3 bootstrap_managed_checkout.py --help
```

Without `--approve-clone`, the command refuses to clone anything and
creates nothing. If a managed checkout already exists at the destination,
the command refuses to overwrite, update, reset, or remove it — an
existing checkout must be assessed with `preflight.py` instead.

## Using the preflight command

```
python3 preflight.py                       # local readiness check (default checkout path)
python3 preflight.py --checkout-path PATH  # local readiness check, explicit path
python3 preflight.py --remote-check        # read-only: confirm upstream hasn't drifted
python3 preflight.py --self-test           # run the preflight's own self-test (no network)
python3 preflight.py --help
```

Exit codes: `0` = ready; `2` = environment fine but the managed checkout is
not installed yet (expected before bootstrap, not an error); `1` = something
is actually wrong (invalid lock, missing Git, wrong commit/origin, dirty
checkout, or upstream drift).

- **`RUNTIME_AND_DEPENDENCY_PLAN.md`** — **approved as a planning
  record.** Covers the recommended Python version, direct dependencies
  and their licenses, required system tools, network/configuration
  needs, a proposed isolated-environment location, proposed installation
  commands, validation, rollback, risks, and an effort estimate.
  **Environment creation and dependency installation remain blocked and
  not authorized.** This document does not install, download, or execute
  anything — see
  `governance/reviews/PHASE-5B-3-RUNTIME-DEPENDENCY-PREPARATION.md` for
  the full review and its "Installation gate" section.
- **`LICENSE_AND_PYTHON_DECISION.md`** — **approved as an evidence and
  technical-decision record. Python 3.13 approved as the technical
  runtime selection.** This record concerns the earlier upstream 7-package
  baseline and remains valid as historical evidence. The active, governed
  runtime contract now points to the 4-package `brand-presentation` manifest
  for execution. Python acquisition, environment creation, and dependency
  installation remain **not authorized**. This document does not grant any
  legal approval and does not install, download, or execute anything — see
  `governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`
  for the full review.

## What this slice deliberately does not do

No launcher, presentation-request handling, PowerPoint generation,
dependency installation, or virtual environment. Those are separate,
later, governed tasks — see the whole-engine plan's "First working
milestone" section and `RUNTIME_AND_DEPENDENCY_PLAN.md`'s "Approval
required next" section.
