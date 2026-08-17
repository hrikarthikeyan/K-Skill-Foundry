#!/usr/bin/env python3
"""Post-render enhancements for the SkillFoundry onboarding deck (stdlib + python-pptx)."""

from __future__ import annotations

import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
APPROVED_ONBOARDING_PPTX = ROOT / "SkillFoundry-Onboarding-v1.21.pptx"
DECK_CHROME_SPEC = ROOT / "skill-foundry-central/onboarding/ppt/deck-chrome-spec.json"
BACKUP_SECTION_DIVIDER_SLIDE_NO = 20
CLOSE_SLIDE_TITLE_PREFIX = "Your next steps"
BRAND_PYTHON = (
    Path.home()
    / ".ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b/bin/python3"
)
INTERNAL_LOGO = (
    ROOT
    / "skill-foundry-central/onboarding/ppt/assets/images/internal-only/ai-skill-foundry-logo.png"
)
INTERNAL_HERO = (
    ROOT
    / "skill-foundry-central/onboarding/ppt/assets/images/internal-only/ai-skill-foundry-hero.png"
)


def _patch_slide1_xml(xml: str, *, footer: str, page_no: int) -> str:
    updated = re.sub(
        r"(SkillFoundry Onboarding v)[\d.]+( · [^<]+)",
        lambda m: footer,
        xml,
        count=1,
    )
    # Page number is the last standalone digit text box on the title slide footer row.
    updated = re.sub(
        r'(<a:t>)\d+(</a:t></a:r></a:p></p:txBody></p:sp>\s*</p:spTree>)',
        r"\g<1>%d\2" % page_no,
        updated,
        count=1,
    )
    return updated


def _media_paths_from_slide_rels(rels_xml: bytes) -> list[str]:
    paths: list[str] = []
    for match in re.finditer(r'Target="([^"]+)"', rels_xml.decode("utf-8")):
        target = match.group(1)
        if "media/" not in target:
            continue
        if target.startswith("../"):
            paths.append("ppt/" + target[3:])
        elif target.startswith("ppt/"):
            paths.append(target)
        else:
            paths.append("ppt/media/" + Path(target).name)
    return paths


def preserve_slide_from_reference(
    output_pptx: Path,
    reference_pptx: Path,
    slide_no: int,
    *,
    footer: str | None = None,
    page_no: int | None = None,
) -> bool:
    """Replace one generated slide (and its media) with the reference deck version."""
    if not reference_pptx.is_file():
        return False

    slide_key = "ppt/slides/slide%d.xml" % slide_no
    rels_key = "ppt/slides/_rels/slide%d.xml.rels" % slide_no
    ref = zipfile.ZipFile(reference_pptx, "r")
    if slide_key not in ref.namelist():
        return False

    slide_xml = ref.read(slide_key)
    if slide_no == 1 and footer is not None and page_no is not None:
        slide_xml = _patch_slide1_xml(
            slide_xml.decode("utf-8"),
            footer=footer,
            page_no=page_no,
        ).encode("utf-8")

    rels_xml = ref.read(rels_key) if rels_key in ref.namelist() else None
    media_paths = _media_paths_from_slide_rels(rels_xml) if rels_xml else []

    with TemporaryDirectory() as tmp:
        working = Path(tmp) / "deck.pptx"
        with zipfile.ZipFile(output_pptx, "r") as source, zipfile.ZipFile(working, "w") as target:
            for item in source.infolist():
                data = source.read(item.filename)
                if item.filename == slide_key:
                    data = slide_xml
                elif rels_xml is not None and item.filename == rels_key:
                    data = rels_xml
                target.writestr(item, data)
            if rels_xml is not None and rels_key not in source.namelist():
                target.writestr(rels_key, rels_xml)
            for media_path in media_paths:
                if media_path in ref.namelist():
                    target.writestr(media_path, ref.read(media_path))
        output_pptx.write_bytes(working.read_bytes())
    return True


def _set_slide_hidden_flag(slide_xml: bytes, *, hidden: bool) -> bytes:
    text = slide_xml.decode("utf-8")
    if hidden:
        if re.search(r"<p:sld\b[^>]*\sshow=\"0\"", text):
            return slide_xml
        text = re.sub(r"(<p:sld\b)", r'\1 show="0"', text, count=1)
    else:
        text = re.sub(r'(<p:sld\b)\s+show="0"', r"\1", text, count=1)
    return text.encode("utf-8")


