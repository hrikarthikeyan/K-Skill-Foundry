#!/usr/bin/env python3
"""Read-only SkillFoundry health summary for consultants and maintainers.

The Doctor composes existing authoritative checks; it does not repair, install,
update, stage, commit, or push anything. Environment checks reuse Project Start
Gate. Capability/skill governance reuses validate_capability_catalogue.py.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sf_version  # noqa: E402

STATUS_RANK = {"PASS": 0, "INFO": 1, "WARNING": 2, "LIMITED": 3, "BLOCKED": 4}
SECTIONS = ("Platform", "Capabilities", "Skills", "Project", "Environment", "Deliverables", "Security")
COUNT_RE = {
    "canonical": re.compile(r"^Canonical capability records:\s*(\d+)\s*$", re.M),
    "user_facing": re.compile(r"^User-facing/onboarding capability count:\s*(\d+)", re.M),
    "governed_capabilities": re.compile(r"^Governed/versioned capabilities:\s*(\d+)/(\d+)\s*$", re.M),
    "governed_skills": re.compile(r"^Governed/versioned skill packages:\s*(\d+)/(\d+)\s*$", re.M),
}


@dataclass
class Health:
    section: str
    status: str
    summary: str
    details: list[str]


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parent.parent


def _worst(statuses: Iterable[str], default: str = "PASS") -> str:
    result = default
    for status in statuses:
        if STATUS_RANK.get(status, 0) > STATUS_RANK.get(result, 0):
            result = status
    return result


def check_platform(repo_root: Path) -> Health:
    try:
        data = sf_version.load_manifest(repo_root)
    except sf_version.VersionManifestError as exc:
        return Health("Platform", "BLOCKED", "canonical version manifest invalid", [str(exc)])
    return Health(
        "Platform",
        "PASS",
        "%s | %s | %s" % (data["platform_version"], data["status"], data["release_id"]),
        ["release date %s" % data["release_date"]],
    )


def parse_catalogue_validation_output(text: str) -> dict[str, int]:
    values: dict[str, int] = {}
    for key, pattern in COUNT_RE.items():
        match = pattern.search(text or "")
        if not match:
            continue
        if len(match.groups()) == 1:
            values[key] = int(match.group(1))
        else:
            values[key] = int(match.group(1))
            values[key + "_total"] = int(match.group(2))
    return values


def check_capabilities_and_skills(repo_root: Path) -> tuple[Health, Health]:
    validator = repo_root / "scripts" / "validate_capability_catalogue.py"
    if not validator.is_file():
        detail = "missing %s" % validator
        blocked = Health("Capabilities", "BLOCKED", "catalogue validator unavailable", [detail])
        return blocked, Health("Skills", "BLOCKED", "skill governance validator unavailable", [detail])
    try:
        proc = subprocess.run(
            [sys.executable, str(validator)],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        detail = "validator could not run: %s" % exc
        return (
            Health("Capabilities", "BLOCKED", "catalogue validation unavailable", [detail]),
            Health("Skills", "BLOCKED", "skill governance validation unavailable", [detail]),
        )
    combined = "\n".join(part for part in (proc.stdout, proc.stderr) if part)
    counts = parse_catalogue_validation_output(combined)
    if proc.returncode != 0:
        tail = [line for line in combined.splitlines() if line.strip()][-8:]
        return (
            Health("Capabilities", "BLOCKED", "catalogue integrity check failed", tail),
            Health("Skills", "BLOCKED", "packaged-skill governance check failed", tail),
        )
    cap_g = counts.get("governed_capabilities")
    cap_t = counts.get("governed_capabilities_total")
    canonical = counts.get("canonical")
    user_facing = counts.get("user_facing")
    skill_g = counts.get("governed_skills")
    skill_t = counts.get("governed_skills_total")
    if None in (cap_g, cap_t, canonical, user_facing, skill_g, skill_t):
        return (
            Health("Capabilities", "WARNING", "validator passed but summary counts were incomplete", []),
            Health("Skills", "WARNING", "validator passed but skill counts were incomplete", []),
        )
    cap_status = "PASS" if cap_g == cap_t == canonical else "WARNING"
    skill_status = "PASS" if skill_g == skill_t else "WARNING"
    return (
        Health("Capabilities", cap_status, "%d/%d governed; %d user-facing" % (cap_g, cap_t, user_facing), []),
        Health("Skills", skill_status, "%d/%d packaged skills governed" % (skill_g, skill_t), []),
    )


def _load_project_start(repo_root: Path):
    path = repo_root / "scripts" / "project_start.py"
    if not path.is_file():
        raise RuntimeError("missing %s" % path)
    spec = importlib.util.spec_from_file_location("sf_doctor_project_start", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load %s" % path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def summarize_project_start(results: list[tuple]) -> tuple[Health, Health, Health]:
    """Map Project Start Gate detail to three consultant-facing surfaces.

    Deliverable-only blockers remain visible as LIMITED rather than making the
    whole platform unusable. Core repository/tool/runtime blockers remain
    BLOCKED. This mapping is intentionally conservative and documented in the
    Doctor contract.
    """
    project_categories = {"repository", "managed_sources"}
    environment_categories = {"computer", "tools", "runtimes", "environment_variables", "optional_tools"}
    deliverable_categories = {"local_assets", "managed_environments", "dependencies"}

    def build(section: str, categories: set[str], limit_blocked: bool = False) -> Health:
        rows = [r for r in results if len(r) >= 5 and r[0] in categories]
        if not rows:
            return Health(section, "INFO", "no checks declared", [])
        statuses = []
        details = []
        for category, name, status, detail, next_action in rows:
            mapped = "LIMITED" if limit_blocked and status == "BLOCKED" else status
            statuses.append(mapped)
            if status in {"WARNING", "BLOCKED"}:
                text = "%s: %s" % (name, detail or status)
                if next_action:
                    text += " | %s" % next_action
                details.append(text)
        worst = _worst(statuses)
        passed = sum(1 for s in statuses if s in {"PASS", "INFO"})
        return Health(section, worst, "%d/%d checks clear" % (passed, len(rows)), details[:8])

    return (
        build("Project", project_categories),
        build("Environment", environment_categories),
        build("Deliverables", deliverable_categories, limit_blocked=True),
    )


def check_project_environment(repo_root: Path, manifest: Path | None = None) -> tuple[Health, Health, Health]:
    try:
        ps = _load_project_start(repo_root)
        manifest_path = ps.find_manifest(str(manifest) if manifest else None, start_dir=repo_root)
        data, initial = ps.load_manifest(manifest_path)
        if data is None:
            return summarize_project_start(initial)
        results, _overall = ps.run_all_checks(data, manifest_path)
        return summarize_project_start(list(initial) + list(results))
    except Exception as exc:  # noqa: BLE001 -- health command must report, not crash
        detail = ["Project Start Gate integration failed: %s" % exc]
        return (
            Health("Project", "BLOCKED", "project prerequisite check unavailable", detail),
            Health("Environment", "BLOCKED", "environment prerequisite check unavailable", detail),
            Health("Deliverables", "LIMITED", "deliverable readiness check unavailable", detail),
        )


def suspicious_tracked_secret_paths(paths: Iterable[str]) -> list[str]:
    suspicious: list[str] = []
    safe_markers = ("example", "sample", "template", "placeholder", "dist")
    exact = {".env", ".env.local", ".env.production", ".env.development", "id_rsa", "id_ed25519"}
    for raw in paths:
        path = raw.replace("\\", "/").strip()
        if not path:
            continue
        lowered_path = path.lower()
        name = Path(path).name.lower()
        if any(marker in name for marker in safe_markers) or "/examples/" in ("/" + lowered_path):
            continue
        if name in exact or name.endswith(".pem") or name.endswith(".key"):
            suspicious.append(path)
    return sorted(set(suspicious))


def check_security(repo_root: Path) -> Health:
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "ls-files", "-z"],
            capture_output=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return Health("Security", "WARNING", "tracked-file secret check unavailable", [str(exc)])
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace").strip() or "git ls-files failed"
        return Health("Security", "WARNING", "tracked-file secret check unavailable", [detail])
    paths = proc.stdout.decode("utf-8", errors="replace").split("\0")
    hits = suspicious_tracked_secret_paths(paths)
    if hits:
        return Health(
            "Security",
            "BLOCKED",
            "%d suspicious secret-like tracked file(s)" % len(hits),
            hits[:10],
        )
    return Health("Security", "PASS", "no obvious secret-like tracked filenames", [])


def overall_health(items: list[Health]) -> tuple[str, str]:
    worst = _worst(item.status for item in items)
    if worst == "BLOCKED":
        return "BLOCKED", "NOT SAFE TO USE UNTIL BLOCKERS ARE RESOLVED"
    if worst in {"LIMITED", "WARNING"}:
        return worst, "SAFE TO USE WITH LIMITATIONS"
    return "PASS", "SAFE TO USE"


def run_doctor(repo_root: Path, *, manifest: Path | None = None, no_environment: bool = False) -> dict:
    root = repo_root.expanduser().resolve()
    items: list[Health] = [check_platform(root)]
    caps, skills = check_capabilities_and_skills(root)
    items.extend([caps, skills])
    if no_environment:
        items.extend(
            [
                Health("Project", "INFO", "skipped (--no-environment)", []),
                Health("Environment", "INFO", "skipped (--no-environment)", []),
                Health("Deliverables", "INFO", "skipped (--no-environment)", []),
            ]
        )
    else:
        items.extend(check_project_environment(root, manifest))
    items.append(check_security(root))
    by_section = {item.section: item for item in items}
    ordered = [by_section[name] for name in SECTIONS]
    overall_status, verdict = overall_health(ordered)
    return {
        "doctor_schema_version": 1,
        "repo_root": str(root),
        "overall_status": overall_status,
        "verdict": verdict,
        "checks": [asdict(item) for item in ordered],
    }


def render_text(report: dict) -> str:
    lines = ["SkillFoundry Doctor", ""]
    for item in report["checks"]:
        lines.append("%-14s %-8s %s" % (item["section"], item["status"], item["summary"]))
        for detail in item.get("details", []):
            lines.append("  - %s" % detail)
    lines.extend(["", "Overall: %s" % report["verdict"]])
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--manifest", type=Path, default=None, help="Optional Project Start prerequisites.json path")
    parser.add_argument("--no-environment", action="store_true", help="Skip workstation/project prerequisite checks (CI-friendly)")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = run_doctor(args.repo_root or repo_root_from_script(), manifest=args.manifest, no_environment=args.no_environment)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render_text(report))
    return 1 if report["overall_status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
