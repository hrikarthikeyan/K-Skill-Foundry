#!/usr/bin/env python3
"""Focused tests for the hybrid contract (Brand Presentation recovery, Slices 4-5).

Run: python3 .cursor/skills/brand-presentation/test_hybrid_render.py

Requires python-pptx. If unimportable, every test reports BLOCKED rather
than a false PASS. Also requires the pinned BrandPresentationAgent managed
checkout to exist and pass preflight (freeform_connector refuses to import
render_deck.py otherwise) -- if preflight does not report READY, the
freeform-specific tests report BLOCKED with that reason; the pure
template-native test (which does not touch the checkout) is unaffected.

Test-runner contract: a test function may `return "BLOCKED: <reason>"` or
`return "PENDING: <reason>"` to short-circuit. main() reports that tag
verbatim and counts it as neither PASS nor FAIL -- fixing a real bug where
an early `print("BLOCKED ...")` + bare `return` was still reported as PASS
by the old runner.

Known, disclosed environment gap: matplotlib/numpy (chart_frame's actual
chart-generation dependency) are not available in any interpreter this
session may use (not installed anywhere ungoverned on this machine; the
quarantined environment that does have them is deliberately not used).
chart_frame's WIRING (embedding a produced PNG onto a real layout) is
proven directly. chart_frame's GENERATION step is proven to fail closed
(a real failure, not simulated) rather than proven to succeed -- see
test_chart_frame_generation_fails_closed_without_matplotlib and the Slice 5
report.
"""

from __future__ import annotations

import os
import subprocess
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
    import hybrid_render as hr
    import freeform_connector as freeform

    return tf, hr, freeform


def _default_template_fixture(tmp_dir):
    from pptx import Presentation

    path = Path(tmp_dir) / "default-fixture.pptx"
    Presentation().save(str(path))
    return path


def _checkout_preflight_ready():
    result = subprocess.run([sys.executable, str(SKILL_DIR / "preflight.py")], capture_output=True, text=True)
    return result.returncode == 0


_NOT_READY = "BLOCKED: preflight did not report READY for the managed BrandPresentationAgent checkout"


# --- standard slide still uses real layout/placeholders (unchanged Slice 3 path) --


def test_standard_slide_still_uses_real_layout_and_placeholders():
    tf, hr, _freeform = load_modules()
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
        hr.render_hybrid_deck(str(template), deck, str(out_path))
        reopened = tf.open_template(out_path)
        slide = reopened.slides[-1]
        title_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 0][0]
    assert slide.slide_layout.name == "Title Slide"
    assert title_ph.text_frame.text == "Opening"


import base64

