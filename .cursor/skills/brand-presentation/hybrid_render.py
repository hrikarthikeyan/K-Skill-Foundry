#!/usr/bin/env python3
"""Hybrid template-native renderer (Brand Presentation recovery, Slice 4).

One real PowerPoint slide can carry BOTH:
- real-layout, real-placeholder standard content (title_slide/agenda_slide/
  end_slide/text), bridged via the existing, unmodified Slice 3
  deck_bridge.py; and
- currently-demonstrated freeform content (kpi_grid/quadrant), drawn by the
  existing, unmodified pinned BrandPresentationAgent_01 functions, via the
  new freeform_connector.py -- never reimplemented.

Like `template_native_render.render_slides()`, this clears the template's
own example slides AND its own PowerPoint Sections before adding anything
(`template_foundation.clear_slides()`/`clear_sections()`), and adds exactly
one new section named "Backup" containing the whole generated deck once
all slides are added (`add_backup_section()`).

Minimal added slide-spec fields, alongside deck_bridge's existing "layout"
and "placeholder_bindings":

    "freeform": [ <existing render_deck.py element dict, e.g. a kpi_grid or
                   quadrant spec, unchanged from the pinned schema> ],
    "images": { "<picture placeholder idx>": "/path/to/real-image.png" },
    "numbered": { "<placeholder idx>": true | [<paragraph indices>] }

A slide with none of these keys behaves exactly as it did in Slice 3.
"images" uses template_native_render._populate_image_placeholder() -- a
real image file inserted into a real PICTURE placeholder at the layout's
own position/size, never a freehand picture at guessed coordinates.
"numbered" uses template_native_render._apply_auto_numbering() -- real
auto-numbering (1. 2. 3. ...) for a placeholder whose content is ordered
steps, replacing the bullet character rather than adding to it (`true` for
every paragraph, or a list of 0-based paragraph indices when a heading or
trailing note shares the placeholder with the numbered steps -- those get
no bullet at all, never a stray one next to the numbered list). Use for
sequential steps; leave unset (bulleted) for unordered lists.

Pilot/migration path only -- not wired into generate_presentation.py, does
not touch prerequisites.json, does not restore the quarantined environment.
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))
import template_foundation as tf  # noqa: E402
import template_native_render as tnr  # noqa: E402
import deck_bridge as bridge  # noqa: E402
import freeform_connector as freeform  # noqa: E402

TemplateFoundationError = tf.TemplateFoundationError
FreeformConnectorError = freeform.FreeformConnectorError


def render_hybrid_deck(template_path, deck, out_path):
    """Render `deck` (deck.json-shaped: {"slides": [...]}) against the real
    template at `template_path`. Each slide is bridged for its standard
    content exactly as in Slice 3 (deck_bridge.bridge_slide -- same
    failure-clear guarantees, unmodified), then any "freeform" elements are
    drawn on that same slide via freeform_connector, using the pinned
    checkout's own functions. Returns the resolved out_path.
    """
    prs = tf.open_template(template_path)
    tf.clear_slides(prs)
    slides_meta = deck.get("slides", [])
    if not slides_meta:
        raise TemplateFoundationError("render_hybrid_deck() requires at least one slide")

    needs_freeform = any(slide_meta.get("freeform") for slide_meta in slides_meta)
    rd_module = None
    brand = None
    if needs_freeform:
        rd_module = freeform.load_render_deck_module()
        brand = freeform.make_brand(rd_module)

    for slide_index, slide_meta in enumerate(slides_meta):
        spec = bridge.bridge_slide(slide_meta)  # validates + builds {"layout", "placeholders"}
        layout = tf.get_layout_by_name(prs, spec["layout"])
        slide = prs.slides.add_slide(layout)

        for idx_key, text in spec["placeholders"].items():
            tnr._populate_placeholder(slide, slide_index, spec["layout"], idx_key, text)

        for idx_key, image_path in (slide_meta.get("images") or {}).items():
            tnr._populate_image_placeholder(slide, slide_index, spec["layout"], idx_key, image_path)

        for idx_key, spec_value in (slide_meta.get("numbered") or {}).items():
            idx = int(idx_key)
            placeholder = tnr._find_placeholder(slide, idx)
            if placeholder is None:
                raise TemplateFoundationError(
                    "slide %d (layout %r): 'numbered' references placeholder idx=%s, which was not populated"
                    % (slide_index, spec["layout"], idx)
                )
            paragraph_indices = None if spec_value is True else list(spec_value)
            tnr._apply_auto_numbering(placeholder.text_frame, paragraph_indices)

        for el in slide_meta.get("freeform", []):
            freeform.draw_freeform_element(slide, el, rd_module, brand)

    tf.add_backup_section(prs, name="Backup")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return out_path


def main(argv=None):
    import argparse
    import json

    parser = argparse.ArgumentParser(
        description="Pilot/dev tool: render a deck.json-shaped hybrid deck (real layouts + real "
        "placeholders + currently-demonstrated freeform content) against a real template. "
        "Not the production path."
    )
    parser.add_argument("template", help="path to a .pptx/.potx generation-base template")
    parser.add_argument("deck_json", help="path to a deck.json file with bridging metadata")
    parser.add_argument("-o", "--out", required=True, help="output .pptx path")
    args = parser.parse_args(argv)

    deck = json.loads(Path(args.deck_json).read_text(encoding="utf-8"))
    try:
        out_path = render_hybrid_deck(args.template, deck, args.out)
    except (TemplateFoundationError, FreeformConnectorError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1
    print("OK  %d slide(s) -> %s" % (len(deck.get("slides", [])), out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