def _presentation_sld_ids(presentation_xml: str) -> list[tuple[str, str]]:
    return re.findall(r'<p:sldId id="(\d+)" r:id="([^"]+)"', presentation_xml)


def _slide_no_from_rid(presentation_rels_xml: str, rid: str) -> int | None:
    match = re.search(
        r'Id="%s"[^>]*Target="slides/slide(\d+)\.xml"' % re.escape(rid),
        presentation_rels_xml,
    )
    if not match:
        return None
    return int(match.group(1))


def _rebuild_section_lst(
    presentation_xml: str,
    *,
    divider_slide_no: int,
    section_name: str,
    reference_presentation_xml: str | None = None,
) -> str:
    sld_ids = _presentation_sld_ids(presentation_xml)
    if divider_slide_no < 1 or divider_slide_no > len(sld_ids):
        return presentation_xml

    main_ids = sld_ids[: divider_slide_no - 1]
    backup_ids = sld_ids[divider_slide_no - 1 :]

    default_name = "Default Section"
    backup_section_name = section_name
    default_guid = "{9B843AA9-4B7A-DD45-8DE3-0FCCBCAA57E7}"
    backup_guid = "{EADF5A50-1C8F-A449-9ED9-D270A6CB5FFA}"
    if reference_presentation_xml:
        ref_sections = re.findall(
            r'<p14:section name="([^"]*)" id="(\{[^"]+\})"',
            reference_presentation_xml,
        )
        if ref_sections:
            default_name, default_guid = ref_sections[0]
            if len(ref_sections) > 1:
                backup_section_name, backup_guid = ref_sections[1]

    def _section_xml(name: str, guid: str, ids: list[tuple[str, str]]) -> str:
        body = "".join('<p14:sldId id="%s"/>' % sid for sid, _ in ids)
        return (
            '<p14:section name="%s" id="%s"><p14:sldIdLst>%s</p14:sldIdLst></p14:section>'
            % (name, guid, body)
        )

    section_lst = (
        '<p14:sectionLst xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main">'
        + _section_xml(default_name, default_guid, main_ids)
        + _section_xml(backup_section_name, backup_guid, backup_ids)
        + "</p14:sectionLst>"
    )

    if "<p14:sectionLst" in presentation_xml:
        return re.sub(
            r"<p14:sectionLst[^>]*>.*?</p14:sectionLst>",
            section_lst,
            presentation_xml,
            count=1,
            flags=re.DOTALL,
        )

    insert_before = "</p:presentation>"
    if insert_before not in presentation_xml:
        return presentation_xml
    return presentation_xml.replace(insert_before, section_lst + insert_before, 1)


def apply_backup_section_layout(
    output_pptx: Path,
    *,
    divider_slide_no: int = BACKUP_SECTION_DIVIDER_SLIDE_NO,
    section_name: str = "Backup",
    reference_pptx: Path | None = None,
) -> bool:
    """Hide backup appendix slides and restore the owner PowerPoint section grouping."""
    reference = reference_pptx or APPROVED_ONBOARDING_PPTX
    ref_pres_xml = None
    if reference.is_file():
        with zipfile.ZipFile(reference, "r") as ref:
            if "ppt/presentation.xml" in ref.namelist():
                ref_pres_xml = ref.read("ppt/presentation.xml").decode("utf-8")

    with TemporaryDirectory() as tmp:
        working = Path(tmp) / "deck.pptx"
        with zipfile.ZipFile(output_pptx, "r") as source:
            presentation_xml = source.read("ppt/presentation.xml").decode("utf-8")
            presentation_rels = source.read("ppt/_rels/presentation.xml.rels").decode("utf-8")
            ordered_slide_nos: list[int] = []
            for _, rid in _presentation_sld_ids(presentation_xml):
                slide_no = _slide_no_from_rid(presentation_rels, rid)
                if slide_no is not None:
                    ordered_slide_nos.append(slide_no)

            updated_pres = _rebuild_section_lst(
                presentation_xml,
                divider_slide_no=divider_slide_no,
                section_name=section_name,
                reference_presentation_xml=ref_pres_xml,
            )

            with zipfile.ZipFile(working, "w") as target:
                for item in source.infolist():
                    data = source.read(item.filename)
                    if item.filename == "ppt/presentation.xml":
                        data = updated_pres.encode("utf-8")
                    elif item.filename.startswith("ppt/slides/slide") and item.filename.endswith(".xml"):
                        match = re.search(r"slide(\d+)\.xml", item.filename)
                        if match:
                            slide_no = int(match.group(1))
                            try:
                                position = ordered_slide_nos.index(slide_no) + 1
                            except ValueError:
                                position = 0
                            if position >= divider_slide_no:
                                data = _set_slide_hidden_flag(data, hidden=True)
                    target.writestr(item, data)
        output_pptx.write_bytes(working.read_bytes())
    return True


