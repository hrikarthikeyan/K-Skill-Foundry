#!/usr/bin/env python3
"""Focused tests for template_native_render.py (Brand Presentation recovery, Slice 2).

Run: python3 .cursor/skills/brand-presentation/test_template_native_render.py

Requires python-pptx (it is what's under test). If unimportable, every test
reports BLOCKED rather than a false PASS.

Tests 1-4 and 6 use python-pptx's own bundled default template as a portable
fixture. Test 5 (the core "change layout -> regenerate -> new real layout"
requirement) additionally pilots against a real Autodesk template when
BRAND_PRESENTATION_PILOT_TEMPLATE is set and exists locally -- no path to any
customer/Autodesk asset is hardcoded here.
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
    # Plain `import` via sys.path, not importlib.util.spec_from_file_location:
    # template_native_render.py imports template_foundation the same way, so
    # this must match or `except tf.TemplateFoundationError` here would never
    # catch the (distinct) class template_native_render.py actually raises.
    if str(SKILL_DIR) not in sys.path:
        sys.path.insert(0, str(SKILL_DIR))
    import template_foundation as tf
    import template_native_render as tnr
    return tf, tnr


def _default_template_fixture(tmp_dir):
    from pptx import Presentation

    path = Path(tmp_dir) / "default-fixture.pptx"
    Presentation().save(str(path))
    return path


def test_real_layout_is_used():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        out_path = Path(tmp) / "out.pptx"
        tnr.render_slides(str(template), [{"layout": "Title and Content", "placeholders": {}}], str(out_path))
        reopened = tf.open_template(out_path)
        slide = reopened.slides[-1]
    assert slide.slide_layout.name == "Title and Content", slide.slide_layout.name


def test_text_reaches_a_real_placeholder():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        out_path = Path(tmp) / "out.pptx"
        tnr.render_slides(
            str(template),
            [{"layout": "Title Slide", "placeholders": {"0": "Q3 Roadmap", "1": "Consulting readout"}}],
            str(out_path),
        )
        reopened = tf.open_template(out_path)
        slide = reopened.slides[-1]
        title = [p for p in slide.placeholders if p.placeholder_format.idx == 0][0]
        subtitle = [p for p in slide.placeholders if p.placeholder_format.idx == 1][0]
    assert title.text_frame.text == "Q3 Roadmap"
    assert subtitle.text_frame.text == "Consulting readout"


def test_missing_layout_fails():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        out_path = Path(tmp) / "out.pptx"
        try:
            tnr.render_slides(str(template), [{"layout": "Not A Real Layout", "placeholders": {}}], str(out_path))
            raised = False
        except tf.TemplateFoundationError:
            raised = True
    assert raised, "expected a clear failure for an unknown layout"
    assert not out_path.exists(), "no output should be written when a layout is invalid"


def test_missing_or_non_text_placeholder_fails_clearly():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        out_path = Path(tmp) / "out.pptx"

        # (a) placeholder idx that does not exist on this layout
        try:
            tnr.render_slides(str(template), [{"layout": "Title Only", "placeholders": {"999": "x"}}], str(out_path))
            raised_missing = False
        except tf.TemplateFoundationError:
            raised_missing = True
        assert raised_missing, "expected a clear failure for an unknown placeholder idx"

        # (b) placeholder that exists but is not text-capable (PICTURE)
        try:
            tnr.render_slides(
                str(template), [{"layout": "Picture with Caption", "placeholders": {"1": "not a picture"}}], str(out_path)
            )
            raised_non_text = False
        except tf.TemplateFoundationError:
            raised_non_text = True
        assert raised_non_text, "expected a clear failure for a non-text-capable placeholder"


def test_changing_layout_changes_the_saved_layout():
    """The core Slice 2 requirement: same logical slide, layout A vs layout B,
    each independently regenerated, save/reopen reports the newly chosen
    real layout -- not the previous one, not a fallback."""
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)

        spec_a = [{"layout": "Title and Content", "placeholders": {"0": "Same logical slide"}}]
        out_a = Path(tmp) / "version-a.pptx"
        tnr.render_slides(str(template), spec_a, str(out_a))
        slide_a = tf.open_template(out_a).slides[-1]

        spec_b = [{"layout": "Comparison", "placeholders": {"0": "Same logical slide"}}]
        out_b = Path(tmp) / "version-b.pptx"
        tnr.render_slides(str(template), spec_b, str(out_b))
        slide_b = tf.open_template(out_b).slides[-1]

    assert slide_a.slide_layout.name == "Title and Content", slide_a.slide_layout.name
    assert slide_b.slide_layout.name == "Comparison", slide_b.slide_layout.name


import base64

_ONE_PX_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def _write_test_png(tmp_dir):
    path = Path(tmp_dir) / "test-image.png"
    path.write_bytes(_ONE_PX_PNG)
    return path


def test_image_inserted_into_real_picture_placeholder():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        image_path = _write_test_png(tmp)
        out_path = Path(tmp) / "out.pptx"
        tnr.render_slides(
            str(template),
            [{"layout": "Picture with Caption", "placeholders": {"0": "Title"}, "images": {"1": str(image_path)}}],
            str(out_path),
        )
        slide = tf.open_template(out_path).slides[-1]
    pic_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 1][0]
    assert pic_ph.image is not None, "expected the placeholder to now hold a real image"


def test_image_into_non_picture_placeholder_fails_clearly():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        image_path = _write_test_png(tmp)
        out_path = Path(tmp) / "out.pptx"
        try:
            tnr.render_slides(
                str(template),
                [{"layout": "Picture with Caption", "images": {"0": str(image_path)}}],  # idx 0 is TITLE
                str(out_path),
            )
            raised = False
        except tf.TemplateFoundationError as exc:
            raised = True
            message = str(exc)
    assert raised, "expected TemplateFoundationError for a non-picture placeholder idx"
    assert "not a picture placeholder" in message


def test_numbered_placeholder_gets_real_numbering_not_a_bullet():
    from pptx.oxml.ns import qn

    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        out_path = Path(tmp) / "out.pptx"
        tnr.render_slides(
            str(template),
            [{
                "layout": "Title and Content",
                "placeholders": {"1": "Open the workspace\nSay hello\nStart a project"},
                "numbered": {"1": True},
            }],
            str(out_path),
        )
        slide = tf.open_template(out_path).slides[-1]
    body_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 1][0]
    for paragraph in body_ph.text_frame.paragraphs:
        pPr = paragraph._p.find(qn("a:pPr"))
        assert pPr is not None, "expected paragraph properties after numbering"
        assert pPr.find(qn("a:buAutoNum")) is not None, "expected real auto-numbering"
        assert pPr.find(qn("a:buChar")) is None, "must not also carry a bullet character"


def test_numbered_partial_indices_leaves_others_without_a_bullet():
    from pptx.oxml.ns import qn

    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        out_path = Path(tmp) / "out.pptx"
        tnr.render_slides(
            str(template),
            [{
                "layout": "Title and Content",
                "placeholders": {"1": "ChatGPT\nOpen the file\nCopy the text\nConnect the folder"},
                "numbered": {"1": [1, 2, 3]},
            }],
            str(out_path),
        )
        slide = tf.open_template(out_path).slides[-1]
    body_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 1][0]
    paragraphs = list(body_ph.text_frame.paragraphs)
    heading_pPr = paragraphs[0]._p.find(qn("a:pPr"))
    assert heading_pPr.find(qn("a:buNone")) is not None, "heading paragraph must not carry a bullet or number"
    for p in paragraphs[1:]:
        pPr = p._p.find(qn("a:pPr"))
        assert pPr.find(qn("a:buAutoNum")) is not None
        assert pPr.find(qn("a:buChar")) is None


def test_numbered_missing_placeholder_fails_clearly():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        out_path = Path(tmp) / "out.pptx"
        try:
            tnr.render_slides(
                str(template),
                [{"layout": "Title Only", "numbered": {"1": True}}],  # idx 1 was never populated
                str(out_path),
            )
            raised = False
        except tf.TemplateFoundationError as exc:
            raised = True
            message = str(exc)
    assert raised
    assert "was not populated" in message


def test_image_missing_file_fails_clearly():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        out_path = Path(tmp) / "out.pptx"
        try:
            tnr.render_slides(
                str(template),
                [{"layout": "Picture with Caption", "images": {"1": str(Path(tmp) / "does-not-exist.png")}}],
                str(out_path),
            )
            raised = False
        except tf.TemplateFoundationError as exc:
            raised = True
            message = str(exc)
    assert raised, "expected TemplateFoundationError for a missing image file"
    assert "not found" in message


def test_pilot_image_placeholder_against_real_autodesk_template():
    """Insert the real SkillFoundry hero asset (already checked into this
    repo, used by the governed v1.21 onboarding deck for the same purpose)
    into the real Autodesk template's title-slide picture placeholder."""
    pilot_path = os.environ.get("BRAND_PRESENTATION_PILOT_TEMPLATE")
    if not pilot_path or not Path(pilot_path).is_file():
        return "PENDING: no BRAND_PRESENTATION_PILOT_TEMPLATE available locally"

    hero = SKILL_DIR.parent.parent.parent / "skill-foundry-central" / "onboarding" / "ppt" / "assets" / "images" / "ai-skill-foundry-hero.png"
    if not hero.is_file():
        return "PENDING: SkillFoundry hero asset not found at %s" % hero

    tf, tnr = load_modules()
    layout_names = tf.list_layout_names(tf.open_template(pilot_path))
    if "Title Slide 1 (Dark)" not in layout_names:
        return "PENDING: pilot template has no 'Title Slide 1 (Dark)' layout"

    with tempfile.TemporaryDirectory() as tmp:
        out_path = Path(tmp) / "pilot-image.pptx"
        tnr.render_slides(
            pilot_path,
            [{"layout": "Title Slide 1 (Dark)", "images": {"10": str(hero)}}],
            str(out_path),
        )
        slide = tf.open_template(out_path).slides[-1]
    pic_ph = [p for p in slide.placeholders if p.placeholder_format.idx == 10][0]
    assert pic_ph.image is not None


