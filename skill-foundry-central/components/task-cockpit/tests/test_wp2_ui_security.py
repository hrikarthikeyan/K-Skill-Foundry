import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class UiSecurityTests(unittest.TestCase):
    def test_candidate_dynamic_text_uses_escape_html(self):
        js=(ROOT/"web"/"app.js").read_text(encoding="utf-8")
        self.assertIn("escapeHtml(displayTitle(candidate))",js)
        self.assertIn("escapeHtml(candidate.project || 'Personal')",js)
        self.assertIn("escapeHtml(candidate.summary || candidate.source_ref",js)
        self.assertIn("escapeHtml(candidate.candidate_type)",js)

    def test_no_script_inserts_source_body(self):
        js=(ROOT/"web"/"app.js").read_text(encoding="utf-8")
        self.assertNotIn("candidate.body",js)
        self.assertNotIn("message.body",js)

    def test_project_records_use_derived_display_labels(self):
        js=(ROOT/"web"/"app.js").read_text(encoding="utf-8")
        self.assertIn("item?.work_item_id",js)
        self.assertIn("projectLinked",js)

if __name__ == "__main__":
    unittest.main()
