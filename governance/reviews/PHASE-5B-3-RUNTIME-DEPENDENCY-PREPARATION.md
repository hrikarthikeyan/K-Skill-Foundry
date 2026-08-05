# Engineering Change Review — Phase 5B-3 Runtime and Dependency Preparation

Based on `governance/templates/ENGINEERING_CHANGE_REVIEW.md`. Scope
authorized by `skill-foundry-intake/decomposition/BRAND-PRESENTATION-AGENT-WHOLE-ENGINE-INTEGRATION-PLAN.md`
(Approved for governed implementation) and
`governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md` (Approved),
building on approved Connection Slice 01
(`governance/reviews/PHASE-5B-3-CONNECTION-SLICE-01-PREFLIGHT.md`) and
approved Connection Slice 02
(`governance/reviews/PHASE-5B-3-CONNECTION-SLICE-02-BOOTSTRAP.md`).

This is a **read-only review**. It produces a reviewed installation plan
only. It does not install anything, does not create a virtual environment,
does not execute upstream code or tests, and does not create a launcher.

## Review outcome

**Approved as a planning record.**

- **Approval date:** 2026-08-05.
- **Approved by:** AI_Native_LC project owner.
- **Review implementation commit** (verified via Git, matching both
  local and remote `review/phase-5b-3-runtime-dependency-preparation`):
  `1ec0e2156410718a9b8904b1c167bbf28bbd65a3`.
- **Runtime environment status:** Not created.
- **Dependency installation status:** Not authorized.
- **License-review status:** Blocked pending documented resolution.
- **Approved governed source:**
  `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git`
  at `5ed17a3bde60dab4700aa1051f7724cd14abfb87` (unchanged).

This approval covers the accuracy and usefulness of the planning record
only. It does **not**:

- authorize installing Python 3.12, 3.13, or any other version;
- authorize creating a virtual environment;
- authorize installing, downloading, or substituting any dependency;
- determine the legal acceptability of any package's license;
- authorize upstream execution, launcher development, or PowerPoint
  generation;
- authorize production or external/public promotion.

**Installation blockers** (must all be resolved by a separate governed
record before any environment-creation or installation command runs):

1. `pymupdf` licensing disposition (dual AGPL-3.0/commercial) — not
   accepted, licensed, or otherwise resolved yet.
2. `svglib` (LGPLv3) obligations and suitability — not confirmed yet.
3. `numpy` license/notice confirmation — PyPI metadata was empty; not
   confirmed yet.
4. `Pillow` license/notice confirmation — PyPI metadata was empty; not
   confirmed yet.
5. Transitive-dependency inventory and license review — not performed
   yet.
6. Selection and approved acquisition method for Python 3.12 or 3.13 —
   not selected yet.

Any additional blocker discovered later must also be resolved before
installation is authorized — this list is not necessarily final.

- **Component / files changed:** New review record (this file) and new
  `skill-foundry-central/integrations/brand-presentation-agent/RUNTIME_AND_DEPENDENCY_PLAN.md`.
  No code changed.

- **Integration approach:** Connection-first whole-engine reuse (unchanged;
  not re-decided in this task).

- **Project-owner decision:** Approved and active (see decision record
  above). Not re-asked in this task.

- **Verified current requirement:** Before any installation can be
  authorized, determine — from source evidence and authoritative package
  metadata only — the required Python version, direct and (where reliably
  known) transitive dependencies, required system tools, network/
  configuration requirements, and package-license posture for
  BrandPresentationAgent_01 at the pinned commit
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87`.

- **Existing implementation inspected:** The managed checkout's
  `requirements.txt` (7 pinned direct dependencies); all 9 Python scripts
  under `scripts/` plus `render_qa.ps1`; `CLAUDE.md`'s "QA Loop" and
  "Rendering & Fonts" sections; `AGENTS.md`; `README.md`; confirmed
  absence of `requirements-dev.txt`, `pyproject.toml`, `setup.py`/`setup.cfg`,
  `Pipfile`(+lock), `poetry.lock`, `uv.lock`, `environment.yml`,
  `package.json`, `Dockerfile`, `Makefile`, `SKILL.md`, any `LICENSE`/`NOTICE`
  file, and any `.env`(`.example`) file.

- **Implementation reused:** None (this task produces documentation only;
  no code was written).

- **Smallest justified change:** One review record plus one plan document,
  both documentation. No script, checker, installer, or dependency
  resolver was written, matching the task's explicit instruction not to
  create runtime-management code.

- **Alternative requiring no code:** N/A — this task is documentation
  only; no code alternative applies.

- **New abstraction introduced:** None.

- **New dependency introduced:** None. No package was installed,
  downloaded, or added to any manifest in `AI_Native_LC`.

- **Behavior preserved:** The managed checkout is unmodified (verified:
  origin unchanged, HEAD still pinned at
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87`, clean working tree, detached
  HEAD, no `__pycache__`, no virtual environment, no build artifacts).

