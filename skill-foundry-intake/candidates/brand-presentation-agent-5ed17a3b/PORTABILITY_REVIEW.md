# Portability Review — BrandPresentationAgent_01 @ 5ed17a3b

## Across AI tools

| Tool | Portability |
|---|---|
| **Claude Code** | Strong fit by design. `CLAUDE.md` is the canonical contract file. |
| **Cursor** | Not specifically targeted (no `.cursor/` folder or `.mdc` rules), but nothing prevents Cursor from reading `AGENTS.md`/`CLAUDE.md` and using the same plain-Python-CLI tools. |
| **GitHub Copilot** | No Copilot-specific adapter exists, but the "plain Python CLI, JSON in/out" design means no adapter is structurally required to invoke the tools — only to make them discoverable as Copilot-native actions. |
| **ChatGPT skill packaging** | Explicitly designed for. `AGENTS.md` is provided specifically "for ChatGPT/Codex compatibility" (byte-identical to `CLAUDE.md`), and `skill/tools.json` is generated in a JSON-Schema form directly usable as an OpenAI function/tool definition. `work/log.md` also records a real-world caveat: some hosted agent sandboxes (e.g. "ChatGPT Agent Studio's default configuration") may not expose a Python execution tool at all and would fall back to a different native runtime — an honestly self-documented limitation, not a hidden one. |

This is a substantially more deliberate cross-agent design than
CursorTemplateDevelopment, which had no equivalent portability contract or
self-test at all.

## Across operating systems

| OS | Assessment |
|---|---|
| **Windows** | Fully supported — `render_qa.ps1` (PowerShell + PowerPoint COM) is Windows/PowerPoint-specific, used historically per `work/log.md` for higher-fidelity QA during development. |
| **macOS** | The core pipeline (`render_deck.py` and all Asset Pass scripts) is plain Python with a deliberately pure-Python graphics chain (svglib → reportlab → pymupdf, chosen specifically to avoid a native Cairo dependency per `README.md`) — this is portability-motivated by design. The QA step's portable path (LibreOffice + `pdftoppm`) is documented as cross-platform. Neither path was executed in this phase, so actual macOS behavior is **not verified** by this review. |
| **Linux** | Same reasoning as macOS — the core pipeline should be portable by design, and the LibreOffice/Poppler QA path is standard on Linux, but this was **not verified** by execution. |

## Hardcoded personal paths

**None found** anywhere in the repository (see `SECURITY_STATIC_REVIEW.md`)
— a meaningful contrast to CursorTemplateDevelopment, which had several.

## Tool-specific assumptions

- `render_qa.ps1` assumes Windows + PowerPoint installed (an explicit,
  documented, optional path — not the only QA path, unlike
  CursorTemplateDevelopment's `deck-builder`, whose update-mode asset
  procedure had no non-PowerShell alternative at all).
- No agent-name branching was found in any script — `scripts/
  check_portability.py` specifically greps for and would fail on terms
  like "Cursor", "Claude Code", "Codex", "ChatGPT" appearing in executable
  script logic, and this review's independent reading of the scripts found
  no such branching either.

## Environment-specific commands / shell incompatibilities

- `render_qa.ps1` is PowerShell-only, but the QA Loop documented in
  `CLAUDE.md` itself uses POSIX-style `soffice`/`pdftoppm`/`rm` commands as
  the primary, portable path — `render_qa.ps1` is presented as an
  alternative, not a requirement.
- All Python scripts use `argparse` and standard-library/pip-installable
  packages only; no shell-specific syntax was found inside any `.py` file.

## Operating-system dependencies

LibreOffice + Poppler (portable QA path) or PowerShell + PowerPoint (COM,
Windows-only QA path) are both external to the core Python pipeline, which
itself has no OS-specific dependency.

## Bundled assets too large for portable skill packages

`assets/manifest.json` (13.0 MB) and the locally-cached icon/logo library
are too large to bundle inside a single portable skill package wholesale —
same conclusion as `BRAND_AND_ASSET_REVIEW.md`. The repository's own
on-demand design for the large `photography`/`product-logos` collections
already anticipates this.

## Missing standard SKILL.md structure

There is no file literally named `SKILL.md` — the equivalent role is
played by `CLAUDE.md`/`AGENTS.md` (the agent contract) plus `skill/
tools.json` (the machine-readable tool manifest) and `skill/README.md`.
This is a different, but not necessarily worse, convention than
CursorTemplateDevelopment's `SKILL.md`-per-skill pattern — it would need
translation if the target packaging format specifically requires a file
named `SKILL.md`.

## Missing agents/openai.yaml metadata

**Missing** — no `agents/openai.yaml` or equivalent OpenAI-specific
manifest was found. `skill/tools.json` covers similar ground (JSON-Schema
tool definitions) but is not in the specific `agents/openai.yaml` format
if that exact format is required by a target integration.

## Claude-specific files

None beyond `CLAUDE.md` itself being named for Claude Code (but its
content is tool-agnostic, and it is explicitly mirrored byte-for-byte as
`AGENTS.md`).

## Cursor-specific files

None found (no `.cursor/` folder).

## Files that should become adapters

- `scripts/render_qa.ps1` (Windows/PowerPoint-COM-specific QA path) —
  candidate adapter, with the LibreOffice/Poppler path as the canonical,
  portable default.
- A future `agents/openai.yaml` or Copilot-specific manifest, if a target
  platform strictly requires that exact format rather than the more
  general `skill/tools.json`.

## Files that should remain canonical

`CLAUDE.md`/`AGENTS.md` (the contract), `brand.json`, `design-system.md`,
`scripts/render_deck.py` and the other core Python CLIs, and the
`story.json`/`deck.json` schemas — all are already tool-agnostic by
design and require no adaptation to remain canonical.
