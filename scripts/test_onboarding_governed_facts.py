#!/usr/bin/env python3
"""Focused regression tests for machine-governed onboarding facts."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_onboarding():
    path = ROOT / "scripts/onboarding_sync.py"
    spec = importlib.util.spec_from_file_location("onboarding_governed_facts", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_runtime_surface_slide_uses_canonical_manifest() -> None:
    m = load_onboarding()
    surfaces = m.load_platform_runtime_surfaces()
    slide_text = json.dumps(m._build_start_tool_slide(), ensure_ascii=False)
    for surface in surfaces:
        assert m.RUNTIME_SURFACE_LABELS[surface] in slide_text, surface


def test_capability_footer_uses_live_catalogue_counts() -> None:
    m = load_onboarding()
    caps = m.parse_catalogue_capabilities()
    count, areas = m.capability_stats(caps)
    footer = m.render_capabilities_footer([])
    assert f"{count} capabilities across {areas} outcome areas" in footer


def test_capability_slide_summary_uses_live_catalogue_counts() -> None:
    m = load_onboarding()
    caps = m.parse_catalogue_capabilities()
    count, areas = m.capability_stats(caps)
    deck = {
        "slides": [
            {
                "_id": "s04 capabilities",
                "elements": [
                    {"type": "text", "paras": [{"runs": [{"t": "35+ capabilities across 10 outcome areas"}]}]}
                ],
            },
            {"_id": "s07 close", "elements": []},
        ]
    }
    m.update_onboarding_deck_content(deck)
    slide = next(item for item in deck["slides"] if item.get("_id") == "s04 capabilities")
    rendered = json.dumps(slide, ensure_ascii=False)
    assert f"{count}+ capabilities across {areas} outcome areas" in rendered


def test_release_identity_change_does_not_create_onboarding_drift() -> None:
    m = load_onboarding()
    original = m.PLATFORM_MANIFEST.read_text(encoding="utf-8")
    baseline = m.fingerprint_capability_sources()
    try:
        data = json.loads(original)
        data["release_id"] = str(data.get("release_id", "")) + "-probe"
        m.PLATFORM_MANIFEST.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        changed = m.fingerprint_capability_sources()
        assert changed == baseline
    finally:
        m.PLATFORM_MANIFEST.write_text(original, encoding="utf-8")


def main() -> int:
    tests = [
        test_runtime_surface_slide_uses_canonical_manifest,
        test_capability_footer_uses_live_catalogue_counts,
        test_capability_slide_summary_uses_live_catalogue_counts,
        test_release_identity_change_does_not_create_onboarding_drift,
    ]
    for fn in tests:
        fn()
        print("PASS", fn.__name__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
