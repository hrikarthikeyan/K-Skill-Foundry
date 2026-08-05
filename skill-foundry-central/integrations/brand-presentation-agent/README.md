# BrandPresentationAgent_01 — Connection-First Integration

This directory holds the governed connection layer for the approved
whole-engine integration with BrandPresentationAgent_01 (Phase 5B-3,
Connection Slice 01). It does **not** contain any BrandPresentationAgent_01
source code, and it does not create, install, or run anything on its own.

Governing records: `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
and `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md` (both
approved), plus `governance/reviews/PHASE-5B-3-CONNECTION-SLICE-01-PREFLIGHT.md`
(this slice's engineering review).

## Files

- **`source-lock.json`** — the single source of truth for which upstream
  repository, branch, and exact commit are approved, and the internal-use
  classification. This is also the provenance record for this integration.
- **`MANAGED_CHECKOUT_RULES.md`** — mandatory rules for the future managed
  checkout (not created by this slice).
- **`preflight.py`** — a small, read-only, standard-library-only command
  that checks whether the environment is ready to connect to the engine.
  It never clones, fetches, installs, or executes anything.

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

## What this slice deliberately does not do

No managed checkout, launcher, presentation-request handling, PowerPoint
generation, dependency installation, or virtual environment. Those are
separate, later, governed tasks — see the whole-engine plan's "First working
milestone" section.