def test_pilot_layout_change_against_real_autodesk_template():
    """Same proof as above, against a real Autodesk template when one is
    locally available. Reports the exact layout names used."""
    pilot_path = os.environ.get("BRAND_PRESENTATION_PILOT_TEMPLATE")
    if not pilot_path or not Path(pilot_path).is_file():
        return "PENDING: no BRAND_PRESENTATION_PILOT_TEMPLATE available locally"

    tf, tnr = load_modules()
    prs_names = tf.list_layout_names(tf.open_template(pilot_path))
    layout_a = next((n for n in prs_names if "Title" in n), prs_names[0])
    layout_b = next((n for n in prs_names if n != layout_a and "Title" not in n), prs_names[-1])

    with tempfile.TemporaryDirectory() as tmp:
        out_a = Path(tmp) / "pilot-version-a.pptx"
        tnr.render_slides(pilot_path, [{"layout": layout_a, "placeholders": {}}], str(out_a))
        slide_a = tf.open_template(out_a).slides[-1]

        out_b = Path(tmp) / "pilot-version-b.pptx"
        tnr.render_slides(pilot_path, [{"layout": layout_b, "placeholders": {}}], str(out_b))
        slide_b = tf.open_template(out_b).slides[-1]

    print("Pilot layout A used: %r -> saved as %r" % (layout_a, slide_a.slide_layout.name))
    print("Pilot layout B used: %r -> saved as %r" % (layout_b, slide_b.slide_layout.name))
    assert slide_a.slide_layout.name == layout_a
    assert slide_b.slide_layout.name == layout_b
    assert slide_a.slide_layout.name != slide_b.slide_layout.name