- **Tests executed:** No upstream test was run (explicitly out of scope).
  Local, read-only environment checks only:
  `python3 --version` (three separate interpreters found — see plan
  document); `git --version`; existence checks for `soffice`, `pdftoppm`,
  LibreOffice.app, Microsoft PowerPoint.app, `convert`, `gs`, `fc-list`,
  `python3.12`, `python3.13`, `brew`, `xcode-select -p`, `cc --version`;
  `python3 -c "import venv"` (module presence only — no environment
  created); `python3 -m pip --version` (version query only — no install
  performed). PyPI JSON API metadata query
  (`https://pypi.org/pypi/<package>/<version>/json`) for all 7 direct
  dependencies (read-only; no package archive or wheel downloaded).
  `session_manager.py validate`; `session_manager.py self-test`;
  `check_engineering_restraint.py`; `git diff --check` — reported
  separately in the final report.

- **Security and rights controls preserved:** No DAM URL, DAM identifier,
  or secret value is printed anywhere in this review or in the plan
  document. Only environment-variable *names* (not values) are recorded.
  No credential file was read or created.

- **Accessibility preserved:** Not applicable (documentation only).

- **Provenance preserved:** `source-lock.json` (unmodified) remains the
  governance-side provenance record. This review adds no new provenance
  claim beyond what is already locked.

- **Deliberately deferred items (YAGNI):** Creating the isolated Python
  environment; installing any dependency; running `pip install`, `pip
  download`, or `pip wheel` in any form; running a license scanner;
  installing LibreOffice, Poppler, or any other system tool; building the
  thin launcher; running the presentation workflow; generating a
  PowerPoint file; resolving the full transitive dependency graph (only
  reliably-known facts are recorded; completeness is explicitly not
  claimed).

- **Unrelated changes excluded:** No renderer, DAM, brand, launcher, or
  presentation-generation code was touched. `preflight.py` and
  `bootstrap_managed_checkout.py` were not modified. No unrelated cleanup
  or refactoring was bundled into this change.

## New skill or integration — connection-first versus restructuring

- **Does this change create a new skill or integration?** No — this task
  documents runtime/dependency facts for the already-approved
  connection-first integration. The connection-first-versus-restructuring
  question was already decided in
  `governance/reviews/PHASE-5B-3-CONNECTION-FIRST-DECISION.md` and is not
  reopened here.
- **Was connection-first considered?** Already approved and active; not
  re-considered in this task.
- **Was restructuring considered?** Already rejected for now; not
  re-considered in this task.
- **Recommended approach:** Connection-first (unchanged).
- **Project-owner decision:** Connection-first (unchanged; approved
  2026-08-05).
- **Connection-first Sonnet High token estimate:** This review:
  ~35,000–80,000 tokens, ~1–2 focused sessions. The later, separately
  authorized installation task: ~30,000–75,000 tokens, ~1–2 focused
  sessions. Rough planning ranges, not billing or usage guarantees.
- **Restructuring Sonnet High token estimate:** Not re-estimated; see the
  whole-engine plan's existing restructuring estimate
  (~700,000–1,500,000+ tokens, ~12–22 focused sessions), unchanged.
- **Estimated focused sessions:** See above.
- **Evidence justifying restructuring, when selected:** Not selected;
  N/A.

## Findings — Python runtime

- **Combined `requires_python` constraint across all 7 direct
  dependencies:** the binding lower bound is `numpy==2.5.0`'s
  `requires_python: >=3.12`; the binding upper bound is
  `reportlab==5.0.0`'s `requires_python: <4,>=3.9`. Net requirement:
  **Python >=3.12, <4**.
