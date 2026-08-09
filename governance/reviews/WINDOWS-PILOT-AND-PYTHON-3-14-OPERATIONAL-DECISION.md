# Windows pilot and Python 3.14 operational decision

**Status:** Accepted (project-owner directed, 2026-08-09)

**Scope:** Repository cross-platform operation and Python version range for
tooling vs. the pinned Brand Presentation stack.

**Does not authorize:** Python acquisition beyond what the machine already has,
managed-checkout bootstrap, virtual-environment creation, dependency
installation, upstream execution, launcher development, package substitution, or
changes to the Phase 5B-3 license dispositions.

## Summary

A real Windows 11 machine with Python 3.14.5 was used to pilot repository
operation. Windows PowerShell session wrappers and Windows-safe cleanup in the
session self-test were added. Python 3.14 is accepted for repository tooling
(`>=3.13,<3.15`). The pinned presentation stack still requires Python 3.13 on
Windows and macOS because `pymupdf==1.28.0` has no cp314 wheel on those
platforms (verified against official PyPI metadata on 2026-08-09).

## Decisions

| # | Decision | Rationale |
|---|----------|-----------|
| 1 | Add `scripts/sign-in.ps1`, `sign-off.ps1`, `session-status.ps1` | Native PowerShell has no bash; POSIX wrappers do not run |
| 2 | Harden `session_manager.py` temp cleanup for Windows read-only `.git` files | Self-test left sandboxes behind on Windows |
| 3 | Skip Windows App Execution Alias Python stubs in `project_start.py` | `WindowsApps\python3.exe` breaks detection and self-test |
| 4 | Raise Brand Presentation `max_version` to `3.15` (exclusive) | Allows 3.14.x for tooling on the owner's machine |
| 5 | Add `PINNED_WHEEL_GAPS` check for `pymupdf==1.28.0` on Python 3.14 | Honest BLOCKED before install |
| 6 | Keep Phase 5B-3 Python **3.13** as the technical selection for the pinned presentation environment | Governance record unchanged; 3.14 is operational for repo scripts only |

## PyPI wheel evidence (2026-08-09)

Pinned versions from `prerequisites.json`. Method: official PyPI JSON API.

| Package | Version | Windows cp314 wheel | Notes |
|---------|---------|---------------------|-------|
| python-pptx | 1.0.2 | N/A (py3-none-any) | Pure Python |
| matplotlib | 3.11.0 | Yes | win_amd64, win_arm64 |
| numpy | 2.5.0 | Yes | win_amd64, win_arm64 |
| Pillow | 12.2.0 | Yes | win_amd64, win_arm64 |
| svglib | 2.0.2 | N/A (py3-none-any) | Pure Python |
| reportlab | 5.0.0 | N/A (py3-none-any) | Pure Python |
| pymupdf | 1.28.0 | **No** | Only cp314t manylinux wheel observed |

Versions 1.28.1 through 1.31.0 were also checked for Windows cp314 wheels: none
found.

## Tests run (Windows 11, Python 3.14.5)

- `python scripts/session_manager.py validate` — PASS
- `python scripts/session_manager.py self-test` — PASS
- `python scripts/check_engineering_restraint.py` — PASS
- `python scripts/project_start.py --self-test` — PASS (24 cases)
- `powershell -File scripts/project-start.ps1 --check --manifest .cursor/skills/brand-presentation/prerequisites.json` — BLOCKED as expected (managed source/env missing; pymupdf wheel gap reported; Python interpreter PASS at 3.14.5)
- `python .cursor/skills/brand-presentation/preflight.py` — PASS (checkout not installed; expected)

## Files changed

- `scripts/sign-in.ps1`, `sign-off.ps1`, `session-status.ps1` (new)
- `scripts/session_manager.py`, `project_start.py`, `project-start.ps1`, `project-start.sh`
- `scripts/sign-in`, `sign-off`, `session-status`
- `.cursor/rules/session-continuity.mdc`, `SESSION_PROTOCOL.md`
- `.cursor/skills/brand-presentation/prerequisites.json`, `generate_presentation.py`, `QUICKSTART.md`, `setup.sh`
- `skill-foundry-central/decisions/ADR-0007-windows-support-and-python-3-14-operational-range.md` (this review's ADR)

## Exact next action

On Windows/macOS, install Python 3.13 alongside 3.14 when ready to create the
managed presentation environment. Continue with governed managed-checkout
bootstrap and environment creation only after existing Phase 5B-3 blockers
are resolved.