def preserve_title_slide_from_reference(
    output_pptx: Path,
    reference_pptx: Path,
    *,
    footer: str,
    page_no: int = 1,
) -> bool:
    """Replace generated slide 1 with the reference deck slide 1 (layout lock)."""
    return preserve_slide_from_reference(
        output_pptx,
        reference_pptx,
        1,
        footer=footer,
        page_no=page_no,
    )


def patch_theme_hyperlink_white(output_pptx: Path) -> None:
    """Set the deck theme default hyperlink color to white (fallback for older viewers)."""
    with TemporaryDirectory() as tmp:
        working = Path(tmp) / "deck.pptx"
        with zipfile.ZipFile(output_pptx, "r") as source, zipfile.ZipFile(working, "w") as target:
            for item in source.infolist():
                data = source.read(item.filename)
                if item.filename == "ppt/theme/theme1.xml":
                    text = data.decode("utf-8")
                    text = re.sub(
                        r"(<a:hlink>\s*<a:srgbClr val=\")([0-9A-Fa-f]{6})(\"/>)",
                        r"\1FFFFFF\3",
                        text,
                        count=1,
                    )
                    data = text.encode("utf-8")
                target.writestr(item, data)
        output_pptx.write_bytes(working.read_bytes())


def apply_title_slide_internal_branding(output_pptx: Path) -> None:
    """Legacy helper — superseded by owner slide-1 lock in SkillFoundry-Onboarding-v1.21.pptx.

    Do not call from enhance_onboarding_pptx; it overwrites the approved hero layout.
    """
    if not BRAND_PYTHON.is_file():
        raise RuntimeError("Brand presentation python environment not found: %s" % BRAND_PYTHON)
    if not INTERNAL_LOGO.is_file() or not INTERNAL_HERO.is_file():
        raise FileNotFoundError(
            "Internal-only title slide assets missing: %s, %s" % (INTERNAL_LOGO, INTERNAL_HERO)
        )

    script = r'''
import sys
from pathlib import Path
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches

def _send_to_back(slide, shape):
    tree = slide.shapes._spTree
    element = shape._element
    tree.remove(element)
    tree.insert(2, element)

path = Path(sys.argv[1])
logo_path = Path(sys.argv[2])
hero_path = Path(sys.argv[3])
prs = Presentation(str(path))
slide = prs.slides[0]

for shape in list(slide.shapes):
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        shape.element.getparent().remove(shape.element)

logo_h = 0.5
logo_w = logo_h * (360 / 50)
logo = slide.shapes.add_picture(
    str(logo_path), Inches(0.6), Inches(0.5), width=Inches(logo_w), height=Inches(logo_h)
)
hero = slide.shapes.add_picture(
    str(hero_path), Inches(0), Inches(5.95), width=Inches(13.333), height=Inches(1.55)
)
_send_to_back(slide, hero)
_send_to_back(slide, logo)
prs.save(str(path))
'''
    import subprocess

    subprocess.run(
        [str(BRAND_PYTHON), "-c", script, str(output_pptx), str(INTERNAL_LOGO), str(INTERNAL_HERO)],
        check=True,
    )


def load_title_slide_lock_spec() -> dict:
    spec = json.loads(DECK_CHROME_SPEC.read_text(encoding="utf-8"))
    lock = spec.get("title_slide_lock")
    if not isinstance(lock, dict):
        raise RuntimeError("deck-chrome-spec.json is missing title_slide_lock")
    return lock


_OOXML_NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}
_EMU_PER_INCH = 914400


def _xfrm_geometry_in(spPr: ET.Element | None) -> dict | None:
    """Read a:xfrm off/ext from a shape's p:spPr and convert EMU to inches."""
    if spPr is None:
        return None
    xfrm = spPr.find("a:xfrm", _OOXML_NS)
    if xfrm is None:
        return None
    off = xfrm.find("a:off", _OOXML_NS)
    ext = xfrm.find("a:ext", _OOXML_NS)
    if off is None or ext is None:
        return None
    return {
        "x": round(int(off.get("x")) / _EMU_PER_INCH, 3),
        "y": round(int(off.get("y")) / _EMU_PER_INCH, 3),
        "w": round(int(ext.get("cx")) / _EMU_PER_INCH, 3),
        "h": round(int(ext.get("cy")) / _EMU_PER_INCH, 3),
    }