- **Local machine reviewed (read-only):** macOS 26.6 (build 25G72),
  arm64 (Apple Silicon).
  - `python3` (default, both `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3`
    and `/usr/local/bin/python3`): **3.14.6**. Satisfies `>=3.12` but is
    newer than the highest Python version for which the 7 packages'
    published wheel filenames were confirmed in this review (see below).
  - Apple's system stub `/usr/bin/python3`: **3.9.6** — below the
    `>=3.12` floor; not suitable for this integration.
  - No `python3.12` or `python3.13` binary found on PATH. No pyenv, no
    conda.
  - `git`: 2.50.1.
  - Homebrew present at `/opt/homebrew/bin/brew` (not used; noted only as
    a possible future install path for a pinned Python version, subject
    to a separate approval).
  - Xcode Command Line Tools present (`/Library/Developer/CommandLineTools`,
    Apple clang 21.0.0) — a compiler is available if any package lacks a
    prebuilt wheel for the eventual chosen Python version.
  - `venv` stdlib module present (checked by import only; no environment
    created). `pip` present (26.1.2; version query only, nothing
    installed).
- **Wheel-availability evidence (from PyPI JSON API, read-only, no
  archive downloaded):** confirmed macOS wheels (both `x86_64` and
  Apple-Silicon `arm64`) for `matplotlib==3.11.0` and `numpy==2.5.0`
  through **cp313** (Python 3.13); confirmed macOS wheels for
  `Pillow==12.2.0` through at least cp312 in the portion of the file
  list inspected; `pymupdf==1.28.0` ships an **abi3** (stable-ABI) macOS
  wheel for `cp310` and later, which is expected to work unmodified on
  newer Python 3.x releases including 3.12–3.14; `svglib==2.0.2` and
  `reportlab==5.0.0` publish **sdist only** (no prebuilt wheel), so
  installing them would compile from source — the local compiler toolchain
  is present, but this is slower and more failure-prone than a wheel
  install; `python-pptx==1.0.2` publishes **sdist only** but is pure
  Python (no compiled extension), so this poses no compiler risk.
- **Not confirmed (must be re-checked before installation, not assumed):**
  whether `matplotlib`, `numpy`, or `Pillow` publish a wheel for
  **cp314** specifically. The PyPI file listing used in this review was
  filtered and truncated to a representative sample per package, sorted
  alphabetically — a `cp314` wheel would sort after `cp313` and may have
  been cut from the visible sample even if it exists. This review does
  **not** claim `cp314` wheels are absent — only that their presence is
  unconfirmed.
- **Recommendation:** Use a dedicated Python **3.12 or 3.13** interpreter
  for this integration's isolated environment, not the machine's current
  default `python3` (3.14), because 3.12/3.13 wheel availability is
  positively confirmed for the packages that matter most (`matplotlib`,
  `numpy`, `Pillow`), while 3.14 wheel availability is unconfirmed for
  those same packages. Re-confirm wheel availability for the exact chosen
  interpreter at installation time before running `pip install`.

## Findings — package licenses (from PyPI JSON API metadata only)

Recorded: package; version; declared license; source type;
apparent internal-use compatibility; attribution/notice requirements;
uncertainty. This is **not** legal advice. Ambiguous entries are marked
as requiring confirmation, per the task's explicit instruction.

1. **python-pptx 1.0.2** — License: **MIT** (declared in both the
   `license` field and an OSI classifier). Source: PyPI JSON API.
   Internal-use compatibility: permissive; internal use is compatible.
   Attribution: MIT requires retaining the copyright/license notice in
   copies of the software (not necessarily in generated output).
   Uncertainty: none.

2. **matplotlib 3.11.0** — License: a custom, PSF-derived permissive
   license (BSD/PSF-style; classifier: "PSF License"). Source: PyPI JSON
   API. Internal-use compatibility: permissive; internal use is
   compatible. Attribution: the license text requires retaining
   matplotlib's own copyright notice and license text in copies, and
   summarizing changes in any distributed derivative — not applicable to
   using it unmodified as a library. Important note: matplotlib's own
   license metadata **bundles many third-party notices** (fonts,
   FreeType [dual FTL/GPLv2-or-later], HarfBuzz, Qhull, ColorBrewer
   [Apache-2.0], SheenBidi [Apache-2.0], several SIL OFL-1.1 fonts, and
   others). None of these are copyleft in a way that would obligate
   source disclosure for *internal, non-distributed* use, but this
   bundled-notice list should be revisited before any external
   distribution. Uncertainty: the FreeType dependency is dual-licensed
   FTL **or** GPL-2.0-or-later; which one matplotlib's own build actually
   uses was not determined from PyPI metadata and would require
   inspecting the built wheel — flagged as requiring confirmation only if
   this integration is ever externally distributed.

