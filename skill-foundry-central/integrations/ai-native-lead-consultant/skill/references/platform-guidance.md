# Platform Guidance

## Shared Principle

Keep one platform-neutral source of consulting truth. Use platform adapters only to load the same operating model into each environment. Store customer context in ordinary Markdown and source files so it remains portable.

## ChatGPT

Use the packaged skill directly. Keep detailed operating content in references so it is loaded progressively. When a project or connected source contains customer context, read it before producing substantive work.

## Claude Code

Use a repository-root `CLAUDE.md` for shared project instructions. The adapter in `assets/CLAUDE.md` contains a compact version of this skill. Store engagement context in the repository and instruct Claude Code to read the relevant context files before work and update them after material decisions.

## Cursor

Use a project rule in `.cursor/rules/` with an `.mdc` extension. The adapter in `assets/ai-native-lead-consultant.mdc` is configured as a project-wide rule. Keep the full engagement context in ordinary project files rather than embedding customer facts in the rule.

## GitHub Copilot

Use `.github/copilot-instructions.md` for repository-wide instructions. The adapter in `assets/copilot-instructions.md` contains the compact operating model. Keep instructions short enough to remain useful and store customer or initiative context in separate version-controlled Markdown files.

## Portability Rules

- Keep the operating model stable across platforms.
- Keep customer context outside the platform adapter.
- Use the same evidence labels, capability names, workflows, and output patterns everywhere.
- Never assume conversation memory is durable; rely on the engagement workspace.
- Update adapters when a platform changes its instruction-file format.
