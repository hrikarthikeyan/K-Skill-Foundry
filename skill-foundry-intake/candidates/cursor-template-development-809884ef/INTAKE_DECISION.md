# Intake Decision — CursorTemplateDevelopment @ 809884ef

## Decision

**Ready for decomposition review.**

## Source reconciliation required

- The inspected CursorTemplateDevelopment repository at commit
  `809884efc310f74614b352da3201fe2ff8276945` does not contain the
  previously reviewed **BrandPresentationAgent_01** native PowerPoint
  system.
- It contains an HTML deck builder, a presentation-review capability, and
  a Pandoc-based PowerPoint conversion script.
- These components may be useful, but they are not the authoritative
  source of the preferred native PowerPoint creation system.
- The authoritative Git repository, branch, and commit for
  BrandPresentationAgent_01 must be identified before decomposing or
  selecting the primary PowerPoint capability.
- Do not guess the missing source.
- CursorTemplateDevelopment remains inventoried, not approved, not
  promoted, not integrated, and not production ready.

## Reasoning

Static inspection found a coherent, traceable set of presentation-related
capabilities (`deck-builder`, `deck-review`, and the Pandoc-based
`build-pptx.ps1` path) with no blocking security finding and no evidence
of executed or malicious code. However, the candidate does **not** yet
contain a single, complete native-PowerPoint AI-agent capability — it
contains two disconnected partial paths (an HTML-only generator and a
generic Pandoc converter) plus a separate review skill. This is exactly
the situation the decomposition-review process exists for: enough verified
signal to proceed to structured, per-component human review, but not
enough to promote anything as-is.

## Major strengths

- Real, working brand and slide-template knowledge exists
  (`deck-builder/create.md`'s 12 slide types and brand rules).
- A genuine native-`.pptx` generation path exists
  (`build-pptx.ps1` + Pandoc + reference template), not just an HTML
  simulation.
- An independent, reasonably mature quality-review methodology exists
  (`deck-review`'s rubrics, review tracks, and storytelling frameworks)
  that operates on finished `.pptx`/`.pdf` files.
- No embedded secrets, no executable-bit scripts, no credential-bearing
  URLs, no destructive commands, and no submodules/Git LFS complexity were
  found.
- Everything is traceable to a specific, verified upstream commit.

## Major risks

- **License is unknown.** No `LICENSE` file or statement exists anywhere
  in the repository.
- **No single component produces native PowerPoint with agent-driven
  narrative/branding logic.** `deck-builder` (agent-driven) outputs HTML,
  not `.pptx`. `build-pptx.ps1` (produces `.pptx`) is a generic converter
  with no agent logic.
- **No automated tests or rendering verification exist anywhere** for
  either presentation path — all "quality assurance" found is a manual
  checklist for the AI agent, or a review skill for already-finished
  decks.
- **Windows/PowerShell-only environment assumptions** in the update-mode
  image procedure and in all `build-*.ps1` scripts — portability to
  macOS/Linux and to non-PowerShell AI tools is unverified.
- **External tool dependencies** (Pandoc, a LaTeX engine) are required for
  native `.pptx`/`.docx`/`.pdf` generation and are not bundled or version
  pinned.
- **Repository-wide housekeeping issues**: a 40.2 MB unrelated ZIP file, a
  committed `.pyc` build artifact, hardcoded personal Windows paths in
  scratch scripts and a config file, and a large volume (`tmp/`) of
  leftover, non-deliverable extraction data.
- **A handful of low/medium-severity credential-keyword pattern matches**
  in unrelated third-party API documentation require human confirmation
  before any promotion touching those paths (see
  `SECURITY_STATIC_REVIEW.md`) — none of these are in the presentation
  capability itself.

## Missing evidence

- No execution was performed, so it is **not verified** that
  `build-pptx.ps1` actually produces a valid, correctly branded `.pptx`
  file, nor that `deck-builder`'s HTML output renders correctly in a
  browser.
- License and usage-rights status for the Autodesk brand assets and
  reference templates is unconfirmed.
- Whether the credential-keyword pattern matches in third-party API
  documentation are real secrets or merely field-name documentation is
  unconfirmed (pattern scanning alone cannot resolve this).

## Required human decisions

1. Confirm the license/rights status of this repository and its Autodesk
   brand assets before any component is promoted.
2. Decide whether to pursue a native-`.pptx` renderer built around Pandoc
   (`build-pptx.ps1`'s approach), a different native-`.pptx` approach
   (e.g. a Python library such as `python-pptx`, not present in this
   repository), or continue evaluating other candidates, since neither
   existing path alone satisfies "native PowerPoint creation" with
   agent-driven narrative and branding.
3. Decide whether `deck-review` should be adopted as an independent
   quality-assurance component regardless of which renderer is chosen.
4. Confirm, or ask the repository owner to confirm, that the
   credential-keyword pattern matches noted in `SECURITY_STATIC_REVIEW.md`
   are not live secrets, before any file touching those paths is
   promoted (this is not required to proceed with decomposition review of
   the presentation-only components, since none of those matches fall
   within the presentation capability).

## Exact recommended next step

Identify and verify the authoritative Git source for
BrandPresentationAgent_01, then perform a separate governed intake of that
exact source before selecting the primary PowerPoint capability.