3. **numpy 2.5.0** — License field and classifiers on PyPI are **empty**.
   Source: PyPI JSON API (no reliable license metadata returned).
   NumPy is widely known to be BSD-3-Clause licensed, but that fact is
   **not** present in this package version's official PyPI metadata, and
   per this task's rule not to rely on inference from general knowledge
   when authoritative metadata is available, this entry is **marked as
   requiring confirmation** rather than asserted. Attribution/uncertainty:
   requires confirmation via the package's own bundled `LICENSE.txt` (not
   read in this review, since that would require downloading the
   package).

4. **Pillow 12.2.0** — License field and classifiers on PyPI are
   **empty**. Source: PyPI JSON API. Pillow is widely known to use the
   HPND-style "Historical Permission Notice and Disclaimer" (MIT-CMU)
   license, but this is likewise **not** present in this version's PyPI
   metadata. **Marked as requiring confirmation.**

5. **svglib 2.0.2** — License field on PyPI is empty; one classifier is
   present: **"License :: OSI Approved :: GNU Lesser General Public
   License v3 (LGPLv3)"**. Source: PyPI JSON API. This is a copyleft
   license (weaker/"lesser" copyleft that permits dynamic linking without
   requiring the linking application to be GPL/LGPL). Internal-use
   compatibility: using it unmodified as a library, without distributing
   a modified version of svglib itself, is the common compatible pattern,
   but this is a **legal determination, not one this review can make**.
   **Marked as requiring confirmation** before any production or
   external-facing use, consistent with the task's explicit instruction
   not to provide legal advice.

6. **reportlab 5.0.0** — License: **"BSD license (see license.txt for
   details), Copyright (c) 2000-2025, ReportLab Inc."**; classifier:
   "License :: OSI Approved :: BSD License". Source: PyPI JSON API.
   Internal-use compatibility: permissive; internal use is compatible.
   Attribution: standard BSD notice retention. Uncertainty: the license
   field points to a `license.txt` inside the package for full terms,
   which was not read in this review (would require downloading the
   package) — the classifier corroborates a standard BSD license, so this
   is recorded with low uncertainty, not zero.

7. **pymupdf 1.28.0** — License: **"Dual Licensed - GNU AFFERO GPL 3.0 or
   Artifex Commercial License."** Source: PyPI JSON API. This is the
   single most significant licensing finding in this review: AGPL-3.0 is
   a strong copyleft license with network-use provisions (using AGPL
   software to offer a network service can itself trigger source-disclosure
   obligations), and the stated alternative is a **paid commercial
   license from Artifex**. Internal-use compatibility: **requires
   confirmation** before any installation, and especially before any
   production promotion or any use that could be construed as offering a
   network service built on this dependency. This review takes no
   position on which license Autodesk's use would fall under or whether a
   commercial license is required — that is a legal determination outside
   this review's scope. **Flagged as a risk requiring project-owner and/or
   legal confirmation before installation is authorized.**

- **Transitive dependencies:** Not claimed complete. Reliable, official,
  read-only metadata for the full transitive graph (e.g., matplotlib's own
  `contourpy`, `cycler`, `fonttools`, `kiwisolver`, `pyparsing`,
  `python-dateutil`, `packaging` — named here only because PyPI's JSON API
  `requires_dist` field for matplotlib 3.11.0 lists them, not because they
  were independently verified beyond that field) exists for some packages
  but was not exhaustively resolved into a full pinned lock file in this
  review. Resolving and license-reviewing the full transitive graph is
  **explicitly deferred** to the installation task, using `pip install
  --dry-run` or `pip download --no-deps` output at that time — not
  performed now, consistent with the prohibition on running any
  installation command in this review.

## Findings — system tools

