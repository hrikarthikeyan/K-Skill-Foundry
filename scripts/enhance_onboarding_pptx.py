#!/usr/bin/env python3
"""Post-render enhancements for the SkillFoundry onboarding deck (stdlib + python-pptx)."""

from __future__ import annotations

import re
import sys
import zipfile
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
BRAND_PYTHON = (
    Path.home()
    / ".ai-native-lc/managed-envs/brand-presentation-agent-5ed17a3b/bin/python3"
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


def preserve_title_slide_from_reference(
    output_pptx: Path,
    reference_pptx: Path,
    *,
    footer: str,
    page_no: int = 1,
) -> bool:
    """Replace generated slide 1 with the reference deck slide 1 (layout lock)."""
    if not reference_pptx.is_file():
        return False

    ref = zipfile.ZipFile(reference_pptx, "r")
    slide1_xml = ref.read("ppt/slides/slide1.xml")
    slide1_rels = ref.read("ppt/slides/_rels/slide1.xml.rels")
    patched_xml = _patch_slide1_xml(
        slide1_xml.decode("utf-8"),
        footer=footer,
        page_no=page_no,
    ).encode("utf-8")

    with TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        working = tmp_path / "deck.pptx"
        with zipfile.ZipFile(output_pptx, "r") as source, zipfile.ZipFile(working, "w") as target:
            for item in source.infolist():
                data = source.read(item.filename)
                if item.filename == "ppt/slides/slide1.xml":
                    data = patched_xml
                elif item.filename == "ppt/slides/_rels/slide1.xml.rels":
                    data = slide1_rels
                target.writestr(item, data)
        output_pptx.write_bytes(working.read_bytes())
    return True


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
slide = prs.slides[-1]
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
    title_reference: Path | None = None,
) -> None:
    reference = title_reference or (ROOT / "SkillFoundry-Onboarding-v1.17.pptx")
    preserve_title_slide_from_reference(
        output_pptx,
        reference,
        footer=footer,
        page_no=1,
    )
    add_close_slide_email_hyperlink(output_pptx, email)
    patch_theme_hyperlink_white(output_pptx)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if len(args) < 3:
        print("Usage: enhance_onboarding_pptx.py <deck.pptx> <footer> <email>", file=sys.stderr)
        return 2
    enhance_onboarding_pptx(Path(args[0]), footer=args[1], email=args[2])
    return 0


if __name__ == "__main__":
    sys.exit(main())
