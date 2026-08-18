#!/usr/bin/env python3
"""Regression tests for the SkillFoundry evidence-support guardrail."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("source_verifier.py")
spec = importlib.util.spec_from_file_location("skillfoundry_source_verifier", MODULE_PATH)
sv = importlib.util.module_from_spec(spec)
assert spec and spec.loader
sys.modules[spec.name] = sv
spec.loader.exec_module(sv)


def payload(
    *,
    claim="Solar power generated 5.5% of global electricity in 2023.",
    anchor="5.5% of global electricity in 2023",
    text="In 2023, solar power generated 5.5% of global electricity.",
    verdict="SUPPORTED",
    quote="In 2023, solar power generated 5.5% of global electricity.",
    status=200,
    error=None,
    confidence=0.92,
    mismatch="none",
):
    return {
        "claim": claim,
        "anchor": anchor,
        "source": {
            "id": "SRC-1",
            "url": "https://example.org/report",
            "title": "Example report",
            "classification": "Public",
            "source_tier": "C",
            "http_status": status,
            "access_error": error,
            "text": text,
        },
        "assessment": {
            "verdict": verdict,
            "confidence": confidence,
            "evidence_quote": quote,
            "reason": "The source states the cited figure directly.",
            "mismatch_type": mismatch,
            "missing_element": None,
        },
    }


class ValidateTests(unittest.TestCase):
    def test_supported_exact_quote_passes(self):
        result = sv.validate(payload())
        self.assertEqual(result.verdict, "SUPPORTED")
        self.assertEqual(result.quality_gate, "PASS")
        self.assertTrue(result.quote_verified)
        self.assertTrue(result.numeric_match)
        self.assertEqual(result.quote_match, "exact")

    def test_supported_without_quote_is_downgraded(self):
        p = payload(quote=None)
        result = sv.validate(p)
        self.assertEqual(result.verdict, "PARTIAL")
        self.assertEqual(result.quality_gate, "REVIEW")
        self.assertFalse(result.quote_verified)

    def test_unlocatable_quote_is_downgraded(self):
        p = payload(quote="This sentence was never on the page.")
        result = sv.validate(p)
        self.assertEqual(result.verdict, "PARTIAL")
        self.assertIn("grounding", " ".join(result.warnings).lower())

    def test_whitespace_normalization_is_allowed_but_flagged(self):
        p = payload(
            text="In 2023, solar power generated\n5.5% of global electricity.",
            quote="In 2023, solar power generated 5.5% of global electricity.",
        )
        result = sv.validate(p)
        self.assertEqual(result.verdict, "SUPPORTED")
        self.assertEqual(result.quote_match, "normalized-whitespace")
        self.assertTrue(result.warnings)

    def test_numeric_specificity_mismatch_is_downgraded(self):
        p = payload(
            claim="The cost fell by 89% between 2010 and 2023.",
            anchor="fell by 89% between 2010 and 2023",
            text="The cost fell by 80% between 2010 and 2023.",
            quote="The cost fell by 80% between 2010 and 2023.",
        )
        result = sv.validate(p)
        self.assertEqual(result.verdict, "PARTIAL")
        self.assertEqual(result.mismatch_type, "number")
        self.assertFalse(result.numeric_match)
        self.assertIn("89%", result.numeric_focus)

    def test_semantic_unsupported_is_not_softened(self):
        p = payload(verdict="UNSUPPORTED", quote=None, mismatch="number")
        p["assessment"]["missing_element"] = "the claimed 45% efficiency figure"
        result = sv.validate(p)
        self.assertEqual(result.verdict, "UNSUPPORTED")
        self.assertEqual(result.quality_gate, "FAIL")

    def test_dead_or_blocked_source_is_unreachable_not_unsupported(self):
        for status in (403, 404, 410, 429, 503):
            with self.subTest(status=status):
                p = payload(status=status)
                p["source"]["text"] = ""
                result = sv.validate(p)
                self.assertEqual(result.verdict, "UNREACHABLE")
                self.assertEqual(result.quality_gate, "NOT_VERIFIABLE")

    def test_tool_failure_is_separate_system_error(self):
        p = payload(verdict="SYSTEM_ERROR", quote=None)
        p["assessment"]["reason"] = "Provider authentication failed."
        p["source"]["text"] = ""
        result = sv.validate(p)
        self.assertEqual(result.verdict, "SYSTEM_ERROR")
        self.assertEqual(result.quality_gate, "SYSTEM_ERROR")

    def test_public_web_is_denied_for_non_public_source(self):
        self.assertTrue(sv.public_web_allowed("Public"))
        self.assertFalse(sv.public_web_allowed("Internal"))
        self.assertFalse(sv.public_web_allowed("Confidential"))
        self.assertFalse(sv.public_web_allowed("Highly confidential / restricted"))


class ParserTests(unittest.TestCase):
    def test_two_links_in_one_sentence_remain_two_claims(self):
        text = (
            "Capacity reached [2,200 GW](https://example.org/a), while China "
            "added [more than 60%](https://example.org/b) of new capacity."
        )
        claims = sv.extract_citations(text)
        self.assertEqual(len(claims), 2)
        self.assertEqual(claims[0].claim, claims[1].claim)
        self.assertEqual(claims[0].anchor, "2,200 GW")
        self.assertEqual(claims[1].anchor, "more than 60%")


class WindowTests(unittest.TestCase):
    def test_evidence_window_prefers_material_numbers(self):
        filler = "Background paragraph about energy markets. " * 120
        target = "The global weighted average solar cost declined by 89% between 2010 and 2023."
        text = filler + "\n\n" + target + "\n\n" + filler
        out = sv.prepare_evidence_window(
            text,
            "Solar cost fell by 89% between 2010 and 2023.",
            "fell by 89% between 2010 and 2023",
            max_chars=1500,
        )
        self.assertIn(target, out["evidence_window"])
        self.assertLessEqual(out["window_chars"], 1500)
        self.assertTrue(out["truncated"])


class ReplacementTests(unittest.TestCase):
    def test_partial_candidate_is_never_a_replacement(self):
        out = sv.select_replacement(
            [{"url": "a", "verdict": "PARTIAL", "quote_verified": True, "confidence": 0.99, "source_tier": "C"}]
        )
        self.assertIsNone(out["replacement"])
        self.assertEqual(out["best_partial"]["url"], "a")

    def test_supported_grounded_candidate_wins_by_source_tier(self):
        out = sv.select_replacement(
            [
                {"url": "secondary", "verdict": "SUPPORTED", "quote_verified": True, "confidence": 0.99, "source_tier": "D"},
                {"url": "primary", "verdict": "SUPPORTED", "quote_verified": True, "confidence": 0.87, "source_tier": "C"},
                {"url": "bad", "verdict": "SUPPORTED", "quote_verified": False, "confidence": 1.0, "source_tier": "C"},
            ]
        )
        self.assertEqual(out["replacement"]["url"], "primary")
        self.assertEqual(out["supported_candidates"], 2)


class CliTests(unittest.TestCase):
    def test_cli_validate_smoke(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "input.json"
            path.write_text(json.dumps(payload()), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(MODULE_PATH), "validate", "--input", str(path)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertEqual(data["quality_gate"], "PASS")

    def test_cli_strict_returns_nonzero_for_review(self):
        with tempfile.TemporaryDirectory() as td:
            p = payload(quote=None)
            path = Path(td) / "input.json"
            path.write_text(json.dumps(p), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(MODULE_PATH), "validate", "--strict", "--input", str(path)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