- **Native `.pptx` generation requires no Office application.**
  `scripts/render_deck.py` builds the presentation using only the
  `python-pptx` library (confirmed by static import review in Part 8).
  No PowerPoint, LibreOffice, or other Office application is invoked
  anywhere in the generation path.
- **PowerPoint/LibreOffice are needed only for the optional visual QA
  step**, and only one of two alternative paths is needed, not both:
  - Windows: `scripts/render_qa.ps1` drives PowerPoint via COM
    (`New-Object -ComObject PowerPoint.Application`) — Windows-only,
    not applicable on this macOS machine.
  - macOS/Linux (documented in upstream `CLAUDE.md`, invoked manually,
    not called from any `.py` file — confirmed via `grep`): LibreOffice
    (`soffice --headless --convert-to pdf`) followed by Poppler
    (`pdftoppm -jpeg -r 150 ...`).
- **Current local availability (read-only checks; nothing installed):**
  - `soffice` (LibreOffice): **not found**. LibreOffice.app: **not
    installed**.
  - `pdftoppm` (Poppler): **not found**.
  - Microsoft PowerPoint.app: **installed** on this Mac, but upstream's
    only PowerPoint-automation script (`render_qa.ps1`) is Windows-only
    PowerShell/COM and cannot drive macOS PowerPoint; it would need a
    macOS-specific equivalent (e.g., AppleScript), which upstream does
    not provide. PowerPoint being installed on this Mac does not, by
    itself, satisfy the documented QA path.
  - ImageMagick (`convert`): not found. Ghostscript (`gs`): not found.
    `fc-list` (fontconfig): not found.
  - Homebrew is available and could install LibreOffice/Poppler later,
    subject to a separate approval — not installed in this review.
- **Conclusion:** generating a `.pptx` file requires no additional system
  tool beyond the Python dependencies already reviewed. The documented
  QA step requires LibreOffice + Poppler on macOS/Linux, and neither is
  currently installed on this machine.

## Findings — network and configuration

- **Network access during normal execution:** `scripts/fetch_assets.py`
  and `scripts/fetch_product_logo.py` use only the Python standard
  library's `urllib.request`/`urllib.parse` (no third-party HTTP
  library) to reach a constant `ALLOWED_HOST` inside the scripts,
  pointing at Autodesk's internal DAM/CDN. Per this task's explicit
  instruction, the actual URL/host value is **not printed** here.
- **Credentials:** no API key, token, or credential file access was found
  anywhere in the 9 Python scripts (confirmed by static review in Part
  8).
- **Environment variables:** the only environment-variable access found
  anywhere in the codebase is `os.environ.get("WINDIR", ...)`, used
  solely for a Windows font-path lookup. No other environment variable
  name is read. No `.env` file or `.env.example` exists in the checkout.
- **Configuration:** `brand.json` (branding/design tokens) and the
  `skill/tools.json` manifest are the only structured configuration
  files; neither was found to require a secret value.

## YAGNI and Ponytail review

Answering `ENGINEERING_RESTRAINT.md`'s 12 required review questions:

1. **What verified current requirement does this satisfy?** Before any
   installation can be responsibly authorized, the exact Python version,
   dependencies, system tools, network needs, and license posture must be
   known from evidence — not assumed.
2. **Could it be completed without new code?** Yes, and it was: this task
   produced two documents only. No script, checker, or installer was
   written.
3. **What existing implementation is reused?** The already-approved
   source lock, managed checkout, and preflight/bootstrap tooling from
   Slices 01–02 (unmodified); the upstream `requirements.txt` and source
   files (read only).
4. **What is the smallest change that works?** One review record and one
   plan document — no code.
5. **Was a new abstraction introduced?** No.
6. **Why is that abstraction required now?** N/A — none introduced.
7. **Was a dependency introduced?** No. Nothing was installed or added to
   any manifest.
8. **Why were existing options insufficient?** N/A — no dependency was
   needed for a documentation task.
9. **What observable behavior is preserved?** The managed checkout is
   unchanged (same commit, clean, detached). No prior governed artifact
   was modified.
10. **What tests were executed?** See "Tests executed" above — all
    read-only inspection, no installation, no upstream execution.
11. **What was deliberately deferred under YAGNI?** Environment creation;
    dependency installation; system-tool installation; launcher
    development; presentation generation; full transitive-dependency
    resolution; legal confirmation of flagged licenses.
