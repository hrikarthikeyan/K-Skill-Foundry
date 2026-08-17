#!/usr/bin/env python3
"""Template-native foundation for Brand Presentation (Recovery Slice 1).

Opens a supplied real PowerPoint generation-base template with python-pptx
and exposes its actual slide layouts and placeholders. The template is
authoritative: this module never hardcodes a layout index or duplicates
Autodesk layout coordinates. Callers select a layout by its exact name.

This is a read-only inspection foundation. It does not render decks, does
not touch the pinned/quarantined BrandPresentationAgent checkout, and does
not decide which template is the enterprise-approved one -- see
skill-foundry-central/decisions/ADR-0010-brand-presentation-template-native-recovery.md.
"""

from __future__ import annotations

import argparse
import io
import sys
import zipfile


class TemplateFoundationError(Exception):
    """A requested layout or template does not exist or cannot be read."""


_TEMPLATE_MAIN_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.presentationml.template.main+xml"
_PRESENTATION_MAIN_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"


def _reopen_as_potx(path):
    """A .potx package declares its main part as presentationml.template.main+xml,
    which python-pptx's Presentation() refuses to open even though the rest of the
    OOXML package (masters, layouts, slides) is identical to a .pptx. Patch only
    that one content-type declaration in memory -- the file on disk is never
    modified -- and reopen. Returns None if the file does not use that content
    type (i.e. the original failure had a different cause)."""
    from pptx import Presentation

    with open(path, "rb") as fh:
        raw = fh.read()
    src = zipfile.ZipFile(io.BytesIO(raw))
    content_types = src.read("[Content_Types].xml")
    if _TEMPLATE_MAIN_CONTENT_TYPE.encode("utf-8") not in content_types:
        return None

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "[Content_Types].xml":
                data = data.replace(
                    _TEMPLATE_MAIN_CONTENT_TYPE.encode("utf-8"),
                    _PRESENTATION_MAIN_CONTENT_TYPE.encode("utf-8"),
                )
            dst.writestr(item, data)
    buf.seek(0)
    return Presentation(buf)


def open_template(path):
    """Open a .pptx/.potx generation-base template with python-pptx.

    Tries the file as-is first (the normal .pptx case). If python-pptx
    rejects it specifically because it is a .potx package (main part
    content type presentationml.template.main+xml), retries via
    `_reopen_as_potx`. Raises TemplateFoundationError with a clear message
    if the file still cannot be opened.
    """
    from pptx import Presentation
    from pptx.exc import PackageNotFoundError

    try:
        return Presentation(str(path))
    except ValueError as exc:
        try:
            reopened = _reopen_as_potx(path)
        except (KeyError, zipfile.BadZipFile, OSError):
            reopened = None
        if reopened is not None:
            return reopened
        raise TemplateFoundationError("Could not open template %r: %s" % (str(path), exc)) from exc
    except (PackageNotFoundError, OSError) as exc:
        raise TemplateFoundationError("Could not open template %r: %s" % (str(path), exc)) from exc


def clear_slides(prs):
    """Delete every existing slide from `prs` in place, leaving slide masters
    and layouts untouched.

    A generation-base template (especially a real-world .potx/.pptx used as
    an example gallery) commonly ships with its own slides already in it --
    this template's own file had 102. python-pptx has no public "delete
    slide" method, so this uses the documented underlying mechanism: drop
    the presentation part's relationship to each slide (which also makes
    that slide's own exclusively-owned parts, e.g. its notes slide, unreachable
    and therefore excluded on save), then remove its <p:sldId> entry from the
    slide ID list. Must be called before adding any new slides -- callers
    that add slides first and clear after would also delete their own new
    slides.
    """
    from pptx.oxml.ns import qn

    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        rId = sldId.get(qn("r:id"))
        prs.part.drop_rel(rId)
        sldIdLst.remove(sldId)
    clear_sections(prs)


_SECTION_EXT_URI = "{521415D9-36F7-43E2-AB2F-B90AF26B5E84}"
_P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"


def clear_sections(prs):
    """Remove any PowerPoint Sections (the named groupings shown in
    View > Slide Sorter, e.g. a template gallery's own "Title and
    Divider" / "Content Slides (Light)" organizational sections) from
    `prs`. Sections are metadata separate from the slides themselves (a
    `<p:extLst>` extension on the presentation part), so deleting slides
    does not remove them -- left alone, a generated deck would carry
    stale sections that no longer describe its actual content. Called
    automatically by `clear_slides()`. Safe to call on a presentation
    with no sections at all (no-op)."""
    from pptx.oxml.ns import qn

    root = prs.part._element
    ext_lst = root.find(qn("p:extLst"))
    if ext_lst is None:
        return
    for ext in list(ext_lst):
        if ext.find("{%s}sectionLst" % _P14_NS) is not None:
            ext_lst.remove(ext)
    if len(ext_lst) == 0:
        root.remove(ext_lst)


