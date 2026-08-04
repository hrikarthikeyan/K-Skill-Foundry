# System-Wide Engineering Audit — AI_Native_LC

Read-only audit performed alongside establishing
`../ENGINEERING_RESTRAINT.md`. This records findings and recommendations
only. **No implementation code was changed as a result of this audit.**
Recommendations use only these values: keep unchanged; reuse; simplify in
a targeted change; split because a current boundary requires it; replace
because a verified defect exists; delete only after usage evidence; defer
under YAGNI; investigate.

Scope note: candidate intake reports for CursorTemplateDevelopment and
BrandPresentationAgent_01 live only on their own separate, unmerged intake
branches, not on `main` or this governance branch. They were reviewed from
memory (both were authored in this same working context) rather than by
checking out those branches, consistent with not merging or disturbing
them during this task.

## 1. Root governance documentation

- **Purpose:** Orient any tool or person working in the repository;
  establish workspace-wide rules.
- **Current requirement:** Yes — actively read and followed by every tool
  across every phase so far.
- **Main files:** `CLAUDE.md`, `AGENTS.md`, `WORKSPACE.md`, `START_HERE.md`,
  `PROJECT_STATUS.md`, `SESSION_PROTOCOL.md`, `REPOSITORY_INFO.md`,
  `ENGINEERING_RESTRAINT.md`.
- **Dependencies:** None.
- **Duplication found:** `CLAUDE.md` and `AGENTS.md` cover substantially
  overlapping ground (intake, promotion, session, safety rules) as
  separate free-text documents rather than one shared source — unlike
  BrandPresentationAgent_01's `CLAUDE.md`/`AGENTS.md`, which are
  byte-identical by design. They have stayed in sync across every phase so
  far, but this is manual discipline, not an enforced guarantee.
- **Speculative behavior found:** None.
- **Unnecessary abstraction found:** None.
- **Portability concern:** None (plain Markdown).
- **Security or rights concern:** None.
- **Test coverage:** Not applicable (documentation); existence and
  cross-references are checked by the new governance checker.
- **Recommendation:** keep unchanged. (The `CLAUDE.md`/`AGENTS.md` drift
  risk is noted in the remediation register as a watch item, not an
  active problem — no drift has actually occurred.)

## 2. Session-management system

- **Purpose:** Cross-tool sign-in/status/sign-off with file-based state, so
  work can hand off between tools without relying on chat memory.
- **Current requirement:** Yes — used in every phase since Phase 4.
- **Main files:** `scripts/session_manager.py` (999 lines), the three
  wrapper scripts, `sessions/`, `CURRENT_SESSION.md`, `LATEST_HANDOFF.md`.
- **Dependencies:** Python 3 standard library only.
- **Duplication found:** None significant.
- **Speculative behavior found:** None — every command exists because it
  was explicitly required and is actively used.
- **Unnecessary abstraction found:** None — the `SessionPaths` class exists
  specifically to isolate the self-test sandbox from real session state, a
  real requirement, not speculative.
- **Portability concern:** Pure standard library, `pathlib`-based; not
  verified on Windows, but no OS-specific code exists.
- **Security or rights concern:** A credential-pattern scan runs before
  writing any session record — a real, preserved control.
- **Test coverage:** `self-test` covers sign-in, status, conflict refusal,
  approved takeover, sign-off, and archive creation. **Demonstrated gap:**
  during real use in Phase 5A and 5B-1, three real defects (a git-status
  parsing bug, a doubled archive path, and mislabeled "unfinished work"
  text) were found by actually running sign-off for real — none were
  caught by `self-test`, because its assertions checked *that* fields were
  populated, not their *exact* content.
- **Recommendation:** keep unchanged overall; the self-test assertion gap
  is recorded separately in the remediation register as **simplify in a
  targeted change** (strengthen assertions to check exact string content,
  not just presence) — this has direct, demonstrated evidence (three real
  bugs that escaped it).

## 3. Repository tracking

- **Purpose:** Record known upstream repositories, their baseline commits,
  and monitoring status.
