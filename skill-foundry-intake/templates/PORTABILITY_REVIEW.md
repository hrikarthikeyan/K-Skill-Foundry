# Portability Review Template
# Copy into candidates/<candidate-id>/PORTABILITY_REVIEW.md and fill it in.
# Findings must be based on static reading, not execution, unless a step is
# explicitly marked as having been executed and by whom.

# Portability Review — [Candidate Name] @ [short commit]

## Across AI tools

| Tool | Portability |
|---|---|
| [Claude Code / Cursor / GitHub Copilot / ChatGPT / etc.] | [assessment, with the specific file/contract it relies on] |

## Across operating systems

| OS | Assessment |
|---|---|
| Windows | [supported / not verified / not applicable, and why] |
| macOS | [supported / not verified / not applicable, and why] |
| Linux | [supported / not verified / not applicable, and why] |

## Hardcoded personal paths

[Found anywhere? Cross-reference SECURITY_STATIC_REVIEW.md.]

## Tool-specific assumptions

[Anything that assumes one specific tool/agent by name, or one OS's tooling
with no documented alternative.]

## Environment-specific commands / shell incompatibilities

[PowerShell-only vs POSIX-only commands; whether a portable alternative
exists for each.]

## Operating-system dependencies

[External tools required, and whether they're OS-specific.]

## Bundled assets too large for portable skill packages

[Anything that can't reasonably ship inside a single portable package.]

## Missing or non-standard structure

[Does it use a standard SKILL.md structure, or an equivalent convention?
Note the difference without assuming one is worse.]
