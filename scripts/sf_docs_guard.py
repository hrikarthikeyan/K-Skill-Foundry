#!/usr/bin/env python3
"""Read-only checks for governed SkillFoundry documentation/runtime parity.

The guard deliberately checks only machine-verifiable facts:
- current status claims against the engineering-restraint register;
- declared runtime surfaces against their continuity instruction surfaces;
- handoff schema/project-identity parity;
- onboarding capability/runtime facts against canonical manifests/catalogues.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any


class DocsGuardError(RuntimeError):
    pass


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parent.parent


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise DocsGuardError("cannot load %s" % path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def read_required(path: Path) -> str:
    if not path.is_file():
        raise DocsGuardError("required file missing: %s" % path)
    return path.read_text(encoding="utf-8")


def parse_restraint_statuses(text: str) -> dict[str, str]:
    matches = list(re.finditer(r"^##\s+(REG-\d{3}):.*$", text, flags=re.MULTILINE))
    out: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[match.start():end]
        status = re.search(r"^-\s+\*\*Status:\*\*\s*(.+?)\s*$", block, flags=re.MULTILINE)
        if status:
            out[match.group(1)] = status.group(1).strip().lower()
    return out


def _status_sentences(text: str) -> list[str]:
    compact = re.sub(r"\s+", " ", text)
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", compact) if x.strip()]


def check_project_status_against_register(root: Path) -> list[str]:
    register = read_required(root / "governance/ENGINEERING_RESTRAINT_REGISTER.md")
    status_doc = read_required(root / "PROJECT_STATUS.md")
    authoritative = parse_restraint_statuses(register)
    issues: list[str] = []
    for sentence in _status_sentences(status_doc):
        ids = sorted(set(re.findall(r"REG-\d{3}", sentence)))
        if not ids:
            continue
        lowered = sentence.lower()
        if "unimplemented" in lowered:
            for reg_id in ids:
                if authoritative.get(reg_id) == "completed":
                    issues.append(
                        "%s is completed in ENGINEERING_RESTRAINT_REGISTER.md but PROJECT_STATUS.md says unimplemented: %s"
                        % (reg_id, sentence[:220])
                    )
        if "completed" in lowered:
            for reg_id in ids:
                auth = authoritative.get(reg_id)
                if auth and auth != "completed" and "not completed" not in lowered:
                    issues.append(
                        "%s is %r in ENGINEERING_RESTRAINT_REGISTER.md but PROJECT_STATUS.md claims completed: %s"
                        % (reg_id, auth, sentence[:220])
                    )
    return issues


def load_platform_manifest(root: Path) -> dict[str, Any]:
    path = root / "skill-foundry-central/releases/skillfoundry.manifest.json"
    try:
        data = json.loads(read_required(path))
    except json.JSONDecodeError as exc:
        raise DocsGuardError("invalid platform manifest JSON: %s" % exc) from exc
    surfaces = data.get("documented_runtime_surfaces")
    if not isinstance(surfaces, list) or not surfaces:
        raise DocsGuardError("platform manifest has no documented_runtime_surfaces")
    return data


def _require_terms(label: str, text: str, terms: tuple[str, ...], issues: list[str]) -> None:
    for term in terms:
        if term not in text:
            issues.append("%s omits required continuity term %r" % (label, term))


def check_runtime_surface_parity(root: Path) -> list[str]:
    onboarding = load_module("sf_docs_guard_onboarding", root / "scripts/onboarding_sync.py")
    continuity = load_module("sf_docs_guard_continuity", root / "scripts/work_continuity.py")
    manifest = load_platform_manifest(root)
    surfaces = [str(x) for x in manifest["documented_runtime_surfaces"]]
    issues: list[str] = []

    unknown = [surface for surface in surfaces if surface not in onboarding.RUNTIME_SURFACE_LABELS]
    if unknown:
        issues.append("runtime surface has no onboarding label: %s" % ", ".join(unknown))

    protocol = read_required(root / "docs/AI_WORK_CONTINUITY.md")
    start_here = read_required(root / "START_HERE.md")
    expected_schema = "handoff_schema_version: %s" % continuity.HANDOFF_SCHEMA_VERSION
    _require_terms(
        "docs/AI_WORK_CONTINUITY.md",
        protocol,
        (expected_schema, ".skillfoundry/project.json", "project_id:", "project_state_digest:"),
        issues,
    )

    for surface in surfaces:
        label = onboarding.RUNTIME_SURFACE_LABELS.get(surface, surface)
        if label not in protocol:
            issues.append("docs/AI_WORK_CONTINUITY.md omits declared runtime surface %s" % label)
        if label not in start_here:
            issues.append("START_HERE.md omits declared runtime surface %s" % label)

    surface_files: dict[str, tuple[Path, tuple[str, ...]]] = {
        "cursor": (
            root / ".cursor/rules/work-continuity.mdc",
            ("schema v2", "project_id", "STALE", "UNVERIFIED", "docs/AI_WORK_CONTINUITY.md"),
        ),
        "claude-code": (
            root / "CLAUDE.md",
            ("docs/AI_WORK_CONTINUITY.md", "Continue", "Do handoff", "I'm done"),
        ),
        "chatgpt": (
            root / "docs/external/CHATGPT_PROJECT_INSTRUCTIONS.md",
            (expected_schema, "project_id:", "project_state_digest:", "STALE", "UNVERIFIED"),
        ),
        "m365-copilot": (
            root / "docs/external/COPILOT_M365_INSTRUCTIONS.md",
            (expected_schema, "project_id:", "project_state_digest:", "STALE", "UNVERIFIED"),
        ),
        "github-copilot": (
            root / ".github/copilot-instructions.md",
            (expected_schema, "project_id", "project_state_digest", "STALE", "UNVERIFIED", "docs/AI_WORK_CONTINUITY.md"),
        ),
    }
    for surface in surfaces:
        spec = surface_files.get(surface)
        if spec is None:
            issues.append("no continuity instruction mapping for declared runtime surface %s" % surface)
            continue
        path, terms = spec
        try:
            text = read_required(path)
        except DocsGuardError as exc:
            issues.append(str(exc))
            continue
        _require_terms(str(path.relative_to(root)), text, terms, issues)

    return issues


def check_capability_and_onboarding_facts(root: Path) -> list[str]:
    onboarding = load_module("sf_docs_guard_onboarding_facts", root / "scripts/onboarding_sync.py")
    caps = onboarding.parse_catalogue_capabilities()
    capability_count, category_count = onboarding.capability_stats(caps)
    issues: list[str] = []

    start_here = read_required(root / "START_HERE.md")
    match = re.search(r"full catalogue \((\d+)\+ capabilities\)", start_here)
    if not match:
        issues.append("START_HERE.md has no machine-checkable catalogue capability count")
    elif int(match.group(1)) != capability_count:
        issues.append(
            "START_HERE.md capability count %s does not match canonical user-facing count %s"
            % (match.group(1), capability_count)
        )

    capabilities_doc = read_required(root / "docs/CAPABILITIES.md")
    expected_footer = "%s capabilities across %s outcome areas" % (capability_count, category_count)
    if expected_footer not in capabilities_doc:
        issues.append("docs/CAPABILITIES.md summary mismatch; expected %s" % expected_footer)

    # Verify the generated tool slide is derived from the canonical runtime manifest.
    slide_text = json.dumps(onboarding._build_start_tool_slide(), ensure_ascii=False)
    for surface in onboarding.load_platform_runtime_surfaces():
        label = onboarding.RUNTIME_SURFACE_LABELS[surface]
        if label not in slide_text:
            issues.append("onboarding tool slide omits canonical runtime surface %s" % surface)

    # Verify the historical fixed-number capability text is replaced from live counts.
    probe_deck = {
        "slides": [
            {
                "_id": "s04 capabilities",
                "elements": [
                    {
                        "type": "text",
                        "paras": [{"runs": [{"t": "35+ capabilities across 10 outcome areas"}]}],
                    }
                ],
            },
            {"_id": "s07 close", "elements": []},
        ]
    }
    onboarding.update_onboarding_deck_content(probe_deck)
    cap_slide = next(s for s in probe_deck["slides"] if s.get("_id") == "s04 capabilities")
    rendered = json.dumps(cap_slide, ensure_ascii=False)
    expected_slide = "%s+ capabilities across %s outcome areas" % (capability_count, category_count)
    if expected_slide not in rendered:
        issues.append("onboarding capability slide is not using live catalogue counts")
    return issues


def run_checks(root: Path) -> dict[str, Any]:
    groups = {
        "project_status": check_project_status_against_register,
        "runtime_surface_parity": check_runtime_surface_parity,
        "capability_onboarding_facts": check_capability_and_onboarding_facts,
    }
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for name, fn in groups.items():
        try:
            issues = fn(root)
        except Exception as exc:  # noqa: BLE001 - dependency failures must fail closed
            issues = [str(exc)]
        status = "PASS" if not issues else "FAIL"
        results.append({"check": name, "status": status, "issues": issues})
        failures.extend("%s: %s" % (name, issue) for issue in issues)
    return {
        "status": "PASS" if not failures else "FAIL",
        "checks": results,
        "failure_count": len(failures),
        "failures": failures,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check",), nargs="?", default="check")
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = (args.repo_root or repo_root_from_script()).expanduser().resolve()
    result = run_checks(root)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        for item in result["checks"]:
            print("%s %s" % (item["status"], item["check"]))
            for issue in item["issues"]:
                print("  - %s" % issue)
        print(
            "%s: SkillFoundry governed documentation/runtime parity (%s failure(s))"
            % (result["status"], result["failure_count"])
        )
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