- **Current requirement:** Yes — four repositories actively tracked.
- **Main files:** `tracked-repos/repositories.yaml`,
  `tracked-repos/current-state.yaml`, `tracked-repos/README.md`,
  `TRACKED_REPOSITORIES.md`.
- **Dependencies:** None.
- **Duplication found:** Overlapping fields (owner, URL, observed commit)
  appear in three files across two formats. This is a deliberate,
  documented separation of concerns (human-readable table vs. "what we
  track and why" vs. "latest observed baseline for drift detection"), not
  accidental duplication.
- **Speculative behavior found:** None — no automated-monitoring connector
  was built ahead of it being available; the "not active" status is
  honestly recorded rather than papered over with unused scaffolding.
- **Unnecessary abstraction found:** None.
- **Portability concern:** Not applicable.
- **Security or rights concern:** None — no credentials stored here.
- **Test coverage:** None automated; YAML validity has been checked
  manually (via Ruby's bundled YAML parser) during every phase so far,
  with no failures.
- **Recommendation:** keep unchanged; automated YAML validation for these
  specific files is **investigate** only (no repeated failure has ever
  occurred to justify it as a current requirement yet).

## 4. Intake workflow

- **Purpose:** Define the lifecycle external candidates go through before
  anything can be promoted.
- **Current requirement:** Yes — actively used for two real candidates.
- **Main files:** `skill-foundry-intake/README.md`,
  `skill-foundry-intake/governance/INTAKE_POLICY.md`,
  `skill-foundry-intake/templates/candidate-manifest.yaml`.
- **Dependencies:** None.
- **Duplication found:** None.
- **Speculative behavior found:** The lifecycle folders
  `decomposition/`, `experiments/`, `rejected/`, `promoted-records/` have
  no real content yet (only `candidates/` and `inventory-reports/` have
  been used, on separate branches). This is lightweight, near-zero-cost
  scaffolding for stages of an already-decided lifecycle, not speculative
  code — the next real phase (decomposition) is expected to use these
  folders imminently.
- **Unnecessary abstraction found:** None.
- **Portability concern:** Not applicable.
- **Security or rights concern:** `INTAKE_POLICY.md` requires credential
  scanning and license review before promotion — a real, actively-followed
  control across both intakes so far.
- **Test coverage:** None automated; manual phase-by-phase discipline has
  held up across two real intakes.
- **Recommendation:** keep unchanged.

## 5. Candidate manifests and reports

- **Purpose:** Structured, evidence-based intake documentation per
  candidate.
- **Current requirement:** Yes.
- **Main files:** `skill-foundry-intake/templates/candidate-manifest.yaml`
  (on `main`); the two candidates' full report sets live only on their own
  intake branches (12 files for CursorTemplateDevelopment, 16 for
  BrandPresentationAgent_01).
- **Dependencies:** None.
- **Duplication found:** **Demonstrated.** Roughly 10 report types
  (`SOURCE_PROVENANCE.md`, `REPOSITORY_INVENTORY.md`, `DEPENDENCY_REVIEW.md`,
  `SECURITY_STATIC_REVIEW.md`, `PORTABILITY_REVIEW.md`,
  `DECOMPOSITION_PLAN.md`, `INTAKE_DECISION.md`, `CAPABILITY_MAP.md`,
  `git-tree.tsv`) were freehand-authored twice with very similar section
  structures, because only `candidate-manifest.yaml` has an actual reusable
  template — the other report types do not. This meets the "demonstrated
  duplication" bar (two real, independent occurrences of the same shape),
  not a hypothetical concern.
- **Speculative behavior found:** None — BrandPresentationAgent_01's extra
  report types (story/design contract assessments, PPTX renderer
  assessment, comparison report) exist because that candidate's real
  content required them, not speculatively.
- **Unnecessary abstraction found:** None (plain Markdown, not code).
- **Portability concern:** Not applicable.
- **Security or rights concern:** Careful secret/credential scanning was
  performed and recorded consistently across both intakes.
- **Test coverage:** Not applicable to Markdown content; the *validation
  procedure* (YAML check, link check, secret scan) has been manually
  repeated identically on both intakes.
- **Recommendation:** **simplify in a targeted change** — create shared
  templates for the ~9 repeated report types, mirroring
  `candidate-manifest.yaml`'s existing template pattern. This is a
  concrete, evidence-based recommendation for the remediation register,
  not actioned during this task.

## 6. Central project structure

- **Purpose:** Hold only approved, tested, promoted components.
- **Current requirement:** Yes, as a destination; correctly empty today
  since nothing has been promoted yet.
- **Main files:** `skill-foundry-central/README.md`, `PROJECT_STATE.md`,
  `CHANGELOG.md`, `policies/*`, `registry/*.yaml`, `catalog/components.yaml`,
  `decisions/ADR-0001`, `ADR-0002`, `ADR-0004` (on `main`; `ADR-0003` and
  `ADR-0005` exist only on their respective intake branches).
- **Dependencies:** None.
- **Duplication found:** None.
- **Speculative behavior found:** Five empty `components/` category
  folders (skills, tools, knowledge, brand-packs, adapters) and four empty
  `tests/` category folders (unit, integration, regression, security)
  exist with no real content, since nothing has been promoted. Low-cost
  scaffolding from the original Phase 1 design, not actively harmful, but
  their specific categorization is unproven until real components arrive.
- **Unnecessary abstraction found:** None actionable today.
- **Portability concern:** Not applicable.
- **Security or rights concern:** `SECURITY_POLICY.md`,
  `PROVENANCE_POLICY.md`, `PROMOTION_POLICY.md` are solid and are
  referenced by both intakes.
- **Test coverage:** Not applicable — no components exist yet.
- **Recommendation:** keep unchanged; the specific `components/`/`tests/`
  subcategory scheme is noted as **defer under YAGNI** until real promoted
  components reveal what categories are actually needed.

## 7. Tool-specific adapters

- **Purpose:** Translate the canonical workspace rules into each AI tool's
  native format.
- **Current requirement:** Yes for Cursor and Copilot (real, used files);
  not yet for ChatGPT (correctly not built ahead of need).
- **Main files:** `.cursor/rules/session-continuity.mdc`,
  `.cursor/rules/engineering-restraint.mdc`,
  `.github/copilot-instructions.md`.
- **Dependencies:** None.
- **Duplication found:** Each adapter repeats a short "read these files in
  order" pointer list — necessary repetition since each tool needs its own
  native entry point, not wasteful duplication.
- **Speculative behavior found:** None — no adapter was built for a tool
  that isn't actually in use yet.
- **Unnecessary abstraction found:** None.
- **Portability concern:** This area *is* the portability mechanism.
- **Security or rights concern:** None direct.
- **Test coverage:** Covered by the new governance checker (file existence
  and canonical-policy reference).
- **Recommendation:** keep unchanged.

## 8. Cursor rules

- **Purpose:** Cursor-specific MDC rule files.
- **Current requirement:** Yes.
- **Main files:** `.cursor/rules/session-continuity.mdc`,
  `.cursor/rules/engineering-restraint.mdc`.
- **Dependencies:** None.
- **Duplication / speculative / abstraction found:** None.
- **Portability concern:** Cursor-specific by design — appropriate.
- **Security or rights concern:** None.
- **Test coverage:** Covered by the new governance checker.
- **Recommendation:** keep unchanged.

## 9. Copilot instructions

- **Purpose:** Copilot-specific entry point.
- **Current requirement:** Yes.
- **Main files:** `.github/copilot-instructions.md`.
- **Dependencies:** None.
- **Duplication / speculative / abstraction found:** None.
- **Portability concern:** Copilot-specific by design.
- **Security or rights concern:** None.
- **Test coverage:** Covered by the new governance checker.
- **Recommendation:** keep unchanged.

## 10. Claude instructions

- **Purpose:** Claude Code's own entry point and rules.
- **Current requirement:** Yes — actively followed across every phase.
- **Main files:** `CLAUDE.md`.
- **Dependencies:** None.
- **Duplication found:** Overlaps with `AGENTS.md` — see item 1.
- **Speculative / abstraction found:** None.
- **Portability concern:** Claude-specific by design.
- **Security or rights concern:** Carries the "no secrets/no personal
  paths" rule, preserved throughout.
- **Test coverage:** Covered by the new governance checker.
- **Recommendation:** keep unchanged.

## 11. Session archives

- **Purpose:** Permanent record of every completed session.
- **Current requirement:** Yes — used at every sign-off so far.
- **Main files:** `sessions/archive/<year>/<date>/*.json` and `*.md`,
  `sessions/SESSION_LOG.md`.
- **Dependencies:** None.
- **Duplication found:** Each session is stored as both JSON and Markdown
  by design (JSON for tools, Markdown for people) — intentional, not
  wasteful.
- **Speculative / abstraction found:** None.
- **Portability concern:** Not applicable (data files).
- **Security or rights concern:** Credential scan runs before writing —
  preserved control.
- **Test coverage:** Covered by `self-test` (archive creation) and
  `validate` (JSON validity, credential scan).
- **Recommendation:** keep unchanged.

## 12. Python scripts

- **Purpose:** Implement the session lifecycle and (as of this task) the
  governance checker.
- **Current requirement:** Yes.
- **Main files:** `scripts/session_manager.py`.
- **Dependencies:** Python 3 standard library only.
- **Duplication found:** None within the file.
- **Speculative behavior found:** None — every command is explicitly
  required and actively used.
- **Unnecessary abstraction found:** None.
- **Portability concern:** Pure standard library; not verified on Windows.
- **Security or rights concern:** Credential-scanning function — preserved
  control.
- **Test coverage:** See item 2's demonstrated self-test gap.
- **Recommendation:** keep unchanged, except the self-test strengthening
  already recorded under item 2 (**simplify in a targeted change**).

## 13. Shell wrappers

- **Purpose:** Thin POSIX wrappers so `./scripts/sign-in` etc. can be run
  directly without knowing Python is underneath.
- **Current requirement:** Yes — used every session.
- **Main files:** `scripts/sign-in`, `scripts/sign-off`,
  `scripts/session-status` (~15 lines each).
- **Dependencies:** POSIX shell and `python3` only.
- **Duplication found:** The three scripts are almost identical, differing
  only in the subcommand name. Each is already minimal; consolidating them
  into one generic wrapper would add a layer of indirection for no real
  benefit at this size and stability — this was considered and
  deliberately not flagged as a problem.
- **Speculative behavior found:** None.
- **Portability concern:** POSIX shell only — no Windows-native
  equivalent exists, but there is no verified current requirement for one.
- **Security or rights concern:** Repository root is resolved from the
  script's own location; no hardcoded personal paths (verified in Phase 4).
- **Test coverage:** Exercised implicitly every time sign-in/sign-off run;
  no dedicated wrapper test, low risk given their size and stability.
- **Recommendation:** keep unchanged.

## 14. Test and validation tooling

- **Purpose:** Validate the governance/session-continuity setup; provide
  future scope for real component tests.
- **Current requirement:** `validate`/`self-test` yes; `skill-foundry-central/tests/*`
  not yet (nothing to test).
- **Main files:** `scripts/session_manager.py`'s `validate`/`self-test`
  commands; `skill-foundry-central/tests/{unit,integration,regression,security}/`.
- **Dependencies:** None new.
- **Duplication found:** None.
- **Speculative behavior found:** The four empty test-category subfolders
  were created before any real test exists — low-cost, but their category
  split is unproven.
- **Unnecessary abstraction found:** None.
- **Portability concern:** Not applicable.
- **Security or rights concern:** The empty `security/` test folder
  represents no actual decision yet on a security-test framework —
  correctly deferred, not filled with placeholder scaffolding.
- **Test coverage:** Not applicable yet.
- **Recommendation:** keep unchanged; defer the specific test-category
  split (**defer under YAGNI**) until real component tests arrive.

## 15. Dependency handling

- **Purpose:** Keep AI_Native_LC's own tooling free of third-party
  dependencies where possible.
- **Current requirement:** Met — zero external dependencies anywhere in
  AI_Native_LC's own governance/session system.
- **Main files:** None (no `requirements.txt`/`package.json` exists for
  AI_Native_LC itself, correctly).
- **Duplication / speculative / abstraction found:** None.
- **Portability concern:** None — standard-library-only means no install
  step is required for any tool to use these scripts.
- **Security or rights concern:** Reduces supply-chain/attack surface — a
  positive pattern this task's own new checker also follows (standard
  library only, per instructions).
- **Test coverage:** Not applicable.
- **Recommendation:** keep unchanged — actively preserve this pattern
  going forward, per `ENGINEERING_RESTRAINT.md`'s dependency rules.

## 16. Presentation candidate governance

- **Purpose:** Govern evaluation of untrusted presentation-generation
  candidates before any promotion.
- **Current requirement:** Yes — two real candidates evaluated.
- **Main files:** `ADR-0001`, `ADR-0003` (intake branch), `ADR-0004`,
  `ADR-0005` (intake branch), the two `DECOMPOSITION_PLAN.md` /
  `INTAKE_DECISION.md` pairs.
- **Dependencies:** None.
- **Duplication found:** Same structural overlap noted under item 5,
  extended to the decomposition-plan and intake-decision shape
  specifically.
- **Speculative behavior found:** None — BrandPresentationAgent_01's
  12-component decomposition list (vs. CursorTemplateDevelopment's 8) is
  evidence-based, drawn from real element types found in that candidate's
  actual source.
- **Unnecessary abstraction found:** None — these are proposals, not
  implemented code.
- **Portability concern:** Covered per-candidate already.
- **Security or rights concern:** Asset-rights enforcement (the Widen CDN
  access-identifier finding) was correctly gated pending human review
  rather than bypassed.
- **Test coverage:** Not applicable — no code has been implemented from
  these plans yet.
- **Recommendation:** keep unchanged; this task does not begin
  decomposition. Reuse the shared-template recommendation from item 5 once
  decomposition actually begins.

## 17. Future ChatGPT skill packaging

- **Purpose:** Eventually package approved components for ChatGPT-style
  function-calling/skill format.
- **Current requirement:** Not yet — no ChatGPT skill packaging exists
  anywhere in AI_Native_LC, and `TRACKED_REPOSITORIES.md` honestly records
  ChatGPT automated monitoring as "not active" rather than building unused
  scaffolding around it.
- **Main files:** None yet.
- **Dependencies:** None.
- **Duplication / speculative / abstraction found:** None — and that is
  the correct, restraint-compliant state, worth noting as a positive
  finding rather than a gap.
- **Portability concern:** Not applicable yet.
- **Security or rights concern:** Not applicable yet.
- **Test coverage:** Not applicable.
- **Recommendation:** defer under YAGNI — build only when a real ChatGPT
  integration requirement appears (BrandPresentationAgent_01's own
  `skill/tools.json` pattern may usefully inform that design later).

## 18. Asset and brand governance

- **Purpose:** Keep Autodesk-specific brand assets and rights enforcement
  separate from generic, reusable presentation logic.
- **Current requirement:** Yes — actively surfaced by the
  BrandPresentationAgent_01 intake (real embedded DAM references, real
  `rights`/`permitted_users` metadata found and reviewed).
- **Main files:** `skill-foundry-central/policies/SECURITY_POLICY.md`,
  `PROVENANCE_POLICY.md`; `ADR-0004`; `ADR-0005` and the 13 DAM handling
  rules in `DECOMPOSITION_PLAN.md` (intake branch).
- **Dependencies:** None.
- **Duplication found:** None significant.
- **Speculative behavior found:** None — the DAM handling rules were
  written in direct response to a real, found situation, not a
  hypothetical one.
- **Unnecessary abstraction found:** None.
- **Portability concern:** The brand pack is explicitly scoped as separate
  from the generic engine — correct separation already established as
  policy, not yet implemented in code (correctly, since decomposition has
  not started).
- **Security or rights concern:** This is the security/rights-focused area
  of the whole system; handled carefully, with human confirmation
  obtained and a clear, resolved classification recorded.
- **Test coverage:** Not applicable — no code implemented from this policy
  yet.
- **Recommendation:** keep unchanged; policy is sound and appropriately
  restrained. Implementation waits for governed decomposition.