def add_backup_section(prs, name="Backup"):
    """Add exactly one PowerPoint Section named `name`, containing every
    slide currently in `prs` in their current order. Call only after all
    slides have been added (typically right before save) -- a single
    section is simpler and more honest than guessing a meaningful
    multi-section structure for generated content this tool did not
    author. Raises TemplateFoundationError if `prs` has no slides yet."""
    root = prs.part._element
    sld_id_lst = root.find("{http://schemas.openxmlformats.org/presentationml/2006/main}sldIdLst")
    slide_ids = [sld_id.get("id") for sld_id in sld_id_lst] if sld_id_lst is not None else []
    if not slide_ids:
        raise TemplateFoundationError("add_backup_section() requires at least one slide already added")

    from pptx.oxml.ns import qn

    ext_lst = root.find(qn("p:extLst"))
    if ext_lst is None:
        ext_lst = root.makeelement(qn("p:extLst"), {})
        root.append(ext_lst)

    ext = ext_lst.makeelement(qn("p:ext"), {"uri": _SECTION_EXT_URI})
    ext_lst.append(ext)

    section_lst = ext.makeelement("{%s}sectionLst" % _P14_NS, {})
    ext.append(section_lst)

    import uuid

    section = section_lst.makeelement(
        "{%s}section" % _P14_NS, {"name": name, "id": "{%s}" % str(uuid.uuid4()).upper()}
    )
    section_lst.append(section)

    section_sld_id_lst = section.makeelement("{%s}sldIdLst" % _P14_NS, {})
    section.append(section_sld_id_lst)
    for sid in slide_ids:
        section_sld_id_lst.append(section_sld_id_lst.makeelement("{%s}sldId" % _P14_NS, {"id": sid}))


def iter_layouts(prs):
    """Yield (master_index, layout_index, layout) for every layout across
    every slide master in the template. A template may define more than one
    master; prs.slide_layouts alone only covers the primary one."""
    for master_index, master in enumerate(prs.slide_masters):
        for layout_index, layout in enumerate(master.slide_layouts):
            yield master_index, layout_index, layout


def list_layout_names(prs):
    """Ordered list of every layout name in the template (duplicates kept
    as-is; the template is authoritative, this does not judge its content)."""
    return [layout.name for _, _, layout in iter_layouts(prs)]


def get_layout_by_name(prs, name):
    """Return the layout whose name exactly matches `name`.

    Raises TemplateFoundationError, listing the layouts that do exist, if
    no layout has that exact name. If more than one master defines a layout
    with the same name, the first one encountered is returned."""
    for _, _, layout in iter_layouts(prs):
        if layout.name == name:
            return layout
    available = list_layout_names(prs)
    raise TemplateFoundationError(
        "No layout named %r in this template. Available layouts: %s" % (name, available)
    )


def describe_layout(layout):
    """List of dicts describing each placeholder on a layout: idx, type,
    name -- exactly what a caller needs to know before populating it."""
    described = []
    for placeholder in layout.placeholders:
        fmt = placeholder.placeholder_format
        described.append(
            {
                "idx": fmt.idx,
                "type": str(fmt.type),
                "name": placeholder.name,
            }
        )
    return described


def get_slide_size_inches(prs):
    """(width_in, height_in) for the whole presentation (one size, shared by
    every master/layout/slide -- python-pptx/OOXML does not support per-slide
    sizes)."""
    emu_per_in = 914400
    return prs.slide_width / emu_per_in, prs.slide_height / emu_per_in


def layout_type(layout):
    """The layout's own declared OOXML type (e.g. 'title', 'obj', 'twoObj',
    'blank') -- not exposed by python-pptx's high-level API, read directly
    off the <p:sldLayout type="..."> attribute. May be None (attribute
    omitted defaults to 'obj' by the OOXML spec)."""
    return layout.element.get("type")


