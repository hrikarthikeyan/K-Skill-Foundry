#!/usr/bin/env python3
"""Fail-closed provenance guard for standards used by SkillFoundry architecture diagramming."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

STUB_MARKER = "SF_STANDARD_QUARANTINE_STUB"


def _load_lock(skill_dir: Path) -> dict:
    p = skill_dir / "references" / "standards-lock.json"
    if not p.exists():
        raise FileNotFoundError(f"missing standards lock: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def validate(skill_dir: Path, today: dt.date | None = None) -> list[str]:
    errors: list[str] = []
    today = today or dt.date.today()
    try:
        lock = _load_lock(skill_dir)
    except Exception as exc:
        return [str(exc)]

    arch = (lock.get("standards") or {}).get("archimate")
    if not arch:
        return ["standards lock has no archimate record"]
    if arch.get("status") != "approved":
        errors.append("archimate standards lock is not approved")
    if arch.get("approved_version") != "3.2":
        errors.append(f"unexpected governed ArchiMate version: {arch.get('approved_version')!r}")
    try:
        reverify = dt.date.fromisoformat(arch["reverify_by"])
        if today > reverify:
            errors.append(f"ArchiMate standards lock expired on {reverify.isoformat()}; re-verify authoritative sources")
    except Exception:
        errors.append("standards lock has invalid/missing archimate.reverify_by")

    patterns = []
    for raw in arch.get("blocked_unverified_claim_patterns", []):
        try:
            patterns.append(re.compile(raw, re.I))
        except re.error as exc:
            errors.append(f"invalid blocked pattern {raw!r}: {exc}")

    roots = [skill_dir / "references", skill_dir / "review", skill_dir / "SKILL.md"]
    files: list[Path] = []
    for root in roots:
        if root.is_file():
            files.append(root)
        elif root.exists():
            files.extend(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".json", ".yaml", ".yml", ".py"})

    canonical_disclosure_files = {
        Path("references/standards-lock.json"),
        Path("references/ARCHIMATE_STANDARD_BASELINE.md"),
    }
    for p in files:
        rel = p.relative_to(skill_dir)
        if any(part.startswith("_quarantine") for part in rel.parts):
            continue
        # These two files necessarily record the blocked patterns as machine rules /
        # explicit disclosure; that is not the same as using them as normative guidance.
        if rel in canonical_disclosure_files:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except Exception as exc:
            errors.append(f"cannot read {rel}: {exc}")
            continue
        if STUB_MARKER in text:
            continue
        for pat in patterns:
            if pat.search(text):
                errors.append(f"unverified standards claim {pat.pattern!r} in {rel}")

    required = {
        skill_dir / "references" / "ARCHIMATE_STANDARD_BASELINE.md": ["ArchiMate 3.2", "standards-lock.json"],
        skill_dir / "references" / "ARCHITECTURE_VIEWPOINT_WORKFLOW.md": ["Mandatory consultant viewpoint interview", "LIGHT profile", "MEDIUM profile", "DETAILED profile", "Viewpoint Contract"],
        skill_dir / "references" / "VIEWPOINT_CONTRACT_TEMPLATE.md": ["Prepared for (customer / viewer / company)", "Primary viewer / role", "INFORM | DECIDE | DESIGN", "Available explanation / consumption time", "Ready for Draw.io"],
        skill_dir / "references" / "ARCHITECTURE_PROFESSIONAL_PRACTICES.md": ["P0 - Must have", "Audience acceptance", "Model ID vs View ID vs Artifact Version"],
        skill_dir / "references" / "archimate-guide.md": ["ArchiMate 3.2", "ARCHIMATE_STANDARD_BASELINE.md", "Viewpoint first", "INFORM", "DECIDE", "DESIGN"],
        skill_dir / "references" / "DIAGRAM_CONTROL_METADATA_STANDARD.md": ["DIAGRAM CONTROL", "sfViewName", "sfPreparedFor", "sfVersionSequence", "V0.00"],
        skill_dir / "references" / "drawio-governance.md": ["DIAGRAM CONTROL", "Prepared for", "COLOR KEY", "manage_diagram_metadata.py", "Viewpoint-first rule"],
        skill_dir / "review" / "reviews" / "review-archimate-diagram.md": ["ARCHIMATE_STANDARD_BASELINE.md", "validate_architecture_standards.py", "Audience acceptance"],
        skill_dir / "SKILL.md": ["Standards provenance gate", "validate_architecture_standards.py", "Viewpoint-first creation gate"],
    }
    for p, needles in required.items():
        if not p.exists():
            errors.append(f"missing canonical file: {p.relative_to(skill_dir)}")
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for needle in needles:
            if needle not in text:
                errors.append(f"{p.relative_to(skill_dir)} missing required marker: {needle}")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("skill_dir", nargs="?", default=".cursor/skills/architecture-diagramming")
    args = ap.parse_args()
    errors = validate(Path(args.skill_dir))
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"PASS: architecture standards provenance -> {args.skill_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
