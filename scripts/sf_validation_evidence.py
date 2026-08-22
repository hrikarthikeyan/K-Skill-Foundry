#!/usr/bin/env python3
"""Check that the latest SkillFoundry PASS is bound to current governed content.

This is a read-only promotion/readiness gate.  It does not run validation and it
never grants promotion approval.  It verifies that the recorded central
validation is a PASS from the fingerprint-aware schema and that its governed
repository fingerprint still matches the current platform files.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

RUNNER_REL = Path("skill-foundry-central/tests/validation/run_validation.py")
DEFAULT_RECORD_REL = Path("skill-foundry-central/tests/validation/LAST_VALIDATION.json")


class EvidenceError(RuntimeError):
    pass


def load_runner_module(repo_root: Path) -> ModuleType:
    runner_path = repo_root / RUNNER_REL
    if not runner_path.is_file():
        raise EvidenceError(f"canonical validation runner is missing: {RUNNER_REL.as_posix()}")
    spec = importlib.util.spec_from_file_location("skillfoundry_validation_runner", runner_path)
    if spec is None or spec.loader is None:
        raise EvidenceError(f"cannot load canonical validation runner: {runner_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "compute_repository_fingerprint"):
        raise EvidenceError("canonical validation runner does not expose repository fingerprinting")
    return module


def read_record(path: Path) -> dict[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise EvidenceError(f"validation record is missing: {path}") from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise EvidenceError(f"cannot read validation record {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise EvidenceError("validation record must be a JSON object")
    return raw


def evaluate_record(
    record: dict[str, Any],
    *,
    current_fingerprint: str | None,
    current_file_count: int,
    current_fingerprint_errors: list[str],
    expected_fingerprint_schema: int,
) -> dict[str, Any]:
    errors: list[str] = []
    reason = "ok"

    if current_fingerprint_errors or not current_fingerprint:
        reason = "current-fingerprint-failed"
        errors.extend(current_fingerprint_errors or ["current governed fingerprint is unavailable"])

    if record.get("overall_status") != "PASS":
        if reason == "ok":
            reason = "validation-record-not-pass"
        errors.append(f"recorded overall_status is {record.get('overall_status')!r}, not 'PASS'")

    if int(record.get("schema_version") or 0) < 2:
        if reason == "ok":
            reason = "legacy-or-unbound-validation-record"
        errors.append("validation record predates fingerprint-bound evidence schema; rerun central validation")

    if record.get("fingerprint_schema_version") != expected_fingerprint_schema:
        if reason == "ok":
            reason = "fingerprint-schema-mismatch"
        errors.append(
            "fingerprint schema mismatch: "
            f"recorded={record.get('fingerprint_schema_version')!r}, expected={expected_fingerprint_schema!r}"
        )

    recorded_fingerprint = record.get("repository_fingerprint_sha256")
    recorded_count = record.get("governed_file_count")
    if not isinstance(recorded_fingerprint, str) or len(recorded_fingerprint) != 64:
        if reason == "ok":
            reason = "legacy-or-unbound-validation-record"
        errors.append("validation record has no valid governed repository fingerprint")
    if not isinstance(recorded_count, int) or recorded_count < 0:
        if reason == "ok":
            reason = "legacy-or-unbound-validation-record"
        errors.append("validation record has no valid governed file count")

    if (
        not errors
        and (recorded_fingerprint != current_fingerprint or recorded_count != current_file_count)
    ):
        reason = "stale-validation-record"
        errors.append(
            "governed platform content changed after validation: "
            f"recorded_fingerprint={recorded_fingerprint}, current_fingerprint={current_fingerprint}, "
            f"recorded_file_count={recorded_count}, current_file_count={current_file_count}"
        )

    status = "PASS" if not errors else "FAIL"
    return {
        "status": status,
        "reason": reason if errors else "ok",
        "validation_run_id": record.get("validation_run_id"),
        "validated_at_utc": record.get("validated_at_utc"),
        "recorded_fingerprint": recorded_fingerprint,
        "current_fingerprint": current_fingerprint,
        "recorded_file_count": recorded_count,
        "current_file_count": current_file_count,
        "errors": errors,
        "human_approval_required": True,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", default="check", choices=["check"])
    parser.add_argument("--repo-root", type=Path, default=Path("."))
    parser.add_argument(
        "--record",
        type=Path,
        default=None,
        help="validation JSON to check (default: canonical LAST_VALIDATION.json)",
    )
    args = parser.parse_args(argv)
    root = args.repo_root.expanduser().resolve()
    record_path = args.record
    if record_path is None:
        record_path = root / DEFAULT_RECORD_REL
    elif not record_path.is_absolute():
        record_path = root / record_path
    record_path = record_path.resolve()

    try:
        runner = load_runner_module(root)
        record = read_record(record_path)
        current_fingerprint, current_count, current_errors = runner.compute_repository_fingerprint(root)
        verdict = evaluate_record(
            record,
            current_fingerprint=current_fingerprint,
            current_file_count=current_count,
            current_fingerprint_errors=current_errors,
            expected_fingerprint_schema=runner.FINGERPRINT_SCHEMA_VERSION,
        )
    except EvidenceError as exc:
        verdict = {
            "status": "FAIL",
            "reason": "validation-evidence-unavailable",
            "errors": [str(exc)],
            "human_approval_required": True,
        }

    print(json.dumps(verdict, indent=2, sort_keys=True))
    return 0 if verdict["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
