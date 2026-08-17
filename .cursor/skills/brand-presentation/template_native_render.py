#!/usr/bin/env python3
"""Template-native standard-slide renderer (Brand Presentation recovery, Slice 2).

Creates real slides from a supplied Autodesk PowerPoint template, using its
actual named layouts and real placeholders -- no hardcoded layout indexes,
no hand-drawn textboxes, no coordinates duplicated from the template.

Before adding any slides, `render_slides()` clears both the template's own
example slides AND its own PowerPoint Sections (via `clear_slides()`,
which calls `clear_sections()`) -- a template gallery's leftover section
names (e.g. "Content Slides (Light)") must never survive into generated
output. After adding all slides, it adds exactly one new section named
"Backup" containing the whole generated deck (`add_backup_section()`).

This is a pilot/migration module only. It is not wired into
generate_presentation.py, does not touch prerequisites.json, and does not
migrate charts or freeform diagrams (_kpi_grid/_quadrant/_hub_spoke) --
see skill-foundry-central/decisions/ADR-0010-brand-presentation-template-native-recovery.md.

Minimal slide specification (a list of these; see render_slides()):

    {
        "layout": "Title, Subtitle, and Content",
        "placeholders": {
            "0": "My Title",
            "38": "Body copy for this slide."
        },
        "images": {
            "10": "/path/to/real-image.png"
        },
        "numbered": {
            "38": true,
            "51": [1, 2, 3, 4]
        }
    }

Placeholder keys are the layout's real placeholder idx values (see
template_foundation.describe_layout()), not positional guesses. "images" is
optional and only valid for a PICTURE-type placeholder idx -- it uses
python-pptx's own `PicturePlaceholder.insert_picture()`, keeping the
layout's exact position/size, not a freehand `add_picture()` at guessed
coordinates.

"numbered" is optional: a dict from placeholder idx key (from
"placeholders") to either `true` (every paragraph in that placeholder
becomes a real auto-numbered list, 1. 2. 3. ...) or a list of 0-based
paragraph indices to number (every OTHER paragraph in that placeholder
gets no bullet at all -- for a heading or trailing note mixed into the same
placeholder as a set of steps). Use numbering for content where order is
meaningful -- sequential steps that must happen in a specific order. Use
the default (bulleted) for unordered lists. Never combine the two on one
line: a numbered paragraph gets real numbering with no bullet glyph, never
a manually-typed "1. " prefix left in the text on top of a bullet
character.
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent

# Import via sys.path + plain `import`, not importlib.util.spec_from_file_location,
# so that a caller who imports template_foundation the same way (e.g. this skill's
# own test files) shares the identical module object -- and therefore the identical
# TemplateFoundationError class. Two independently-loaded copies of the same file
# produce two distinct classes that `except` will never match across the boundary.
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))
import template_foundation as tf  # noqa: E402

TemplateFoundationError = tf.TemplateFoundationError


def _non_text_placeholder_types():
    """Placeholder types where plain-text population doesn't make sense.

    python-pptx's own `has_text_frame` is NOT a reliable signal for this --
    verified empirically: a PICTURE placeholder reports has_text_frame=True
    and silently accepts .text_frame.text = "..." even though a real
    PowerPoint picture placeholder has no "click to add text" prompt.
    OBJECT is deliberately excluded from this denylist: a real "content"
    placeholder (OBJECT) is multi-purpose and commonly holds typed text in
    practice, so it is treated as text-capable here.
    """
    from pptx.enum.shapes import PP_PLACEHOLDER

    return {
        PP_PLACEHOLDER.PICTURE,
        PP_PLACEHOLDER.CHART,
        PP_PLACEHOLDER.TABLE,
        PP_PLACEHOLDER.MEDIA_CLIP,
        PP_PLACEHOLDER.BITMAP,
    }


def _find_placeholder(slide, idx):
    for placeholder in slide.placeholders:
        if placeholder.placeholder_format.idx == idx:
            return placeholder
    return None


def _populate_placeholder(slide, slide_index, layout_name, idx_key, text):
    try:
        idx = int(idx_key)
    except (TypeError, ValueError):
        raise TemplateFoundationError(
            "slide %d (layout %r): placeholder key %r is not a valid placeholder idx"
            % (slide_index, layout_name, idx_key)
        )

    placeholder = _find_placeholder(slide, idx)
    if placeholder is None:
        available = sorted(p.placeholder_format.idx for p in slide.placeholders)
        raise TemplateFoundationError(
            "slide %d (layout %r): no placeholder with idx=%s on this layout. Available idx: %s"
            % (slide_index, layout_name, idx, available)
        )
    placeholder_type = placeholder.placeholder_format.type
    if placeholder_type in _non_text_placeholder_types():
        raise TemplateFoundationError(
            "slide %d (layout %r): placeholder idx=%s (%s, name=%r) cannot accept text"
            % (slide_index, layout_name, idx, placeholder_type, placeholder.name)
        )
    placeholder.text_frame.text = str(text)


def _apply_auto_numbering(text_frame, paragraph_indices=None):
    """Replace paragraphs' bullet formatting with real auto-numbering
    (1. 2. 3. ...), for content where order is meaningful. python-pptx has
    no high-level API for this -- it requires the same raw-oxml technique
    as other unsupported-by-python-pptx OOXML features: get/add <a:pPr> on
    the paragraph, remove any inherited bullet-choice element, add
    <a:buAutoNum type="arabicPeriod"/>. Never leaves a bullet character
    alongside the numbering -- this replaces it, it does not add to it.

    `paragraph_indices=None` (default) numbers every paragraph in the
    placeholder. Pass a list/set of 0-based paragraph indices to number only
    those (e.g. a heading or trailing note mixed into the same placeholder
    as a set of steps) -- every OTHER paragraph gets `<a:buNone/>` (no
    bullet, no number), since a heading sitting next to a numbered list
    should not carry a stray bullet of its own either."""
    from pptx.oxml.ns import qn

    paragraphs = list(text_frame.paragraphs)
    numbered = set(range(len(paragraphs))) if paragraph_indices is None else set(paragraph_indices)
    for i, paragraph in enumerate(paragraphs):
        pPr = paragraph._p.get_or_add_pPr()
        for tag in ("a:buChar", "a:buAutoNum", "a:buNone"):
            existing = pPr.find(qn(tag))
            if existing is not None:
                pPr.remove(existing)
        if i in numbered:
            pPr.append(pPr.makeelement(qn("a:buAutoNum"), {"type": "arabicPeriod"}))
        else:
            pPr.append(pPr.makeelement(qn("a:buNone"), {}))


def _populate_image_placeholder(slide, slide_index, layout_name, idx_key, image_path):
    """Insert a real image file into a real PICTURE placeholder, using
    python-pptx's own `PicturePlaceholder.insert_picture()` -- the
    placeholder keeps the layout's exact position/size/crop behavior, it is
    not a freehand `add_picture()` at guessed coordinates."""
    try:
        idx = int(idx_key)
    except (TypeError, ValueError):
        raise TemplateFoundationError(
            "slide %d (layout %r): placeholder key %r is not a valid placeholder idx"
            % (slide_index, layout_name, idx_key)
        )

    placeholder = _find_placeholder(slide, idx)
    if placeholder is None:
        available = sorted(p.placeholder_format.idx for p in slide.placeholders)
        raise TemplateFoundationError(
            "slide %d (layout %r): no placeholder with idx=%s on this layout. Available idx: %s"
            % (slide_index, layout_name, idx, available)
        )
    placeholder_type = placeholder.placeholder_format.type
    from pptx.enum.shapes import PP_PLACEHOLDER

    if placeholder_type != PP_PLACEHOLDER.PICTURE:
        raise TemplateFoundationError(
            "slide %d (layout %r): placeholder idx=%s (%s, name=%r) is not a picture placeholder"
            % (slide_index, layout_name, idx, placeholder_type, placeholder.name)
        )
    if not Path(image_path).is_file():
        raise TemplateFoundationError(
            "slide %d (layout %r): image not found: %s" % (slide_index, layout_name, image_path)
        )
    placeholder.insert_picture(str(image_path))


def render_slides(template_path, slides, out_path):
    """Render `slides` (a list of minimal slide specs, see module docstring)
    against the real template at `template_path`, saving to `out_path`.

    Each slide is created with prs.slides.add_slide(real_layout) using the
    layout's exact name -- never a hardcoded index, never a silent fallback
    to a blank layout. Raises TemplateFoundationError with a clear message
    if a requested layout or placeholder does not exist, or a requested
    placeholder cannot accept text. Returns the resolved out_path.
    """
    prs = tf.open_template(template_path)
    tf.clear_slides(prs)

    if not slides:
        raise TemplateFoundationError("render_slides() requires at least one slide specification")

    for slide_index, spec in enumerate(slides):
        layout_name = spec.get("layout")
        if not layout_name:
            raise TemplateFoundationError("slide %d: missing required 'layout' name" % slide_index)

        layout = tf.get_layout_by_name(prs, layout_name)
        slide = prs.slides.add_slide(layout)

        for idx_key, text in (spec.get("placeholders") or {}).items():
            _populate_placeholder(slide, slide_index, layout_name, idx_key, text)

        for idx_key, image_path in (spec.get("images") or {}).items():
            _populate_image_placeholder(slide, slide_index, layout_name, idx_key, image_path)

        for idx_key, spec_value in (spec.get("numbered") or {}).items():
            idx = int(idx_key)
            placeholder = _find_placeholder(slide, idx)
            if placeholder is None:
                raise TemplateFoundationError(
                    "slide %d (layout %r): 'numbered' references placeholder idx=%s, which was not populated"
                    % (slide_index, layout_name, idx)
                )
            paragraph_indices = None if spec_value is True else list(spec_value)
            _apply_auto_numbering(placeholder.text_frame, paragraph_indices)

    tf.add_backup_section(prs, name="Backup")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return out_path


def main(argv=None):
    import argparse
    import json

    parser = argparse.ArgumentParser(
        description="Pilot/dev tool: render minimal slide specs against a real PowerPoint "
        "template's real layouts and placeholders. Not the production path."
    )
    parser.add_argument("template", help="path to a .pptx/.potx generation-base template")
    parser.add_argument("slides_json", help="path to a JSON file: a list of slide specs (see module docstring)")
    parser.add_argument("-o", "--out", required=True, help="output .pptx path")
    args = parser.parse_args(argv)

    slides = json.loads(Path(args.slides_json).read_text(encoding="utf-8"))
    try:
        out_path = render_slides(args.template, slides, args.out)
    except TemplateFoundationError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1
    print("OK  %d slide(s) -> %s" % (len(slides), out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
