# Brand Presentation Agent license and Python decision

**Execution note (current):** this decision record captures
license evidence for the original 7-package upstream contract. SkillFoundry's
active execution path has moved to the 4-package template-native runtime
after ADR-0010; this file remains a historical evidence artifact and not a
current installer authorization.

## Status

**Approved as an evidence and technical-decision record.**

**Python 3.13 technically approved.**

Python acquisition not authorized.
Environment creation not authorized.
Dependency installation not authorized.
Installation blocked pending required dispositions.

No legal disposition granted.

**Correction (2026-08-16):** this document previously stated "No Python
installed. No environment created. No dependency installed." That was
factually wrong — an environment at the approved path convention already
existed (created 2026-08-05) with all 7 pinned packages installed,
including `pymupdf` and `svglib`, despite their disposition below being
open. It has been quarantined (renamed, not deleted), not restored to use.
See `skill-foundry-central/decisions/ADR-0008-quarantine-brand-presentation-environment-license-gap.md`.
This correction grants no legal disposition and authorizes nothing new.

See `governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`
for the full engineering-change review this document summarizes.

## Approval note

- **Project-owner approval date:** 2026-08-05.
- **Approved governance review:**
  `governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`.
- **Review implementation commit:**
  `1cd0ebcda112848b2db07299b4d5b71b365860df`.
