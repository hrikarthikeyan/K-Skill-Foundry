#!/usr/bin/env python3
"""Capability-discovery + guided-interaction smoke test (stdlib only).

Validates that broad consulting requests are guided, explicit tasks are direct,
full inventories are opt-in, and technical implementation discovery remains
separate from consultant-facing capabilities.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "skill-foundry-central/catalog/capabilities.yaml"
RULE = ROOT / ".cursor/rules/capability-discovery.mdc"
CONTRACT = ROOT / "skill-foundry-central/contracts/GUIDED_CONSULTING_INTERACTION.md"
GUIDE = ROOT / "docs/CAPABILITIES.md"
SKILLS_README = ROOT / ".cursor/skills/README.md"

AVAIL_LABEL = {
    "available": "Available",
    "limited": "Limited",
    "planned": "Planned",
    "experimental": "Experimental",
}

CATEGORY_ORDER = [
    "Research & Discovery", "Meetings & Workshops", "Analysis & Synthesis",
    "Strategy & Value", "Architecture & Roadmaps", "Customer / Engagement Management",
    "Engagement Intelligence", "Deliverable Creation", "Deliverable QA",
    "Communication", "Project Workspace", "Platform & Onboarding",
]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_rule_description(rule_text: str) -> str:
    match = re.search(r"^description:\s*>\s*\n((?:  .+\n?)+)", rule_text, re.MULTILINE)
    if not match:
        return rule_text
    return re.sub(r"^  ?", "", match.group(1), flags=re.MULTILINE).replace("\n", " ").strip()


def parse_capabilities(path: Path) -> list[dict]:
    text = read_text(path)
    caps: list[dict] = []
    current: dict | None = None
    impl: dict | None = None
    in_implementations = False
    for line in text.splitlines():
        if line.startswith("  - id: ") and not line.startswith("      - id:"):
            if current:
                caps.append(current)
            current = {"id": line.split(":", 1)[1].strip(), "example_requests": [], "implementations": []}
            in_implementations = False
            impl = None
            continue
        if current is None:
            continue
        if line.startswith("    display_name: "):
            current["display_name"] = line.split(":", 1)[1].strip()
        elif line.startswith("    category: "):
            current["category"] = line.split(":", 1)[1].strip()
        elif line.startswith("    availability: "):
            current["availability"] = line.split(":", 1)[1].strip()
        elif line.startswith("    default_implementation: "):
            current["default_implementation"] = line.split(":", 1)[1].strip()
        elif line.startswith('      - "'):
            current["example_requests"].append(line.strip()[2:].strip('"'))
        elif line.strip() == "implementations:":
            in_implementations = True
        elif in_implementations and line.startswith("      - id: "):
            impl = {"id": line.split(":", 1)[1].strip()}
            current["implementations"].append(impl)
        elif impl is not None:
            stripped = line.strip()
            if stripped.startswith("governance_status:"):
                impl["governance_status"] = stripped.split(":", 1)[1].strip()
            elif stripped == "default: true":
                impl["default"] = True
    if current:
        caps.append(current)
    return caps


def validate_catalogue(caps: list[dict]) -> list[str]:
    errors: list[str] = []
    for cap in caps:
        cid = cap["id"]
        defaults = [i for i in cap.get("implementations", []) if i.get("default")]
        availability = cap.get("availability")
        if availability in {"available", "limited"} and len(defaults) != 1:
            errors.append(f"{cid}: {availability} capability requires one default implementation")
        if availability in {"planned", "experimental"} and defaults:
            errors.append(f"{cid}: {availability} capability must not be a normal default")
    return errors


def governance_regressions() -> list[str]:
    """Protect the canonical availability/default implementation rules."""
    experimental = {
        "id": "experimental",
        "availability": "experimental",
        "implementations": [{"id": "experimental-impl", "default": False}],
    }
    experimental_default = {
        "id": "experimental-default",
        "availability": "experimental",
        "implementations": [{"id": "experimental-impl", "default": True}],
    }
    available_missing = {
        "id": "available-missing",
        "availability": "available",
        "implementations": [{"id": "available-impl", "default": False}],
    }
    failures: list[str] = []
    if validate_catalogue([experimental]):
        failures.append("experimental default:false must pass")
    if not validate_catalogue([experimental_default]):
        failures.append("experimental default:true must fail")
    if not validate_catalogue([available_missing]):
        failures.append("available without a default must fail")
    return failures


def technical_intent(question: str) -> bool:
    q = question.lower()
    return any(p in q for p in (
        "technical skill packages", "implementation inventory", ".cursor/skills",
        "skill.md packages", "technical implementations",
    ))


def explore_intent(question: str) -> bool:
    q = question.lower()
    return any(p in q for p in (
        "show all available capabilities", "list every capability", "full capability catalogue",
        "show the full capability", "all capabilities and their availability",
    )) and not technical_intent(question)


def direct_intent(question: str) -> bool:
    q = question.lower().strip()
    direct_starts = (
        "analyse this ", "analyze this ", "create a ", "create an ", "draft the ",
        "draft an ", "extract ", "review this ", "summarise this ", "summarize this ",
    )
    return q.startswith(direct_starts) and not explore_intent(question) and not technical_intent(question)


def interaction_mode(question: str) -> str:
    if technical_intent(question):
        return "technical"
    if explore_intent(question):
        return "explore"
    if direct_intent(question):
        return "direct"
    return "guided"


def validate_rule_text(rule_text: str, contract_text: str) -> list[str]:
    errors: list[str] = []
    for ref in (
        "skill-foundry-central/contracts/GUIDED_CONSULTING_INTERACTION.md",
        "skill-foundry-central/catalog/capabilities.yaml",
        "docs/CAPABILITIES.md",
        ".cursor/skills/README.md",
    ):
        if ref not in rule_text:
            errors.append(f"Rule missing reference: {ref}")
    for marker in ("GUIDED", "DIRECT", "EXPLORE", "Do not dump", "Skills are not the same thing as capabilities"):
        if marker.lower() not in rule_text.lower():
            errors.append(f"Rule missing guided-interaction marker: {marker}")
    for marker in ("Understand", "Orient", "Recommend", "Guide", "Start", "Continue"):
        if marker not in contract_text:
            errors.append(f"Contract missing guided step: {marker}")
    if "no more than two" not in contract_text.lower() and "at most two" not in contract_text.lower():
        errors.append("Contract must cap blocking questions at two")
    return errors


def capability_blob(cap: dict) -> str:
    return " ".join([
        cap.get("id", ""), cap.get("display_name", ""), cap.get("category", ""),
        " ".join(cap.get("example_requests", [])),
    ]).lower()


def find_capabilities(caps: list[dict], keywords: list[str]) -> list[dict]:
    return [c for c in caps if c.get("availability") in {"available", "limited"}
            and all(k.lower() in capability_blob(c) for k in keywords)]


def guided_orientation() -> str:
    return "\n".join([
        "SkillFoundry helps you move customer work from understanding to action.",
        "I can help you understand the customer and problem, prepare meetings/workshops,",
        "analyse evidence and engagement state, shape strategy/value/architecture,",
        "prepare decisions and executive communication, create governed deliverables,",
        "and preserve continuity across the engagement.",
        "Tell me the situation you are facing and I will recommend the next useful step.",
    ])


def guided_task(question: str, caps: list[dict]) -> str:
    q = question.lower()
    if "workshop" in q:
        hits = find_capabilities(caps, ["workshop"])
        supported = bool(hits)
        return "\n".join([
            "Yes — workshop preparation is supported." if supported else "I can help structure the workshop using the consulting workflow.",
            "The first thing I would establish is the decision or outcome the workshop must enable.",
            "Recommended path: outcome -> participants/evidence -> gaps/questions -> agenda/method -> outputs/follow-up.",
            "If a project is active, I should read its current context before asking you to repeat what is already known.",
            "What is the main decision or change you need from the workshop?",
        ])
    if "management" in q:
        return "\n".join([
            "It sounds like the immediate need is management alignment or a decision, not simply a document.",
            "I would first read the current project context, identify what is already decided versus still open,",
            "then recommend the executive storyline and smallest useful output.",
            "If the audience/decision is already evident in the project context, I will proceed; otherwise I will ask only for that missing point.",
        ])
    return guided_orientation()


def direct_task(question: str, caps: list[dict]) -> str:
    q = question.lower()
    if "transcript" in q:
        hits = find_capabilities(caps, ["transcript"])
        if not hits:
            return "The requested transcript-analysis capability is not available."
        return "I will analyse the transcript directly for decisions, actions, risks, open questions, stakeholder signals, and changes from prior context."
    return "I will execute the requested consulting task directly using the relevant governed capability and current project context."


def explore_overview(caps: list[dict]) -> str:
    by_category: dict[str, list[dict]] = {}
    for cap in caps:
        by_category.setdefault(cap.get("category", ""), []).append(cap)
    lines = ["Full SkillFoundry capability catalogue:"]
    for cat in CATEGORY_ORDER:
        items = by_category.get(cat, [])
        if not items:
            continue
        lines.append(f"**{cat}**")
        for cap in items:
            label = AVAIL_LABEL.get(cap.get("availability", ""), cap.get("availability", ""))
            lines.append(f"- {cap.get('display_name', cap['id'])} [{label}]")
    return "\n".join(lines)


def technical_inventory() -> str:
    return "\n".join([
        "Technical implementation inventory (.cursor/skills skill packages):",
        "- ai-native-lead-consultant",
        "- customer-context-intelligence",
        "- architecture-diagramming",
        "- process-mapping",
        "- brand-presentation",
        "See .cursor/skills/README.md for implementation details.",
    ])


QUESTIONS = [
    {"q": "What can you do?", "mode": "guided"},
    {"q": "What skills are available?", "mode": "guided"},
    {"q": "Which skills have been installed?", "mode": "guided"},
    {"q": "What can I use here?", "mode": "guided"},
    {"q": "Can you help with a workshop?", "mode": "guided"},
    {"q": "I need to prepare something for management.", "mode": "guided"},
    {"q": "Analyse this transcript and extract decisions, actions, risks, and open questions.", "mode": "direct"},
    {"q": "Create an architecture diagram from these approved requirements.", "mode": "direct"},
    {"q": "Show all available capabilities.", "mode": "explore"},
    {"q": "Show me the technical skill packages.", "mode": "technical"},
    {"q": "What folders are under .cursor/skills?", "mode": "technical"},
]


def score_description_match(prompt: str, description: str) -> tuple[int, list[str]]:
    p, d = prompt.lower(), description.lower()
    score, reasons = 0, []
    groups = [
        (["what can you do", "what can i use", "skills are available", "skills have been installed"], 3, "broad discovery"),
        (["workshop", "management", "help with"], 2, "guided situation"),
        (["show all available capabilities", "full capability"], 3, "explicit explore"),
        (["technical skill packages", ".cursor/skills", "implementation inventory"], 3, "technical inventory"),
    ]
    for phrases, weight, label in groups:
        if any(ph in p for ph in phrases) and any(ph in d for ph in phrases):
            score += weight; reasons.append(f"+{weight} {label}")
    if "guide open consulting requests" in d:
        score += 1; reasons.append("+1 guided-interaction description")
    return score, reasons


def run_acceptance(description: str) -> list[str]:
    failures: list[str] = []
    print("Rule-load + mode acceptance heuristic")
    print("=" * 72)
    for item in QUESTIONS:
        mode = interaction_mode(item["q"])
        score, reasons = score_description_match(item["q"], description)
        print(f"{item['q']}\n  mode={mode} expected={item['mode']} score={score} {'; '.join(reasons)}")
        if mode != item["mode"]:
            failures.append(f"mode mismatch: {item['q']} -> {mode}, expected {item['mode']}")
        if item["mode"] in {"guided", "explore", "technical"} and score < 1:
            failures.append(f"rule description may not load reliably: {item['q']}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--acceptance", action="store_true")
    args = parser.parse_args()
    required = (CATALOGUE, RULE, CONTRACT, GUIDE, SKILLS_README)
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        print("Missing required files: " + ", ".join(missing), file=sys.stderr); return 1
    rule_text, contract_text = read_text(RULE), read_text(CONTRACT)
    errors = validate_rule_text(rule_text, contract_text)
    caps = parse_capabilities(CATALOGUE)
    errors.extend(validate_catalogue(caps))
    errors.extend(governance_regressions())
    if errors:
        print("\n".join(errors), file=sys.stderr); return 1
    description = parse_rule_description(rule_text)
    if args.acceptance:
        failures = run_acceptance(description)
        if failures:
            print("ACCEPTANCE: FAIL\n- " + "\n- ".join(failures)); return 1
        print("ACCEPTANCE: PASS"); return 0

    failures: list[str] = []
    print(f"Catalogue: {len(caps)} capabilities")
    print("Guided interaction contract: OK")
    print("=" * 72)
    for item in QUESTIONS:
        q, expected = item["q"], item["mode"]
        mode = interaction_mode(q)
        if mode == "technical": answer = technical_inventory()
        elif mode == "explore": answer = explore_overview(caps)
        elif mode == "direct": answer = direct_task(q, caps)
        else: answer = guided_task(q, caps)
        print(f"\n{q}\nMode: {mode}\n{answer.splitlines()[0]}")
        if mode != expected:
            failures.append(f"mode mismatch for {q!r}")
        lines = answer.splitlines()
        if mode in {"guided", "direct"}:
            if len(lines) > 12:
                failures.append(f"{mode} answer is too catalogue-like for {q!r}")
            if "Full SkillFoundry capability catalogue" in answer:
                failures.append(f"{mode} answer leaked full catalogue")
            if ".cursor/skills" in answer:
                failures.append(f"{mode} answer leaked technical implementation detail")
        if mode == "guided" and "workshop" in q.lower():
            if "Recommended path" not in answer or "decision or outcome" not in answer:
                failures.append("workshop guidance must recommend an outcome-led path")
        if mode == "guided" and "management" in q.lower() and "decision" not in answer.lower():
            failures.append("management guidance must orient around decision/alignment")
        if mode == "direct" and "transcript" in q.lower() and "analyse" not in answer.lower():
            failures.append("direct transcript request must execute, not describe a catalogue")
        if mode == "explore" and len(lines) < 20:
            failures.append("explicit explore request should expose catalogue breadth")
        if mode == "technical" and ".cursor/skills" not in answer:
            failures.append("technical inventory must expose implementation surface")
    if failures:
        print("\nRESULT: FAIL\n- " + "\n- ".join(failures)); return 1
    print(f"\nRESULT: PASS ({len(QUESTIONS)} scenarios)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