def inspect_title_slide_shapes(pptx_path: Path) -> dict:
    """Return picture and text-box geometry for slide 1.

    Reads ppt/slides/slide1.xml directly (stdlib zipfile + ElementTree) --
    no python-pptx and no Brand Presentation managed environment required.
    Only what the title-slide lock needs: direct slide-level p:pic/p:sp
    transforms. Not a general OOXML/PPTX parser.
    """
    with zipfile.ZipFile(pptx_path, "r") as archive:
        slide_xml = archive.read("ppt/slides/slide1.xml")
    root = ET.fromstring(slide_xml)
    spTree = root.find("p:cSld/p:spTree", _OOXML_NS)
    if spTree is None:
        raise RuntimeError("slide1.xml has no shape tree (p:cSld/p:spTree)")

    pictures = []
    text_boxes = []
    for shape in spTree:
        tag = shape.tag.rsplit("}", 1)[-1]
        if tag == "pic":
            geometry = _xfrm_geometry_in(shape.find("p:spPr", _OOXML_NS))
            if geometry is None:
                raise RuntimeError(
                    "Picture shape %r has no usable transform in slide1.xml"
                    % shape.findtext("p:nvPicPr/p:cNvPr", default="", namespaces=_OOXML_NS)
                )
            pictures.append(geometry)
        elif tag == "sp":
            txBody = shape.find("p:txBody", _OOXML_NS)
            if txBody is None:
                continue
            text = "".join(t.text or "" for t in txBody.findall(".//a:t", _OOXML_NS)).strip()
            if not text or text.isdigit() or text.startswith("SkillFoundry Onboarding"):
                continue
            geometry = _xfrm_geometry_in(shape.find("p:spPr", _OOXML_NS))
            if geometry is None:
                raise RuntimeError("Text shape %r has no usable transform in slide1.xml" % text)
            text_boxes.append({**geometry, "text": text.replace("\n", " ")})

    return {"pictures": pictures, "text_boxes": text_boxes}


def validate_title_slide_lock(
    pptx_path: Path,
    *,
    lock_spec: dict | None = None,
) -> list[str]:
    """Validate slide 1 geometry against the owner-approved lock spec."""
    lock = lock_spec if lock_spec is not None else load_title_slide_lock_spec()
    tolerance = float(lock.get("tolerance_in", 0.02))
    observed = inspect_title_slide_shapes(pptx_path)
    issues: list[str] = []

    expected_pictures = lock.get("pictures", [])
    if len(observed["pictures"]) != len(expected_pictures):
        issues.append(
            "Expected %s pictures on slide 1, found %s"
            % (len(expected_pictures), len(observed["pictures"]))
        )
    for index, expected in enumerate(expected_pictures):
        if index >= len(observed["pictures"]):
            break
        actual = observed["pictures"][index]
        for key in ("x", "y", "w", "h"):
            if abs(float(actual[key]) - float(expected[key])) > tolerance:
                issues.append(
                    "Picture %s (%s): %s=%s expected %s"
                    % (index, expected.get("role", "?"), key, actual[key], expected[key])
                )

    for expected in lock.get("text_boxes", []):
        role = expected.get("role", "text")
        match = None
        expected_text = str(expected.get("text", "")).strip()
        for candidate in observed["text_boxes"]:
            if expected_text and expected_text not in candidate.get("text", ""):
                continue
            match = candidate
            break
        if match is None:
            issues.append("Missing text box for role %s (%s)" % (role, expected_text or "any"))
            continue
        for key in ("x", "y", "w", "h"):
            if key not in expected:
                continue
            if abs(float(match[key]) - float(expected[key])) > tolerance:
                issues.append(
                    "Text box %s: %s=%s expected %s"
                    % (role, key, match[key], expected[key])
                )

    slide_xml = zipfile.ZipFile(pptx_path, "r").read("ppt/slides/slide1.xml").decode("utf-8")
    for removed in lock.get("removed_elements", []):
        if "copyright" in removed.lower() and "Autodesk" in slide_xml and "All rights reserved" in slide_xml:
            issues.append("Removed element still present: %s" % removed)

    return issues