_ONE_PX_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def test_image_binding_inserts_a_real_image_alongside_placeholders():
    tf, hr, _freeform = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        image_path = Path(tmp) / "pic.png"
        image_path.write_bytes(_ONE_PX_PNG)
        deck = {
            "slides": [
                {
                    "layout": "Picture with Caption",
                    "placeholder_bindings": {"0": "heading"},
                    "images": {"1": str(image_path)},
                    "elements": [{"type": "text", "heading": "With a real photo"}],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        hr.render_hybrid_deck(str(template), deck, str(out_path))
        slide = tf.open_template(out_path).slides[-1]
        title_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 0][0]
        pic_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 1][0]
    assert title_ph.text_frame.text == "With a real photo"
    assert pic_ph.image is not None


# --- kpi_grid / quadrant still work (Slice 4, re-verified under Slice 5's connector) --


def test_kpi_grid_freeform_renders_on_a_real_layout():
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, _freeform = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        deck = {
            "slides": [
                {
                    "layout": "Title Only",
                    "placeholder_bindings": {"0": "heading"},
                    "elements": [{"type": "text", "heading": "Key metrics"}],
                    "freeform": [
                        {
                            "type": "kpi_grid",
                            "x": 0.6,
                            "y": 2.0,
                            "w": 12.1,
                            "h": 3.0,
                            "tiles": [{"value": "42%", "label": "Adoption"}, {"value": "3.2x", "label": "Velocity"}],
                        }
                    ],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        hr.render_hybrid_deck(str(template), deck, str(out_path))
        reopened = tf.open_template(out_path)
        slide = reopened.slides[-1]
    assert slide.slide_layout.name == "Title Only"
    assert len(slide.shapes) > 1, "expected kpi_grid to add freeform shapes to the slide"


def test_quadrant_freeform_renders_on_a_real_layout():
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, _freeform = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        deck = {
            "slides": [
                {
                    "layout": "Title Only",
                    "placeholder_bindings": {"0": "heading"},
                    "elements": [{"type": "text", "heading": "Positioning"}],
                    "freeform": [
                        {
                            "type": "quadrant",
                            "x": 0.6,
                            "y": 1.5,
                            "w": 6.0,
                            "h": 5.0,
                            "items": [{"label": "Us", "qx": 0.7, "qy": 0.8, "color": "$twilight"}],
                        }
                    ],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        hr.render_hybrid_deck(str(template), deck, str(out_path))
        reopened = tf.open_template(out_path)
        slide = reopened.slides[-1]
    assert slide.slide_layout.name == "Title Only"
    assert len(slide.shapes) > 1, "expected quadrant to add freeform shapes to the slide"


# --- hub_spoke works using the existing asset path --------------------------


def test_hub_spoke_renders_using_the_existing_asset_path():
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, _freeform = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        deck = {
            "slides": [
                {
                    "layout": "Title Only",
                    "placeholder_bindings": {"0": "heading"},
                    "elements": [{"type": "text", "heading": "Connected platform"}],
                    "freeform": [
                        {
                            "type": "hub_spoke",
                            "cx": 6.5,
                            "cy": 4.0,
                            "radius": 1.8,
                            # real icon ids, taken from the pinned checkout's own
                            # deck-architecture.json example, resolved against its
                            # real assets/icons/ library -- not invented.
                            "hub": {"label": "Connected platform", "icon": "cloud"},
                            "spokes": [
                                {"label": "Design", "icon": "design"},
                                {"label": "Ops", "icon": "gear"},
                            ],
                        }
                    ],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        hr.render_hybrid_deck(str(template), deck, str(out_path))
        reopened = tf.open_template(out_path)
        slide = reopened.slides[-1]
    assert slide.slide_layout.name == "Title Only"
    # hub circle + hub icon + hub label + 2x(connector + spoke circle + spoke icon + spoke label)
    assert len(slide.shapes) >= 10, "expected hub_spoke to add real hub/spoke/icon shapes"


# --- missing hub_spoke asset fails clearly, never silently omitted ---------


def test_hub_spoke_missing_icon_asset_fails_clearly():
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, freeform = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        deck = {
            "slides": [
                {
                    "layout": "Blank",
                    "freeform": [
                        {
                            "type": "hub_spoke",
                            "cx": 5,
                            "cy": 4,
                            "radius": 1.5,
                            "hub": {"label": "X", "icon": "definitely-not-a-real-icon-id"},
                            "spokes": [],
                        }
                    ],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        try:
            hr.render_hybrid_deck(str(template), deck, str(out_path))
            raised = False
        except freeform.FreeformConnectorError as exc:
            raised = True
            message = str(exc)
    assert raised, "expected a clear failure for a missing hub_spoke icon asset, not a silently omitted icon"
    assert "definitely-not-a-real-icon-id" in message


# --- chart_frame works using the existing chart path (embedding half) ------


def test_chart_frame_embeds_a_produced_chart_image():
    """Proves the embedding half of the chart_frame connection: given a
    real PNG at the path the connector expects, the pinned _chart_frame
    correctly draws the title banner and embeds it on a real-layout slide.
    Uses a PIL-generated stand-in image, NOT scripts/make_chart.py's own
    output -- matplotlib/numpy are not available in any interpreter this
    session may use (see module docstring); the generation half is instead
    proven to fail closed below, using its own real (unmocked) failure."""
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, freeform = load_modules()
    from PIL import Image

    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        stand_in_png = Path(tmp) / "stand-in-chart.png"
        Image.new("RGB", (400, 200), color=(200, 200, 200)).save(stand_in_png)

        rd_module = freeform.load_render_deck_module()
        brand = freeform.make_brand(rd_module)
        prs = tf.open_template(template)
        slide = prs.slides.add_slide(tf.get_layout_by_name(prs, "Blank"))
        el = {"type": "chart_frame", "x": 0.6, "y": 0.6, "w": 6.0, "h": 3.0, "title": "Adoption over time", "image": str(stand_in_png)}
        rd_module._chart_frame(slide, brand, el, str(tmp))
    assert len(slide.shapes) >= 2, "expected a title banner shape plus the embedded chart picture"


def test_chart_frame_generation_fails_closed_without_matplotlib():
    """Real (not simulated) proof of fail-closed behavior: this development
    environment genuinely has no matplotlib available anywhere governed, so
    invoking the real scripts/make_chart.py genuinely fails -- and that
    failure must surface clearly, never as a silently empty chart frame."""
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, freeform = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        deck = {
            "slides": [
                {
                    "layout": "Blank",
                    "freeform": [
                        {
                            "type": "chart_frame",
                            "x": 0.6,
                            "y": 0.6,
                            "w": 6.0,
                            "h": 3.0,
                            "title": "Adoption",
                            "chart_spec": {
                                "type": "bar",
                                "categories": ["Q1", "Q2"],
                                "series": [{"name": "Adoption", "values": [10, 20]}],
                            },
                        }
                    ],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        try:
            hr.render_hybrid_deck(str(template), deck, str(out_path))
            raised = False
            message = ""
        except freeform.FreeformConnectorError as exc:
            raised = True
            message = str(exc)
    assert raised, "chart generation must fail closed, never silently produce an empty chart frame"
    assert not out_path.exists(), "no output should be written when chart generation fails mid-slide"
    # confirm the failure is about the chart tool/matplotlib, not a silent
    # reroute through the license-blocked packages
    for blocked_name in ("fitz", "svglib", "reportlab"):
        assert blocked_name not in message.lower(), message


# --- unsupported/unmigrated type still fails clearly ------------------------


def test_unsupported_freeform_type_fails_clearly():
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, freeform = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        deck = {"slides": [{"layout": "Blank", "freeform": [{"type": "not_a_connected_freeform_type"}]}]}
        out_path = Path(tmp) / "out.pptx"
        try:
            hr.render_hybrid_deck(str(template), deck, str(out_path))
            raised = False
        except freeform.FreeformConnectorError as exc:
            raised = True
            message = str(exc)
    assert raised, "expected a clear failure for a freeform type this connector does not support"
    assert "not_a_connected_freeform_type" in message


# --- no pymupdf/svglib/reportlab import is required -------------------------


def test_no_problematic_dependency_is_required():
    """Poison-pill proof: block fitz/svglib/reportlab from being importable
    at all (sys.modules[name] = None makes any `import name` raise
    ImportError), then run the hybrid path for the three freeform types that
    do not depend on chart generation (kpi_grid, quadrant, hub_spoke -- all
    real, using a real icon asset), and confirm it still succeeds."""
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, _freeform = load_modules()
    blocked = ("fitz", "svglib", "svglib.svglib", "reportlab", "reportlab.graphics")
    previous = {name: sys.modules.get(name, "__absent__") for name in blocked}
    for name in blocked:
        sys.modules[name] = None
    try:
        with tempfile.TemporaryDirectory() as tmp:
            template = _default_template_fixture(tmp)
            deck = {
                "slides": [
                    {
                        "layout": "Blank",
                        "freeform": [
                            {"type": "kpi_grid", "x": 0.6, "y": 0.6, "w": 6.0, "h": 1.5, "tiles": [{"value": "1", "label": "A"}]},
                            {"type": "quadrant", "x": 0.6, "y": 2.3, "w": 4.0, "h": 3.0, "items": []},
                            {
                                "type": "hub_spoke",
                                "cx": 9.5,
                                "cy": 4.0,
                                "radius": 1.2,
                                "hub": {"label": "X", "icon": "cloud"},
                                "spokes": [{"label": "Y", "icon": "gear"}],
                            },
                        ],
                    }
                ]
            }
            out_path = Path(tmp) / "out.pptx"
            hr.render_hybrid_deck(str(template), deck, str(out_path))
            assert out_path.is_file()
    finally:
        for name, value in previous.items():
            if value == "__absent__":
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value


# --- layout inventory survives ----------------------------------------------


def test_layout_inventory_survives_hybrid_render():
    if not _checkout_preflight_ready():
        return _NOT_READY
    tf, hr, _freeform = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        original = set(tf.list_layout_names(tf.open_template(template)))
        deck = {
            "slides": [
                {
                    "layout": "Title Only",
                    "placeholder_bindings": {"0": "heading"},
                    "elements": [{"type": "text", "heading": "X"}],
                    "freeform": [
                        {"type": "kpi_grid", "x": 0.6, "y": 2.0, "w": 6.0, "h": 2.0, "tiles": [{"value": "1", "label": "A"}]},
                        {
                            "type": "hub_spoke",
                            "cx": 9.5,
                            "cy": 4.0,
                            "radius": 1.0,
                            "hub": {"label": "X"},
                            "spokes": [{"label": "Y"}],
                        },
                    ],
                }
            ]
        }
        out_path = Path(tmp) / "out.pptx"
        hr.render_hybrid_deck(str(template), deck, str(out_path))
        reopened_names = set(tf.list_layout_names(tf.open_template(out_path)))
    assert original == reopened_names, (original, reopened_names)


# --- Pilot: standard + freeform slides against the real Autodesk template ---


def test_pilot_hybrid_deck_against_real_autodesk_template():
    """Covers kpi_grid, quadrant, and hub_spoke end to end against the real
    template (all three succeed with no matplotlib dependency). chart_frame
    is attempted too but is expected to fail generation in this environment
    (no matplotlib available anywhere governed) -- that failure is reported,
    not hidden, and does not fail this test; see the module docstring and
    the two dedicated chart_frame tests above for what IS proven about it.
    """
    pilot_path = os.environ.get("BRAND_PRESENTATION_PILOT_TEMPLATE")
    if not pilot_path or not Path(pilot_path).is_file():
        return "PENDING: no BRAND_PRESENTATION_PILOT_TEMPLATE available locally"
    if not _checkout_preflight_ready():
        return _NOT_READY

    tf, hr, freeform = load_modules()
    original_layout_names = set(tf.list_layout_names(tf.open_template(pilot_path)))

    deck = {
        "slides": [
            {
                "layout": "Title Slide 1 (Dark)",
                "placeholder_bindings": {"12": "title"},
                "elements": [{"type": "title_slide", "title": [{"t": "Q3 Business Review"}]}],
            },
            {
                "layout": "4_Title and Content - 1 Column",
                "placeholder_bindings": {"0": "heading"},
                "elements": [{"type": "text", "heading": "Program health"}],
                "freeform": [
                    {
                        "type": "kpi_grid",
                        "x": 0.6,
                        "y": 2.6,
                        "w": 12.1,
                        "h": 2.0,
                        "tiles": [{"value": "92%", "label": "On track"}, {"value": "4", "label": "Open risks"}],
                    }
                ],
            },
            {
                "layout": "Title Only",
                "placeholder_bindings": {"0": "heading"},
                "elements": [{"type": "text", "heading": "Ecosystem"}],
                "freeform": [
                    {
                        "type": "hub_spoke",
                        "cx": 6.5,
                        "cy": 4.2,
                        "radius": 1.8,
                        "hub": {"label": "Platform", "icon": "cloud"},
                        "spokes": [{"label": "Design", "icon": "design"}, {"label": "Ops", "icon": "gear"}],
                    }
                ],
            },
            {
                "layout": "Title Only",
                "placeholder_bindings": {"0": "heading"},
                "elements": [{"type": "text", "heading": "Positioning"}],
                "freeform": [
                    {
                        "type": "quadrant",
                        "x": 0.6,
                        "y": 1.5,
                        "w": 6.0,
                        "h": 5.0,
                        "items": [{"label": "Us", "qx": 0.7, "qy": 0.8}],
                    }
                ],
            },
        ]
    }

    with tempfile.TemporaryDirectory() as tmp:
        out_path = Path(tmp) / "pilot-hybrid.pptx"
        hr.render_hybrid_deck(pilot_path, deck, str(out_path))
        reopened = tf.open_template(out_path)
        all_slides = list(reopened.slides)
        reopened_layout_names = set(tf.list_layout_names(reopened))

    # render_hybrid_deck() now calls clear_slides() before adding new slides
    # (this template shipped with its own example slides -- they must not
    # leak into a generated deck), so the output has ONLY the new slides.
    assert len(all_slides) == 4, "clear_slides() must remove pre-existing slides; expected only the 4 new ones"
    new_slides = all_slides
    expected_layouts = [
        "Title Slide 1 (Dark)",
        "4_Title and Content - 1 Column",
        "Title Only",
        "Title Only",
    ]
    for slide, expected in zip(new_slides, expected_layouts):
        assert slide.slide_layout.name == expected, (slide.slide_layout.name, expected)
        print("Pilot slide layout: %r" % slide.slide_layout.name)

    assert new_slides[1].placeholders and len(new_slides[1].shapes) > 1  # kpi_grid added shapes
    assert len(new_slides[2].shapes) >= 10  # hub_spoke added hub/spoke/icon shapes
    assert len(new_slides[3].shapes) > 1  # quadrant added shapes

    assert original_layout_names == reopened_layout_names, "all template layouts must remain available"
    print("Layout inventory preserved: %d layouts" % len(reopened_layout_names))

    # chart_frame: attempted, reported, not hidden -- expected to fail in
    # this environment (no matplotlib anywhere governed on this machine).
    try:
        chart_deck = {
            "slides": [
                {
                    # a real layout from this template, not a python-pptx-default
                    # name like "Blank" -- this pilot template has no such layout.
                    "layout": "Title Only",
                    "freeform": [
                        {
                            "type": "chart_frame",
                            "x": 0.6,
                            "y": 0.6,
                            "w": 6.0,
                            "h": 3.0,
                            "title": "Adoption",
                            "chart_spec": {"type": "bar", "categories": ["Q1"], "series": [{"name": "S", "values": [1]}]},
                        }
                    ],
                }
            ]
        }
        hr.render_hybrid_deck(pilot_path, chart_deck, str(Path(tempfile.mkdtemp()) / "chart-attempt.pptx"))
        print("Pilot chart_frame: succeeded (matplotlib was available)")
    except freeform.FreeformConnectorError as exc:
        print("Pilot chart_frame: generation failed as expected in this environment (%s)" % str(exc)[:120])


def main() -> int:
    tests = [
        test_standard_slide_still_uses_real_layout_and_placeholders,
        test_image_binding_inserts_a_real_image_alongside_placeholders,
        test_kpi_grid_freeform_renders_on_a_real_layout,
        test_quadrant_freeform_renders_on_a_real_layout,
        test_hub_spoke_renders_using_the_existing_asset_path,
        test_hub_spoke_missing_icon_asset_fails_clearly,
        test_chart_frame_embeds_a_produced_chart_image,
        test_chart_frame_generation_fails_closed_without_matplotlib,
        test_unsupported_freeform_type_fails_clearly,
        test_no_problematic_dependency_is_required,
        test_layout_inventory_survives_hybrid_render,
        test_pilot_hybrid_deck_against_real_autodesk_template,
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