def _shape_geometry_inches(shape):
    emu_per_in = 914400
    try:
        return {
            "left": round(shape.left / emu_per_in, 2) if shape.left is not None else None,
            "top": round(shape.top / emu_per_in, 2) if shape.top is not None else None,
            "width": round(shape.width / emu_per_in, 2) if shape.width is not None else None,
            "height": round(shape.height / emu_per_in, 2) if shape.height is not None else None,
        }
    except AttributeError:
        return {"left": None, "top": None, "width": None, "height": None}


def describe_layout_shapes(layout):
    """Full shape inventory for a layout -- placeholders AND the decorative,
    non-placeholder shapes (logos, background graphics, static legal text)
    that `describe_layout()` deliberately omits (it is scoped to what a
    caller needs to populate). Documents design fidelity: non-placeholder
    shapes are template/master-inherited art, rendered under every slide
    that uses this layout, but are NOT copied onto a new slide's own shape
    tree by `prs.slides.add_slide()` -- see clear_slides()'s docstring
    neighbor, template_native_render.py, for why that distinction matters
    for content authors, not for rendering fidelity."""
    described = []
    for shape in layout.shapes:
        entry = {
            "name": shape.name,
            "shape_type": str(shape.shape_type),
            "is_placeholder": shape.is_placeholder,
            **_shape_geometry_inches(shape),
        }
        if shape.is_placeholder:
            fmt = shape.placeholder_format
            entry["placeholder_idx"] = fmt.idx
            entry["placeholder_type"] = str(fmt.type)
        if shape.has_text_frame and shape.text_frame.text:
            entry["static_text"] = shape.text_frame.text
        described.append(entry)
    return described


def _theme_root(master):
    """The master's theme part, parsed as lxml regardless of which Part
    subclass python-pptx hands back for a theme part (not always an XmlPart
    with a ready-made `.element`) -- parse `.blob` directly instead."""
    from lxml import etree
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT

    theme_part = master.part.part_related_by(RT.THEME)
    return etree.fromstring(theme_part.blob)


def get_theme_colors(master):
    """The 12-slot theme color scheme (dk1/lt1/dk2/lt2/accent1-6/hlink/
    folHlink) for the master's theme, as hex strings. A `sysClr` (system
    color reference, e.g. 'windowText'/'window') resolves to its `lastClr`
    fallback hex, which is what actually renders."""
    a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    root = _theme_root(master)
    clr_scheme = root.find(".//{%s}clrScheme" % a_ns)
    colors = {}
    for child in clr_scheme:
        slot = child.tag.split("}")[-1]
        srgb = child.find("{%s}srgbClr" % a_ns)
        if srgb is not None:
            colors[slot] = "#" + srgb.get("val")
            continue
        sys_clr = child.find("{%s}sysClr" % a_ns)
        if sys_clr is not None:
            colors[slot] = "#" + sys_clr.get("lastClr")
    return colors


def get_theme_fonts(master):
    """Major (heading) and minor (body) Latin typeface names for the
    master's theme."""
    a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    root = _theme_root(master)
    major = root.find(".//{%s}fontScheme/{%s}majorFont/{%s}latin" % (a_ns, a_ns, a_ns))
    minor = root.find(".//{%s}fontScheme/{%s}minorFont/{%s}latin" % (a_ns, a_ns, a_ns))
    return {
        "major_latin": major.get("typeface") if major is not None else None,
        "minor_latin": minor.get("typeface") if minor is not None else None,
    }


def describe_master(master):
    """Summary of one slide master: its own name (often blank -- masters are
    not always named by template authors), theme colors, and theme fonts."""
    return {
        "name": master.name,
        "theme_colors": get_theme_colors(master),
        "theme_fonts": get_theme_fonts(master),
    }


def _print_inventory(template_path, layout_name=None):
    prs = open_template(template_path)
    print("Template: %s" % template_path)
    print()
    print("Layouts:")
    for name in list_layout_names(prs):
        print("- %s" % name)

    if layout_name:
        layout = get_layout_by_name(prs, layout_name)
        print()
        print("Layout: %s" % layout_name)
        placeholders = describe_layout(layout)
        if not placeholders:
            print("- (no placeholders)")
        for p in placeholders:
            print("- idx=%s type=%s name=%r" % (p["idx"], p["type"], p["name"]))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Read-only inventory of a real PowerPoint template's slide layouts "
        "and placeholders (Brand Presentation recovery, template-native foundation)."
    )
    parser.add_argument("template", help="path to a .pptx/.potx generation-base template")
    parser.add_argument(
        "--layout",
        help="exact layout name to also inspect placeholder details for",
    )
    args = parser.parse_args(argv)

    try:
        _print_inventory(args.template, args.layout)
    except TemplateFoundationError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
