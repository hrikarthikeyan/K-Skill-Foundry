#!/usr/bin/env python3
"""Focused tests for deck_bridge.py (Brand Presentation recovery, Slice 3).

Run: python3 .cursor/skills/brand-presentation/test_deck_bridge.py

Requires python-pptx. If unimportable, every test reports BLOCKED rather
than a false PASS.

Tests 1-6 use python-pptx's own bundled default template as a portable
fixture (its "Title Slide" and "Title and Content" / "Comparison" layouts
stand in for real Autodesk layouts). A separate pilot test additionally
renders a small representative 4-slide deck against a real Autodesk
template when BRAND_PRESENTATION_PILOT_TEMPLATE is set and exists locally --
no customer/Autodesk asset path is hardcoded here.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent

try:
    import pptx  # noqa: F401

    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False


def load_modules():
    if str(SKILL_DIR) not in sys.path:
        sys.path.insert(0, str(SKILL_DIR))
    import template_foundation as tf
    import deck_bridge as bridge

    return tf, bridge


def _default_template_fixture(tmp_dir):
    from pptx import Presentation

    path = Path(tmp_dir) / "default-fixture.pptx"
    Presentation().save(str(path))
    return path


# --- 1: existing standard-slide content is bridged to real placeholders ----


def test_existing_content_is_bridged_to_real_placeholders():
    _tf, bridge = load_modules()
    slide = {
        "layout": "Title Slide",
        "placeholder_bindings": {"0": "title", "1": "subtitle"},
        "elements": [
            {"type": "title_slide", "title": [{"t": "Q3"}, {"t": "Roadmap"}], "subtitle": "Consulting readout"}
        ],
    }
    spec = bridge.bridge_slide(slide)
    assert spec["layout"] == "Title Slide"
    assert spec["placeholders"]["0"] == "Q3 Roadmap"
    assert spec["placeholders"]["1"] == "Consulting readout"


# --- 2: title slide uses requested real layout ------------------------------


def test_title_slide_uses_requested_real_layout():
    tf, bridge = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        deck = {
            "slides": [
                {
                    "layout": "Title Slide",
                    "placeholder_bindings": {"0": "title"},
                    "elements": [{"type": "title_slide", "title": [{"t": "Opening"}]}],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        bridge.render_bridged_deck(str(template), deck, str(out_path))
        slide = tf.open_template(out_path).slides[-1]
    assert slide.slide_layout.name == "Title Slide"


# --- 3: content slide uses requested real layout ----------------------------


def test_content_slide_uses_requested_real_layout():
    tf, bridge = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        deck = {
            "slides": [
                {
                    "layout": "Title and Content",
                    "placeholder_bindings": {"0": "heading", "1": "body"},
                    "elements": [
                        {"type": "text", "heading": "Why template-native"},
                        {"type": "text", "body": "Real layouts, real placeholders."},
                    ],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        bridge.render_bridged_deck(str(template), deck, str(out_path))
        reopened = tf.open_template(out_path)
        slide = reopened.slides[-1]
        title_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 0][0]
        body_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 1][0]
    assert slide.slide_layout.name == "Title and Content"
    assert title_ph.text_frame.text == "Why template-native"
    assert body_ph.text_frame.text == "Real layouts, real placeholders."


# --- 4: unsupported slide type fails clearly --------------------------------


def test_unsupported_slide_type_fails_clearly():
    _tf, bridge = load_modules()
    deck = {"slides": [{"layout": "Blank", "elements": [{"type": "kpi_grid", "items": []}]}]}
    try:
        bridge.bridge_deck(deck)
        raised = False
    except bridge.TemplateFoundationError as exc:
        raised = True
        message = str(exc)
    assert raised, "expected a clear failure for an unsupported (not-yet-migrated) element type"
    assert "kpi_grid" in message


# --- content-loss guard: end_slide tagline must be bound, never dropped ----


def test_end_slide_with_unbound_tagline_fails_clearly():
    _tf, bridge = load_modules()
    slide = {
        "layout": "Blank",  # zero-placeholder layout
        "elements": [{"type": "end_slide", "tagline": "Make Anything"}],
        # no placeholder_bindings at all -- the tagline would be silently dropped
    }
    try:
        bridge.bridge_slide(slide)
        raised = False
    except bridge.TemplateFoundationError as exc:
        raised = True
        message = str(exc)
    assert raised, "expected a clear failure instead of silently dropping a non-empty tagline"
    assert "tagline" in message


def test_end_slide_without_dynamic_tagline_is_allowed():
    _tf, bridge = load_modules()
    slide = {"layout": "Blank", "elements": [{"type": "end_slide"}]}
    spec = bridge.bridge_slide(slide)
    assert spec == {"layout": "Blank", "placeholders": {}}


# --- 5: changing layout metadata changes the actual saved layout -----------


def test_changing_layout_metadata_changes_saved_layout():
    tf, bridge = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)

        def deck_with_layout(layout_name):
            return {
                "slides": [
                    {
                        "layout": layout_name,
                        "placeholder_bindings": {"0": "heading"},
                        "elements": [{"type": "text", "heading": "Same logical slide"}],
                    }
                ]
            }

        out_a = Path(tmp) / "version-a.pptx"
        bridge.render_bridged_deck(str(template), deck_with_layout("Title and Content"), str(out_a))
        slide_a = tf.open_template(out_a).slides[-1]

        out_b = Path(tmp) / "version-b.pptx"
        bridge.render_bridged_deck(str(template), deck_with_layout("Comparison"), str(out_b))
        slide_b = tf.open_template(out_b).slides[-1]

    assert slide_a.slide_layout.name == "Title and Content", slide_a.slide_layout.name
    assert slide_b.slide_layout.name == "Comparison", slide_b.slide_layout.name


# --- 6: template layout inventory survives ----------------------------------


def test_template_layout_inventory_survives():
    tf, bridge = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        original = set(tf.list_layout_names(tf.open_template(template)))

        deck = {
            "slides": [
                {"layout": "Title Slide", "placeholder_bindings": {"0": "title"},
                 "elements": [{"type": "title_slide", "title": [{"t": "X"}]}]}
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        bridge.render_bridged_deck(str(template), deck, str(out_path))

        reopened = set(tf.list_layout_names(tf.open_template(out_path)))
    assert original == reopened, (original, reopened)


# --- Pilot: a small representative deck against the real Autodesk template -


def _pilot_deck(layouts):
    return {
        "slides": [
            {
                "layout": layouts["title"],
                "placeholder_bindings": {"12": "title"},
                "elements": [{"type": "title_slide", "title": [{"t": "AI-Native Transformation"}]}],
            },
            {
                "layout": layouts["agenda"],
                "placeholder_bindings": {"0": "title", "28": "items"},
                "elements": [
                    {
                        "type": "agenda_slide",
                        "title": "Agenda",
                        "items": ["Current state", "Target architecture", "Migration plan", "Next steps"],
                    }
                ],
            },
            {
                "layout": layouts["content"],
                "placeholder_bindings": {"0": "heading", "1": "body"},
                "elements": [
                    {"type": "text", "heading": "Why template-native rendering"},
                    {
                        "type": "text",
                        "body": "Real Autodesk layouts let consultants use PowerPoint's native Layout "
                        "function and benefit from centrally updated templates.",
                    },
                ],
            },
            {
                # "End Slide" has zero placeholders -- valid only when there is no
                # dynamic tagline to carry (its brand lockup is baked into the
                # layout's own artwork). No "tagline" field here, deliberately.
                "layout": layouts["end"],
                "elements": [{"type": "end_slide"}],
            },
        ]
    }


def test_pilot_deck_against_real_autodesk_template():
    pilot_path = os.environ.get("BRAND_PRESENTATION_PILOT_TEMPLATE")
    if not pilot_path or not Path(pilot_path).is_file():
        return "PENDING: no BRAND_PRESENTATION_PILOT_TEMPLATE available locally"

    tf, bridge = load_modules()
    layouts = {
        "title": "Title Slide 1 (Dark)",
        "agenda": "Agenda Slide 1",
        "content": "4_Title and Content - 1 Column",
        "end": "End Slide",
    }
    deck = _pilot_deck(layouts)
    original_layout_names = set(tf.list_layout_names(tf.open_template(pilot_path)))

    with tempfile.TemporaryDirectory() as tmp:
        out_path = Path(tmp) / "pilot-deck.pptx"
        bridge.render_bridged_deck(pilot_path, deck, str(out_path))
        reopened = tf.open_template(out_path)
        all_slides = list(reopened.slides)
        reopened_layout_names = set(tf.list_layout_names(reopened))

    # The pilot template is a real working file that ships with its own
    # example slides. render_bridged_deck() -> render_slides() now calls
    # clear_slides() before adding new ones, so the output must contain
    # ONLY our 4 new slides, not the file's original slide count plus 4.
    assert len(all_slides) == 4, "clear_slides() must remove pre-existing slides; expected only the 4 new ones"
    slides = all_slides
    for slide, expected_layout in zip(slides, layouts.values()):
        print("Pilot slide layout: %r -> saved as %r" % (expected_layout, slide.slide_layout.name))
        assert slide.slide_layout.name == expected_layout

    title_ph = [p for p in slides[0].placeholders if p.placeholder_format.idx == 12][0]
    assert title_ph.text_frame.text == "AI-Native Transformation"

    agenda_items_ph = [p for p in slides[1].placeholders if p.placeholder_format.idx == 28][0]
    assert "Current state" in agenda_items_ph.text_frame.text

    heading_ph = [p for p in slides[2].placeholders if p.placeholder_format.idx == 0][0]
    assert heading_ph.text_frame.text == "Why template-native rendering"

    assert original_layout_names == reopened_layout_names, "template layout inventory must survive"
    print("Pilot layout inventory preserved: %d layouts" % len(reopened_layout_names))


def main() -> int:
    tests = [
        test_existing_content_is_bridged_to_real_placeholders,
        test_title_slide_uses_requested_real_layout,
        test_content_slide_uses_requested_real_layout,
        test_unsupported_slide_type_fails_clearly,
        test_end_slide_with_unbound_tagline_fails_clearly,
        test_end_slide_without_dynamic_tagline_is_allowed,
        test_changing_layout_metadata_changes_saved_layout,
        test_template_layout_inventory_survives,
        test_pilot_deck_against_real_autodesk_template,
    ]
    if not PPTX_AVAILABLE:
        for test in tests:
            print("BLOCKED %s: python-pptx is not importable in this interpreter" % test.__name__)
        print("\nOverall: BLOCKED -- these tests validate python-pptx-dependent code and cannot run without it.")
        return 2

    failed = 0
    for test in tests:
        name = test.__name__
        try:
            result = test()
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL %s: %s" % (name, exc))
            continue
        if isinstance(result, str) and (result.startswith("BLOCKED") or result.startswith("PENDING")):
            tag, _, detail = result.partition(":")
            print("%s %s: %s" % (tag.strip(), name, detail.strip()))
        else:
            print("PASS %s" % name)

    print("\nOverall: %s" % ("PASS" if not failed else "FAIL"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
