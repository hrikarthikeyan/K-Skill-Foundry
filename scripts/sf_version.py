#!/usr/bin/env python3
"""Read and validate the canonical SkillFoundry platform version manifest.

Stdlib only. The manifest is intentionally independent from onboarding deck
filenames so version checks never infer product state from file names or mtimes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

MANIFEST_REL = Path("skill-foundry-central/releases/skillfoundry.manifest.json")
SCHEMA_VERSION = 1
ALLOWED_STATUS = {"pilot", "preview", "supported", "deprecated"}
SEMVER = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


class VersionManifestError(RuntimeError):
    pass


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parent.parent


def manifest_path(repo_root: Path) -> Path:
    return repo_root.expanduser().resolve() / MANIFEST_REL


def _need_dict(value: Any, field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise VersionManifestError(f"{field} must be an object")
    return value


def _need_nonempty_str(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise VersionManifestError(f"{field} must be a non-empty string")
    return value.strip()


def validate_manifest(data: Any) -> dict[str, Any]:
    root = _need_dict(data, "manifest")
    if root.get("schema_version") != SCHEMA_VERSION:
        raise VersionManifestError(
            f"schema_version must be {SCHEMA_VERSION}; got {root.get('schema_version')!r}"
        )
    if root.get("product") != "SkillFoundry":
        raise VersionManifestError("product must be 'SkillFoundry'")
    if root.get("version_scheme") != "independent-semver":
        raise VersionManifestError("version_scheme must be 'independent-semver'")

    version = _need_nonempty_str(root.get("platform_version"), "platform_version")
    if not SEMVER.fullmatch(version):
        raise VersionManifestError(f"platform_version is not SemVer: {version!r}")

    release_id = _need_nonempty_str(root.get("release_id"), "release_id")
    if not SAFE_ID.fullmatch(release_id):
        raise VersionManifestError(f"release_id has unsafe characters: {release_id!r}")

    release_date = _need_nonempty_str(root.get("release_date"), "release_date")
    try:
        dt.date.fromisoformat(release_date)
    except ValueError as exc:
        raise VersionManifestError(f"release_date must be YYYY-MM-DD: {release_date!r}") from exc

    status = _need_nonempty_str(root.get("status"), "status")
    if status not in ALLOWED_STATUS:
        raise VersionManifestError(f"status must be one of {sorted(ALLOWED_STATUS)}")

    authority = _need_dict(root.get("authority"), "authority")
    _need_nonempty_str(authority.get("managed_by"), "authority.managed_by")
    canonical = _need_nonempty_str(authority.get("canonical_path"), "authority.canonical_path")
    if canonical != MANIFEST_REL.as_posix():
        raise VersionManifestError(
            f"authority.canonical_path must be {MANIFEST_REL.as_posix()!r}; got {canonical!r}"
        )

    contracts = _need_dict(root.get("compatibility_contracts"), "compatibility_contracts")
    for key in ("component_release_schema", "component_state_schema"):
        value = contracts.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise VersionManifestError(f"compatibility_contracts.{key} must be an integer >= 1")

    surfaces = root.get("documented_runtime_surfaces")
    if not isinstance(surfaces, list) or not surfaces:
        raise VersionManifestError("documented_runtime_surfaces must be a non-empty list")
    clean_surfaces: list[str] = []
    for index, item in enumerate(surfaces):
        text = _need_nonempty_str(item, f"documented_runtime_surfaces[{index}]")
        clean_surfaces.append(text)
    if len(clean_surfaces) != len(set(clean_surfaces)):
        raise VersionManifestError("documented_runtime_surfaces contains duplicates")

    notes = root.get("notes", [])
    if not isinstance(notes, list) or any(not isinstance(x, str) or not x.strip() for x in notes):
        raise VersionManifestError("notes must be a list of non-empty strings")
    return root


def load_manifest(repo_root: Path) -> dict[str, Any]:
    path = manifest_path(repo_root)
    if not path.is_file():
        raise VersionManifestError(f"canonical manifest missing: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise VersionManifestError(f"cannot read canonical manifest: {exc}") from exc
    return validate_manifest(data)


def summary(data: dict[str, Any]) -> str:
    return (
        f"SkillFoundry platform {data['platform_version']} | {data['status']} | "
        f"{data['release_id']} | {data['release_date']}"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("show", "check"), nargs="?", default="show")
    parser.add_argument("--repo-root", type=Path, default=None)
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = (args.repo_root or repo_root_from_script()).resolve()
    try:
        data = load_manifest(root)
    except VersionManifestError as exc:
        if args.json:
            print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        else:
            print(f"FAIL: {exc}", file=sys.stderr)
        return 2

    if args.json:
        out = {"status": "PASS", "manifest": data, "canonical_path": MANIFEST_REL.as_posix()}
        print(json.dumps(out, indent=2, sort_keys=True))
    elif args.command == "check":
        print(f"PASS: {summary(data)}")
    else:
        print(summary(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
