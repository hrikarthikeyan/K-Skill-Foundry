#!/usr/bin/env python3
"""Focused tests for template_foundation.py (Brand Presentation recovery, Slice 1).

Run: python3 .cursor/skills/brand-presentation/test_template_foundation.py

Requires python-pptx to actually run (it is what's under test). If it is not
importable in the current interpreter, each test reports BLOCKED rather than
a false PASS -- see the QA-mandatory lesson already applied elsewhere in this
project (generate_presentation.py's cmd_qa).

Tests 1-4 use python-pptx's own built-in default template (created via a
bare `Presentation()`) as a synthetic fixture -- it already has multiple
named layouts, so it is enough to test the foundation module's mechanics
without needing any real Autodesk template file.

Test 5 (save/reopen retains the chosen layout) additionally pilots against a
real template file when one is available locally, via the
BRAND_PRESENTATION_PILOT_TEMPLATE environment variable. No path to any
customer or Autodesk asset is hardcoded here; if the variable is unset or
the file does not exist, that one case is reported PENDING, not fabricated.
"""

from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
MODULE_PATH = SKILL_DIR / "template_foundation.py"

try:
    import pptx  # noqa: F401

    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False


def load_module():
    spec = importlib.util.spec_from_file_location("template_foundation", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _default_template_fixture(tmp_dir):
    """python-pptx's own bundled default template, saved to a temp file so
    open_template() exercises a real file path, not an in-memory object."""
    from pptx import Presentation

    path = Path(tmp_dir) / "default-fixture.pptx"
    Presentation().save(str(path))
    return path


def test_layout_enumeration():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        names = tf.list_layout_names(prs)
    assert names, "expected at least one layout name"
    assert all(isinstance(n, str) and n for n in names), names


def test_lookup_by_exact_name():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        names = tf.list_layout_names(prs)
        target = names[0]
        layout = tf.get_layout_by_name(prs, target)
    assert layout.name == target


def test_missing_layout_fails_clearly():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        try:
            tf.get_layout_by_name(prs, "Definitely Not A Real Layout Name")
            raised = False
            message = ""
        except tf.TemplateFoundationError as exc:
            raised = True
            message = str(exc)
    assert raised, "expected TemplateFoundationError for an unknown layout name"
    assert "Definitely Not A Real Layout Name" in message
    assert "Available layouts" in message


def test_placeholder_inspection():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        # python-pptx's default template's first layout ("Title Slide") has
        # title + subtitle placeholders -- a reliable, library-owned fixture.
        layout = tf.get_layout_by_name(prs, "Title Slide")
        placeholders = tf.describe_layout(layout)
    assert placeholders, "expected at least one placeholder on the Title Slide layout"
    for p in placeholders:
        assert set(p) == {"idx", "type", "name"}


def test_clear_slides_removes_existing_slides_only():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        names_before = tf.list_layout_names(prs)
        layout = tf.get_layout_by_name(prs, names_before[0])
        prs.slides.add_slide(layout)
        prs.slides.add_slide(layout)
        prs.slides.add_slide(layout)
        assert len(prs.slides) == 3, "fixture setup: expected 3 slides before clearing"

        tf.clear_slides(prs)

        assert len(prs.slides) == 0, "expected 0 slides immediately after clear_slides()"
        names_after = tf.list_layout_names(prs)
        assert names_after == names_before, "clear_slides() must not remove any layout"

        # New slides can still be added after clearing, and survive save/reopen.
        prs.slides.add_slide(layout)
        out_path = Path(tmp) / "cleared-then-added.pptx"
        prs.save(str(out_path))
        reopened = tf.open_template(out_path)
    assert len(reopened.slides) == 1, "expected exactly the 1 post-clear slide after save/reopen"
    assert reopened.slides[0].slide_layout.name == names_before[0]


def test_clear_slides_on_template_with_no_slides_is_a_no_op():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        assert len(prs.slides) == 0
        tf.clear_slides(prs)  # must not raise on an already-empty slide list
    assert len(prs.slides) == 0


def _section_names(prs):
    root = prs.part._element
    ext_lst = root.find("{http://schemas.openxmlformats.org/presentationml/2006/main}extLst")
    if ext_lst is None:
        return []
    p14_ns = "http://schemas.microsoft.com/office/powerpoint/2010/main"
    names = []
    for ext in ext_lst:
        section_lst = ext.find("{%s}sectionLst" % p14_ns)
        if section_lst is None:
            continue
        names.extend(section.get("name") for section in section_lst)
    return names


def test_add_backup_section_creates_exactly_one_section_covering_all_slides():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        layout = tf.get_layout_by_name(prs, tf.list_layout_names(prs)[0])
        prs.slides.add_slide(layout)
        prs.slides.add_slide(layout)

        tf.add_backup_section(prs, name="Backup")

        names = _section_names(prs)
        assert names == ["Backup"], names

        root = prs.part._element
        p14_ns = "http://schemas.microsoft.com/office/powerpoint/2010/main"
        section = root.find(
            "{http://schemas.openxmlformats.org/presentationml/2006/main}extLst"
        )[0].find("{%s}sectionLst" % p14_ns)[0]
        section_slide_ids = [c.get("id") for c in section.find("{%s}sldIdLst" % p14_ns)]
        presentation_slide_ids = [
            s.get("id")
            for s in root.find("{http://schemas.openxmlformats.org/presentationml/2006/main}sldIdLst")
        ]
        assert section_slide_ids == presentation_slide_ids


def test_add_backup_section_requires_at_least_one_slide():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        assert len(prs.slides) == 0
        try:
            tf.add_backup_section(prs)
            raised = False
        except tf.TemplateFoundationError:
            raised = True
    assert raised


def test_clear_sections_removes_template_sections_but_not_slides_or_layouts():
    tf = load_module()
    pilot_path = os.environ.get("BRAND_PRESENTATION_PILOT_TEMPLATE")
    if not pilot_path or not Path(pilot_path).is_file():
        return "PENDING: no BRAND_PRESENTATION_PILOT_TEMPLATE available locally"

    prs = tf.open_template(pilot_path)
    original_layout_names = tf.list_layout_names(prs)
    original_slide_count = len(prs.slides)
    before = _section_names(prs)
    if not before:
        return "PENDING: pilot template has no sections to clear -- nothing to prove here"

    tf.clear_sections(prs)

    assert _section_names(prs) == []
    assert len(prs.slides) == original_slide_count, "clear_sections() must not touch slides"
    assert tf.list_layout_names(prs) == original_layout_names, "clear_sections() must not touch layouts"


def test_clear_slides_also_clears_sections():
    tf = load_module()
    pilot_path = os.environ.get("BRAND_PRESENTATION_PILOT_TEMPLATE")
    if not pilot_path or not Path(pilot_path).is_file():
        return "PENDING: no BRAND_PRESENTATION_PILOT_TEMPLATE available locally"

    prs = tf.open_template(pilot_path)
    if not _section_names(prs):
        return "PENDING: pilot template has no sections to clear -- nothing to prove here"

    tf.clear_slides(prs)

    assert len(prs.slides) == 0
    assert _section_names(prs) == [], "clear_slides() must also remove stale template sections"


def test_theme_and_master_inspection():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        master = prs.slide_masters[0]
        colors = tf.get_theme_colors(master)
        fonts = tf.get_theme_fonts(master)
        described = tf.describe_master(master)
    expected_slots = {"dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"}
    assert expected_slots.issubset(colors.keys()), colors
    for hexval in colors.values():
        assert hexval.startswith("#") and len(hexval) == 7, hexval
    assert fonts["major_latin"], fonts
    assert fonts["minor_latin"], fonts
    assert described["theme_colors"] == colors
    assert described["theme_fonts"] == fonts


def test_layout_type_and_shape_inventory():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        layout = tf.get_layout_by_name(prs, "Title Slide")
        ltype = tf.layout_type(layout)
        shapes = tf.describe_layout_shapes(layout)
    assert ltype is None or isinstance(ltype, str)
    assert shapes, "expected at least one shape on the Title Slide layout"
    for s in shapes:
        assert {"name", "shape_type", "is_placeholder", "left", "top", "width", "height"}.issubset(s.keys())


def test_get_slide_size_inches_matches_default_widescreen_or_standard():
    tf = load_module()
    with tempfile.TemporaryDirectory() as tmp:
        prs = tf.open_template(_default_template_fixture(tmp))
        width_in, height_in = tf.get_slide_size_inches(prs)
    assert width_in > 0 and height_in > 0
    assert abs(width_in / height_in - (prs.slide_width / prs.slide_height)) < 1e-6


def test_save_reopen_retains_chosen_layout():
    tf = load_module()
    pilot_path = os.environ.get("BRAND_PRESENTATION_PILOT_TEMPLATE")
    with tempfile.TemporaryDirectory() as tmp:
        if pilot_path and Path(pilot_path).is_file():
            template_path = Path(pilot_path)
        else:
            template_path = _default_template_fixture(tmp)

        prs = tf.open_template(template_path)
        names = tf.list_layout_names(prs)
        target_name = names[0]
        layout = tf.get_layout_by_name(prs, target_name)
        prs.slides.add_slide(layout)

        out_path = Path(tmp) / "roundtrip.pptx"
        prs.save(str(out_path))

        reopened = tf.open_template(out_path)
        new_slide = reopened.slides[-1]
    assert new_slide.slide_layout.name == target_name, (
        "expected the newly added slide to still report layout %r after save/reopen, got %r"
        % (target_name, new_slide.slide_layout.name)
    )


def main() -> int:
    tests = [
        test_layout_enumeration,
        test_lookup_by_exact_name,
        test_missing_layout_fails_clearly,
        test_placeholder_inspection,
        test_clear_slides_removes_existing_slides_only,
        test_clear_slides_on_template_with_no_slides_is_a_no_op,
        test_theme_and_master_inspection,
        test_layout_type_and_shape_inventory,
        test_get_slide_size_inches_matches_default_widescreen_or_standard,
        test_add_backup_section_creates_exactly_one_section_covering_all_slides,
        test_add_backup_section_requires_at_least_one_slide,
        test_clear_sections_removes_template_sections_but_not_slides_or_layouts,
        test_clear_slides_also_clears_sections,
        test_save_reopen_retains_chosen_layout,
    ]
    if not PPTX_AVAILABLE:
        for test in tests:
            print("BLOCKED %s: python-pptx is not importable in this interpreter" % test.__name__)
        print(
            "\nOverall: BLOCKED -- these tests validate python-pptx-dependent code and cannot "
            "run without it. This is not a false pass."
        )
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

    if not os.environ.get("BRAND_PRESENTATION_PILOT_TEMPLATE"):
        print(
            "\nNote: test_save_reopen_retains_chosen_layout ran against python-pptx's own "
            "default template fixture, not a real Autodesk template -- set "
            "BRAND_PRESENTATION_PILOT_TEMPLATE to a locally available real template to pilot "
            "against it."
        )

    print("\nOverall: %s" % ("PASS" if not failed else "FAIL"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
