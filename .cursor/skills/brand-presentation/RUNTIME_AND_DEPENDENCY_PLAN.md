# BrandPresentationAgent_01 — Runtime and Dependency Plan

**Execution note (current):** this is a legacy planning record for the original
7-package upstream install baseline. The active runtime contract in SkillFoundry
now uses the 4 direct dependencies declared in
`.cursor/skills/brand-presentation/prerequisites.json` (ADR-0010 recovery
path). Use this record for historical context and review traceability, not as
the current execution playbook.

This is a **plan only**. Nothing in this document has been installed,
downloaded, or executed. It exists so a human can review and approve the
exact commands and settings *before* anyone runs them. See
`governance/reviews/PHASE-5B-3-RUNTIME-DEPENDENCY-PREPARATION.md` for the
full engineering-change review this plan is based on.

## Status

**Approved as a planning record.**

**Environment creation not authorized. Dependency installation not
authorized. Blocked pending license review.**

No environment created. No dependency installed. No upstream code
executed.

## Approval note

- **Project-owner approval date:** 2026-08-05.
- **Approved review record:**
  `governance/reviews/PHASE-5B-3-RUNTIME-DEPENDENCY-PREPARATION.md`.
- **Approved source and commit:**
  `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git` at
  `5ed17a3bde60dab4700aa1051f7724cd14abfb87` (unchanged).
- **Recommended Python range:** 3.12 or 3.13 — unchanged by this
  approval.
- **Final Python selection:** Remains separately gated; not decided by
  this approval.
- **Isolated environment path:** Remains proposed only
  (`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`) —
  not created.
- **Proposed installation commands below:** Remain unauthorized.
- **Package-license blockers:** Remain unresolved —
  `pymupdf` (dual AGPL-3.0/commercial), `svglib` (LGPLv3), `numpy` and
  `Pillow` (no PyPI license metadata).
- **Transitive dependencies:** Remain unresolved.
- **Dependency substitution or removal:** Not authorized by this
  approval — none of the seven pinned packages may be changed without a
  separate governed review.
- **Next step:** A separate governed approval is required before any
  installation command in this document is run. See this document's
  "Approval required next" section and the review record's "Installation
  gate" section for exactly what must be resolved first.

## Package-license and Python-runtime decision review

A dedicated follow-up review has completed the factual license
evidence-gathering and Python-runtime comparison this plan calls for —
see
`.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`
and
`governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`.

- **License status:** Direct-package factual evidence complete. `numpy`
  and `Pillow`'s previously "requires confirmation" license findings are
  now **factually resolved** (BSD-3-Clause; MIT-CMU) via official PyPI
  `license_expression` metadata corroborated by each project's own
  bundled license file.
- **Open dispositions:** `pymupdf` (dual AGPL-3.0/commercial); `svglib`
  (LGPL-3.0-or-later); Autodesk internal-policy confirmation; transitive
  dependency review (not yet executed).
- **Technical Python selection:** **Python 3.13 approved** — both 3.12
  and 3.13 are equally compatible with all 7 pinned packages, but Python
  3.12 has already moved into source-only security patching while 3.13
  remains in its regular, fully-supported bugfix phase with a longer
  remaining runway. This is a technical decision only; it does not
  resolve the license dispositions above and does not authorize
  installing anything.
- **Python acquisition method:** Proposed official python.org installer
  — **not authorized**. No evidence exists in this repository that any
  acquisition method (python.org installer or Homebrew) is
  Autodesk-approved.
- **Environment path:** Approved as a convention only
  (`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`) —
  not created.
- **Installation: Blocked.** Unchanged by this update. The proposed
  installation commands below remain behind the existing "DO NOT RUN"
  notice, unmodified — no factual error was found in them during this
  approval.

## Governed source

- Repository: `https://git.autodesk.com/consulting/BrandPresentationAgent_01.git`
- Pinned commit: `5ed17a3bde60dab4700aa1051f7724cd14abfb87` (branch `main`)
- Managed checkout: `~/.ai-native-lc/managed-sources/brand-presentation-agent`
  (outside this Git repository, per
  `MANAGED_CHECKOUT_RULES.md`) — confirmed present, clean, and pinned at
  the exact commit above.
- Source lock: `source-lock.json` (unmodified by this review).

## Local machine reviewed

Checked read-only; nothing changed:

- macOS 26.6 (build 25G72), Apple Silicon (arm64).
- `python3` default: **3.14.6**, at
  `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3` (also
  symlinked at `/usr/local/bin/python3`).
- Apple's built-in system stub `/usr/bin/python3`: **3.9.6** (too old for
  this integration — see below).
- No `python3.12` or `python3.13` binary currently on this machine. No
  pyenv. No conda.
- `git` 2.50.1.
- Homebrew present (`/opt/homebrew/bin/brew`) — not used in this review;
  could install a specific Python version later if approved.
- A working C compiler is already present (Xcode Command Line Tools,
  Apple clang 21.0.0) — useful only if a package has to be built from
  source instead of using a prebuilt wheel.
- Python's built-in `venv` module is present (checked only that it can be
  imported — no environment was created).
- `pip` 26.1.2 is present (checked only its version — nothing was
  installed).

## Recommended Python runtime

All 7 packages together require **Python 3.12 or newer, and below Python
4** (the tightest limit comes from `numpy==2.5.0`, which needs 3.12 or
newer; `reportlab==5.0.0` caps it below 4, which is not a practical
concern today).

**Recommendation: use Python 3.12 or 3.13** for the dedicated environment
— not this machine's current default of Python 3.14. Reason: official
prebuilt installers ("wheels") for `matplotlib`, `numpy`, and `Pillow` are
confirmed available for 3.12 and 3.13 on macOS (both Intel and Apple
Silicon). Whether those same packages have a prebuilt installer for 3.14
yet was **not confirmed** in this review — using 3.12 or 3.13 avoids that
open question rather than assuming it will work. This should be
re-checked at installation time, before running any install command.

Neither Python 3.12 nor 3.13 is currently installed on this machine.
Installing one (for example, via Homebrew or python.org) would be part of
the later, separately approved installation task — not done now.

## Direct dependencies

From the upstream `requirements.txt` (read, not modified):

| Package | Version | Used for | License (from PyPI) |
|---|---|---|---|
| python-pptx | 1.0.2 | Building the `.pptx` file | MIT |
| matplotlib | 3.11.0 | Charts | Custom permissive (PSF-style), bundles some third-party notices |
| numpy | 2.5.0 | Chart math | Not stated in PyPI metadata — needs confirmation |
| Pillow | 12.2.0 | Images | Not stated in PyPI metadata — needs confirmation |
| svglib | 2.0.2 | Vector graphics | LGPLv3 (per PyPI classifier) — needs confirmation before production use |
| reportlab | 5.0.0 | Vector graphics | BSD |
| pymupdf | 1.28.0 | Vector graphics | **Dual: GNU AGPL 3.0, or a paid Artifex commercial license — needs confirmation before installation is approved** |

"Needs confirmation" means: this review found the fact from official
package metadata, but a full legal/licensing judgment about Autodesk's
specific internal use is outside what this review can decide. It is not
a claim that there is definitely a problem — only that a person (and
possibly Autodesk Legal) should confirm it before this goes further,
especially for `pymupdf`.

Full lower-level ("transitive") dependencies of these 7 packages were
**not** fully resolved in this review — that is explicitly left for the
installation task, using `pip`'s own dry-run/no-install reporting rather
than guessing.

## Requirements discrepancies

None found. Every import actually used in the 9 upstream Python scripts
matches a package declared in `requirements.txt`, and every declared
package is actually imported somewhere. No unused declared dependency.
No undeclared import.

## System tools

- **Generating the `.pptx` file itself needs no extra system tool** —
  just the 7 Python packages above. No PowerPoint, no LibreOffice.
- **Optional visual quality check ("QA") only** — not required to produce
  the file — needs one of:
  - Windows: Microsoft PowerPoint (via the provided `render_qa.ps1`
    script).
  - macOS/Linux: LibreOffice + Poppler (`soffice` and `pdftoppm`),
    following the steps written in upstream's own `CLAUDE.md`.
- On this Mac right now: Microsoft PowerPoint **is** installed, but the
  QA script only knows how to drive PowerPoint on Windows — it cannot use
  the Mac copy of PowerPoint. Neither LibreOffice nor Poppler is currently
  installed on this Mac. Installing either would be a separate, later,
  approved step — not done in this review.

## Network and configuration

- The scripts that fetch brand assets use Python's own built-in web
  request tool (no extra network library) to reach one internal Autodesk
  address for approved brand assets. The exact address is not printed
  here, per the review instructions, to avoid exposing internal
  identifiers in a document.