def test_template_layout_inventory_survives_save_reopen():
    tf, tnr = load_modules()
    with tempfile.TemporaryDirectory() as tmp:
        template = _default_template_fixture(tmp)
        original_layouts = set(tf.list_layout_names(tf.open_template(template)))

        out_path = Path(tmp) / "out.pptx"
        tnr.render_slides(str(template), [{"layout": "Title Only", "placeholders": {}}], str(out_path))

        reopened_layouts = set(tf.list_layout_names(tf.open_template(out_path)))
    assert original_layouts == reopened_layouts, (original_layouts, reopened_layouts)


def main() -> int:
    tests = [
        test_real_layout_is_used,
        test_text_reaches_a_real_placeholder,
        test_missing_layout_fails,
        test_missing_or_non_text_placeholder_fails_clearly,
        test_changing_layout_changes_the_saved_layout,
        test_image_inserted_into_real_picture_placeholder,
        test_image_into_non_picture_placeholder_fails_clearly,
        test_image_missing_file_fails_clearly,
        test_numbered_placeholder_gets_real_numbering_not_a_bullet,
        test_numbered_partial_indices_leaves_others_without_a_bullet,
        test_numbered_missing_placeholder_fails_clearly,
        test_pilot_image_placeholder_against_real_autodesk_template,
        test_pilot_layout_change_against_real_autodesk_template,
        test_template_layout_inventory_survives_save_reopen,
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
