#!/usr/bin/env python3
"""One-off generator for a customer-facing wastewater pitch deck."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

OUT = Path(__file__).resolve().parent / "autodesk-wastewater-management-pitch.pptx"

BLACK = RGBColor(0, 0, 0)
WHITE = RGBColor(255, 255, 255)
GREY = RGBColor(102, 102, 102)
LIGHT = RGBColor(245, 245, 240)
YELLOW = RGBColor(255, 254, 0)
BLUE = RGBColor(29, 145, 208)
TEAL = RGBColor(42, 208, 169)
ORANGE = RGBColor(240, 157, 79)


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def add_bar(slide, top=0, height=0.12, color=YELLOW):
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0), Inches(top), prs.slide_width, Inches(height)
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = color
        bar.line.fill.background()

    def add_footer(slide, text="Autodesk | Water & Wastewater"):
        box = slide.shapes.add_textbox(Inches(0.6), Inches(6.95), Inches(8), Inches(0.35))
        tf = box.text_frame
        tf.text = text
        p = tf.paragraphs[0]
        p.font.size = Pt(10)
        p.font.color.rgb = GREY

    def title_block(slide, title, subtitle=None, dark=False):
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = BLACK if dark else WHITE
        add_bar(slide)
        tbox = slide.shapes.add_textbox(Inches(0.9), Inches(1.4), Inches(11.5), Inches(1.8))
        tf = tbox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(40)
        p.font.bold = True
        p.font.color.rgb = WHITE if dark else BLACK
        if subtitle:
            sbox = slide.shapes.add_textbox(Inches(0.9), Inches(3.2), Inches(11), Inches(1.2))
            stf = sbox.text_frame
            stf.word_wrap = True
            sp = stf.paragraphs[0]
            sp.text = subtitle
            sp.font.size = Pt(22)
            sp.font.color.rgb = YELLOW if dark else GREY
        add_footer(slide)

    def bullet_slide(title, bullets, subtitle=None):
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = WHITE
        add_bar(slide)
        tbox = slide.shapes.add_textbox(Inches(0.9), Inches(0.55), Inches(11.5), Inches(0.9))
        tp = tbox.text_frame.paragraphs[0]
        tp.text = title
        tp.font.size = Pt(30)
        tp.font.bold = True
        tp.font.color.rgb = BLACK
        y = 1.55
        if subtitle:
            sbox = slide.shapes.add_textbox(Inches(0.9), Inches(1.45), Inches(11), Inches(0.6))
            sp = sbox.text_frame.paragraphs[0]
            sp.text = subtitle
            sp.font.size = Pt(16)
            sp.font.color.rgb = GREY
            y = 2.05
        bbox = slide.shapes.add_textbox(Inches(0.9), Inches(y), Inches(11.5), Inches(4.8))
        tf = bbox.text_frame
        tf.word_wrap = True
        for i, item in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = item
            p.font.size = Pt(20)
            p.font.color.rgb = BLACK
            p.space_after = Pt(14)
        add_footer(slide)

    def three_column_slide(title, columns):
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = WHITE
        add_bar(slide)
        tbox = slide.shapes.add_textbox(Inches(0.9), Inches(0.55), Inches(11.5), Inches(0.8))
        tp = tbox.text_frame.paragraphs[0]
        tp.text = title
        tp.font.size = Pt(30)
        tp.font.bold = True
        colors = [BLUE, TEAL, ORANGE]
        lefts = [0.9, 4.6, 8.3]
        for idx, (heading, points) in enumerate(columns):
            card = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(lefts[idx]),
                Inches(1.6),
                Inches(3.5),
                Inches(4.8),
            )
            card.fill.solid()
            card.fill.fore_color.rgb = LIGHT
            card.line.color.rgb = colors[idx]
            hbox = slide.shapes.add_textbox(
                Inches(lefts[idx] + 0.2), Inches(1.85), Inches(3.1), Inches(0.7)
            )
            hp = hbox.text_frame.paragraphs[0]
            hp.text = heading
            hp.font.size = Pt(18)
            hp.font.bold = True
            hp.font.color.rgb = colors[idx]
            bbox = slide.shapes.add_textbox(
                Inches(lefts[idx] + 0.2), Inches(2.55), Inches(3.1), Inches(3.5)
            )
            tf = bbox.text_frame
            tf.word_wrap = True
            for i, pt in enumerate(points):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.text = pt
                p.font.size = Pt(14)
                p.font.color.rgb = BLACK
                p.space_after = Pt(8)
        add_footer(slide)

    s1 = prs.slides.add_slide(blank)
    title_block(
        s1,
        "Autodesk for Wastewater Management",
        "A connected platform for planning, delivery, and operations",
        dark=True,
    )
    meta = s1.shapes.add_textbox(Inches(0.9), Inches(5.0), Inches(8), Inches(1.0))
    mp = meta.text_frame.paragraphs[0]
    mp.text = "Customer overview | August 2026"
    mp.font.size = Pt(16)
    mp.font.color.rgb = WHITE

    bullet_slide(
        "Why utilities are transforming now",
        [
            "Aging networks and treatment assets need renewal without service disruption",
            "Tighter environmental regulation and reporting expectations",
            "More frequent storm events driving capacity and resilience priorities",
            "Siloed design, construction, and operations data slowing decisions",
            "Skilled workforce gaps increasing pressure to standardize and automate",
        ],
        subtitle="Industry context for your conversation",
    )

    three_column_slide(
        "Autodesk capabilities across the wastewater lifecycle",
        [
            (
                "Plan & Design",
                [
                    "Conceptual and preliminary design for networks and plants",
                    "Hydraulic modeling and scenario analysis",
                    "Coordinated BIM for treatment facilities and civil works",
                    "Standards-based documentation for approvals",
                ],
            ),
            (
                "Build & Deliver",
                [
                    "Model-based quantity and constructability workflows",
                    "Field-to-office coordination on construction sites",
                    "Issue tracking and change visibility across teams",
                    "Safer handover from project delivery to operations",
                ],
            ),
            (
                "Operate & Optimize",
                [
                    "Connected asset and performance information",
                    "Operational dashboards and incident response context",
                    "Foundation for digital twin and predictive insight",
                    "Better continuity from capital program to O&M",
                ],
            ),
        ],
    )

    bullet_slide(
        "Outcomes customers can expect",
        [
            "Faster, more confident planning for network and plant investments",
            "Fewer clashes and rework between design, construction, and commissioning",
            "Clearer compliance evidence across design assumptions and as-built records",
            "A single source of truth that survives project handover",
            "Improved collaboration between engineers, contractors, and utility operators",
        ],
        subtitle="Value themes — tailor with customer-specific proof points",
    )

    s5 = prs.slides.add_slide(blank)
    s5.background.fill.solid()
    s5.background.fill.fore_color.rgb = BLACK
    add_bar(s5)
    tbox = s5.shapes.add_textbox(Inches(0.9), Inches(2.0), Inches(11), Inches(1.2))
    tp = tbox.text_frame.paragraphs[0]
    tp.text = "Let's shape your next step"
    tp.font.size = Pt(36)
    tp.font.bold = True
    tp.font.color.rgb = WHITE
    sub = s5.shapes.add_textbox(Inches(0.9), Inches(3.2), Inches(11), Inches(2.2))
    stf = sub.text_frame
    stf.word_wrap = True
    for i, line in enumerate(
        [
            "Start with one high-value workflow: capital planning, plant upgrade, or network resilience",
            "Align stakeholders on data, standards, and handover expectations",
            "Define a phased roadmap from pilot to enterprise scale",
        ]
    ):
        p = stf.paragraphs[0] if i == 0 else stf.add_paragraph()
        p.text = line
        p.font.size = Pt(20)
        p.font.color.rgb = YELLOW
        p.space_after = Pt(10)
    cta = s5.shapes.add_textbox(Inches(0.9), Inches(5.6), Inches(10), Inches(0.6))
    cp = cta.text_frame.paragraphs[0]
    cp.text = "Questions and discussion"
    cp.font.size = Pt(18)
    cp.font.color.rgb = WHITE
    add_footer(s5, "Autodesk | Confidential customer conversation")

    prs.save(OUT)
    print(f"Wrote {OUT}")
    print(f"Slides: {len(prs.slides)}")


if __name__ == "__main__":
    main()
