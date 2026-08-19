import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
SKILL = HERE.parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


drawio_qa = load_module("drawio_qa", SKILL / "scripts" / "validate_drawio.py")
std_qa = load_module("std_qa", SKILL / "scripts" / "validate_architecture_standards.py")
meta = load_module("diagram_meta", SKILL / "scripts" / "manage_diagram_metadata.py")


def fixture(*, color_key=True, passive=False, control=True, mismatch=False):
    root_attrs = (
        'sfMetadataSchema="skillfoundry.diagram-control.v2" '
        'sfArtifactId="test-artifact" sfViewName="Executive Context" sfPreparedFor="Example Customer" sfCreatedBy="Test Consultant" '
        'sfCreatedAt="190826 - 11" sfReviewedBy="No Name" sfReviewedAt="000000 - 00" '
        'sfVersion="V0.00" sfVersionSequence="0" sfPreviousVersion="" sfLastModifiedAt="190826 - 11"'
    )
    meta_text = "LEGEND " + ("COLOR KEY: navy = operating zone; " if color_key else "") + (
        "color denotes zone, shape denotes ArchiMate type. Scope: test Status: Conceptual "
        "Maintainer: Architecture"
    )
    control_text = (
        "DIAGRAM CONTROL&#10;View: Executive Context&#10;Prepared for: Example Customer&#10;Created by: Test Consultant&#10;Reviewed by: No Name&#10;"
        "Created at: 190826 - 11&#10;Reviewed at: 000000 - 00&#10;"
        f"Version: {'V0.01' if mismatch else 'V0.00'}"
    )
    a_style = "shape=mxgraph.archimate3.application;appType=passive;" if passive else "shape=mxgraph.archimate3.application;appType=comp;"
    rel = "data moves (flow)" if passive else "invokes (triggering)"
    control_cell = (
        f'<mxCell id="sf-diagram-control" value="{control_text}" vertex="1" parent="1" style="text;">'
        '<mxGeometry x="700" y="20" width="280" height="108" as="geometry"/></mxCell>'
        if control else ""
    )
    return f'''<mxfile {root_attrs}><diagram><mxGraphModel pageWidth="1000" pageHeight="700"><root>
<mxCell id="0"/><mxCell id="1" parent="0"/>
<mxCell id="title" value="Architecture Overview" vertex="1" parent="1" style="text;"/>
<mxCell id="meta" value="{meta_text}" vertex="1" parent="1" style="text;"/>
{control_cell}
<mxCell id="a" value="{'Data' if passive else 'Component'}" vertex="1" parent="1" style="{a_style}"/>
<mxCell id="b" value="Function" vertex="1" parent="1" style="shape=mxgraph.archimate3.application;appType=func;"/>
<mxCell id="e" value="{rel}" edge="1" source="a" target="b" parent="1"/>
</root></mxGraphModel></diagram></mxfile>'''