12. **Were security, rights, accessibility, provenance, and data
    protections preserved?** Yes: no secret or DAM identifier was
    printed; only environment-variable *names* were recorded; provenance
    remains anchored in the unmodified `source-lock.json`; accessibility
    is not applicable to a documentation-only change.

**Conclusion:** no runtime-management framework is required; no
dependency was added; no installation was performed; the upstream engine
remains intact; the proposed environment is separate and disposable
(deleting one directory fully removes it); the launcher and any
presentation execution remain deferred to later, separately governed
tasks.

## Installation gate

A later installation task cannot be authorized until a separate governed
record confirms all of the following:

1. `pymupdf` disposition is accepted, commercially licensed, replaced
   through a separately approved change, or otherwise resolved by the
   appropriate Autodesk reviewer (Legal, open-source, licensing, or
   compliance owner, as applicable — no specific team is named here
   because none is established in this repository).
2. `svglib` obligations and usage are reviewed.
3. `numpy` license and notice requirements are confirmed.
4. `Pillow` license and notice requirements are confirmed.
5. The method for inventorying and reviewing transitive dependencies is
   approved.
6. Python 3.12 or 3.13 is selected.
7. The approved Python acquisition method is documented.
8. The isolated environment location is approved.
9. The exact installation commands are reviewed.
10. The rollback steps are reviewed.
11. No new material blocker has been discovered since this approval.

Package substitution is **not** the default resolution — connection-first
means preserving the existing engine's declared dependencies unless a
separately governed decision approves a change. Resolving a blocker may
mean confirming the license is acceptable, obtaining a commercial license,
or another outcome decided by the appropriate reviewer — not automatically
removing or replacing the package.

## YAGNI and Ponytail review — this approval task

Answering the task's 12 review questions for the approval action itself
(distinct from the original review's own YAGNI answers above):

1. **What was approved?** The runtime and dependency review and plan as
   an accurate planning record — not installation, not any package's
   legal acceptability.
2. **What remains blocked?** Environment creation, dependency
   installation, and all six installation blockers listed above.
3. **Why is merging the plan useful before installation?** It gives the
   project owner a single, reviewed, approved reference for what would
   be installed and why, before committing to any irreversible action —
   and it makes the open license questions visible and governed rather
   than left implicit.
4. **Was any code created?** No — this task only edited documentation
   (this review record, the plan document, and status files).
5. **Was any package installed?** No.
6. **Was the managed checkout changed?** No — verified unchanged before
   and after this approval task.
7. **Was any upstream behavior duplicated?** No.
8. **Was dependency substitution avoided?** Yes — all seven pinned
   versions in `requirements.txt` remain exactly as upstream declares
   them; none were removed, replaced, upgraded, or downgraded.
9. **Was a runtime-management framework avoided?** Yes — no installer,
   resolver, or environment-management script was written.
10. **Are unresolved license findings clearly separated from legal
    conclusions?** Yes — every finding is phrased as "requires
    confirmation" or "not stated in PyPI metadata," never as "approved"
    or "prohibited."
11. **Are installation commands explicitly unauthorized?** Yes — see the
    "DO NOT RUN" notice added directly above the proposed commands in
    `RUNTIME_AND_DEPENDENCY_PLAN.md`.
12. **Is this the smallest sufficient approval action?** Yes — one
    approval section per document, plus minimal status-file updates; no
    new document, script, or process was created.

**Conclusion:** planning record approved; installation blocked; no
package or environment created; no upstream execution; no dependency
changed; connection-first preserved; launcher remains deferred.

## What is deliberately not resolved by this review

- The full transitive dependency graph and its licenses (deferred to the
  installation task, using dry-run/no-deps pip output, not installation).
- Whether Python 3.12 or 3.13 should be the final pinned choice (both
  satisfy the constraint; either could be selected at installation time).
- Whether `cp314` wheels exist for `matplotlib`, `numpy`, or `Pillow`
  (unconfirmed, not claimed absent).
- Any legal determination about the `svglib` (LGPLv3), `numpy`/`Pillow`
  (license metadata absent), or `pymupdf` (AGPL-3.0/commercial dual
  license) findings above. These require project-owner and/or legal
  confirmation before installation is authorized, especially `pymupdf`.
- Installing LibreOffice/Poppler for the optional QA step.
- Creating the isolated Python environment itself.