def add_close_slide_email_hyperlink(
    output_pptx: Path,
    email: str,
) -> None:
    """Highlight platform contact email on the close slide and add a mailto hyperlink."""
    if not BRAND_PYTHON.is_file():
        raise RuntimeError("Brand presentation python environment not found: %s" % BRAND_PYTHON)

    script = r'''
import sys
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Pt

def _force_run_white(run):
    r_pr = run._r.get_or_add_rPr()
    solid = r_pr.find(qn("a:solidFill"))
    if solid is None:
        solid = parse_xml(
            '<a:solidFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'
        )
        r_pr.insert(0, solid)
    else:
        solid.clear()
    solid.append(
        parse_xml(
            '<a:srgbClr xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" val="FFFFFF"/>'
        )
    )
    hlink = r_pr.find(qn("a:hlinkClick"))
    if hlink is not None:
        ext_lst = hlink.find(qn("a:extLst"))
        if ext_lst is None:
            ext_lst = parse_xml(
                '<a:extLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'
            )
            hlink.append(ext_lst)
        else:
            for ext in list(ext_lst.findall(qn("a:ext"))):
                ext_lst.remove(ext)
        ext_lst.append(
            parse_xml(
                '<a:ext uri="{A12FA001-AC4F-418D-AE19-62706E023703}" '
                'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                '<ahyp:hlinkClr xmlns:ahyp="http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor" val="tx"/>'
                "</a:ext>"
            )
        )

path = Path(sys.argv[1])
email = sys.argv[2]
prs = Presentation(str(path))
close_slide = None
for slide in prs.slides:
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        if "Your next steps" in shape.text_frame.text:
            close_slide = slide
            break
    if close_slide is not None:
        break
if close_slide is None:
    raise RuntimeError("Close slide not found for email hyperlink")
slide = close_slide
for shape in slide.shapes:
    if not shape.has_text_frame:
        continue
    for para in shape.text_frame.paragraphs:
        if email not in para.text:
            continue
        prefix, _, suffix = para.text.partition(email)
        para.text = ""
        if prefix:
            run = para.add_run()
            run.text = prefix
            run.font.color.rgb = RGBColor(0xC8, 0xC4, 0xC0)
            run.font.size = Pt(14)
        mail = para.add_run()
        mail.text = email
        mail.font.bold = True
        mail.font.underline = True
        mail.font.size = Pt(20)
        mail.hyperlink.address = "mailto:%s" % email
        _force_run_white(mail)
        if suffix:
            run = para.add_run()
            run.text = suffix
            run.font.color.rgb = RGBColor(0xC8, 0xC4, 0xC0)
            run.font.size = Pt(14)
prs.save(str(path))
'''
    import subprocess

    subprocess.run(
        [str(BRAND_PYTHON), "-c", script, str(output_pptx), email],
        check=True,
    )


def enhance_onboarding_pptx(
    output_pptx: Path,
    *,
    footer: str,
    email: str,
    approved_reference: Path | None = None,
) -> None:
    reference = approved_reference or APPROVED_ONBOARDING_PPTX
    preserve_slide_from_reference(output_pptx, reference, 1, footer=footer, page_no=1)
    preserve_slide_from_reference(output_pptx, reference, 2)
    if reference.is_file():
        with zipfile.ZipFile(reference, "r") as ref:
            if "ppt/slides/slide%d.xml" % BACKUP_SECTION_DIVIDER_SLIDE_NO in ref.namelist():
                preserve_slide_from_reference(
                    output_pptx,
                    reference,
                    BACKUP_SECTION_DIVIDER_SLIDE_NO,
                )
    add_close_slide_email_hyperlink(output_pptx, email)
    apply_backup_section_layout(
        output_pptx,
        divider_slide_no=BACKUP_SECTION_DIVIDER_SLIDE_NO,
        reference_pptx=reference,
    )
    patch_theme_hyperlink_white(output_pptx)
    issues = validate_title_slide_lock(output_pptx)
    if issues:
        raise RuntimeError(
            "Title slide lock validation failed after enhance:\n" + "\n".join("- " + i for i in issues)
        )


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if len(args) < 3:
        print("Usage: enhance_onboarding_pptx.py <deck.pptx> <footer> <email>", file=sys.stderr)
        return 2
    enhance_onboarding_pptx(Path(args[0]), footer=args[1], email=args[2])
    return 0


if __name__ == "__main__":
    sys.exit(main())