def visual_fixture(*, overlap=False, tangential=False, guide=True, line_cross=False, label_overlap=False):
    guide_cell = (
        '<mxCell id="sf-how-to-read" value="HOW TO READ — Start at A and follow 1 → 9. Numbers show the narrative sequence, not ArchiMate semantics; use the notation legend for formal relationships." vertex="1" parent="1" style="text;fontSize=10;"><mxGeometry x="250" y="120" width="420" height="50" as="geometry"/></mxCell>'
        if guide else ""
    )
    b_x = 210 if overlap else 420
    if tangential:
        entry_x, entry_y = "0.5", "0"
        points = '<Array as="points"><mxPoint x="320" y="300"/></Array>'
    else:
        entry_x, entry_y = "0", "0.5"
        points = '<Array as="points"><mxPoint x="320" y="300"/></Array>'
    obstruction = (
        '<mxCell id="obstruction" value="Readable annotation" vertex="1" parent="1" style="text;fontSize=10;"><mxGeometry x="300" y="285" width="90" height="30" as="geometry"/></mxCell>'
        if line_cross else ""
    )
    edge_value = ("1 this relationship label is intentionally far too long and overlaps the connected shapes (triggering)" if label_overlap else "1 request (triggering)")
    parts = [
        '<mxfile sfMetadataSchema="skillfoundry.diagram-control.v2" sfArtifactId="layout-test" sfViewName="Executive Context" sfPreparedFor="Example Customer" sfCreatedBy="Test Consultant" sfCreatedAt="190826 - 11" sfReviewedBy="No Name" sfReviewedAt="000000 - 00" sfVersion="V0.00" sfVersionSequence="0" sfPreviousVersion="" sfLastModifiedAt="190826 - 11"><diagram><mxGraphModel pageWidth="1000" pageHeight="700"><root>',
        '<mxCell id="0"/><mxCell id="1" parent="0"/>',
        '<mxCell id="title" value="Architecture Overview" vertex="1" parent="1" style="text;fontSize=20;"><mxGeometry x="30" y="20" width="600" height="40" as="geometry"/></mxCell>',
        '<mxCell id="meta" value="RELATIONSHIP / NOTATION LEGEND; COLOR KEY: blue = app; Scope: test; Status: Conceptual; Maintainer: Architecture" vertex="1" parent="1" style="text;fontSize=9;"><mxGeometry x="30" y="620" width="650" height="40" as="geometry"/></mxCell>',
        '<mxCell id="sf-diagram-control" value="DIAGRAM CONTROL&#10;View: Executive Context&#10;Prepared for: Example Customer&#10;Created by: Test Consultant&#10;Reviewed by: No Name&#10;Created at: 190826 - 11&#10;Reviewed at: 000000 - 00&#10;Version: V0.00" vertex="1" parent="1" style="text;fontSize=9;"><mxGeometry x="700" y="20" width="280" height="108" as="geometry"/></mxCell>',
        guide_cell,
        obstruction,
        '<mxCell id="a" value="A  1 request" vertex="1" parent="1" style="shape=mxgraph.archimate3.application;appType=comp;fontSize=11;"><mxGeometry x="80" y="250" width="150" height="100" as="geometry"/></mxCell>',
        f'<mxCell id="b" value="B" vertex="1" parent="1" style="shape=mxgraph.archimate3.application;appType=func;fontSize=11;"><mxGeometry x="{b_x}" y="250" width="160" height="100" as="geometry"/></mxCell>',
        f'<mxCell id="e" value="{edge_value}" edge="1" source="a" target="b" parent="1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;exitX=1;exitY=0.5;entryX={entry_x};entryY={entry_y};"><mxGeometry relative="1" as="geometry">{points}</mxGeometry></mxCell>',
        '</root></mxGraphModel></diagram></mxfile>',
    ]
    return "".join(parts)


class DrawioTests(unittest.TestCase):
    def run_case(self, body, **kwargs):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.drawio"
            p.write_text(body, encoding="utf-8")
            return drawio_qa.validate_detailed(p, **kwargs)

    def governed(self, body, profile="archimate-informed"):
        return self.run_case(
            body, require_edges=True, require_labeled_edges=True,
            require_scope_label=True, require_metadata=True, profile=profile,
        )

    def test_good_archimate_informed(self):
        errors, _ = self.governed(fixture())
        self.assertEqual([], errors)

    def test_metadata_requires_color_key(self):
        errors, _ = self.governed(fixture(color_key=False))
        self.assertTrue(any("COLOR KEY" in e for e in errors))

    def test_metadata_requires_top_right_control(self):
        errors, _ = self.governed(fixture(control=False))
        self.assertTrue(any("DIAGRAM CONTROL" in e for e in errors))

    def test_visible_embedded_version_mismatch_blocks(self):
        errors, _ = self.governed(fixture(mismatch=True))
        self.assertTrue(any("does not match embedded metadata" in e for e in errors))

    def test_missing_view_or_prepared_for_blocks_release(self):
        body = fixture().replace('sfPreparedFor="Example Customer"', 'sfPreparedFor=""').replace('Prepared for: Example Customer&#10;', '')
        errors, _ = self.governed(body)
        self.assertTrue(any("Prepared for" in e or "sfPreparedFor" in e for e in errors))

    def test_passive_flow_blocks_strict(self):
        errors, _ = self.governed(fixture(passive=True), profile="archimate-strict")
        self.assertTrue(any("passive structure" in e for e in errors))

    def test_passive_flow_warns_informed(self):
        errors, warnings = self.governed(fixture(passive=True))
        self.assertEqual([], errors)
        self.assertTrue(any("passive structure" in w for w in warnings))

    def test_visual_layout_good(self):
        errors, _ = self.run_case(visual_fixture(), require_visual_layout=True)
        self.assertEqual([], errors)

    def test_visual_layout_blocks_overlap(self):
        errors, _ = self.run_case(visual_fixture(overlap=True), require_visual_layout=True)
        self.assertTrue(any("visual overlap" in e for e in errors))

    def test_visual_layout_blocks_tangential_arrow(self):
        errors, _ = self.run_case(visual_fixture(tangential=True), require_visual_layout=True)
        self.assertTrue(any("perpendicular" in e or "tangentially" in e for e in errors))

    def test_numbered_diagram_requires_how_to_read(self):
        errors, _ = self.run_case(visual_fixture(guide=False), require_visual_layout=True)
        self.assertTrue(any("HOW TO READ" in e for e in errors))

    def test_visual_layout_blocks_connector_through_text(self):
        errors, _ = self.run_case(visual_fixture(line_cross=True), require_visual_layout=True)
        self.assertTrue(any("connector crosses text box" in e for e in errors))

    def test_visual_layout_blocks_edge_label_overlap(self):
        errors, _ = self.run_case(visual_fixture(label_overlap=True), require_visual_layout=True)
        self.assertTrue(any("relationship label overlaps" in e for e in errors))