- **Source repository and pinned commit:**
  `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git` at
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87` (unchanged).
- **Python 3.13:** Technically selected — every one of the 7 pinned
  packages is equally compatible with 3.12 and 3.13; 3.13 was chosen
  because Python 3.12 has already moved into source-only security
  patching while 3.13 remains in its regular, fully-supported bugfix
  phase with a longer remaining runway. This is a technical decision
  only — it is not a legal approval and does not authorize acquiring or
  installing anything.
- **Rejected technical alternatives:** Python 3.12 (shorter remaining
  support runway); Python 3.14 (outside this review's requested
  3.12-vs-3.13 comparison scope); Apple's system Python 3.9 (below the
  `>=3.12` floor required by `numpy==2.5.0`).
- **Proposed environment path:** Approved as a path convention only
  (`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`) —
  the directory itself is not created by this approval.
- **Python acquisition:** The official python.org installer remains
  proposed as the preferred *candidate* and remains **unauthorized** —
  no evidence in this repository shows any acquisition method
  (python.org installer or Homebrew) is Autodesk-approved.
- **PyMuPDF disposition:** Remains open — dual AGPL-3.0/commercial
  license selection requires an Autodesk Legal/licensing/compliance
  decision, not made by this approval.
- **svglib disposition:** Remains open — LGPL-3.0-or-later obligations
  and suitability require an Autodesk decision, not made by this
  approval.
- **Internal-policy confirmation:** Remains open.
- **Transitive dependencies:** Remain unresolved.
- **Package substitution:** Not authorized — none of the 7 pinned
  packages may be changed without a separate governed review.
- **Next step:** A separate governed approval is required before any
  installation action — see this document's "Installation gate" section.

## Governed source

- Repository: `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git`
- Branch: `main`
- Pinned commit: `5ed17a3bde60dab4700aa1051f7724cd14abfb87`
- Managed checkout: `~/.ai-native-lc/managed-sources/brand-presentation-agent`
  — confirmed present, pinned at the exact commit above, clean, detached,
  and unchanged by this review.
- Internal-use classification: controlled Autodesk-internal (per
  `source-lock.json`, unmodified).
- Production status: Not approved.

## Purpose

Controlled Autodesk-internal use of an existing Autodesk Consulting
presentation-generation engine (BrandPresentationAgent_01), invoked as a
whole via the approved connection-first integration. No public or
external distribution is proposed or approved.

## Direct package evidence

| Package | Version | Official license evidence | Factual status | Obligations or concern | Autodesk disposition needed | Installation blocker | Next action |
|---|---|---|---|---|---|---|---|
| python-pptx | 1.0.2 | MIT (official `LICENSE` file, GitHub tag `v1.0.2`) | Evidence confirmed; no unresolved metadata question | Standard MIT notice retention | No | No factual blocker, governance confirmation still required | Record only |
| matplotlib | 3.11.0 | Custom PSF-derived permissive license (official PyPI metadata) | Evidence confirmed; obligations must be reviewed | Bundles third-party notices (FreeType, HarfBuzz, Qhull, fonts) | Only if externally distributed | No factual blocker, governance confirmation still required | Revisit only if external distribution is ever proposed |
| numpy | 2.5.0 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 (official PyPI `license_expression`, corroborated by official `LICENSE.txt` at tag `v2.5.0`) | Evidence confirmed; no unresolved metadata question | Standard notice retention | No | No factual blocker, governance confirmation still required | Record only |
| Pillow | 12.2.0 | MIT-CMU (official PyPI `license_expression`, corroborated by official `LICENSE` at tag `12.2.0`) | Evidence confirmed; no unresolved metadata question | Standard notice retention | No | No factual blocker, governance confirmation still required | Record only |
| svglib | 2.0.2 | LGPL-3.0-or-later (official PyPI `license_expression`/classifier, corroborated by full `LICENSE.txt` at tag `v2.0.2`) | Evidence confirmed; obligations must be reviewed | Copyleft (weaker/library form); internal-use suitability is a legal judgment | Yes | **Unresolved** | Route to Autodesk reviewer |
| reportlab | 5.0.0 | BSD license (official PyPI metadata and classifier) | Evidence confirmed; obligations must be reviewed | Standard BSD notice retention (expected; full bundled text not independently fetched) | No | No factual blocker, governance confirmation still required | Optional: fetch full bundled text if certainty is later required |
| pymupdf | 1.28.0 | Dual: GNU AGPL v3, or Artifex commercial license (official `COPYING` file at tag `1.28.0`; official project README's own "Licensing" section) | Dual-license selection required | Project's own docs: AGPL free for open-source projects; commercial license for proprietary applications — this integration is proprietary | Yes | **Unresolved — most significant blocker** | Route to Autodesk reviewer; do not select on Autodesk's behalf |

## Items factually resolved

- All 7 direct packages now have an identified license from official,
  version-exact evidence.
- `numpy` (BSD-3-Clause plus minor bundled permissive components) and
  `Pillow` (MIT-CMU) — previously recorded as having no PyPI license
  metadata — are resolved via PyPI's `license_expression` (PEP 639 SPDX)
  field, independently corroborated by each project's own bundled
  license file at the pinned tag. This was incomplete legacy metadata,
  not an absent license.
- `svglib`'s license is confirmed with full primary-source text as
  LGPL-3.0-or-later.
- `pymupdf`'s dual-license structure and the project's own stated
  open-source-vs-proprietary distinction are confirmed with full
  primary-source text.
- Python 3.14 wheel availability (flagged "unconfirmed" in the prior
  review) is now confirmed present for `matplotlib`, `numpy`, and
  `Pillow` — recorded as a factual correction; not used to change the
  3.12-vs-3.13 recommendation below, which this task scoped to those two
  versions only.

## Items requiring Autodesk disposition

- `pymupdf`: AGPL-3.0 vs. commercial-license selection for this
  proprietary internal use.
- `svglib`: LGPL-3.0-or-later obligations and internal-use suitability.
- Transitive dependencies: not yet inventoried (see proposed method
  below).
- Internal Autodesk source-code policy verification (see below).
- Ordinary governance confirmation that the permissive licenses
  (`python-pptx`, `matplotlib`, `numpy`, `Pillow`, `reportlab`) are
  acceptable for this use — no factual blocker found, but sign-off is
  still a human governance step, not one this review can complete.

## PyMuPDF decision request

BrandPresentationAgent_01 pins `pymupdf==1.28.0`, dual-licensed by
Artifex Software, Inc.: (a) GNU AGPL v3, described by the project as
free for open-source projects, or (b) a paid Artifex commercial
license, described by the project as the path for proprietary
applications. This integration is a proprietary, Autodesk-internal tool.
**Which disposition applies?** Options (none selected here): accept
AGPL-3.0 as applicable; obtain an Artifex commercial license; require a
replacement/alternative-library assessment; request more information
from Artifex; decline to proceed with this dependency as pinned.

## svglib decision request

BrandPresentationAgent_01 pins `svglib==2.0.2`, licensed under
LGPL-3.0-or-later. **Is using `svglib` unmodified, as a library
dependency, for this internal, non-distributed use, acceptable under
Autodesk's obligations for LGPL-licensed software, and are any
notice/attribution steps required?**

## NumPy and Pillow findings

Both packages' apparently missing PyPI `license` field was factually
resolved by this review — legacy metadata gap, not absence of license.
`numpy` is BSD-3-Clause (plus minor bundled permissive components);
`Pillow` is MIT-CMU. Both independently corroborated against each
project's own bundled license file at the exact pinned release tag. No
further notice review identified beyond the standard attribution
language already present in each license text.

## Transitive dependency review proposal

A later, separately authorized task should, only after license and
installation authorization: install only the 7 exact direct requirements
into the isolated environment; capture the resolved package inventory
(`pip list --format=json` or `pip freeze`); record dependency
relationships (`pip show`); capture official license evidence for each
resolved package using the same evidence-priority order as this review;
flag any resolved package with copyleft terms, dual licensing,
commercial terms, missing metadata, a source-build requirement, or a
platform-specific binary; produce one reproducible resolved-inventory
document; keep all artifacts outside the managed checkout; avoid
modifying global Python; stop before upstream execution if a new
material blocker appears. Candidate commands (`pip install -r
requirements.txt`, `pip list`, `pip show`) are proposed and
**unauthorized** — not run in this task.

## Python comparison

| Criterion | Python 3.12 | Python 3.13 | Evidence | Risk |
|---|---|---|---|---|
| Supported by all 7 exact package pins | Yes (binding floor: `numpy>=3.12`) | Yes | Official PyPI `requires_python` | None either |
| macOS/Apple-Silicon wheels (compiled packages) | Confirmed (`matplotlib`, `numpy`, `Pillow` `cp312`/arm64) | Confirmed (`cp313`/arm64) | PyPI file listings | None either |
| `pymupdf` wheel coverage | Covered by `cp310-abi3` stable ABI | Same | PyPI file listing | None either |
| Pure-Python packages | Works identically | Works identically | PyPI `requires_python` | None either |
| Source-build risk | Low, no compiler strictly needed | Low, same | This review | Equal |
| Release date / lifecycle stage | 2023-10-02; **already in source-only security-fix mode** since 3.12.10 (2025-04-08); security fixes to ~Oct 2028 | 2024-10-07; **still in regular bugfix phase** with binary installers; security fixes to ~Oct 2029 | Official CPython PEP 693 / PEP 719 "Lifespan" sections | 3.12 has a shorter, more restricted remaining runway |
| Architecture compatibility (this Mac, arm64) | Yes | Yes | This review | None either |

## Technical Python recommendation

**Selected: Python 3.13.**

Every one of the 7 pinned packages is equally compatible with 3.12 and
3.13 — the deciding factor is that Python 3.12 has already passed into
source-only security patching (no further binary installers), while
Python 3.13 is still in its regular, fully-supported bugfix phase with a
longer remaining runway (security fixes expected until ~October 2029
versus ~October 2028). This is a technical, not legal, judgment, and the
project owner may approve it independently of the open license
dispositions above. Python 3.14 wheel availability was separately
confirmed present but was outside this task's requested 3.12-vs-3.13
comparison scope.

## Proposed acquisition method

**Candidate: official python.org installer** — official upstream
source, does not silently move the pinned version the way a package
manager's `upgrade` command could. Homebrew is already present on this
Mac but its presence does not by itself mean it is Autodesk-approved.
**No evidence exists in this repository that either method is an
approved Autodesk software-acquisition path.** Acquisition therefore
**remains blocked pending internal policy confirmation** — no command
was run.

**Project-owner preference recorded (2026-08-16):** the project owner
has stated a preference for the official python.org installer as the
acquisition method, to be acted on once internal policy confirmation is
obtained. This is **not** the internal Autodesk software-acquisition
policy confirmation itself — that confirmation is a separate item this
document does not treat as something the project owner can grant on
their own (see "Approval required next" below). Acquisition remains
blocked and no command has been run.

## Proposed isolated environment

Proposed location (not created):

```
~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b
```

## Installation gate

All of the following must be resolved by a separate governed record
before installation is authorized:

1. `pymupdf` AGPL-3.0/commercial licensing disposition.
2. `svglib` LGPL-3.0-or-later obligations and usage disposition.
3. Relevant Autodesk internal source-code, licensing, compliance, and
   software-acquisition policy confirmation.
4. Python 3.13 acquisition-method approval (currently blocked pending
   internal policy confirmation — see "Proposed acquisition method"
   above).
5. Approval to create the isolated environment at the governed path
   (`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b` —
   the path convention itself is approved; creating the directory is
   not).
6. Approval of the exact proposed installation commands.
7. Approval of the transitive-dependency inventory method (approved as
   planning in this document; not yet executed).
8. A defined stop condition: if the resolved transitive inventory (once
   that later task runs) reveals a new material licensing or
   compatibility blocker, installation work must stop and that blocker
   must be routed the same way as the `pymupdf`/`svglib` questions above.
9. Review of the rollback steps.
10. No new material blocker discovered since this review.

**Already satisfied by this approval:** item 5 above ("Python 3.13
acquisition-method approval") should not be confused with the *technical*
Python version choice — **Python 3.13 is now approved as the technical
runtime selection** (see "Approval note" above). What remains open is
*how* to acquire it, not *which version*.

Package substitution is **not** the default resolution to any of the
above. Connection-first means preserving the existing engine's declared
dependencies unless a separately governed decision approves a change —
any substitution would itself require its own connection-first-versus-
restructuring review, since it changes the approved intact engine.

## Review handoff packet

See `governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`'s
"Autodesk reviewer handoff packet" section for the concise material
prepared for the appropriate Autodesk Legal, open-source, licensing, or
compliance owner (no specific team, form, or ticket type is named, as
none is established in this repository). That section explicitly states
that Claude Code has not made and cannot make a legal conclusion.

## Decisions the project owner may make

- The technical Python choice (3.13, as recommended above).
- The proposed isolated-environment path.
- The proposed rollback approach (delete the one isolated-environment
  directory).
- The proposed transitive-dependency review method (approving the
  *method*, not running it).

## Decisions Claude Code cannot make

- Legal acceptability of any package's license for Autodesk's use.
- License selection on Autodesk's behalf (e.g., choosing AGPL vs.
  commercial for `pymupdf`).
- Commercial-license sufficiency or necessity.
- Internal Autodesk source-code policy compliance.
- Production approval.

## Deliberately deferred

- Python installation.
- Environment creation.
- Package installation.
- Transitive-dependency resolution.
- Upstream imports and tests.
- Launcher development.
- PowerPoint generation.
- Promotion.

## Effort estimate

- This review: ~40,000–90,000 Sonnet High-effort tokens, ~1–2 focused
  sessions.
- A later, separately authorized post-disposition installation task:
  ~30,000–75,000 Sonnet High-effort tokens, ~1–2 focused sessions.

These are rough planning ranges, not billing or usage guarantees.

## Approval required next

The appropriate Autodesk reviewer must record the required license
dispositions for `pymupdf` and `svglib`, and confirm internal
source-code policy compliance. The project owner must approve the
technical Python recommendation (3.13) and an acquisition method (once
internal policy confirms one). Installation remains blocked until all
of these are recorded.
