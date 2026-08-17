#!/usr/bin/env python3
"""Central SkillFoundry validation runner (stdlib only).

Discovers every skill, validates baseline package structure, runs configured
skill unit tests, checks the five integrated feature areas, and writes a
machine-readable + human-readable last-validation record centrally.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOGUE = HERE / "validation_catalogue.json"


def repo_root_from_here() -> Path:
    # skill-foundry-central/tests/validation -> repo root
    return HERE.parents[2]


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    out: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def run_cmd(cmd: list[str], cwd: Path) -> dict:
    p = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    return {
        "command": cmd,
        "returncode": p.returncode,
        "stdout": p.stdout[-12000:],
        "stderr": p.stderr[-12000:],
        "status": "PASS" if p.returncode == 0 else "FAIL",
    }


def git_value(root: Path, args: list[str]) -> str | None:
    try:
        p = subprocess.run(["git", *args], cwd=root, text=True, capture_output=True)
    except OSError:
        return None
    return p.stdout.strip() if p.returncode == 0 else None


def git_working_tree_dirty(root: Path) -> bool | None:
    """True if git status reports any modified/staged/untracked path, False if
    clean, None if git status could not be determined (e.g. no git available).
    """
    status = git_value(root, ["status", "--porcelain"])
    if status is None:
        return None
    return bool(status)


def check_skills(root: Path, cfg: dict) -> tuple[list[dict], list[str]]:
    results: list[dict] = []
    failures: list[str] = []
    skill_root = root / ".cursor" / "skills"
    seen_names: dict[str, str] = {}
    discovered = sorted(p for p in skill_root.iterdir() if p.is_dir() and (p / "SKILL.md").exists()) if skill_root.exists() else []

    for d in discovered:
        text = (d / "SKILL.md").read_text(encoding="utf-8")
        fm = frontmatter(text)
        errors: list[str] = []
        if not fm.get("name"):
            errors.append("missing frontmatter name")
        if not fm.get("description"):
            errors.append("missing frontmatter description")
        name = fm.get("name", d.name)
        if name in seen_names:
            errors.append(f"duplicate skill name also used by {seen_names[name]}")
        else:
            seen_names[name] = d.name
        known = cfg.get("known_skills", {}).get(d.name, {})
        for term in known.get("required_skill_terms", []):
            if term.lower() not in text.lower():
                errors.append(f"missing expected skill contract term: {term}")
        status = "PASS" if not errors else "FAIL"
        results.append({"skill": d.name, "declared_name": name, "status": status, "errors": errors})
        failures.extend(f"skill {d.name}: {e}" for e in errors)

    expected = set(cfg.get("known_skills", {}))
    actual = {d.name for d in discovered}
    for missing in sorted(expected - actual):
        failures.append(f"expected known skill missing: {missing}")
    return results, failures


def check_five_features(root: Path, cfg: dict) -> tuple[list[dict], list[str]]:
    out: list[dict] = []
    failures: list[str] = []
    fcfg = cfg.get("five_feature_checks", {})
    for feature, spec in fcfg.items():
        errors: list[str] = []
        for rel in spec.get("files", []):
            if not (root / rel).is_file():
                errors.append(f"missing file: {rel}")
        if feature == "presentation_narrative_qa":
            track_dir = root / spec["track_dir"]
            count = len([p for p in track_dir.glob("*.md") if p.name.lower() != "readme.md"]) if track_dir.exists() else 0
            if count < int(spec.get("minimum_tracks", 0)):
                errors.append(f"narrative track count {count} below minimum {spec['minimum_tracks']}")
        if feature == "brand_compliance_qa":
            p = root / ".cursor/skills/brand-presentation/review/brand/README.md"
            text = p.read_text(encoding="utf-8") if p.exists() else ""
            for term in spec.get("required_guardrail_terms", []):
                if term.lower() not in text.lower():
                    errors.append(f"brand guardrail term missing: {term}")
        if feature == "business_data_architecture_expansion":
            p = root / ".cursor/skills/architecture-diagramming/SKILL.md"
            text = p.read_text(encoding="utf-8") if p.exists() else ""
            for term in spec.get("required_terms", []):
                if term.lower() not in text.lower():
                    errors.append(f"architecture routing term missing: {term}")
        status = "PASS" if not errors else "FAIL"
        out.append({"feature": feature, "status": status, "errors": errors})
        failures.extend(f"feature {feature}: {e}" for e in errors)
    return out, failures


def run_unit_suites(root: Path, cfg: dict) -> tuple[list[dict], list[str]]:
    results: list[dict] = []
    failures: list[str] = []
    for skill, spec in cfg.get("known_skills", {}).items():
        for rel in spec.get("test_dirs", []):
            d = root / rel
            if not d.is_dir():
                failures.append(f"configured test directory missing: {rel}")
                results.append({"skill": skill, "test_dir": rel, "status": "FAIL", "reason": "missing directory"})
                continue
            r = run_cmd([sys.executable, "-m", "unittest", "discover", "-s", str(d), "-p", "test_*.py"], root)
            r.update({"skill": skill, "test_dir": rel})
            results.append(r)
            if r["status"] != "PASS":
                failures.append(f"unit tests failed for {skill}: {rel}")
    return results, failures


def run_global_checks(root: Path) -> list[dict]:
    checks: list[dict] = []
    candidates = [
        [sys.executable, "scripts/validate_capability_catalogue.py"],
        [sys.executable, "scripts/test_validate_capability_catalogue.py"],
        [sys.executable, "scripts/check_engineering_restraint.py"],
        [sys.executable, "scripts/test_capability_discovery_rule.py"],
        [sys.executable, "skill-foundry-central/tests/validation/test_run_validation.py"],
    ]
    for cmd in candidates:
        if (root / cmd[1]).is_file():
            checks.append(run_cmd(cmd, root))
    return checks


def _repository_state_label(working_tree_dirty: bool | None) -> str:
    if working_tree_dirty is None:
        return "UNKNOWN (git status unavailable)"
    return "DIRTY (uncommitted changes present at validation time)" if working_tree_dirty else "CLEAN"


def render_md(record: dict) -> str:
    lines = [
        "# SkillFoundry Last Validation",
        "",
        f"- **Timestamp (UTC):** {record['validated_at_utc']}",
        f"- **Overall:** {record['overall_status']}",
        f"- **Git commit:** {record.get('git_commit') or 'unavailable'}",
        f"- **Branch:** {record.get('git_branch') or 'unavailable'}",
        f"- **Repository state:** {_repository_state_label(record.get('working_tree_dirty'))}",
        f"- **Skills discovered:** {len(record['skills'])}",
        "",
        "## Five integrated feature areas",
        "",
    ]
    for item in record["five_features"]:
        lines.append(f"- **{item['feature']}** — {item['status']}")
        for e in item["errors"]:
            lines.append(f"  - {e}")
    lines += ["", "## Skill package baseline", ""]
    for item in record["skills"]:
        lines.append(f"- **{item['skill']}** — {item['status']}")
        for e in item["errors"]:
            lines.append(f"  - {e}")
    lines += ["", "## Unit suites", ""]
    for item in record["unit_suites"]:
        lines.append(f"- **{item['skill']}** `{item['test_dir']}` — {item['status']}")
    lines += ["", "## Global governance/catalogue checks", ""]
    if record["global_checks"]:
        for item in record["global_checks"]:
            lines.append(f"- `{' '.join(item['command'])}` — {item['status']}")
    else:
        lines.append("- None available in this checkout.")
    if record["failures"]:
        lines += ["", "## Failures", ""] + [f"- {x}" for x in record["failures"]]
    lines += [
        "",
        "## Interpretation",
        "",
        "Automated PASS proves only the deterministic baseline covered by these tests. Semantic consulting quality, architecture correctness, BPMN meaning, visual presentation quality, and authoritative Autodesk brand interpretation still require the governed human/agent review described in each skill.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--no-write", action="store_true", help="run without updating central validation records")
    args = parser.parse_args()
    root = (args.repo_root or repo_root_from_here()).resolve()
    cfg = json.loads(CATALOGUE.read_text(encoding="utf-8"))

    skills, failures = check_skills(root, cfg)
    features, f2 = check_five_features(root, cfg)
    failures += f2
    unit_suites, f3 = run_unit_suites(root, cfg)
    failures += f3
    global_checks = run_global_checks(root)
    failures += [f"global check failed: {' '.join(x['command'])}" for x in global_checks if x["status"] != "PASS"]

    stamp = utc_now()
    record = {
        "schema_version": 1,
        "validated_at_utc": stamp,
        "overall_status": "PASS" if not failures else "FAIL",
        "git_commit": git_value(root, ["rev-parse", "HEAD"]),
        "git_branch": git_value(root, ["branch", "--show-current"]),
        "working_tree_dirty": git_working_tree_dirty(root),
        "skills": skills,
        "five_features": features,
        "unit_suites": unit_suites,
        "global_checks": global_checks,
        "failures": failures,
    }

    if not args.no_write:
        HERE.mkdir(parents=True, exist_ok=True)
        (HERE / "LAST_VALIDATION.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        (HERE / "LAST_VALIDATION.md").write_text(render_md(record), encoding="utf-8")
        safe = stamp.replace(":", "").replace("-", "")
        hist = HERE / "history" / f"{safe}.json"
        hist.parent.mkdir(parents=True, exist_ok=True)
        hist.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"overall_status": record["overall_status"], "validated_at_utc": stamp, "failure_count": len(failures)}, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
