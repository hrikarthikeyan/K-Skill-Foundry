import tempfile
import unittest
from pathlib import Path
import importlib.util

SCRIPT = Path(__file__).parents[1] / "scripts" / "validate_bpmn_semantics.py"
spec = importlib.util.spec_from_file_location("qa", SCRIPT)
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)

GOOD = '''<mxfile><diagram><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/><mxCell id="s" value="Start" style="shape=mxgraph.bpmn.event;" vertex="1" parent="1"/><mxCell id="t" value="Review request" style="shape=mxgraph.bpmn.task2;" vertex="1" parent="1"/><mxCell id="z" value="End" style="shape=mxgraph.bpmn.event;" vertex="1" parent="1"/><mxCell id="e1" edge="1" source="s" target="t" parent="1"/><mxCell id="e2" edge="1" source="t" target="z" parent="1"/></root></mxGraphModel></diagram></mxfile>'''
BAD = '''<mxfile><diagram><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/><mxCell id="t" value="" style="shape=mxgraph.bpmn.task2;" vertex="1" parent="1"/><mxCell id="e" edge="1" source="t" target="missing" parent="1"/></root></mxGraphModel></diagram></mxfile>'''

class Tests(unittest.TestCase):
    def run_case(self, body):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.drawio"
            p.write_text(body, encoding="utf-8")
            return qa.validate(p)
    def test_good(self): self.assertEqual([], self.run_case(GOOD))
    def test_bad(self):
        errors = self.run_case(BAD)
        self.assertTrue(any("start event" in e for e in errors))
        self.assertTrue(any("end event" in e for e in errors))
        self.assertTrue(any("unlabeled" in e for e in errors))
        self.assertTrue(any("missing source or target" in e for e in errors))

if __name__ == "__main__": unittest.main()
