#!/usr/bin/env python3
"""Read-only SkillFoundry retention and evidence audit (stdlib only)."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass, asdict
from fnmatch import fnmatch
from pathlib import Path

MANAGED_IGNORE_MARKER = "# sf-retention:v0.7.4:start"
MANAGED_IGNORE_END = "# sf-retention:v0.7.4:end"
MANAGED_IGNORE_PATTERNS = (
    "skill-foundry-central/tests/validation/history/*.json",
    "skill-foundry-intake/inbox/*.zip",
    "skill-foundry-intake/inbox/*.pyz",
    "sessions/archive/",
)
POLICY_REL = "skill-foundry-central/policies/EVIDENCE_RETENTION_POLICY.md"
OPEN_ITEMS_REL = "governance/OPEN_ITEMS.md"
LAST_VALIDATION_REL = "skill-foundry-central/tests/validation/LAST_VALIDATION.json"
HISTORY_DIR_REL = "skill-foundry-central/tests/validation/history"


@dataclass(frozen=True)
class Classification:
    retention_class: str
    recommended_git_treatment: str


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parent.parent


def normalize_path(text: str) -> str:
    return text.replace("\\", "/").lstrip("./")


def classify_path(path: str) -> Classification:
    rel = normalize_path(path)
    if fnmatch(rel, "skill-foundry-central/tests/validation/history/*.json"):
        return Classification("VALIDATION_HISTORY", "sharepoint-retained-ignore-new")
    if fnmatch(rel, "skill-foundry-intake/inbox/*.zip") or fnmatch(rel, "skill-foundry-intake/inbox/*.pyz"):
        return Classification("PACKAGE_ARCHIVE", "sharepoint-retained-ignore")
    if rel.startswith("sessions/archive/"):
        return Classification("SESSION_ARCHIVE", "sharepoint-retained-ignore")
    if rel.startswith("governance/reviews/") or rel.startswith("skill-foundry-intake/promoted-records/"):
        return Classification("GOVERNANCE_EVIDENCE", "dedicated-governance-disposition")
    if rel.startswith("skill-foundry-intake/candidates/"):
        return Classification("CANDIDATE_OR_QUARANTINE", "governance-disposition-no-platform-mix")
    if rel.startswith("skill-foundry-intake/upstream-mirrors/"):
        return Classification("UPSTREAM_MIRROR", "review-before-git")
    if rel in {"LATEST_HANDOFF.md", "CURRENT_SESSION.md", "PROJECT_STATUS.md"}:
        return Classification("PROJECT_CONTINUITY", "separate-project-context-commit")
    if rel.startswith("skill-foundry-central/onboarding/"):
        return Classification("GENERATED_ONBOARDING", "separate-generated-commit")
    if rel in {
        "skill-foundry-central/tests/validation/LAST_VALIDATION.json",
        "skill-foundry-central/tests/validation/LAST_VALIDATION.md",
    }:
        return Classification("CURRENT_VALIDATION_POINTER", "separate-evidence-commit")
    return Classification("PLATFORM_OR_OTHER", "review")


def managed_ignore_block() -> str:
    lines = [MANAGED_IGNORE_MARKER]
    lines.extend(MANAGED_IGNORE_PATTERNS)
    lines.append(MANAGED_IGNORE_END)
    return "\n".join(lines)


def _git_status_paths(root: Path) -> list[str]:
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain=v1", "--untracked-files=all"],
            cwd=root,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            timeout=20,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    if proc.returncode != 0:
        return []
    out: list[str] = []
    for line in proc.stdout.splitlines():
        if len(line) < 4:
            continue
        raw = line[3:]
        if " -> " in raw:
            raw = raw.split(" -> ", 1)[1]
        out.append(normalize_path(raw.strip('"')))
    return out


def run_check(root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for rel in (POLICY_REL, OPEN_ITEMS_REL):
        if not (root / rel).is_file():
            errors.append(f"missing governed retention artifact: {rel}")

    ignore_path = root / ".gitignore"
    if not ignore_path.is_file():
        errors.append("missing .gitignore")
    else:
        text = ignore_path.read_text(encoding="utf-8")
        block = managed_ignore_block()
        if block not in text:
            errors.append("managed SkillFoundry retention ignore block is missing or altered")

    last_path = root / LAST_VALIDATION_REL
    if last_path.is_file():
        try:
            record = json.loads(last_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"cannot parse {LAST_VALIDATION_REL}: {exc}")
        else:
            run_id = str(record.get("validation_run_id") or "").strip()
            if not run_id:
                warnings.append("LAST_VALIDATION.json has no validation_run_id; legacy evidence may require review")
            else:
                history = root / HISTORY_DIR_REL / f"{run_id}.json"
                if not history.is_file():
                    warnings.append(f"LAST_VALIDATION history record missing: {history.relative_to(root).as_posix()}")
    else:
        warnings.append("LAST_VALIDATION.json is absent; no current validation pointer was checked")

    for path in _git_status_paths(root):
        c = classify_path(path)
        if c.retention_class in {"GOVERNANCE_EVIDENCE", "CANDIDATE_OR_QUARANTINE", "UPSTREAM_MIRROR"}:
            warnings.append(f"review disposition: {path} [{c.retention_class}]")
    return errors, warnings


def command_check(root: Path, as_json: bool) -> int:
    errors, warnings = run_check(root)
    status = "PASS" if not errors else "FAIL"
    if as_json:
        print(json.dumps({"status": status, "errors": errors, "warnings": warnings}, indent=2))
    else:
        print(f"SkillFoundry retention audit: {status}")
        for item in warnings:
            print(f"WARN: {item}")
        for item in errors:
            print(f"ERROR: {item}")
    return 0 if not errors else 1


def command_status(root: Path, as_json: bool) -> int:
    paths = _git_status_paths(root)
    rows = []
    counts: dict[str, int] = {}
    for path in paths:
        c = classify_path(path)
        counts[c.retention_class] = counts.get(c.retention_class, 0) + 1
        rows.append({"path": path, **asdict(c)})
    if as_json:
        print(json.dumps({"path_count": len(paths), "counts": counts, "items": rows}, indent=2, sort_keys=True))
    else:
        print("SkillFoundry retention status")
        for key in sorted(counts):
            print(f"{key}: {counts[key]}")
        for row in rows:
            print(f"- {row['path']} | {row['retention_class']} | {row['recommended_git_treatment']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "status"), nargs="?", default="check")
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = (args.repo_root or repo_root_from_script()).expanduser().resolve()
    if args.command == "status":
        return command_status(root, args.json)
    return command_check(root, args.json)


if __name__ == "__main__":
    raise SystemExit(main())
