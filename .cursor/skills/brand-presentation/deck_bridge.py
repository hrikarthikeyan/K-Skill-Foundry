#!/usr/bin/env python3
"""Bridge from the existing BrandPresentationAgent deck.json model to the
Slice 2 template-native renderer (Brand Presentation recovery, Slice 3).

Reuses the existing deck model's own element types and field names
(title_slide/agenda_slide/end_slide/text) and their content -- never the
old hand-drawn coordinates. Each bridged deck.json slide carries two small,
additive fields the old renderer never used:

    "layout": "Exact Autodesk Layout Name"
    "placeholder_bindings": {"<placeholder idx>": "<existing field name>"}

"layout" is required. "placeholder_bindings" is optional (some real
layouts, e.g. a closing "End Slide", have no placeholders at all -- that is
a valid, deliberate case, not an error).

Only the four demonstrated standard slide types are supported in this
slice (title_slide, agenda_slide, end_slide, text). Anything else --
kpi_grid, quadrant, hub_spoke, chart_frame, rect, image, icon, etc. --
fails clearly. Nothing is silently approximated.

See skill-foundry-central/decisions/ADR-0010-brand-presentation-template-native-recovery.md
and .cursor/skills/brand-presentation/template_native_render.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))
import template_foundation as tf  # noqa: E402
import template_native_render as tnr  # noqa: E402

TemplateFoundationError = tf.TemplateFoundationError

# The demonstrated standard slide forms this slice bridges. Everything else
# (kpi_grid, quadrant, hub_spoke, chart_frame, rect, image, icon, icon_circle,
# badge, oval, line/connector, ...) is deliberately out of scope -- see
# ADR-0010 and the Slice 3 task boundary.
SUPPORTED_ELEMENT_TYPES = frozenset({"title_slide", "agenda_slide", "end_slide", "text"})


def _extract_field_text(value):
    """Turn an existing deck-model field's value into plain text for a real
    placeholder. Deliberately does not reproduce old run-level styling
    (bold/color emphasis) -- that is old-geometry/old-styling fidelity, not
    needed to prove the layout+placeholder bridge (see ADR-0010)."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        if not value:
            return ""
        if isinstance(value[0], dict) and "t" in value[0]:
            # e.g. title_slide's "title": [{"t": "...", "emph": true}, ...]
            return " ".join(str(run.get("t", "")) for run in value)
        # e.g. agenda_slide's "items": ["First", "Second", ...]
        return "\n".join("%d. %s" % (i + 1, str(item)) for i, item in enumerate(value))
    return str(value)


def _find_field(elements, field_name):
    for el in elements:
        if field_name in el:
            return el[field_name]
    return None


def bridge_slide(slide):
    """Translate one existing deck.json slide (carrying the added 'layout'
    and optional 'placeholder_bindings' metadata) into a Slice 2 minimal
    slide spec: {"layout": ..., "placeholders": {idx: text}}.

    Raises TemplateFoundationError -- never silently approximates -- for:
    an unsupported element type on this slide, a missing 'layout', a
    placeholder_bindings entry referencing a field not present on any
    element of this slide, or an end_slide with a non-empty tagline that
    isn't bound to a real placeholder (content loss -- see below).
    """
    elements = slide.get("elements", [])

    for el in elements:
        el_type = el.get("type")
        if el_type not in SUPPORTED_ELEMENT_TYPES:
            raise TemplateFoundationError(
                "Unsupported element type for template-native bridging: %r (supported: %s)"
                % (el_type, sorted(SUPPORTED_ELEMENT_TYPES))
            )

    layout_name = slide.get("layout")
    if not layout_name:
        raise TemplateFoundationError("slide is missing required 'layout' metadata for template-native bridging")

    bindings = slide.get("placeholder_bindings") or {}

    # Content-loss guard: an end_slide's tagline is dynamic content. A
    # zero-placeholder closing layout (e.g. a design-only "End Slide" whose
    # brand lockup is baked into the layout artwork) is valid ONLY when
    # there is no dynamic tagline to carry. If there is one, it must be
    # bound to a real placeholder -- never silently dropped.
    for el in elements:
        if el.get("type") == "end_slide":
            tagline = el.get("tagline")
            if tagline and "tagline" not in bindings.values():
                raise TemplateFoundationError(
                    "slide (layout %r): end_slide has a non-empty tagline %r but no "
                    "placeholder_bindings entry references it -- refusing to silently drop it. "
                    "Bind a placeholder idx to \"tagline\", or remove the tagline if this "
                    "closing layout's artwork is design-only." % (layout_name, tagline)
                )

    placeholders = {}
    for idx_key, field_name in bindings.items():
        value = _find_field(elements, field_name)
        if value is None:
            raise TemplateFoundationError(
                "slide (layout %r): placeholder_bindings references field %r, not found on any element"
                % (layout_name, field_name)
            )
        placeholders[idx_key] = _extract_field_text(value)

    return {"layout": layout_name, "placeholders": placeholders}


def bridge_deck(deck):
    """One bridged Slice 2 slide spec per deck.json slide, in order."""
    return [bridge_slide(slide) for slide in deck.get("slides", [])]


def render_bridged_deck(template_path, deck, out_path):
    """Bridge an existing-style deck.json dict and render it against a real
    template in one call. Pilot/migration path only -- not wired into
    generate_presentation.py."""
    specs = bridge_deck(deck)
    return tnr.render_slides(template_path, specs, out_path)


def main(argv=None):
    import argparse
    import json

    parser = argparse.ArgumentParser(
        description="Pilot/dev tool: bridge an existing-style deck.json (with added layout/"
        "placeholder_bindings metadata) to real Autodesk template layouts and placeholders. "
        "Not the production path."
    )
    parser.add_argument("template", help="path to a .pptx/.potx generation-base template")
    parser.add_argument("deck_json", help="path to a deck.json file with bridging metadata")
    parser.add_argument("-o", "--out", required=True, help="output .pptx path")
    args = parser.parse_args(argv)

    deck = json.loads(Path(args.deck_json).read_text(encoding="utf-8"))
    try:
        out_path = render_bridged_deck(args.template, deck, args.out)
    except TemplateFoundationError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1
    print("OK  %d slide(s) -> %s" % (len(deck.get("slides", [])), out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