- No password, API key, or credential is read or needed anywhere in the
  scripts.
- The only setting read from the computer's environment anywhere in the
  code is a Windows-only font-location setting — not relevant on macOS or
  Linux.
- No `.env` file or secret-configuration file exists in the checkout.

## Recommended isolated environment

**Proposed** location (not created yet):
`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`

This mirrors the managed-checkout convention (outside this Git
repository, named with the short commit hash, so it is unambiguous which
pinned source it belongs to) and keeps the presentation engine's
dependencies fully separate from anything else on this machine or in this
repository.

## Proposed future installation commands

**Not run in this review.** These are the exact commands a later,
separately approved task would run, for a human to check in advance:

**DO NOT RUN:** These commands are planning material only and are not
authorized until all recorded installation blockers are resolved and the
project owner approves the installation task.

```
# 1. Create the isolated environment (using Python 3.12 or 3.13, not this
#    machine's current default python3):
python3.12 -m venv ~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b

# 2. Activate it:
source ~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b/bin/activate

# 3. Install the exact pinned dependencies from the managed checkout:
python -m pip install -r ~/.ai-native-lc/managed-sources/brand-presentation-agent/requirements.txt
```

No `--upgrade`, no unpinned package, no editable install. Nothing beyond
what upstream's own `requirements.txt` already declares.

## Proposed installation validation

For the later installation task to actually run (not run now):

1. `python -m pip check` — confirms no conflicting dependency versions.
2. `python -c "import pptx, matplotlib, numpy, PIL"`
   — confirms every currently required package imports in the runtime
   environment for the active 4-package path. (The legacy 7-package plan is
   retained in this historical section only.)
3. Re-run `scripts/check_portability.py` (an existing upstream
   self-check) inside the new environment, only after installation is
   approved and completed — not part of this review.
4. Confirm the managed checkout itself is still unchanged (same commit,
   clean, no stray files) after installation.

## Rollback plan

If installation fails or produces an unwanted result: delete the isolated
environment directory
(`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`). Because
the environment is fully separate from this repository, from the managed
checkout, and from any other Python installation on the machine, removing
that one directory fully undoes the installation with no other cleanup
required.

## Risks and blockers

- **`pymupdf`'s AGPL-3.0/commercial dual license** is the most significant
  open item. This should be confirmed (and, if needed, escalated to
  Autodesk Legal) before the installation task is approved.
- **`svglib`'s LGPLv3 license**, and the **missing license metadata for
  `numpy` and `Pillow`** on PyPI, should also be confirmed before any
  production or external-facing use, even though internal-only use is the
  common, lower-risk pattern for these kinds of licenses.
- **Unconfirmed Python 3.14 wheel availability** for `matplotlib`,
  `numpy`, and `Pillow` — mitigated by recommending Python 3.12/3.13
  instead, and by re-checking at install time.
- **`svglib` and `reportlab` have no prebuilt macOS installer** (only
  source packages) — installation may be slower and could fail without a
  compiler; a compiler is already present on this machine, which reduces
  this risk.
- **LibreOffice and Poppler are not installed** on this Mac, so the
  optional visual QA step cannot run yet — this does not block generating
  a `.pptx` file, only the optional QA step.
- **Full transitive dependency list is not yet resolved** — the
  installation task should capture this with pip's own reporting, not
  assume it.

## Deliberately deferred

- Creating the isolated Python environment.
- Installing any dependency.
- Installing LibreOffice or Poppler.
- Resolving the full transitive dependency graph.
- Legal confirmation of the flagged licenses.
- Building the thin launcher.
- Running the presentation workflow or generating any PowerPoint file.

## Effort estimate

Rough planning ranges, not billing or usage guarantees:

- This review: ~35,000–80,000 Sonnet High-effort tokens, ~1–2 focused
  sessions.
- The later, separately approved installation task: ~30,000–75,000
  Sonnet High-effort tokens, ~1–2 focused sessions.

## Approval required next

A human (the project owner, and for the licensing questions above,
possibly Autodesk Legal) should review this plan and decide whether to
approve:

1. The recommended Python version (3.12 or 3.13).
2. The proposed isolated-environment location.
3. The exact installation commands listed above, unchanged.
4. Whether `pymupdf`, `svglib`, `numpy`, and `Pillow`'s licensing findings
   are acceptable for this internal use, or need further legal review
   first.

No installation should happen until that approval is given.