class DiagramMetadataTests(unittest.TestCase):
    SIMPLE = '''<mxfile><diagram id="d"><mxGraphModel pageWidth="1000" pageHeight="700"><root><mxCell id="0"/><mxCell id="1" parent="0"/><mxCell id="title" value="Architecture Overview" vertex="1" parent="1" style="text;"/></root></mxGraphModel></diagram></mxfile>'''

    def load_file(self, text=None):
        d = tempfile.TemporaryDirectory()
        p = Path(d.name) / "x.drawio"
        p.write_text(text or self.SIMPLE, encoding="utf-8")
        tree, root, model, graph_root = meta.load(p)
        return d, p, tree, root, model, graph_root

    def test_new_diagram_defaults_to_v000(self):
        d, p, tree, root, model, graph_root = self.load_file()
        try:
            meta.initialize(root, model, graph_root, "Test Consultant", "190826 - 11", "Executive Context", "Example Customer")
            self.assertEqual("V0.00", root.get("sfVersion"))
            self.assertEqual("0", root.get("sfVersionSequence"))
            self.assertEqual("Executive Context", root.get("sfViewName"))
            self.assertEqual("Example Customer", root.get("sfPreparedFor"))
            self.assertEqual("No Name", root.get("sfReviewedBy"))
            self.assertEqual("000000 - 00", root.get("sfReviewedAt"))
            self.assertEqual([], meta.check(root, model, graph_root))
        finally:
            d.cleanup()


    def test_view_and_prepared_for_are_mandatory(self):
        d, p, tree, root, model, graph_root = self.load_file()
        try:
            with self.assertRaises(ValueError):
                meta.initialize(root, model, graph_root, "Test Consultant", "190826 - 11", "", "Example Customer")
            with self.assertRaises(ValueError):
                meta.initialize(root, model, graph_root, "Test Consultant", "190826 - 11", "Executive Context", "")
        finally:
            d.cleanup()

    def test_version_rollover_v099_to_v100(self):
        d, p, tree, root, model, graph_root = self.load_file()
        try:
            meta.initialize(root, model, graph_root, "Test Consultant", "190826 - 11", "Executive Context", "Example Customer")
            root.set("sfVersionSequence", "99")
            root.set("sfVersion", "V0.99")
            root.set("sfPreviousVersion", "V0.98")
            meta.ensure_control(model, graph_root, root)
            old, new = meta.bump(root, model, graph_root, "190826 - 12")
            self.assertEqual(("V0.99", "V1.00"), (old, new))
            self.assertEqual("100", root.get("sfVersionSequence"))
            self.assertEqual("V0.99", root.get("sfPreviousVersion"))
        finally:
            d.cleanup()

    def test_legacy_v12_normalizes_to_v102(self):
        legacy = self.SIMPLE.replace('value="Architecture Overview"', 'value="Architecture Overview v1.2"')
        d, p, tree, root, model, graph_root = self.load_file(legacy)
        try:
            meta.initialize(root, model, graph_root, "Test Consultant", "190826 - 11", "Executive Context", "Example Customer")
            self.assertEqual("V1.02", root.get("sfVersion"))
            self.assertEqual("102", root.get("sfVersionSequence"))
            self.assertEqual("v1.2", root.get("sfVersionMigratedFrom"))
            self.assertEqual([], meta.check(root, model, graph_root))
        finally:
            d.cleanup()

    def test_review_stamp_does_not_bump_version(self):
        d, p, tree, root, model, graph_root = self.load_file()
        try:
            meta.initialize(root, model, graph_root, "Test Consultant", "190826 - 11", "Executive Context", "Example Customer")
            meta.review(root, model, graph_root, "Reviewer Person", "190826 - 13")
            self.assertEqual("V0.00", root.get("sfVersion"))
            self.assertEqual("Reviewer Person", root.get("sfReviewedBy"))
            self.assertEqual("190826 - 13", root.get("sfReviewedAt"))
            self.assertEqual([], meta.check(root, model, graph_root))
        finally:
            d.cleanup()


