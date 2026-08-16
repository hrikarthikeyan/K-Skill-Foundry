# ADR-0008: Quarantine the Brand Presentation managed environment (license gap)

Status: Accepted

Date: 2026-08-16

## Context

While adding an unrelated diagram-review skill, `./scripts/onboarding-sync`
triggered an onboarding-deck render that invoked
`~/.ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b`. Inspecting
that environment showed it was created 2026-08-05 with **all 7 pinned
packages already installed**, including the two with legal dispositions
explicitly recorded as **open/unresolved** in
`.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`:

- `pymupdf==1.28.0` — dual AGPL-3.0/commercial, described there as "the most
  significant blocker."
- `svglib==2.0.2` — LGPL-3.0-or-later.

`PROJECT_STATUS.md` and the license decision record both stated
"Installation: Blocked" and "Environment: Not created" pending exactly these
dispositions plus internal policy confirmation. The environment's actual
existence and full package installation contradicts that record. The
onboarding-deck pipeline (`render_deck.py`, invoked via
`generate_presentation.py` / `enhance_onboarding_pptx.py`) depends on this
environment and had been generating real `.pptx` output using it (at least
through onboarding deck v1.20/v1.21).

## Decision

1. **Quarantine, not delete.** Renamed the environment directory to
   `~/.ai-native-lc/managed-envs/QUARANTINED-2026-08-16-brand-presentation-agent-5ed17a3b`.
   Any script hardcoded to the original path (`generate_presentation.py`
   `ENV_DIR`, `prerequisites.json`) now fails loudly instead of silently
   running on packages with an open license disposition. Nothing was
   deleted; the rename is reversible.
2. **The onboarding-deck render pipeline is paused** until `pymupdf` and
   `svglib` receive an Autodesk Legal/licensing disposition, per the
   existing installation gate in `LICENSE_AND_PYTHON_DECISION.md`.
3. **No new legal, technical, or acquisition decision was made here.** This
   ADR only records the discrepancy and the containment action. It does not
   resolve, reinterpret, or retroactively approve the prior installation.
4. **How this happened is not established by this review.** No evidence in
   this repository records who installed these packages or under what
   authorization. This ADR does not assign that.

## Evidence

- `pip list` inside the (now-quarantined) environment showed all 7 pinned
  packages present, including `pymupdf 1.28.0` and `svglib 2.0.2`.
- Environment directory timestamp: 2026-08-05 14:42 (same date as the
  license/Python decision record's approval date).
- `onboarding-sync` run on 2026-08-16 invoked
  `.../managed-envs/brand-presentation-agent-5ed17a3b/bin/python3` to render
  `SkillFoundry-Onboarding-v1.21.pptx` before this ADR's quarantine action.

## Consequences

### Positive

- Removes a live discrepancy between recorded governance state and actual
  machine state.
- Stops further use of `pymupdf`/`svglib` pending their license disposition.

### Trade-offs

- The onboarding-deck pipeline cannot render until either the environment is
  restored (after disposition) or a separate approved environment is
  created.
- No further onboarding-deck version bumps are possible until this is
  resolved.

## Next governed action

Obtain the Autodesk Legal/licensing disposition for `pymupdf` and `svglib`
(see `LICENSE_AND_PYTHON_DECISION.md`), and separately decide whether to
restore this environment, rebuild it under a fresh governed path, or use an
alternative.

## References

- `.cursor/skills/brand-presentation/LICENSE_AND_PYTHON_DECISION.md`
- `governance/reviews/PHASE-5B-3-PACKAGE-LICENSE-AND-PYTHON-DECISION.md`
- `PROJECT_STATUS.md`
