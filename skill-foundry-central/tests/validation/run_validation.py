#!/usr/bin/env python3
"""Central SkillFoundry validation runner (stdlib only).

Discovers every skill, validates baseline package structure, runs configured
skill unit tests, checks the five integrated feature areas, and writes a
machine-readable + human-readable last-validation record centrally.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOGUE = HERE / "validation_catalogue.json"

# Every command in this list is part of the canonical central-validation
# baseline.  A missing command is a validation failure, not an optional skip.
GLOBAL_CHECK_SPECS = (
    ("scripts/validate_capability_catalogue.py", ()),
    ("scripts/sf_version.py", ("check",)),
    ("scripts/test_sf_version.py", ()),
    ("scripts/test_sf_upgrade.py", ()),
    ("scripts/test_sf_doctor.py", ()),
    ("scripts/test_work_continuity.py", ()),
    ("scripts/test_sf_docs_guard.py", ()),
    ("scripts/test_onboarding_governed_facts.py", ()),
    ("scripts/sf_docs_guard.py", ("check",)),
    ("scripts/test_validate_capability_catalogue.py", ()),
    ("scripts/check_engineering_restraint.py", ()),
    ("scripts/test_capability_discovery_rule.py", ()),
    ("scripts/test_guided_consulting_behavior.py", ()),
    ("scripts/test_cci_trigger_boundaries.py", ()),
    ("scripts/test_onboarding_sync.py", ()),
    ("scripts/test_onboarding_release_consistency.py", ()),
    ("scripts/test_upstream_wave1_integration.py", ()),
    ("scripts/test_canonical_test_coverage.py", ()),
    ("scripts/test_pcc_baseline_detachment.py", ()),
    ("scripts/onboarding_sync.py", ("--check",)),
    ("scripts/sf_retention_audit.py", ("check",)),
    ("scripts/test_sf_retention_audit.py", ()),
    ("scripts/sf_context_manager.py", ("check",)),
    ("scripts/test_sf_context_manager.py", ()),
    ("scripts/test_sf_assurance.py", ()),
    ("scripts/test_sf_assurance_v075_compatibility.py", ()),
    ("scripts/test_sf_work_intelligence.py", ()),
    ("scripts/test_sf_work_intelligence_real_context_chain.py", ()),
    ("scripts/test_sf_work_intelligence_assurance.py", ()),
    ("scripts/test_sf_work_intelligence_state.py", ()),
    ("scripts/test_sf_obsidian_projection.py", ()),
    ("scripts/test_sf_experimental_runtime_activation.py", ()),
    ("scripts/test_sf_validation_evidence.py", ()),
    ("skill-foundry-central/components/task-cockpit/tests/run_tests.py", ()),
    ("skill-foundry-central/tests/validation/test_run_validation.py", ()),
)

# This regression intentionally exercises onboarding apply/idempotency behavior.
# Run it in a disposable repository mirror so central validation never mutates
# the actual checkout.
ISOLATED_GLOBAL_CHECKS = frozenset({"scripts/test_onboarding_sync.py"})
ISOLATED_MIRROR_EXTRA_FILES = (
    "skill-foundry-central/releases/skillfoundry.manifest.json",
    "SkillFoundry-Onboarding-v1.21.pptx",
)
DEFAULT_COMMAND_TIMEOUT_SECONDS = 300
FINGERPRINT_SCHEMA_VERSION = 1

# Validation evidence is bound to platform-owned/runtime-governed content, not
# volatile execution evidence, intake packages, backups, or session records.
# Keeping the scope explicit avoids a patch copied into the intake inbox (or a
# new validation-history record) invalidating an otherwise identical platform.
GOVERNED_FINGERPRINT_DIRS = (
    ".cursor/rules",
    ".cursor/skills",
    ".agents",
    ".claude",
    ".github",
    "scripts",
    "docs",
    "governance",
    "skill-foundry-central/catalog",
    "skill-foundry-central/components",
    "skill-foundry-central/contracts",
    "skill-foundry-central/onboarding",
    "skill-foundry-central/policies",
    "skill-foundry-central/tests/validation",
)
GOVERNED_FINGERPRINT_ROOT_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "START_HERE.md",
    "ONBOARDING_PPT.md",
    "TRACKED_REPOSITORIES.md",
)
FINGERPRINT_EXCLUDED_PREFIXES = (
    "governance/reviews/",
    "skill-foundry-central/tests/validation/history/",
)
FINGERPRINT_EXCLUDED_EXACT = {
    "skill-foundry-central/tests/validation/LAST_VALIDATION.json",
    "skill-foundry-central/tests/validation/LAST_VALIDATION.md",
}
FINGERPRINT_SKIP_DIR_NAMES = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "node_modules",
}
FINGERPRINT_SKIP_FILE_NAMES = {".DS_Store", "Thumbs.db"}
FINGERPRINT_SKIP_SUFFIXES = {".pyc", ".pyo"}


def repo_root_from_here() -> Path:
    # skill-foundry-central/tests/validation -> repo root
    return HERE.parents[2]


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def new_validation_run_id() -> str:
    precise = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return f"{precise}-{uuid.uuid4().hex[:12]}"


def _fingerprint_excluded(rel: str, name: str) -> bool:
    if rel in FINGERPRINT_EXCLUDED_EXACT:
        return True
    if any(rel.startswith(prefix) for prefix in FINGERPRINT_EXCLUDED_PREFIXES):
        return True
    if name in FINGERPRINT_SKIP_FILE_NAMES:
        return True
    return Path(name).suffix.lower() in FINGERPRINT_SKIP_SUFFIXES


def governed_fingerprint_files(root: Path) -> list[Path]:
    """Return the deterministic, platform-owned file set used for evidence binding."""
    root = root.resolve()
    found: dict[str, Path] = {}

    def add_file(path: Path) -> None:
        rel = path.relative_to(root).as_posix()
        if not _fingerprint_excluded(rel, path.name):
            found[rel] = path

    for rel in GOVERNED_FINGERPRINT_ROOT_FILES:
        path = root / rel
        if path.is_file() or path.is_symlink():
            add_file(path)

    for rel_root in GOVERNED_FINGERPRINT_DIRS:
        base = root / rel_root
        if base.is_symlink():
            add_file(base)
            continue
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base, topdown=True, followlinks=False):
            here = Path(dirpath)
            kept_dirs: list[str] = []
            for dirname in dirnames:
                child = here / dirname
                child_rel = child.relative_to(root).as_posix() + "/"
                if dirname in FINGERPRINT_SKIP_DIR_NAMES:
                    continue
                if any(child_rel.startswith(prefix) for prefix in FINGERPRINT_EXCLUDED_PREFIXES):
                    continue
                if child.is_symlink():
                    add_file(child)
                    continue
                kept_dirs.append(dirname)
            dirnames[:] = kept_dirs
            for filename in filenames:
                add_file(here / filename)

    return [found[rel] for rel in sorted(found)]


def compute_repository_fingerprint(root: Path) -> tuple[str | None, int, list[str]]:
    """Hash governed platform content by relative path, type, and bytes/target."""
    root = root.resolve()
    errors: list[str] = []
    try:
        files = governed_fingerprint_files(root)
    except OSError as exc:
        return None, 0, [f"cannot enumerate governed fingerprint files: {exc}"]

    digest = hashlib.sha256()
    for path in files:
        rel = path.relative_to(root).as_posix()
        try:
            digest.update(rel.encode("utf-8"))
            digest.update(b"\0")
            if path.is_symlink():
                digest.update(b"L\0")
                digest.update(os.readlink(path).encode("utf-8", errors="surrogateescape"))
            else:
                digest.update(b"F\0")
                with path.open("rb") as handle:
                    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                        digest.update(chunk)
            digest.update(b"\0")
        except OSError as exc:
            errors.append(f"cannot fingerprint {rel}: {exc}")
    return (digest.hexdigest() if not errors else None), len(files), errors


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        temp.write_text(text, encoding="utf-8")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def write_validation_records(record: dict, evidence_dir: Path = HERE) -> Path:
    """Write an immutable history record, then atomically refresh LAST_* pointers."""
    run_id = str(record.get("validation_run_id") or "").strip()
    if not run_id or not re.fullmatch(r"[A-Za-z0-9._-]+", run_id):
        raise ValueError("validation_run_id is missing or unsafe for a history filename")
    evidence_dir.mkdir(parents=True, exist_ok=True)
    history_dir = evidence_dir / "history"
    history_dir.mkdir(parents=True, exist_ok=True)
    history_path = history_dir / f"{run_id}.json"
    serialized = json.dumps(record, indent=2) + "\n"
    # Exclusive creation makes history append-only even if a run-id collision
    # or accidental replay occurs.  LAST_* remains the mutable convenience view.
    with history_path.open("x", encoding="utf-8") as handle:
        handle.write(serialized)
    _atomic_write_text(evidence_dir / "LAST_VALIDATION.json", serialized)
    _atomic_write_text(evidence_dir / "LAST_VALIDATION.md", render_md(record))
    return history_path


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


def _subprocess_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def run_cmd(
    cmd: list[str],
    cwd: Path,
    timeout_seconds: int = DEFAULT_COMMAND_TIMEOUT_SECONDS,
    *,
    env: dict[str, str] | None = None,
) -> dict:
    """Run one deterministic validation command and always return a verdict.

    A hung command must not leave central validation without evidence.  Timeout
    and launch failures are represented as structured FAIL results so callers
    can preserve the command, reason, and partial output in the validation
    record.
    """
    try:
        p = subprocess.run(
            cmd,
            cwd=cwd,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            env=env,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = _subprocess_text(exc.stdout or getattr(exc, "output", ""))[-12000:]
        stderr = _subprocess_text(exc.stderr)[-12000:]
        message = f"command timed out after {timeout_seconds} seconds"
        stderr = (stderr + ("\n" if stderr else "") + message)[-12000:]
        return {
            "command": cmd,
            "returncode": None,
            "stdout": stdout,
            "stderr": stderr,
            "status": "FAIL",
            "reason": "command-timeout",
            "timed_out": True,
            "timeout_seconds": timeout_seconds,
        }
    except OSError as exc:
        return {
            "command": cmd,
            "returncode": None,
            "stdout": "",
            "stderr": str(exc)[-12000:],
            "status": "FAIL",
            "reason": "command-launch-error",
            "timed_out": False,
            "timeout_seconds": timeout_seconds,
        }
    return {
        "command": cmd,
        "returncode": p.returncode,
        "stdout": p.stdout[-12000:],
        "stderr": p.stderr[-12000:],
        "status": "PASS" if p.returncode == 0 else "FAIL",
        "reason": None if p.returncode == 0 else "nonzero-exit",
        "timed_out": False,
        "timeout_seconds": timeout_seconds,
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


def run_unit_suites(root: Path, cfg: dict, timeout_seconds: int = DEFAULT_COMMAND_TIMEOUT_SECONDS) -> tuple[list[dict], list[str]]:
    results: list[dict] = []
    failures: list[str] = []
    for skill, spec in cfg.get("known_skills", {}).items():
        for rel in spec.get("test_dirs", []):
            d = root / rel
            if not d.is_dir():
                failures.append(f"configured test directory missing: {rel}")
                results.append({"skill": skill, "test_dir": rel, "status": "FAIL", "reason": "missing directory"})
                continue
            r = run_cmd([sys.executable, "-m", "unittest", "discover", "-s", str(d), "-p", "test_*.py"], root, timeout_seconds)
            r.update({"skill": skill, "test_dir": rel})
            results.append(r)
            if r["status"] != "PASS":
                failures.append(f"unit tests failed for {skill}: {rel}")
    return results, failures


def _copy_validation_mirror_file(root: Path, mirror: Path, source: Path) -> None:
    # Fingerprint discovery resolves files; macOS can therefore express a
    # temporary child under /private while the supplied root remains /var.
    rel = source.resolve().relative_to(root.resolve())
    dest = mirror / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    if source.is_symlink():
        dest.symlink_to(os.readlink(source))
    else:
        shutil.copy2(source, dest)


def build_isolated_validation_mirror(root: Path, mirror: Path) -> None:
    """Copy only governed validation inputs into a disposable mirror."""
    mirror.mkdir(parents=True, exist_ok=True)
    for source in governed_fingerprint_files(root):
        _copy_validation_mirror_file(root, mirror, source)
    for rel in ISOLATED_MIRROR_EXTRA_FILES:
        source = root / rel
        if source.is_file() or source.is_symlink():
            _copy_validation_mirror_file(root, mirror, source)


def run_isolated_global_check(
    root: Path, rel: str, args: tuple[str, ...], timeout_seconds: int
) -> dict:
    command = [sys.executable, rel, *args]
    try:
        with tempfile.TemporaryDirectory(prefix="skillfoundry-central-check-") as td:
            temp = Path(td)
            mirror = temp / "repo"
            build_isolated_validation_mirror(root, mirror)
            home = temp / "home"
            home.mkdir()
            env = os.environ.copy()
            env["HOME"] = str(home)
            result = run_cmd(command, mirror, timeout_seconds, env=env)
            result["isolated_repository_mirror"] = True
            return result
    except OSError as exc:
        return {
            "command": command,
            "returncode": None,
            "stdout": "",
            "stderr": "cannot build isolated validation mirror: %s" % exc,
            "status": "FAIL",
            "reason": "isolated-mirror-error",
            "timed_out": False,
            "timeout_seconds": timeout_seconds,
            "isolated_repository_mirror": True,
        }


def run_global_checks(root: Path, timeout_seconds: int = DEFAULT_COMMAND_TIMEOUT_SECONDS) -> list[dict]:
    checks: list[dict] = []
    for rel, args in GLOBAL_CHECK_SPECS:
        cmd = [sys.executable, rel, *args]
        if not (root / rel).is_file():
            checks.append(
                {
                    "command": cmd,
                    "returncode": None,
                    "stdout": "",
                    "stderr": f"required central validation check is missing: {rel}",
                    "status": "FAIL",
                    "reason": "missing-required-check",
                    "timed_out": False,
                    "timeout_seconds": timeout_seconds,
                }
            )
            continue
        if rel in ISOLATED_GLOBAL_CHECKS:
            checks.append(run_isolated_global_check(root, rel, args, timeout_seconds))
        else:
            checks.append(run_cmd(cmd, root, timeout_seconds))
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
        f"- **Validation run ID:** {record.get('validation_run_id') or 'unavailable'}",
        f"- **Overall:** {record['overall_status']}",
        f"- **Repository fingerprint:** {record.get('repository_fingerprint_sha256') or 'unavailable'}",
        f"- **Fingerprint schema:** {record.get('fingerprint_schema_version', 'unavailable')}",
        f"- **Governed files fingerprinted:** {record.get('governed_file_count', 'unavailable')}",
        f"- **Git commit:** {record.get('git_commit') or 'unavailable'}",
        f"- **Branch:** {record.get('git_branch') or 'unavailable'}",
        f"- **Repository state:** {_repository_state_label(record.get('working_tree_dirty'))}",
        f"- **Skills discovered:** {len(record['skills'])}",
        f"- **Per-command timeout:** {record.get('command_timeout_seconds', DEFAULT_COMMAND_TIMEOUT_SECONDS)} seconds",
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
            if item.get("status") != "PASS":
                if item.get("reason"):
                    lines.append(f"  - reason: {item['reason']}")
                detail = (item.get("stderr") or "").strip().splitlines()
                if detail:
                    lines.append(f"  - {detail[-1]}")
    else:
        lines.append("- No global checks configured.")
    if record.get("fingerprint_errors"):
        lines += ["", "## Fingerprint errors", ""] + [f"- {x}" for x in record["fingerprint_errors"]]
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
    parser.add_argument(
        "--evidence-dir",
        type=Path,
        default=None,
        help="write LAST_VALIDATION/history to an alternate directory (testing/isolated CI use)",
    )
    parser.add_argument(
        "--command-timeout-seconds",
        type=int,
        default=DEFAULT_COMMAND_TIMEOUT_SECONDS,
        help="maximum seconds allowed for each unit/global validation subprocess (default: %(default)s)",
    )
    args = parser.parse_args()
    if args.command_timeout_seconds <= 0:
        parser.error("--command-timeout-seconds must be greater than zero")
    root = (args.repo_root or repo_root_from_here()).resolve()
    cfg = json.loads(CATALOGUE.read_text(encoding="utf-8"))

    skills, failures = check_skills(root, cfg)
    features, f2 = check_five_features(root, cfg)
    failures += f2
    unit_suites, f3 = run_unit_suites(root, cfg, args.command_timeout_seconds)
    failures += f3
    global_checks = run_global_checks(root, args.command_timeout_seconds)
    failures += [f"global check failed: {' '.join(x['command'])}" for x in global_checks if x["status"] != "PASS"]

    fingerprint, governed_file_count, fingerprint_errors = compute_repository_fingerprint(root)
    failures += [f"repository fingerprint failed: {error}" for error in fingerprint_errors]

    stamp = utc_now()
    run_id = new_validation_run_id()
    record = {
        "schema_version": 2,
        "validated_at_utc": stamp,
        "validation_run_id": run_id,
        "overall_status": "PASS" if not failures else "FAIL",
        "fingerprint_schema_version": FINGERPRINT_SCHEMA_VERSION,
        "repository_fingerprint_sha256": fingerprint,
        "governed_file_count": governed_file_count,
        "fingerprint_errors": fingerprint_errors,
        "git_commit": git_value(root, ["rev-parse", "HEAD"]),
        "git_branch": git_value(root, ["branch", "--show-current"]),
        "working_tree_dirty": git_working_tree_dirty(root),
        "command_timeout_seconds": args.command_timeout_seconds,
        "skills": skills,
        "five_features": features,
        "unit_suites": unit_suites,
        "global_checks": global_checks,
        "failures": failures,
    }

    if not args.no_write:
        evidence_dir = (args.evidence_dir or HERE).expanduser().resolve()
        try:
            write_validation_records(record, evidence_dir)
        except (OSError, ValueError) as exc:
            print(
                json.dumps(
                    {
                        "overall_status": "FAIL",
                        "validated_at_utc": stamp,
                        "validation_run_id": run_id,
                        "failure_count": len(failures) + 1,
                        "reason": "validation-evidence-write-failed",
                        "error": str(exc),
                    },
                    indent=2,
                ),
                file=sys.stderr,
            )
            return 1

    print(
        json.dumps(
            {
                "overall_status": record["overall_status"],
                "validated_at_utc": stamp,
                "validation_run_id": run_id,
                "repository_fingerprint_sha256": fingerprint,
                "governed_file_count": governed_file_count,
                "failure_count": len(failures),
            },
            indent=2,
        )
    )
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
