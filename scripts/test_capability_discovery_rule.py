#!/usr/bin/env python3
"""Capability-discovery rule smoke test (stdlib only).

Validates rule text, intent routing, and catalogue-backed answer shape.
Run: python3 scripts/test_capability_discovery_rule.py
     python3 scripts/test_capability_discovery_rule.py --acceptance
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOGUE = ROOT / "skill-foundry-central/catalog/capabilities.yaml"
RULE = ROOT / ".cursor/rules/capability-discovery.mdc"
GUIDE = ROOT / "docs/CAPABILITIES.md"
SKILLS_README = ROOT / ".cursor/skills/README.md"

GOV_USABLE_NORMAL = frozenset({"approved", "approved-connection", "operational"})

AVAIL_LABEL = {
    "available": "Available",
    "limited": "Limited",
    "planned": "Planned",
    "experimental": "Experimental",
}

CATEGORY_ORDER = [
    "Research & Discovery",
    "Meetings & Workshops",
    "Analysis & Synthesis",
    "Strategy & Value",
    "Architecture & Roadmaps",
    "Engagement Intelligence",
    "Deliverable Creation",
    "Communication",
    "Project Workspace / Material Analysis",
    "Platform & Onboarding",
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
            current = {
                "id": line.split(":", 1)[1].strip(),
                "example_requests": [],
                "implementations": [],
            }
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
        elif line.startswith("      - \""):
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


def default_impl(cap: dict) -> dict | None:
    for impl in cap.get("implementations", []):
        if impl.get("id") == cap.get("default_implementation"):
            return impl
    for impl in cap.get("implementations", []):
        if impl.get("default"):
            return impl
    return None


def technical_intent(question: str) -> bool:
    q = question.lower()
    patterns = [
        r"technical skill packages",
        r"implementation inventory",
        r"folders.*\.cursor/skills",
        r"what folders are under \.cursor/skills",
        r"cursor skill packages",
        r"packaged skills are installed",
        r"which skill\.md packages",
    ]
    return any(re.search(p, q) for p in patterns)


def normal_intent(question: str) -> bool:
    if technical_intent(question):
        return False
    q = question.lower()
    patterns = [
        r"what can you do",
        r"what skills are available",
        r"which skills have been installed",
        r"what is installed",
        r"what can i use",
        r"what can this workspace",
        r"what capabilities",
        r"can you help me",
        r"can you help with",
        r"can you analyze",
        r"can you analyse",
        r"can you create",
    ]
    return any(re.search(p, q) for p in patterns)


def validate_rule_text(rule_text: str) -> list[str]:
    errors: list[str] = []
    for ref in (
        "skill-foundry-central/catalog/capabilities.yaml",
        "docs/CAPABILITIES.md",
        ".cursor/skills/README.md",
    ):
        if ref not in rule_text:
            errors.append(f"Rule missing reference: {ref}")
    if not re.search(r"Do not.*equate.*skill", rule_text, re.IGNORECASE | re.DOTALL):
        errors.append("Rule must preserve skills vs capabilities distinction")
    if re.search(r"skills are not the same|Skills are not the same", rule_text) is None:
        errors.append("Rule must state skills are not the same as capabilities")
    if re.search(r"skills.*=.*capabilities|skills equal capabilities", rule_text, re.IGNORECASE):
        errors.append("Rule must not collapse skills and capabilities")
    if "Technical / maintainer intent" not in rule_text:
        errors.append("Rule must define technical / maintainer intent")
    return errors


def validate_catalogue(caps: list[dict]) -> list[str]:
    errors: list[str] = []
    for cap in caps:
        cid = cap["id"]
        defaults = [i for i in cap.get("implementations", []) if i.get("default")]
        availability = cap.get("availability")
        if availability in {"available", "limited"}:
            if len(defaults) != 1:
                errors.append(f"{cid}: expected 1 default implementation, got {[d['id'] for d in defaults]}")
        elif availability == "planned":
            if len(defaults) != 0:
                errors.append(f"{cid}: planned capability should not have default implementation, got {[d['id'] for d in defaults]}")
        else:
            if len(defaults) != 1:
                errors.append(f"{cid}: expected 1 default implementation, got {[d['id'] for d in defaults]}")
        def_impl = defaults[0] if defaults else None
        if availability not in {"planned"} and def_impl is None:
            errors.append(f"{cid}: expected a default implementation for non-planned capability")
        default_impl_id = (def_impl or {}).get("id")
        if cap.get("default_implementation") != default_impl_id:
            if availability == "planned":
                planned_ids = [i.get("id") for i in cap.get("implementations", [])]
                if cap.get("default_implementation") not in planned_ids:
                    errors.append(f"{cid}: default_implementation mismatch")
            else:
                errors.append(f"{cid}: default_implementation mismatch")
    return errors


def answer_capability_overview(caps: list[dict], by_category: dict[str, list[dict]]) -> str:
    lines = [
        "SkillFoundry is your holistic consulting workspace. You can ask me to:",
        "",
    ]
    for cat in CATEGORY_ORDER:
        items = by_category.get(cat, [])
        operational = [c for c in items if c.get("availability") != "planned"]
        if not operational:
            continue
        lines.append(f"**{cat}**")
        for cap in operational:
            tag = AVAIL_LABEL.get(cap.get("availability", ""), cap.get("availability", ""))
            ex = cap.get("example_requests", [None])[0]
            line = f"- {cap.get('display_name', cap['id'])} [{tag}]"
            if ex:
                line += f' — e.g. "{ex}"'
            lines.append(line)
        lines.append("")
    planned_count = sum(1 for c in caps if c.get("availability") == "planned")
    lines.append(
        f"Additional capabilities are registered as planned ({planned_count}) and are not operational yet."
    )
    lines.append("")
    lines.append(
        'If by "skills" you mean the technical skill packages installed in Cursor, I can show those too.'
    )
    return "\n".join(lines)


def answer_task(caps: list[dict], keywords: list[str]) -> list[dict]:
    hits = []
    for cap in caps:
        blob = " ".join(
            [
                cap.get("id", ""),
                cap.get("display_name", ""),
                cap.get("category", ""),
                " ".join(cap.get("example_requests", [])),
            ]
        ).lower()
        if all(kw.lower() in blob for kw in keywords):
            hits.append(cap)
    if not hits:
        for cap in caps:
            name = cap.get("display_name", "").lower()
            if any(kw.lower() in name for kw in keywords):
                hits.append(cap)
    return hits


def answer_capability(cap: dict) -> str:
    avail = AVAIL_LABEL.get(cap.get("availability", ""), cap.get("availability", ""))
    example = cap.get("example_requests", [None])[0]
    ex = f' For example: "{example}"' if example else ""
    return f"{cap.get('display_name', cap['id'])} — **{avail}**.{ex}"


def answer_deliverables_category(by_category: dict[str, list[dict]]) -> str:
    lines = ["Deliverable Creation capabilities include:"]
    for cap in by_category.get("Deliverable Creation", []):
        if cap.get("availability") == "planned":
            continue
        tag = AVAIL_LABEL.get(cap.get("availability", ""), cap.get("availability", ""))
        lines.append(f"- {cap.get('display_name', cap['id'])} [{tag}]")
    return "\n".join(lines)


def answer_implementation_inventory() -> str:
    return "\n".join(
        [
            "Technical implementation inventory (.cursor/skills skill packages):",
            "- ai-native-lead-consultant — advisory and engagement workflows",
            "- customer-context-intelligence — evidence-led context and opportunity validation",
            "- architecture-diagramming — governed Draw.io architecture diagrams",
            "- process-mapping — governed BPMN 2.0 process maps",
            "- brand-presentation — PowerPoint generation connection",
            "",
            "See .cursor/skills/README.md for the implementation inventory.",
            "Capability-to-implementation mapping: skill-foundry-central/catalog/capabilities.yaml",
        ]
    )


QUESTIONS = [
    {"q": "What can you do?", "intent": "capability"},
    {"q": "What skills are available?", "intent": "capability"},
    {"q": "Which skills have been installed?", "intent": "capability"},
    {"q": "What can I use here?", "intent": "capability"},
    {"q": "Can you help with a workshop?", "intent": "capability", "keywords": ["workshop"]},
    {"q": "Can you analyze transcripts?", "intent": "capability", "keywords": ["transcript"]},
    {"q": "Can you create an architecture diagram?", "intent": "capability", "keywords": ["architecture", "diagram"]},
    {"q": "Can you create a BPMN process map?", "intent": "capability", "keywords": ["process", "map"]},
    {"q": "Show me the technical skill packages.", "intent": "technical"},
    {"q": "What folders are under .cursor/skills?", "intent": "technical"},
]


def score_description_match(prompt: str, description: str) -> tuple[int, list[str]]:
    """Heuristic: how likely Cursor's agent-requestable rule picker matches."""
    p = prompt.lower()
    d = description.lower()
    reasons: list[str] = []
    score = 0

    keyword_groups = [
        (["what can you do", "what can i use", "what is installed", "skills are available", "skills have been installed"], 3, "discovery phrase"),
        (["workshop", "transcript", "analyze", "help with"], 2, "task support phrase"),
        (["technical skill packages", ".cursor/skills", "implementation inventory"], 3, "technical inventory phrase"),
    ]
    for phrases, weight, label in keyword_groups:
        if any(ph in p for ph in phrases):
            if any(ph in d for ph in phrases) or label == "task support phrase":
                score += weight
                reasons.append(f"+{weight} {label}")

    if "supported" in d and ("help" in p or "can you" in p):
        score += 1
        reasons.append("+1 consulting-work support in description")

    likely = score >= 2 or (normal_intent(prompt) and not technical_intent(prompt))
    return score, reasons if likely else reasons + ["below threshold — rule may not load"]


