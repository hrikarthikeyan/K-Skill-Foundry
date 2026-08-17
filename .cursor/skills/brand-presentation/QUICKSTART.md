# brand-presentation — quick-start guide

Ask Cursor or Claude Code for an Autodesk-branded PowerPoint, and get back a
real, editable `.pptx` — native text and shapes, not a picture of a slide.

This guide is for anyone using the capability, not just the person who set
it up.

## What you get

- A `.pptx` you can open and keep editing in Microsoft PowerPoint.
- Autodesk brand colors, fonts, and layouts applied automatically.
- The same proven engine every time (BrandPresentationAgent_01, pinned
  upstream commit `5ed17a3bde60dab4700aa1051f7724cd14abfb87`) — nothing
  reinvented per request.

## One-time setup (per machine, not per deck)

Someone with access to a terminal runs this once per computer:

```bash
sh .cursor/skills/brand-presentation/setup.sh
```

- If it prints `PASS` or `WARNING` → you're ready, skip to "Ask for a deck" below.
  (`WARNING` just means the optional automated visual-QA tools, LibreOffice
  and Poppler, aren't installed — that's fine and doesn't block anything.)
- If it prints `BLOCKED`, run `sh setup.sh --show-plan` to see exactly what's
  missing (Python 3.13, the isolated environment, or the 7 pinned Python
  packages), then `sh setup.sh --install --approve-install` to fix it. This
  never touches your system Python and never installs anything globally.

**QUARANTINED / NOT READY on this machine.** The managed environment was
quarantined pending an unresolved licensing/governance decision — see
`SKILL.md`'s "Current runtime status" and
`skill-foundry-central/decisions/ADR-0008-quarantine-brand-presentation-environment-license-gap.md`.
`setup.sh` will report `BLOCKED` until that decision is resolved and the
environment is restored or rebuilt under a separate approval. The pilot
deck below was generated before the quarantine and does not reflect
current readiness.

## Ask for a deck

In Cursor or Claude Code, just ask in plain language, e.g.:

> "Create an Autodesk-branded PowerPoint about our Q3 roadmap, with slides
> for: current state, what's changing, timeline, and next steps."

The AI tool will:
1. Ask you a few questions if it needs to (audience, the one thing to
   remember, time limit) — same as talking to a human presentation designer.
2. Show you the slide-by-slide story before building anything, so you can
   redirect early and cheaply.
3. Build the deck using this skill and hand you back the `.pptx` path, plus
   the pinned upstream source commit for provenance.

You don't need to know `deck.json`, Python, or any of the commands below —
the AI tool handles that. The commands are here for reference/troubleshooting.

### Reference: the underlying command

**With an active project** (saves to `Deliverables/Presentations/`):

```bash
python3 .cursor/skills/brand-presentation/generate_presentation.py \
    generate <deck.json> --project-output "My Deck.pptx" --qa
```

**Explicit output path** (when no project is active or the user chose a path):

```bash
python3 .cursor/skills/brand-presentation/generate_presentation.py \
    generate <deck.json> -o <output.pptx> --qa
```

If neither applies, ask the user to open/create a project or choose a path.
See `skill-foundry-central/contracts/ARTIFACT_OUTPUT.md`.

### SkillFoundry internal decks (onboarding, training)

Before rendering decks under `skill-foundry-central/onboarding/ppt/`, the
quality audit runs automatically. It enforces contrast, no text overlap,
footer clearance, vertically centered table cells, and governed chrome.
See `ONBOARDING_PPT.md` and `deck-chrome-spec.json`.

Manual check:

```bash
./scripts/deck-quality --require skill-foundry-central/onboarding/ppt/deck-onboarding.json
```

## Proven example

`~/Documents/AI_Native_LC_Output/AI_Native_LC_Pilot.pptx` — a real 5-slide
"AI-Native Lifecycle Evolution" deck generated end-to-end through this skill,
verified to open in Microsoft PowerPoint with no corruption warning and
fully editable text/shapes.

## Troubleshooting

- **A network command fails with a connection error to `git.autodesk.com`:**
  connect the VPN, then retry.
- **Package installation (`setup.sh --install --approve-install`) fails
  reaching `pypi.org` / `files.pythonhosted.org`:** disconnect the VPN, then
  retry. (These two are opposite requirements — connect for Autodesk Git,
  disconnect for public package downloads.)
- **Automated visual QA is unavailable:** expected unless LibreOffice
  (`soffice`) and Poppler (`pdftoppm`) are installed — optional, not
  required. Open the `.pptx` in PowerPoint directly instead.

## Windows

Use the PowerShell project-start wrapper from the repository root:

```powershell
powershell -File scripts/project-start.ps1 --check --manifest ".cursor\skills\brand-presentation\prerequisites.json"
```

Session sign-in/sign-off on Windows uses the matching `scripts/*.ps1` wrappers
documented in `SESSION_PROTOCOL.md`.

This Windows path was piloted on a real Windows 11 machine with Python 3.14.
Repository tooling works on 3.14. The full pinned presentation stack still
needs Python 3.13 on Windows/macOS today because `pymupdf==1.28.0` has no
cp314 wheel for those platforms on PyPI.
