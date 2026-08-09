# Source Extraction Map

Source package: `customer-context-intelligence-portable (2).zip`

## Intake receipt (Git-excluded)

| Field | Value |
|-------|--------|
| Integration pack | `skill-foundry-intake/inbox/SkillFoundry_CCI_Integration_Pack.zip` |
| Unpacked staging | `skill-foundry-intake/inbox/SkillFoundry_CCI_Integration_Pack/` |
| Git policy | Inbox ZIP archives and unpacked staging folders are **not** committed (see tracked `skill-foundry-intake/inbox/.gitkeep` only). |
| Committed record | `skill-foundry-intake/candidates/customer-context-intelligence/` |

## Preserved in the candidate skill

| Portable source | Candidate destination | Treatment |
|---|---|---|
| `AI_METHOD/CORE.md` | `SKILL.md` | Rewritten as the concise control plane; core evidence rules preserved |
| `AI_METHOD/references/methodology.md` | `references/methodology.md` | Preserved; Stage 0 adapted to use SkillFoundry's existing workspace |
| `evidence-confidence.md` | same name | Preserved |
| `research-playbook.md` | same name | Preserved |
| `discovery-playbook.md` | same name | Preserved |
| `opportunity-classification.md` | same name | Preserved |
| `quality-gates.md` | same name | Preserved; Gate 0 adapted to SkillFoundry workspace |
| `output-templates.md` | `references/output-patterns.md` | Preserved as modular output patterns |
| `anonymized-example.md` | same name | Preserved |
| portable multi-tool intent | `references/tool-selection.md` | Reframed for current SkillFoundry + ChatGPT + M365 Copilot + Claude Code workflow |
| portable project controls | `references/workspace-mapping.md` | Mapped onto current SkillFoundry project structure |

## Intentionally not copied

- `00_ADMIN/` through `09_DECISIONS/`
- portable `.cursor/rules/` and `.cursor/commands/`
- portable `.github/` Copilot instructions/prompts
- portable root `AGENTS.md`
- portable root `CLAUDE.md`
- portable `PROJECT.md`
- `AI_METHOD/scripts/init_project.py`
- `AI_METHOD/scripts/build_source_register.py`
- `AI_METHOD/scripts/validate_project.py`

## Why

SkillFoundry already owns project initialization, active project selection, persistent Context, continuity, artifact routing, governance, onboarding, and cross-system instructions. Copying these portable-platform layers would create a second operating system and conflicting rules.

The v1 candidate therefore contains the reusable **method**, not the portable repository shell.

## Deferred deterministic scripts

The source-register and project-validation scripts may contain useful logic, but they assume the portable numbered-folder layout. Do not copy them unchanged. If future real usage shows a deterministic gap, integrate only the necessary logic into existing SkillFoundry project/context tooling under Engineering Restraint.
