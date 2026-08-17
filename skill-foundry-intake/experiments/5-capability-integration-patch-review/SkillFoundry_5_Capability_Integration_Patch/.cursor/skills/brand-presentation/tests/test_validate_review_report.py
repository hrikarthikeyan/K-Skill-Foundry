import tempfile
import unittest
from pathlib import Path
import importlib.util

SCRIPT = Path(__file__).parents[1] / "scripts" / "validate_review_report.py"
spec = importlib.util.spec_from_file_location("qa", SCRIPT)
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)

GOOD_NARRATIVE = '''# Review\n## Review configuration\nSource deck: a.pptx\nReview track: Executive Decision\n## Executive assessment\nPass with fixes\n## Findings\n- issue\n## Priority actions\n- fix\n## Storytelling assessment\nSCQA used as diagnostic only.\n## Limitations\nNone.\n'''
GOOD_BRAND = '''# Review\n## Review configuration\nSource file: a.pptx\nBrand source: Autodesk approved source v1\n## Executive assessment\nPartial\n## Brand dimension results\nLogo okay.\n## Findings\n- issue\n## Priority actions\n- fix\n## Limitations\nNone.\n'''

class Tests(unittest.TestCase):
    def case(self, body, kind):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "review.md"
            p.write_text(body, encoding="utf-8")
            return qa.validate(p, kind)
    def test_narrative_good(self): self.assertEqual([], self.case(GOOD_NARRATIVE, "narrative"))
    def test_brand_good(self): self.assertEqual([], self.case(GOOD_BRAND, "brand"))
    def test_missing_contract(self): self.assertTrue(self.case("Pass", "brand"))

if __name__ == "__main__": unittest.main()
