# ADR-0007: Windows support and Python 3.14 operational range

Status: Accepted

Date: 2026-08-09

## Context

The repository was developed and piloted primarily on macOS. A real Windows 11
machine with Python 3.14.5 was used to verify cross-platform operation.
The Phase 5B-3 governance record still technically selects Python 3.13 for the
Brand Presentation pinned runtime, but the project owner's machine now runs
Python 3.14 for general development.

## Decision

1. **Windows session continuity is first-class.** Use PowerShell wrappers
   (`scripts/sign-in.ps1`, `scripts/sign-off.ps1`, `scripts/session-status.ps1`)
   on Windows. POSIX shell wrappers remain on macOS/Linux and accept `python`
   when `python3` is absent.

2. **Repository tooling supports Python 3.13 through 3.14.x.** The project
   start gate and session manager may run on Python 3.14. Brand Presentation
   `prerequisites.json` now allows interpreters `>=3.13,<3.15`.

3. **The Phase 5B-3 Python 3.13 technical selection for the pinned presentation
   stack is unchanged.** Python 3.14 is supported for repository tooling only
   until a separate governed package-version review changes the pin.

4. **Pinned `pymupdf==1.28.0` blocks the full presentation stack on Python 3.14
   for Windows and macOS.** Official PyPI metadata (verified 2026-08-09) shows
   no cp314 wheel for that pin on those platforms. Use Python 3.13 for the
   managed presentation environment on Windows/macOS.

5. **Wheel-gap detection is enforced in `project_start.py`.** The checker
   surfaces a BLOCKED result with an explicit next action instead of failing
   later at install time.

## Evidence

- Windows 11 pilot: `session_manager.py validate`, `self-test`,
  `check_engineering_restraint.py`, and `project_start.py --self-test` all PASS.
- PyPI wheel survey on 2026-08-09: matplotlib, numpy, Pillow, python-pptx,
  svglib, and reportlab support cp314 on Windows; `pymupdf==1.28.0` does not.

## Consequences

### Positive

- Windows developers can sign in, check status, and run governance checks
  without bash or a separate Python 3.13 install for repository work.
- Python 3.14 users get an honest, early blocker for the presentation stack
  instead of a cryptic pip failure.

### Trade-offs

- Two Python versions may be needed on Windows/macOS: 3.14 for repo tooling,
  3.13 for the full pinned presentation environment.
- `PINNED_WHEEL_GAPS` in `project_start.py` must be updated if PyPI publishes
  new wheels or the pin changes.

## References

- `governance/reviews/WINDOWS-PILOT-AND-PYTHON-3-14-OPERATIONAL-DECISION.md`
- `SESSION_PROTOCOL.md` (Windows section)
- `governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`
