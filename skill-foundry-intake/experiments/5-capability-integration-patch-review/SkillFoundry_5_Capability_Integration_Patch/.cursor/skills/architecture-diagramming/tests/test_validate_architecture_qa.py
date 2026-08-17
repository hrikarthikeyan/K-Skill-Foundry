import tempfile
import unittest
from pathlib import Path
import importlib.util

SCRIPT = Path(__file__).parents[1] / "scripts" / "validate_drawio.py"
spec = importlib.util.spec_from_file_location("qa", SCRIPT)
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)

GOOD = '''<mxfile><diagram><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/><mxCell id="a" value="Architecture Overview" vertex="1" parent="1"/><mxCell id="b" value="Service" vertex="1" parent="1"/><mxCell id="e" value="uses" edge="1" source="a" target="b" parent="1"/></root></mxGraphModel></diagram></mxfile>'''
BAD = '''<mxfile><diagram><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/><mxCell id="a" value="Thing" vertex="1" parent="1"/><mxCell id="b" value="Other" vertex="1" parent="1"/><mxCell id="e" value="" edge="1" source="a" target="missing" parent="1"/></root></mxGraphModel></diagram></mxfile>'''

class Tests(unittest.TestCase):
    def run_case(self, body, **kwargs):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.drawio"
            p.write_text(body, encoding="utf-8")
            return qa.validate(p, **kwargs)
    def test_existing_default_behavior_is_preserved(self):
        self.assertEqual([], self.run_case(BAD))
    def test_good_strict_architecture_baseline(self):
        self.assertEqual([], self.run_case(GOOD, require_edges=True, require_labeled_edges=True, require_scope_label=True))
    def test_bad_strict_architecture_baseline(self):
        errors = self.run_case(BAD, require_edges=True, require_labeled_edges=True, require_scope_label=True)
        self.assertTrue(any("relationship label" in e for e in errors))
        self.assertTrue(any("missing source or target" in e for e in errors))
        self.assertTrue(any("scope/title" in e for e in errors))

if __name__ == "__main__": unittest.main()
