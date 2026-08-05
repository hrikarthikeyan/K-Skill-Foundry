# Engineering Change Review — Phase 5B-3 Package-License and Python-Runtime Decision

Based on `governance/templates/ENGINEERING_CHANGE_REVIEW.md`. Scope
authorized by `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
(Approved) and `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md`
(Approved), building on the approved runtime and dependency review
(`governance/reviews/PHASE-5B-3-RUNTIME-DEPENDENCY-PREPARATION.md`,
approved as a planning record).

This is an **evidence-gathering and decision-preparation task**. It makes
a technical Python-runtime recommendation. It does **not** make or invent
any legal approval. Nothing was installed, downloaded, resolved, or
executed.

## Review outcome

**Approved as an evidence and technical-decision record.**

- **Approval date:** 2026-08-05.
- **Approved by:** AI_Native_LC project owner.
- **Review implementation commit** (verified via Git, matching both
  local and remote `review/phase-5b-3-license-python-decision`):
  `1cd0ebcda112848b2db07299b4d5b71b365860df`.
- **Technical Python decision:** **Python 3.13 approved** as the
  selected technical runtime for the future isolated environment.
- **Python acquisition:** Not authorized.
- **Proposed environment path:** Approved as a path convention only
  (`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`) —
  not created.
- **Environment creation:** Not authorized.
- **Dependency installation:** Not authorized.
- **Legal disposition:** Not granted.
- **Installation gate:** Blocked.
- **Approved source:**
  `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git`
  at `5ed17a3bde60dab4700aa1051f7724cd14abfb87` (unchanged).

This approval covers the evidence record and the technical Python
choice only. It does **not**:

- constitute Autodesk Legal or compliance approval of any package's
  license;
- select the PyMuPDF license path (AGPL-3.0 vs. commercial) on
  Autodesk's behalf;
- resolve `svglib`'s LGPL-3.0-or-later obligations;
- authorize package substitution, removal, upgrade, or downgrade;
- authorize acquiring or installing Python 3.13 (via python.org,
  Homebrew, or any other method);
- authorize creating the isolated environment;
- authorize installing, downloading, building, or resolving any
  package;
- authorize resolving transitive dependencies;
- authorize upstream execution, imports, scripts, or tests;
- authorize launcher development;
- authorize production promotion or public/external distribution.

- **Verified current requirement:** Resolve or route the direct-package
  license questions and choose the technical Python runtime before
  installation can be considered.
- **Integration approach:** Connection-first whole-engine reuse
  (unchanged; not re-decided in this task).
- **Project-owner decision:** Connection-first approved; installation
  remains blocked (unchanged; not re-asked in this task).
- **Existing implementation inspected:** The managed checkout's
  `requirements.txt` (re-verified byte-for-byte unchanged); the approved
  runtime review and plan; official upstream source repositories and
  license files for all 7 direct dependencies at their exact pinned
  versions; official PyPI JSON API metadata (including the `license_expression`
  field, which the earlier review did not check); official CPython
  release-schedule PEPs (693 for 3.12, 719 for 3.13).
- **Implementation reused:** None (documentation only; no code written).
- **Smallest justified change:** One evidence-backed license-disposition
  packet and one Python-runtime decision record — no licensing framework,
  no automated classifier, no license scanner.
- **Alternative requiring no code:** Install first and review the
  licenses afterward. **Rejected:** installing before resolving a known
  AGPL-3.0/commercial dual-license question (`pymupdf`) and a known
  LGPLv3 copyleft question (`svglib`) would create exactly the kind of
  unreviewed legal exposure this task exists to prevent — reversing an
  installation does not reverse having used the software under an
  unresolved license.
- **New abstractions:** None.
- **New dependencies:** None.
- **Current review estimate:** ~40,000–90,000 Sonnet High-effort tokens,
  ~1–2 focused sessions. Rough planning range, not a billing or usage
  guarantee.
- **Deliberately deferred:** Legal/compliance approval; environment
  creation; Python installation; package installation; transitive
  resolution; upstream execution/tests; launcher; PowerPoint generation;
  promotion.
- **Tests executed:** No installation, no upstream execution. Read-only:
  official GitHub tag/API lookups and raw license-file fetches for
  `python-pptx`, `numpy`, `Pillow`, `svglib`, `pymupdf` at their exact
  pinned tags; PyPI JSON API queries (including `license_expression`,
  `requires_python`, and wheel-filename listings) for all 7 packages;
  official CPython release-schedule PEP fetches; managed-checkout
  read-only re-verification; `session_manager.py validate`/`self-test`;
  `check_engineering_restraint.py`; `git diff --check`.
- **Security and rights controls preserved:** No secret or credential
  value handled. No DAM reference touched.
- **Unrelated changes excluded:** `requirements.txt` was not modified. No
  package was substituted, removed, upgraded, or downgraded. No launcher,
  renderer, or DAM code was touched.

## Evidence standard used

Evidence was collected in this priority order and is labeled by source
for every package below:

1. License file or license metadata bundled in the exact released
   version's official source repository (fetched read-only from the
   project's official GitHub repository at the exact release tag
   matching the pinned version — not a package archive/wheel/sdist
   download).
2. Official project documentation for the exact version or applicable
   release.
3. Official PyPI JSON API metadata for the exact version (including the
   `license`, `license_expression` — PEP 639 SPDX field — and
   `classifiers` fields).
4. Python package classifiers, as supporting evidence only.
5. SPDX identifier, when officially supplied.

No blog, package mirror, license-summary website, forum post, or
AI-generated summary was used. No package archive was downloaded. Where
exact-version evidence was unavailable through these channels, that is
stated explicitly rather than filled in from general knowledge.

Package code license, bundled third-party notices, documentation
license, optional binary/commercial terms, service terms, and trademark
terms are recorded as separate facts, not merged into one conclusion.

## Direct-package disposition table

| Package | Version | Official license evidence | Factual status | Obligations or concern | Autodesk disposition needed | Installation blocker | Next action |
|---|---|---|---|---|---|---|---|
| python-pptx | 1.0.2 | MIT — confirmed via official `LICENSE` file at GitHub tag `v1.0.2` (scanny/python-pptx), matching PyPI classifier "OSI Approved :: MIT License" | 1. Evidence confirmed; no unresolved metadata question | Standard MIT notice retention in copies of the software | No — permissive, low-risk | No factual blocker, governance confirmation still required | Include in reviewer handoff for record-keeping only |
| matplotlib | 3.11.0 | Custom PSF-derived permissive license — confirmed via official PyPI metadata `license` field (full bundled license text), corroborated by classifier "PSF License" | 2. Evidence confirmed; obligations must be reviewed | Bundles third-party notices (FreeType [dual FTL/GPL-2.0-or-later], HarfBuzz, Qhull, ColorBrewer [Apache-2.0], SheenBidi [Apache-2.0], several SIL OFL-1.1 fonts). None obligate source disclosure for internal, non-distributed use; the FreeType dual-license choice actually compiled into the published wheel was not independently determined | Only if this integration is ever externally distributed | No factual blocker, governance confirmation still required | Revisit bundled-notice list only if external distribution is ever proposed |
| numpy | 2.5.0 | **BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0** — confirmed via official PyPI `license_expression` field (PEP 639 SPDX expression), independently corroborated by the official `LICENSE.txt` at GitHub tag `v2.5.0` (numpy/numpy), which is standard BSD-3-Clause text | 1. Evidence confirmed; no unresolved metadata question | Standard BSD notice retention; minor bundled components under other permissive licenses (0BSD, MIT, Zlib, CC0-1.0) | No — permissive, low-risk | No factual blocker, governance confirmation still required | **Correction to the prior review:** the earlier review's "no PyPI license metadata" finding checked only the legacy `license` field, which is empty; the newer `license_expression` field (which the earlier review did not check) resolves this factually. This was incomplete legacy packaging metadata, not an absence of license. |
| Pillow | 12.2.0 | **MIT-CMU** — confirmed via official PyPI `license_expression` field, independently corroborated by the official `LICENSE` file at GitHub tag `12.2.0` (python-pillow/Pillow), which is the classic PIL/Pillow "Historical Permission Notice and Disclaimer"-style text | 1. Evidence confirmed; no unresolved metadata question | Standard notice retention ("the above copyright notice ... appear in all copies") | No — permissive, low-risk | No factual blocker, governance confirmation still required | **Correction to the prior review:** same legacy-vs-`license_expression` gap as numpy; factually resolved, not absent. |
| svglib | 2.0.2 | **LGPL-3.0-or-later** — confirmed via official PyPI `license_expression` field and classifier, independently corroborated by the full `LICENSE.txt` (complete GNU LGPLv3 text) at GitHub tag `v2.0.2` (deeplook/svglib) | 2. Evidence confirmed; obligations must be reviewed | LGPL is a real copyleft license (permits dynamic/library linking without requiring the linking application to be GPL/LGPL, but has reciprocal terms for modifications to svglib itself). This is a legal-suitability judgment, not one this review makes. | Yes — obligations and internal-use suitability require confirmation | **Unresolved** | Route to reviewer for disposition before installation |
| reportlab | 5.0.0 | BSD license — confirmed via official PyPI metadata `license` field ("BSD license (see license.txt for details), Copyright (c) 2000-2025, ReportLab Inc.") and classifier "OSI Approved :: BSD License"; the package's own bundled `license.txt` (referenced by the metadata) was not independently fetched, since reportlab.com's PyPI project URL does not link to an easily reachable public source-control license file without downloading the package itself | 2. Evidence confirmed; obligations must be reviewed (lower uncertainty than others, since the classifier corroborates the stated license, but the full bundled text was not independently read) | Standard BSD notice retention (expected, not independently confirmed from the full text) | No — permissive, low uncertainty | No factual blocker, governance confirmation still required | Optional: independently confirm bundled `license.txt` text only if a future task needs full certainty |
| pymupdf | 1.28.0 | **Dual: GNU AGPL v3, or a commercial license from Artifex Software, Inc.** — confirmed via the official `COPYING` file (full AGPLv3 text) at GitHub tag `1.28.0` (pymupdf/pymupdf) and the project's own official `README.md` "Licensing" section, which states verbatim: "PyMuPDF and MuPDF are maintained by Artifex Software, Inc. — Open source: GNU AGPL v3. **Free for open-source projects.** Commercial: separate commercial licences available from Artifex for proprietary applications." | 3. Dual-license selection required | AGPL-3.0 has network-use provisions; the project's own documentation explicitly frames free AGPL use as intended for **open-source projects**, and frames the commercial license as the path for **proprietary applications** — this is the single most significant finding in this review, because this integration is a proprietary, non-open-source internal tool | Yes — dual-license selection and documented Autodesk disposition required | **Unresolved — the most significant blocker** | Route to reviewer for disposition before installation; do not select a license on Autodesk's behalf |

**Legend for "Factual status":** 1 = evidence confirmed, no unresolved
metadata question. 2 = evidence confirmed, obligations must be reviewed.
3 = dual-license selection required. (Categories 4–8 from the task's
list — commercial-license evidence required, package metadata
incomplete, conflicting official evidence, Autodesk disposition
required, unresolved — did not apply to any of the 7 direct packages
individually beyond what is captured above; category 7/8 language is
used in the "Autodesk disposition needed" and "Installation blocker"
columns instead, since license *evidence* itself is factually complete
for all 7 packages.)

None of the above uses the words "legally approved," "safe for
Autodesk," "prohibited," or "cleared for production" — no governed
Autodesk decision supplied to this task says any of those things, and
this review does not invent one.

## Items factually resolved (metadata questions only)

- All 7 direct packages' licenses are now factually identified from
  official, version-exact evidence. In particular, `numpy`'s and
  `Pillow`'s licenses — previously recorded as "not stated in PyPI
  metadata, requiring confirmation" — are now resolved as BSD-3-Clause
  (plus minor bundled permissive components) and MIT-CMU respectively,
  via PyPI's `license_expression` (PEP 639 SPDX) field, independently
  corroborated by each project's own bundled license file at the exact
  pinned tag.
- `svglib`'s license is confirmed, with full primary-source text, as
  LGPL-3.0-or-later (refining the earlier classifier-only finding of
  "LGPLv3").
- `pymupdf`'s dual-license structure is confirmed with full primary-source
  text (AGPLv3) and the project's own explicit statement about when the
  free AGPL path applies (open-source projects) versus when the
  commercial path applies (proprietary applications).
- **Python 3.14 wheel availability**, which the prior review flagged as
  "unconfirmed" for `matplotlib`, `numpy`, and `Pillow`, is now
  **confirmed present** for all three (macOS x86_64 and arm64 `cp314`
  wheels exist on PyPI today). This is recorded as a factual correction
  to the prior review's flagged uncertainty; it does not change this
  task's Python 3.12-vs-3.13 recommendation below, since the task
  restricts that comparison to 3.12 and 3.13 specifically.

## Items requiring Autodesk disposition (not resolved by this review)

- **`pymupdf`**: dual AGPL-3.0/commercial license selection, given the
  project's own framing that free AGPL use is intended for open-source
  projects and the commercial license is intended for proprietary
  applications. This integration is a proprietary internal tool, which
  is exactly the case the project's own documentation associates with
  the commercial path — but the actual disposition (accept AGPL terms
  as applicable, obtain a commercial license, seek a replacement, or
  another outcome) is an Autodesk Legal/licensing/compliance decision,
  not one this review makes.
- **`svglib`**: LGPL-3.0-or-later obligations and internal-use
  suitability.
- **`numpy`/`Pillow`**: now factually resolved (see above) — no
  remaining Autodesk disposition beyond ordinary governance
  confirmation/sign-off that permissive licenses are acceptable for this
  use, consistent with how `python-pptx` and `reportlab` are treated.
- **Transitive dependencies**: not inventoried in this review (see
  proposed method below); will need their own disposition pass.
- **Internal Autodesk source-code policy verification**: see the
  "Internal policy verification" note below.

## PyMuPDF decision request

**Exact question:** BrandPresentationAgent_01 pins `pymupdf==1.28.0`,
which is dual-licensed by Artifex Software, Inc. under (a) the GNU AGPL
v3, described by the project as free for open-source projects, or (b) a
paid Artifex commercial license, described by the project as the path
for proprietary applications. This integration is a proprietary,
Autodesk-internal tool, not an open-source project. Which disposition
applies?

**Available options (not selected by this review):** accept AGPL-3.0 as
applicable to this specific internal use; obtain an Artifex commercial
license; require a replacement/alternative-library assessment; request
more information from Artifex; decline to proceed with this dependency
as currently pinned.

## svglib decision request

**Exact question:** BrandPresentationAgent_01 pins `svglib==2.0.2`,
licensed under LGPL-3.0-or-later. Is using `svglib` unmodified, as a
library dependency, for this internal, non-distributed use, acceptable
under Autodesk's obligations for LGPL-licensed software, and are there
any notice/attribution steps required?

## NumPy and Pillow findings

Both packages' apparently missing PyPI `license` field was **factually
resolved** by this review — it was incomplete legacy metadata (the
`license` field is a free-text legacy field many modern packages have
stopped populating in favor of the newer `license_expression`/SPDX
field), not an absence of license. `numpy` is BSD-3-Clause (plus a few
bundled permissive-license components); `Pillow` is MIT-CMU. Both were
independently corroborated against each project's own bundled license
file at the exact pinned release tag. No further notice review is
identified as necessary beyond the standard attribution/notice language
already present in each license text.

## Transitive-dependency review proposal (not executed)

Proposed method for a **later** task, to run only after license and
installation authorization, using the future isolated environment:

1. Install only the exact 7 direct requirements from `requirements.txt`
   into the isolated environment (no other packages).
2. Capture the resolved package inventory and exact versions actually
   installed (e.g., via `python -m pip list --format=json` or `pip
   freeze`, run inside that environment only).
3. Record the dependency relationships (e.g., via `python -m pip show
   <package>` for each resolved package, or `pip inspect`).
4. Capture official metadata and license evidence for each resolved
   package, following the same evidence-priority order used in this
   review.
5. Record any bundled third-party notices found in each resolved
   package's own documentation.
6. Flag any direct or transitive package with: copyleft terms; dual
   licensing; commercial terms; missing metadata; a source-build
   requirement (no wheel for the chosen Python/platform); or a
   platform-specific binary dependency.
7. Produce one reproducible resolved-inventory document.
8. Keep the environment and all generated review artifacts outside the
   managed source checkout (consistent with `MANAGED_CHECKOUT_RULES.md`).
9. Do not modify the global/system Python installation.
10. Stop before any upstream script execution if a new material blocker
    appears.

Candidate commands for that later, separately authorized task (proposed
and unauthorized — not run here): `python -m pip install -r
requirements.txt` inside the isolated environment, followed by `python
-m pip list --format=json` and `python -m pip show <package>` for each
resolved package. No license scanner or new framework is proposed —
this reuses `pip`'s and Python's own built-in introspection plus manual
official-metadata review, matching the existing evidence standard.

## Autodesk reviewer handoff packet

A concise packet suitable for the appropriate Autodesk Legal,
open-source, licensing, or compliance owner (no specific team, form, or
ticket type is named, since none is established in this repository):

1. **Business purpose:** Controlled Autodesk-internal use of an existing
   Autodesk Consulting presentation-generation engine
   (BrandPresentationAgent_01).
2. **Source:** `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git`
   at pinned commit `5ed17a3bde60dab4700aa1051f7724cd14abfb87` (branch
   `main`).
3. **Distribution intent:** No public or external distribution approved.
4. **Production status:** Not approved.
5. **Direct package list and versions:** `python-pptx==1.0.2`,
   `matplotlib==3.11.0`, `numpy==2.5.0`, `Pillow==12.2.0`,
   `svglib==2.0.2`, `reportlab==5.0.0`, `pymupdf==1.28.0`.
6. **Intended usage:** Isolated local runtime invoking the intact
   existing engine; no reimplementation of its logic.
7. **Redistribution:** No binaries, source, or generated output from
   these packages are currently intended for redistribution outside
   Autodesk; generated PowerPoint files are Autodesk-internal work
   product, not redistribution of the packages themselves.
8. **PyMuPDF licensing question:** see "PyMuPDF decision request" above.
9. **svglib obligations question:** see "svglib decision request" above.
10. **NumPy and Pillow notice confirmation:** factually resolved (BSD-3-Clause;
    MIT-CMU) — provided for the record, no open question.
11. **Transitive-dependency review proposal:** see above; not yet
    executed.
12. **Requested disposition categories:** approved for this internal
    use; approved with obligations; commercial license required;
    replacement assessment required; additional information required;
    not approved.
13. **Evidence references:** official GitHub repositories and release
    tags cited per package above; official PyPI JSON API metadata;
    official CPython release-schedule PEPs 693 and 719.
14. **Explicit statement:** Claude Code has not made and cannot make a
    legal conclusion on any of the above. This packet presents factual
    license evidence only.

## Internal policy verification

The project owner has indicated that Autodesk internal SharePoint
contains source-code policy and FAQ materials, including documents
named similarly to: "Source Code Policy (July 2025)," "Source Code
Affirmation FAQ," and onboarding/components/"About Box" guidance. These
document names are recorded here as **candidate governing references**
for the human reviewer. Their actual text was not available in this
environment and was not reviewed — no requirement is inferred from their
titles. No approved local copy or link to these documents currently
exists elsewhere in this repository (checked via search; none found).

**Internal policy verification: required by the appropriate Autodesk
reviewer using the current authoritative internal materials.**

## Python 3.12 versus 3.13 comparison

| Criterion | Python 3.12 | Python 3.13 | Evidence | Risk |
|---|---|---|---|---|
| Support from all 7 exact direct package versions | Yes — satisfies the net `>=3.12,<4` requirement exactly at its floor | Yes — satisfies the same requirement with margin | `requires_python` fields read from official PyPI metadata for all 7 packages | None for either |
| Official `Requires-Python` metadata | `numpy==2.5.0` requires `>=3.12` (the binding floor); all others allow it | All 7 packages allow `>=3.13` | Official PyPI JSON API | None for either |
| macOS wheels (compiled packages) | Confirmed: `matplotlib`, `numpy`, `Pillow` all publish `cp312` macOS wheels | Confirmed: same 3 packages all publish `cp313` macOS wheels | PyPI file listings, this review | None for either |
| Apple Silicon (arm64) wheel availability | Confirmed present for `matplotlib`, `numpy`, `Pillow` (`cp312`-`arm64`) | Confirmed present for the same 3 packages (`cp313`-`arm64`) | PyPI file listings, this review | None for either |
| `pymupdf` wheel compatibility | Covered by its `cp310-abi3` stable-ABI wheel (works unmodified on any newer 3.x) | Same — covered by the same `abi3` wheel | PyPI file listing | None for either |
| Pure-Python packages (`python-pptx`, `svglib`, `reportlab`) | sdist-only; no compiled extension; works identically | Same | PyPI file listing, official `requires_python` | None for either |
| Source-build risk | None for the 4 compiled packages (wheels present); `svglib`/`reportlab` build from sdist but are pure Python (no compiler needed in practice) | Same | Same as above | Low, equal for both |
| Package maturity / upstream documentation | 3.12 released 2023-10-02; broadly documented and used | 3.13 released 2024-10-07; broadly documented; free-threaded (`cp313t`) variant also exists but is not needed here | Official PEP 693/719 release-schedule documents | None material |
| Expected security-support lifetime (as of this review) | **Already past its regular bugfix phase** — last full bugfix release with binary installers was 3.12.10 (2025-04-08); now in **source-only security-fix** mode until approximately **October 2028** | **Still in its regular bugfix phase** (with binary installers) at the time of this review; expected security-fix support until approximately **October 2029** | Official PEP 693 ("Lifespan" section) and PEP 719 ("Lifespan" section) | 3.12 has a shorter remaining runway and no further binary installers; 3.13 has ~1 more year of runway than 3.12 from today |
| Compatibility with upstream source syntax | No syntax in the upstream scripts requires a specific 3.12/3.13-only language feature (confirmed by the earlier static-import review; nothing beyond standard library and the 7 declared packages) | Same | Static review from the approved runtime review, re-confirmed | None for either |
| Compatibility with local machine architecture | Yes — macOS arm64, confirmed wheels | Yes — macOS arm64, confirmed wheels | This review | None for either |
| Operational simplicity | Requires installing a version no longer receiving full binary-installer updates | Requires installing a version still receiving full binary-installer updates | Official PEP 693/719 | Minor preference for 3.13 |
| Likely reproducibility | Equal — both are pinned, isolated-environment choices | Equal | N/A | None for either |

## Technical Python recommendation

**Selected: Python 3.13.**

**Why:** Every one of the 7 exact pinned package versions is equally
compatible with 3.12 and 3.13 — wheel availability, architecture support,
and declared `Requires-Python` metadata show no difference between them.
The deciding factor is the official CPython release lifecycle: as of
this review, Python 3.12 has already passed its regular bugfix phase and
receives only source-only security fixes (no further binary installers)
until approximately October 2028, whereas Python 3.13 is still in its
regular bugfix phase (with binary installers) and is expected to receive
security fixes until approximately October 2029 — a longer remaining
support runway from today. Choosing the newer, still-fully-supported
version for a runtime being created now is the smaller-risk choice.

**Rejected alternative:** Python 3.12 — technically compatible, but
starting a brand-new environment on a version already limited to
source-only security patching is a needless, avoidable risk when 3.13 is
equally compatible with every pinned package.

**Compatibility evidence:** See the comparison table above — official
PyPI `requires_python` fields, official PyPI wheel-filename listings for
`macosx`/`arm64`/`cp312`/`cp313`, and official CPython release-schedule
PEPs 693 and 719.

**Remaining uncertainty:** None material to this technical comparison.
(Python 3.14 wheel availability was separately confirmed present for the
three compiled packages during this review, but 3.14 was outside this
task's requested 3.12-vs-3.13 comparison scope and is not part of this
recommendation.)

**May the project owner approve this technical recommendation now?**
Yes — this is a technical compatibility judgment, not a legal one. The
project owner may approve "Python 3.13" as the selected runtime
independent of the still-open license dispositions above.

**Acquisition remains separately gated** — see below.

## Proposed acquisition method

Evaluated, realistic options available on this Mac:

| Option | Source and trust | Install isolation | Upgrade behavior | Apple Silicon support | Admin permissions | Rollback | System-Python interaction | Autodesk approval status |
|---|---|---|---|---|---|---|---|---|
| Official python.org installer | Official CPython release, signed installer from python.org | Installs a distinct versioned framework (as this machine's existing 3.14 already demonstrates) alongside system Python, does not replace it | Manual, user-controlled | Yes — universal2/arm64 installers published | Typically requires local admin to run the installer | Uninstall via the framework's own uninstaller/removal of `/Library/Frameworks/Python.framework/Versions/3.13` | Does not touch `/usr/bin/python3` (Apple's stub) | Not confirmed as Autodesk-approved by anything in this repository |
| Homebrew (`brew install python@3.13`) | Third-party package manager, already installed on this machine (`/opt/homebrew/bin/brew`) | Installs into the Homebrew prefix, separate from system Python | `brew upgrade` can silently move the version forward unless pinned | Yes — native arm64 formula | No admin required (user-owned Homebrew prefix) | `brew uninstall python@3.13` | Does not touch `/usr/bin/python3` | Being installed on this machine does **not**, by itself, mean it is Autodesk-approved — not assumed here |
| Another Autodesk-managed distribution mechanism | Would require evidence of an existing, already-approved Autodesk mechanism | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | **No such mechanism was found evidenced anywhere in this repository or provided to this task** |

**Recommendation:** the **official python.org installer** is the
technically preferable *candidate* (official upstream source, no
third-party package-manager upgrade behavior that could silently move
the pinned version), but **acquisition remains blocked pending internal
policy confirmation** — this repository contains no evidence that either
python.org installers or Homebrew are an Autodesk-approved software
acquisition path, and this review does not assume approval merely
because Homebrew happens to already be installed on this machine. **No
acquisition command was run.**

## YAGNI and Ponytail review

1. **What current decision does this review support?** Whether the
   direct-package licenses are acceptable for this internal use, and
   which Python version to use, before any installation is authorized.
2. **Which factual license questions were resolved?** All 7 packages'
   licenses are now identified from official, version-exact evidence;
   notably `numpy` and `Pillow`'s previously "unknown" PyPI metadata is
   now resolved via the `license_expression` field and corroborating
   primary-source license files.
3. **Which decisions remain human governance decisions?** `pymupdf`'s
   AGPL-vs-commercial disposition; `svglib`'s LGPL obligations; internal
   Autodesk source-code policy verification; final approval of the
   Python 3.13 technical recommendation; approval of an acquisition
   method.
4. **Why is a transitive-review method enough at this stage?** Running
   it now would require actually installing packages, which is exactly
   what remains blocked; proposing the method without running it lets
   the project owner and reviewer see the plan without incurring that
   risk.
5. **Why was no dependency resolver run?** Running one requires
   installing or resolving packages, explicitly out of scope for this
   task.
6. **Why was no licensing framework created?** The requirement is a
   one-time decision packet, not a recurring automated process; a
   framework would be speculative infrastructure for a single use.
7. **Why was no package substituted?** Connection-first means preserving
   the existing engine's declared dependencies; substitution would
   change upstream's tested behavior and requires its own separately
   governed review, not a side effect of a licensing review.
8. **Why was no runtime installed?** Explicitly out of scope; the
   Python recommendation is a decision for a later, separately
   authorized task to act on.
9. **Is the Python recommendation evidence-based?** Yes — wheel
   filenames, `requires_python` metadata, and official CPython
   release-schedule PEPs, not general impression.
10. **Is the proposed acquisition method minimal?** Yes — one
    recommended candidate (python.org installer) plus an honest
    statement that Autodesk approval of any acquisition path is
    unconfirmed; no new tooling proposed.
11. **Was the managed checkout preserved?** Yes — confirmed unchanged
    before and after this review (same origin, same pinned HEAD,
    detached, clean, no stray files).
12. **Is this the smallest sufficient review before seeking human
    disposition?** Yes — one review record, one decision document,
    minimal cross-references in already-existing status files.

**Conclusion:** evidence gathered from authoritative sources; no legal
decision invented; a technical Python recommendation made where
evidence supports it (Python 3.13); installation remains blocked; no
package or source changed; connection-first preserved.

## YAGNI and Ponytail review — this approval task

Answering the task's 12 review questions for the approval action itself
(distinct from the research task's own YAGNI answers above):

1. **What was approved?** The license and Python decision packet as an
   accurate, evidence-backed record, and Python 3.13 as the technical
   runtime selection.
2. **What was not approved?** Any legal disposition for `pymupdf` or
   `svglib`; any Python acquisition method; environment creation; any
   dependency installation, download, build, or resolution; upstream
   execution; the launcher; PowerPoint generation; production or
   external distribution.
3. **Why can Python 3.13 be selected technically without installing
   it?** Choosing a version is a compatibility judgment based on
   published metadata (wheel availability, `requires_python`, official
   CPython support lifecycle) — it requires no installation to evaluate,
   and recording the choice now lets a later, separately authorized task
   act on a decision instead of re-deriving it.
4. **Why can the evidence packet be merged while legal dispositions
   remain open?** The packet's value is as a governed, reviewable record
   of what is factually known and what is not — merging it does not
   itself install anything or grant any approval; leaving it unmerged
   would not make the open questions resolve any faster and would only
   delay the record being available to the appropriate reviewer.
5. **Was any dependency changed?** No — `requirements.txt` re-verified
   byte-for-byte unchanged.
6. **Was any package installed or resolved?** No.
7. **Was the managed checkout changed?** No — confirmed unchanged before
   and after this approval (same origin, same pinned HEAD, detached,
   clean).
8. **Was a licensing framework created?** No.
9. **Was a runtime-management framework created?** No.
10. **Was dependency substitution avoided?** Yes — none of the 7 pinned
    packages were changed, and this approval explicitly does not
    authorize substitution.
11. **Are legal decisions clearly separated from technical decisions?**
    Yes — the "Required approval distinction" wording ("Python 3.13:
    Approved as the technical runtime selection" alongside "Legal and
    licensing disposition: Open") is carried through the review record,
    the decision document, and all status-file updates.
12. **Is this the smallest sufficient approval action?** Yes — one
    approval section per document, plus minimal status-file updates; no
    new document, script, or process was created.

**Conclusion:** evidence packet approved; Python 3.13 technically
approved; acquisition and installation blocked; no legal conclusion
invented; no package or source changed; no environment created;
connection-first preserved; launcher remains deferred.
