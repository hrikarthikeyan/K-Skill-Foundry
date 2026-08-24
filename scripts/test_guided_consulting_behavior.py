#!/usr/bin/env python3
"""Static behavioral contract tests for SkillFoundry's guided consultant UX.

This does not pretend to unit-test an LLM. It protects the instruction surfaces,
cross-tool parity, and anti-patterns so a technically healthy build cannot silently
revert to capability-dump behavior.
"""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "skill-foundry-central/contracts/GUIDED_CONSULTING_INTERACTION.md"
LEAD = ROOT / ".cursor/skills/ai-native-lead-consultant/SKILL.md"
RULE = ROOT / ".cursor/rules/capability-discovery.mdc"
CHATGPT = ROOT / "docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md"
COPILOT = ROOT / "docs/external/COPILOT_M365_INSTRUCTIONS.md"
AGENTS = ROOT / "AGENTS.md"
CLAUDE = ROOT / "CLAUDE.md"
GITHUB_COPILOT = ROOT / ".github/copilot-instructions.md"
WORKFLOWS = ROOT / ".cursor/skills/ai-native-lead-consultant/references/workflows.md"
PORTABLE_AGENTS = ROOT / ".cursor/skills/ai-native-lead-consultant/assets/AGENTS.md"
PORTABLE_CLAUDE = ROOT / ".cursor/skills/ai-native-lead-consultant/assets/CLAUDE.md"
PORTABLE_COPILOT = ROOT / ".cursor/skills/ai-native-lead-consultant/assets/copilot-instructions.md"
PORTABLE_CURSOR = ROOT / ".cursor/skills/ai-native-lead-consultant/assets/ai-native-lead-consultant.mdc"
PORTABLE_ASSETS = (PORTABLE_AGENTS, PORTABLE_CLAUDE, PORTABLE_COPILOT, PORTABLE_CURSOR)


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def rubric(response: str, mode: str) -> list[str]:
    """Small deterministic QA rubric for captured/example responses."""
    low = response.lower()
    errors: list[str] = []
    if mode in {"guided", "direct"}:
        lines = [line.strip() for line in response.splitlines() if line.strip()]
        availability_hits = sum(1 for line in lines if any(tag in line.lower() for tag in (
            "available", "limited", "planned", "experimental"
        )))
        capability_like_hits = sum(1 for term in (
            "discovery preparation", "meeting preparation", "workshop preparation",
            "transcript analysis", "meeting minutes", "evidence synthesis",
            "requirements analysis", "branded deliverable", "bpmn",
        ) if term in low)
        if availability_hits >= 6 or capability_like_hits >= 7:
            errors.append("catalogue_dump")
        if ".cursor/skills" in low or "capability id" in low:
            errors.append("implementation_leak")
    if mode == "guided":
        if not any(term in low for term in ("recommend", "next step", "i would", "path")):
            errors.append("no_recommendation")
        if not any(term in low for term in ("outcome", "decision", "align", "understand")):
            errors.append("no_outcome_orientation")
    if mode == "direct" and any(term in low for term in ("choose a capability", "which capability would you like")):
        errors.append("unnecessary_orchestration")
    return errors


class GuidedBehaviorTests(unittest.TestCase):
    def test_canonical_contract_exists_and_has_three_modes(self):
        body = text(CONTRACT)
        for marker in ("GUIDED", "DIRECT", "EXPLORE", "Understand", "Orient", "Recommend", "Guide", "Start", "Continue"):
            self.assertIn(marker, body)
        self.assertTrue(
            "at most two" in body.lower() or "no more than two" in body.lower(),
            "blocking-question cap must be semantic, not wording-specific",
        )
        self.assertIn("Do not dump", body)

    def test_lead_consultant_and_workflows_reference_contract(self):
        ref = "skill-foundry-central/contracts/GUIDED_CONSULTING_INTERACTION.md"
        self.assertIn(ref, text(LEAD))
        self.assertIn(ref, text(WORKFLOWS))

    def test_cross_tool_instructions_share_mode_language(self):
        for path in (CHATGPT, COPILOT, AGENTS, CLAUDE, GITHUB_COPILOT):
            body = text(path)
            for marker in ("GUIDED", "DIRECT", "EXPLORE"):
                self.assertIn(marker, body, str(path))
            self.assertIn("GUIDED_CONSULTING_INTERACTION.md", body, str(path))

    def test_portable_lead_consultant_assets_preserve_interaction_parity(self):
        for path in PORTABLE_ASSETS:
            body = text(path)
            low = body.lower()
            for marker in ("GUIDED", "DIRECT", "EXPLORE"):
                self.assertIn(marker, body, str(path))
            self.assertIn("open or situation-based requests", low, str(path))
            self.assertIn("sufficiently specified task", low, str(path))
            self.assertIn("full capability catalogue", low, str(path))
            self.assertIn("existing project context", low, str(path))
            self.assertIn("recommend one path", low, str(path))
            self.assertIn("do not dump", low, str(path))
            self.assertTrue(
                "at most two" in low or "no more than two" in low,
                f"portable blocking-question cap missing: {path}",
            )

    def test_capability_rule_rejects_catalogue_dump_default(self):
        body = text(RULE).lower()
        self.assertIn("do not dump the complete catalogue", body)
        self.assertIn("can you help with a workshop", body)
        self.assertIn("do not list every capability", body)

    def test_old_workshop_catalogue_response_fails_rubric(self):
        bad = "\n".join([
            "Discovery preparation — Available", "Meeting preparation — Available",
            "Workshop preparation — Available", "Transcript analysis — Available",
            "Meeting minutes — Available", "Evidence synthesis — Available",
            "Requirements analysis — Available", "Branded deliverable generation — Limited",
            "BPMN process map creation — Available",
        ])
        self.assertIn("catalogue_dump", rubric(bad, "guided"))

    def test_guided_workshop_response_passes_rubric(self):
        good = (
            "Yes. The first thing I would establish is the decision or outcome the workshop must enable. "
            "I recommend this path: outcome -> participants/evidence -> gaps/questions -> agenda -> follow-up. "
            "I will read the current project context first, then start with the objective and evidence gaps."
        )
        self.assertEqual(rubric(good, "guided"), [])

    def test_direct_response_does_not_require_capability_selection(self):
        good = "I will analyse this transcript directly for decisions, actions, risks, and open questions."
        self.assertEqual(rubric(good, "direct"), [])


if __name__ == "__main__":
    unittest.main()