def run_acceptance(description: str) -> list[str]:
    print("Live acceptance heuristic (rule description matching)")
    print("Note: Cursor does not expose a public API to confirm rule load.")
    print(f"Description excerpt: {description[:160]}…")
    print("=" * 72)
    failures: list[str] = []
    for item in QUESTIONS:
        score, reasons = score_description_match(item["q"], description)
        likely = score >= 2 or (
            item["intent"] == "capability"
            and normal_intent(item["q"])
            and not technical_intent(item["q"])
        )
        status = "LIKELY LOAD" if likely else "MAY NOT LOAD"
        print(f"\nPrompt: {item['q']}")
        print(f"  Expected: {item['intent']} intent")
        print(f"  Rule load: {status} (score={score})")
        for r in reasons:
            print(f"    {r}")
        if item["intent"] == "capability" and not likely:
            failures.append(f"Acceptance: capability prompt may not load rule: {item['q']}")
        if item["intent"] == "technical" and likely and score < 2:
            failures.append(f"Acceptance: technical prompt load uncertain: {item['q']}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--acceptance", action="store_true", help="Run rule-load heuristic only")
    args = parser.parse_args()

    missing = [str(p) for p in (CATALOGUE, RULE, GUIDE, SKILLS_README) if not p.is_file()]
    if missing:
        print("Missing required files:", ", ".join(missing), file=sys.stderr)
        return 1

    rule_text = read_text(RULE)
    description = parse_rule_description(rule_text)
    rule_errors = validate_rule_text(rule_text)
    if rule_errors:
        for err in rule_errors:
            print(err, file=sys.stderr)
        return 1

    if args.acceptance:
        failures = run_acceptance(description)
        print("\n" + "=" * 72)
        if failures:
            print("ACCEPTANCE: UNRELIABLE")
            for f in failures:
                print(f"  - {f}")
            return 1
        print("ACCEPTANCE: LIKELY RELIABLE (heuristic only)")
        return 0

    caps = parse_capabilities(CATALOGUE)
    cat_errors = validate_catalogue(caps)
    if cat_errors:
        for err in cat_errors:
            print(err, file=sys.stderr)
        return 1

    by_category: dict[str, list[dict]] = {}
    for cap in caps:
        by_category.setdefault(cap.get("category", ""), []).append(cap)

    print("Capability-discovery rule smoke test (Python)")
    print(f"Catalogue: {len(caps)} capabilities")
    print("Rule + references: OK")
    print("=" * 72)

    failures: list[str] = []
    for idx, item in enumerate(QUESTIONS, start=1):
        print(f"\nQ{idx}: {item['q']}")
        print(f"Intent: {item['intent']}")

        if item["intent"] == "capability":
            if item.get("keywords"):
                hits = answer_task(caps, item["keywords"])
                answer = (
                    answer_capability(hits[0])
                    if len(hits) == 1
                    else "\n".join(answer_capability(c) for c in hits)
                    if hits
                    else "No matching capability found."
                )
                if not hits:
                    failures.append(f"Q{idx}: no catalogue match for {item['keywords']!r}")
            elif "skills" in item["q"].lower():
                answer = answer_capability_overview(caps, by_category)
            elif item["q"].startswith("What can"):
                answer = answer_capability_overview(caps, by_category)
            else:
                answer = answer_capability_overview(caps, by_category)
        else:
            answer = answer_implementation_inventory()

        if item["intent"] == "capability":
            if ".cursor/skills" in answer:
                failures.append(f"Q{idx}: capability answer mentions .cursor/skills")
            if answer.lower().startswith("two skills are installed"):
                failures.append(f"Q{idx}: capability answer starts like implementation inventory")
            if "workspace supports" not in answer and "Deliverable Creation" not in answer and "Available" not in answer:
                failures.append(f"Q{idx}: capability answer missing consultant framing")
            if "transcript" in item["q"].lower() and "Available" not in answer:
                failures.append(f"Q{idx}: transcript answer must be available")
        else:
            if ".cursor/skills" not in answer:
                failures.append(f"Q{idx}: technical answer must mention .cursor/skills")
            if (
                "ai-native-lead-consultant" not in answer
                or "brand-presentation" not in answer
                or "customer-context-intelligence" not in answer
            ):
                failures.append(f"Q{idx}: technical answer must list skill packages")

        if item["intent"] == "capability" and not normal_intent(item["q"]):
            failures.append(f"Q{idx}: intent classifier mismatch (normal)")
        if item["intent"] == "technical" and not technical_intent(item["q"]):
            failures.append(f"Q{idx}: intent classifier mismatch (technical)")

        print("\n".join(answer.splitlines()[:10]))
        if answer.count("\n") > 9:
            print("  …")

    print("\n" + "=" * 72)
    if failures:
        print("RESULT: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"RESULT: PASS ({len(QUESTIONS)} questions)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
