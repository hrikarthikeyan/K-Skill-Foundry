#!/usr/bin/env python3
"""Run SkillFoundry deck quality checks before PowerPoint render.

Checks contrast, text overlap, footer clearance, and tabular cell vertical
centering. Canonical rules: skill-foundry-central/onboarding/ppt/deck-chrome-spec.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ONBOARDING_DECK = ROOT / "skill-foundry-central/onboarding/ppt/deck-onboarding.json"
CHROME_SPEC = ROOT / "skill-foundry-central/onboarding/ppt/deck-chrome-spec.json"


def _load_sync_module():
    import importlib.util

    script = ROOT / "scripts" / "onboarding_sync.py"
    spec = importlib.util.spec_from_file_location("onboarding_sync", script)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def is_skillfoundry_deck_path(deck_path: Path) -> bool:
    resolved = deck_path.resolve()
    onboarding_dir = (ROOT / "skill-foundry-central/onboarding/ppt").resolve()
    try:
        resolved.relative_to(onboarding_dir)
        return True
    except ValueError:
        return False


def deck_requires_skillfoundry_audit(deck: dict, deck_path: Path | None = None) -> bool:
    if deck.get("quality_profile") == "skillfoundry":
        return True
    if deck_path is not None and is_skillfoundry_deck_path(deck_path):
        return True
    return False


def audit_deck_file(deck_path: Path, *, apply_standards: bool = False) -> list[str]:
    mod = _load_sync_module()
    deck = json.loads(deck_path.read_text(encoding="utf-8"))
    if apply_standards:
        mod.apply_deck_visual_standards(deck)
        mod.update_deck_footers(deck)
    return mod.audit_deck_visual_issues(deck)


def require_deck_quality(deck_path: Path, *, apply_standards: bool = False) -> None:
    mod = _load_sync_module()
    deck = json.loads(deck_path.read_text(encoding="utf-8"))
    if apply_standards:
        mod.apply_deck_visual_standards(deck)
        mod.update_deck_footers(deck)
    mod.require_deck_contrast_audit(deck)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="SkillFoundry deck quality audit (pre-render gate).")
    parser.add_argument(
        "deck_json",
        nargs="?",
        default=str(ONBOARDING_DECK),
        help="path to deck.json (default: onboarding deck)",
    )
    parser.add_argument(
        "--apply-standards",
        action="store_true",
        help="apply visual standards and footers before auditing",
    )
    parser.add_argument(
        "--require",
        action="store_true",
        help="exit non-zero when any issue is found (for CI and pre-render gates)",
    )
    args = parser.parse_args(argv)

    deck_path = Path(args.deck_json).expanduser().resolve()
    if not deck_path.is_file():
        print("Missing deck JSON: %s" % deck_path, file=sys.stderr)
        return 2

    if args.require:
        try:
            require_deck_quality(deck_path, apply_standards=args.apply_standards)
        except Exception as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print("PASS deck quality audit: %s" % deck_path)
        return 0

    issues = audit_deck_file(deck_path, apply_standards=args.apply_standards)
    if issues:
        print("Deck quality issues (%d):" % len(issues))
        for issue in issues:
            print("- %s" % issue)
        return 1
    print("PASS deck quality audit: %s" % deck_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