class StandardsTests(unittest.TestCase):
    def make_skill(self, root: Path, bad: bool = False):
        (root / "references").mkdir(parents=True)
        (root / "review" / "reviews").mkdir(parents=True)
        lock = {
            "standards": {
                "archimate": {
                    "status": "approved",
                    "approved_version": "3.2",
                    "reverify_by": "2099-01-01",
                    "blocked_unverified_claim_patterns": [r"ArchiMate\s*4\.0", r"\bC260\b", r"\bi260\.pdf\b"],
                }
            }
        }
        (root / "references" / "standards-lock.json").write_text(json.dumps(lock), encoding="utf-8")
        (root / "references" / "ARCHIMATE_STANDARD_BASELINE.md").write_text("ArchiMate 3.2 standards-lock.json", encoding="utf-8")
        (root / "references" / "ARCHITECTURE_VIEWPOINT_WORKFLOW.md").write_text("Mandatory consultant viewpoint interview Viewpoint Contract LIGHT profile MEDIUM profile DETAILED profile", encoding="utf-8")
        (root / "references" / "VIEWPOINT_CONTRACT_TEMPLATE.md").write_text("Prepared for (customer / viewer / company) Primary viewer / role Purpose: INFORM | DECIDE | DESIGN Available explanation / consumption time Ready for Draw.io", encoding="utf-8")
        (root / "references" / "ARCHITECTURE_PROFESSIONAL_PRACTICES.md").write_text("P0 - Must have Audience acceptance Model ID vs View ID vs Artifact Version", encoding="utf-8")
        (root / "references" / "archimate-guide.md").write_text("ArchiMate 3.2 ARCHIMATE_STANDARD_BASELINE.md Viewpoint first INFORM DECIDE DESIGN", encoding="utf-8")
        (root / "references" / "DIAGRAM_CONTROL_METADATA_STANDARD.md").write_text("DIAGRAM CONTROL sfViewName sfPreparedFor sfVersionSequence V0.00", encoding="utf-8")
        (root / "references" / "drawio-governance.md").write_text("Viewpoint-first rule DIAGRAM CONTROL Prepared for COLOR KEY manage_diagram_metadata.py", encoding="utf-8")
        (root / "review" / "reviews" / "review-archimate-diagram.md").write_text("ARCHIMATE_STANDARD_BASELINE.md validate_architecture_standards.py Audience acceptance", encoding="utf-8")
        (root / "SKILL.md").write_text("Standards provenance gate Viewpoint-first creation gate validate_architecture_standards.py", encoding="utf-8")
        if bad:
            (root / "references" / "bad.md").write_text("Use ArchiMate 4.0 C260 i260.pdf", encoding="utf-8")

    def test_standard_guard_passes_clean_baseline(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.make_skill(root, False)
            self.assertEqual([], std_qa.validate(root, today=dt.date(2026, 8, 19)))

    def test_standard_guard_blocks_unverified_claim(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.make_skill(root, True)
            errs = std_qa.validate(root, today=dt.date(2026, 8, 19))
            self.assertTrue(any("unverified standards claim" in e for e in errs))

    def test_standard_guard_requires_viewpoint_workflow(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.make_skill(root, False)
            (root / "references" / "ARCHITECTURE_VIEWPOINT_WORKFLOW.md").unlink()
            errs = std_qa.validate(root, today=dt.date(2026, 8, 19))
            self.assertTrue(any("ARCHITECTURE_VIEWPOINT_WORKFLOW.md" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
