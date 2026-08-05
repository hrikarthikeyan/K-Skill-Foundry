# Engineering Change Review — Phase 5B-3 Connection Slice 01: Source Lock, Managed-Checkout Rules, Preflight

Based on `governance/templates/ENGINEERING_CHANGE_REVIEW.md`. Scope
authorized by `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
(Approved for governed implementation) and
`governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md` (Approved).

- **Component / files changed:**
  `skill-foundry-central/integrations/brand-presentation-agent/`
  (`source-lock.json`, `MANAGED_CHECKOUT_RULES.md`, `preflight.py`,
  `README.md`). Focused tests are embedded as `preflight.py --self-test`,
  matching the existing convention in `scripts/session_manager.py` and
  `scripts/check_engineering_restraint.py` (both use an embedded
  `--self-test` rather than a separate test file) — no separate
  `test_*.py` file was added, avoiding a duplicate test-entry-point for
  the same logic.

- **Integration approach:** Connection-first whole-engine reuse.

- **Project-owner decision:** Approved and active (see decision record
  above). Not re-asked in this task.

- **Verified current requirement:** Pin the approved whole-engine source
  and provide a read-only readiness check before any checkout,
  installation, or execution is attempted.

- **Existing capability reused:** BrandPresentationAgent_01 as a complete
  presentation engine (not touched by this slice; only referenced by
  commit hash).

- **Existing implementation inspected:** `ENGINEERING_RESTRAINT.md`,
  `CLAUDE.md`, the approved whole-engine plan and decision record,
  `PROJECT_STATUS.md`, `skill-foundry-central/PROJECT_STATE.md`,
  `skill-foundry-central/README.md`, `skill-foundry-central/registry/sources.yaml`
  and `sources.lock.yaml`, `skill-foundry-central/policies/PROVENANCE_POLICY.md`,
  and `scripts/session_manager.py` / `scripts/check_engineering_restraint.py`
  for existing standalone-script and self-test conventions.

- **Target-location reasoning:** `skill-foundry-central/registry/sources.yaml`
  and `sources.lock.yaml` are the existing, documented "registered
  sources" location (per `skill-foundry-central/README.md`), but they are
  (a) written in YAML, and the Python standard library has no YAML
  parser, and (b) scoped by `PROVENANCE_POLICY.md` specifically to
  material "before it is promoted" as a decomposed component — not to a
  whole-engine connection, which this project's own `PROJECT_STATUS.md`
  already tracks as a separate category ("Active integrations", distinct
  from "Approved central components"). Hand-rolling a YAML parser to
  reuse that file's format was rejected as an unjustified new piece of
  parsing code for a governance-critical file. A new, narrowly-scoped
  `skill-foundry-central/integrations/` directory was created instead,
  using JSON (stdlib-readable). Harmonizing the two registries is
  deliberately deferred — no second consumer exists yet to justify it.

- **Smallest justified change:** One source-lock JSON file, one concise
  managed-checkout-rules document, one small read-only preflight script,
  and its focused tests. No launcher, no execution contract, no adapter.

- **Alternative requiring no code:** Manual checking (a person runs `git
  ls-remote` and reads a note by hand each time). Rejected: not repeatable
  for commit verification, and the project owner is explicitly not a
  developer — a plain-language, scriptable, re-runnable check is required
  so anyone can confirm readiness without manually running Git commands
  correctly every time.

- **New abstractions:** None.

- **New dependencies:** None. Python standard library only
  (`json`, `subprocess`, `pathlib`, `argparse`, `tempfile`, `unittest`
  or a plain assert/record harness matching existing repository style).

- **Behavior deliberately deferred:** managed-checkout creation; cloning;
  dependency installation; virtual-environment creation; launcher;
  presentation-request handling; PowerPoint generation; upstream QA
  execution; cross-tool adapters; promotion.

- **Token estimates:**
  - Connection-first whole-engine integration (overall, already approved):
    ~265,000–585,000 Sonnet High-effort tokens, ~6–10 focused sessions.
  - Restructuring (overall, already approved range, not selected):
    ~700,000–1,500,000+ Sonnet High-effort tokens, ~12–22 focused sessions.
  - This slice specifically: ~45,000–100,000 Sonnet High-effort tokens,
    ~1–2 focused sessions. Rough planning ranges, not billing or usage
    guarantees.

- **Tests executed:** `preflight.py --self-test` (13/13 PASS, run 20+
  times consecutively with no failures); `preflight.py` local run with no
  managed checkout (exit 2, reports "not installed yet" clearly, creates
  no directory); `preflight.py --help`; `preflight.py --remote-check`
  against the real upstream repository (MATCH — `main` still at
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87`); `python3 -m py_compile`;
  JSON-validated `source-lock.json`; `session_manager.py validate`;
  `session_manager.py self-test`; `check_engineering_restraint.py`;
  `git diff --check`.

- **Defect found and fixed during this slice's own self-test:** the
  first version of `_build_fake_checkout`'s self-test helper committed
  byte-identical placeholder content on every call. Two checkouts built
  within the same commit-timestamp second (same author/committer/message/
  parent-none too) produced an **identical commit hash**, intermittently
  making the "wrong commit is rejected" self-test case pass for the wrong
  reason (observed failing in roughly 3 of 8 runs before the fix). Fixed
  by including each checkout's own path in the committed content,
  guaranteeing distinct trees regardless of timing. Verified with 20
  consecutive self-test runs, all PASS, after the fix.

- **Security and rights controls preserved:** No credential, DAM
  reference, or asset is part of this slice. The preflight never clones,
  fetches, installs, or executes anything; it only reads local files and
  makes read-only `git` metadata calls.

- **Accessibility preserved:** Not applicable (command-line tool; plain
  text output).

- **Provenance preserved:** The source lock itself is the provenance
  record for this integration (repository, owner, exact commit, use
  classification).

- **Unrelated changes excluded:** No renderer, DAM, brand, launcher, or
  presentation-generation code was created or touched. No unrelated
  cleanup or refactoring was bundled into this change.
