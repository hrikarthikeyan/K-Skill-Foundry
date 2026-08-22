#!/usr/bin/env python3
"""Safe component release projection into a SkillFoundry project workspace.

Stdlib only. The release bundle is a directory containing release.json and
payload/. Files are classified as either central-managed or project-owned.

Safety contract:
- hashes, not mtimes, determine content identity;
- project-owned files are never overwritten;
- central-managed files are updated only when they still equal the hash that
  SkillFoundry last installed (or already equal the incoming release);
- unmanaged pre-existing files are conflicts, not overwrite candidates;
- apply is blocked when any conflict exists;
- changed files and component state are backed up before writes;
- rollback restores exactly the backed-up targets;
- targets are constrained to the project root and .git is never writable;
- no deletion semantics in v1 (a release cannot silently drop an installed
  central-managed path).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
STATE_SCHEMA_VERSION = 1
OWNERSHIP = {"central-managed", "project-owned"}
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


class UpgradeError(RuntimeError):
    pass


@dataclass(frozen=True)
class ReleaseFile:
    source: str
    target: str
    ownership: str
    sha256: str


@dataclass(frozen=True)
class Release:
    bundle_root: Path
    release_id: str
    component_id: str
    version: str
    files: tuple[ReleaseFile, ...]


@dataclass(frozen=True)
class PlanItem:
    target: str
    ownership: str
    action: str
    current_sha256: str | None
    incoming_sha256: str
    previous_sha256: str | None
    reason: str

    @property
    def conflict(self) -> bool:
        return self.action.startswith("conflict-")

    @property
    def writes_content(self) -> bool:
        return self.action in {"create", "update", "seed-project-owned"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def _require_safe_id(value: Any, field: str) -> str:
    text = str(value or "").strip()
    if not SAFE_ID.fullmatch(text):
        raise UpgradeError(f"{field} must match {SAFE_ID.pattern}: {text!r}")
    return text


def _clean_relative_path(value: Any, field: str) -> str:
    text = str(value or "").replace("\\", "/").strip()
    if not text:
        raise UpgradeError(f"{field} is empty")
    p = Path(text)
    if p.is_absolute() or text.startswith("/"):
        raise UpgradeError(f"{field} must be relative: {text}")
    if any(part in {"", ".", ".."} for part in p.parts):
        raise UpgradeError(f"{field} contains an unsafe path segment: {text}")
    if p.parts[0] == ".git":
        raise UpgradeError(f"{field} may not target .git: {text}")
    return p.as_posix()


def _resolve_inside(root: Path, rel: str, *, existing_may_be_symlink: bool = False) -> Path:
    root = root.resolve()
    raw = root / rel
    # Existing symlinks are rejected at the trust boundary rather than followed.
    if raw.exists() and raw.is_symlink() and not existing_may_be_symlink:
        raise UpgradeError(f"Symlink target is not supported: {rel}")
    current = raw.parent
    while current != root:
        if current.exists() and current.is_symlink():
            raise UpgradeError(f"Symlink parent is not supported: {current}")
        if root not in current.parents and current != root:
            raise UpgradeError(f"Path escapes root: {rel}")
        current = current.parent
    try:
        raw.resolve(strict=False).relative_to(root)
    except ValueError as exc:
        raise UpgradeError(f"Path escapes root: {rel}") from exc
    return raw


def load_release(bundle_root: Path) -> Release:
    bundle_root = bundle_root.expanduser().resolve()
    manifest_path = bundle_root / "release.json"
    if not manifest_path.is_file():
        raise UpgradeError(f"Release manifest missing: {manifest_path}")
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise UpgradeError(f"Cannot read release manifest: {exc}") from exc
    if data.get("schema_version") != SCHEMA_VERSION:
        raise UpgradeError(
            f"Unsupported release schema_version {data.get('schema_version')!r}; expected {SCHEMA_VERSION}"
        )
    release_id = _require_safe_id(data.get("release_id"), "release_id")
    component_id = _require_safe_id(data.get("component_id"), "component_id")
    version = _require_safe_id(data.get("version"), "version")
    raw_files = data.get("files")
    if not isinstance(raw_files, list) or not raw_files:
        raise UpgradeError("release.json files must be a non-empty list")

    files: list[ReleaseFile] = []
    seen_targets: set[str] = set()
    for index, raw in enumerate(raw_files, start=1):
        if not isinstance(raw, dict):
            raise UpgradeError(f"files[{index}] must be an object")
        source = _clean_relative_path(raw.get("source"), f"files[{index}].source")
        target = _clean_relative_path(raw.get("target"), f"files[{index}].target")
        ownership = str(raw.get("ownership") or "").strip()
        digest = str(raw.get("sha256") or "").lower().strip()
        if ownership not in OWNERSHIP:
            raise UpgradeError(f"files[{index}].ownership must be one of {sorted(OWNERSHIP)}")
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise UpgradeError(f"files[{index}].sha256 is not a SHA-256 digest")
        if target in seen_targets:
            raise UpgradeError(f"Duplicate target in release: {target}")
        seen_targets.add(target)
        src_path = _resolve_inside(bundle_root, source)
        if not src_path.is_file() or src_path.is_symlink():
            raise UpgradeError(f"Release source missing or unsupported: {source}")
        actual = sha256_file(src_path)
        if actual != digest:
            raise UpgradeError(f"Release source hash mismatch for {source}: {actual} != {digest}")
        files.append(ReleaseFile(source=source, target=target, ownership=ownership, sha256=digest))
    return Release(bundle_root, release_id, component_id, version, tuple(files))


def state_path(project: Path, component_id: str) -> Path:
    return _resolve_inside(project.resolve(), f".skillfoundry/components/{component_id}.json")


def load_state(project: Path, component_id: str) -> dict[str, Any] | None:
    path = state_path(project, component_id)
    if not path.exists():
        return None
    if path.is_symlink() or not path.is_file():
        raise UpgradeError(f"Component state is not a regular file: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise UpgradeError(f"Cannot read component state {path}: {exc}") from exc
    if data.get("schema_version") != STATE_SCHEMA_VERSION:
        raise UpgradeError(f"Unsupported installed state schema for {component_id}")
    if data.get("component_id") != component_id:
        raise UpgradeError(f"Installed state component_id mismatch for {component_id}")
    if not isinstance(data.get("files"), dict):
        raise UpgradeError(f"Installed state files object missing for {component_id}")
    return data


def _previous_file_record(state: dict[str, Any] | None, target: str) -> dict[str, Any] | None:
    if not state:
        return None
    record = state.get("files", {}).get(target)
    return record if isinstance(record, dict) else None


def build_plan(release: Release, project: Path) -> tuple[list[PlanItem], dict[str, Any] | None]:
    project = project.expanduser().resolve()
    if not project.is_dir():
        raise UpgradeError(f"Project directory does not exist: {project}")
    state = load_state(project, release.component_id)
    incoming_targets = {item.target for item in release.files}

    if state:
        for target, old in state.get("files", {}).items():
            if not isinstance(old, dict):
                continue
            if old.get("ownership") == "central-managed" and target not in incoming_targets:
                raise UpgradeError(
                    "Release omits previously central-managed path %s. Deletion/orphan semantics are intentionally "
                    "unsupported in schema v1; publish a release that still declares the path." % target
                )

    plan: list[PlanItem] = []
    for item in release.files:
        target_path = _resolve_inside(project, item.target)
        previous = _previous_file_record(state, item.target)
        previous_sha = str(previous.get("installed_sha256")) if previous and previous.get("installed_sha256") else None
        if target_path.exists() and not target_path.is_file():
            plan.append(
                PlanItem(item.target, item.ownership, "conflict-non-file", None, item.sha256, previous_sha,
                         "Target exists but is not a regular file")
            )
            continue
        current_sha = sha256_file(target_path) if target_path.is_file() else None

        if item.ownership == "project-owned":
            if current_sha is None:
                plan.append(
                    PlanItem(item.target, item.ownership, "seed-project-owned", None, item.sha256, previous_sha,
                             "Project-owned seed is absent; create it once")
                )
            else:
                plan.append(
                    PlanItem(item.target, item.ownership, "preserve-project-owned", current_sha, item.sha256,
                             previous_sha, "Project-owned content is never overwritten")
                )
            continue

        if current_sha is None:
            plan.append(PlanItem(item.target, item.ownership, "create", None, item.sha256, previous_sha,
                                 "Central-managed target is absent"))
        elif current_sha == item.sha256:
            plan.append(PlanItem(item.target, item.ownership, "no-change", current_sha, item.sha256, previous_sha,
                                 "Target already equals incoming release"))
        elif previous_sha is None:
            plan.append(
                PlanItem(item.target, item.ownership, "conflict-unmanaged-existing", current_sha, item.sha256, None,
                         "Existing content was not installed by SkillFoundry and differs from incoming release")
            )
        elif current_sha == previous_sha:
            plan.append(PlanItem(item.target, item.ownership, "update", current_sha, item.sha256, previous_sha,
                                 "Target still equals the last SkillFoundry-installed hash"))
        else:
            plan.append(
                PlanItem(item.target, item.ownership, "conflict-project-modified", current_sha, item.sha256,
                         previous_sha, "Central-managed target was modified after installation")
            )
    return plan, state


def _new_state(release: Release, project: Path) -> dict[str, Any]:
    files: dict[str, Any] = {}
    for item in release.files:
        target = _resolve_inside(project, item.target)
        current = sha256_file(target) if target.is_file() else None
        files[item.target] = {
            "ownership": item.ownership,
            "installed_sha256": current,
            "release_sha256": item.sha256,
        }
    return {
        "schema_version": STATE_SCHEMA_VERSION,
        "component_id": release.component_id,
        "release_id": release.release_id,
        "version": release.version,
        "installed_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "files": files,
    }


def _atomic_copy(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.sf-", dir=str(target.parent))
    os.close(fd)
    temp = Path(temp_name)
    try:
        shutil.copy2(source, temp)
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)


def _atomic_json(data: dict[str, Any], target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.sf-", dir=str(target.parent))
    os.close(fd)
    temp = Path(temp_name)
    try:
        temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)


def _parent_dirs(project: Path, targets: list[Path]) -> list[Path]:
    project = project.resolve()
    result: set[Path] = set()
    for target in targets:
        current = target.parent
        while current != project:
            try:
                current.relative_to(project)
            except ValueError:
                break
            result.add(current)
            current = current.parent
    return sorted(result, key=lambda p: len(p.parts), reverse=True)


def make_backup(project: Path, component_id: str, targets: list[Path]) -> tuple[Path, dict[str, bool], dict[str, bool]]:
    project = project.resolve()
    dirs = _parent_dirs(project, targets)
    dir_existed = {d.relative_to(project).as_posix(): d.is_dir() for d in dirs}
    backup_base = _resolve_inside(project, ".sf-upgrade-backup")
    backup_base.mkdir(parents=True, exist_ok=True)
    root = backup_base / f"{component_id}-{utc_stamp()}"
    root.mkdir(parents=False, exist_ok=False)
    existed: dict[str, bool] = {}
    for target in targets:
        rel = target.relative_to(project).as_posix()
        existed[rel] = target.is_file()
        if target.is_file():
            backup_target = root / "files" / rel
            backup_target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, backup_target)
    (root / "backup.json").write_text(
        json.dumps({"schema_version": 1, "component_id": component_id, "existed": existed,
                    "directories_existed": dir_existed}, indent=2) + "\n",
        encoding="utf-8",
    )
    return root, existed, dir_existed


def rollback(project: Path, backup: Path) -> None:
    project = project.expanduser().resolve()
    raw_backup = backup.expanduser()
    if raw_backup.exists() and raw_backup.is_symlink():
        raise UpgradeError("Backup directory may not be a symlink")
    backup = raw_backup.resolve()
    backup_base = _resolve_inside(project, ".sf-upgrade-backup").resolve()
    try:
        backup.relative_to(backup_base)
    except ValueError as exc:
        raise UpgradeError("Backup must be inside project/.sf-upgrade-backup") from exc
    meta_path = backup / "backup.json"
    if not meta_path.is_file():
        raise UpgradeError(f"backup.json missing: {backup}")
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    existed = data.get("existed")
    dir_existed = data.get("directories_existed")
    if not isinstance(existed, dict) or not isinstance(dir_existed, dict):
        raise UpgradeError("Backup metadata is malformed")
    targets = [_resolve_inside(project, rel) for rel in existed]
    for target in targets:
        rel = target.relative_to(project).as_posix()
        src = backup / "files" / rel
        if existed.get(rel):
            if not src.is_file():
                raise UpgradeError(f"Backup payload missing: {src}")
            _atomic_copy(src, target)
        else:
            if target.is_symlink():
                raise UpgradeError(f"Refusing to remove symlink during rollback: {rel}")
            target.unlink(missing_ok=True)
    for path in _parent_dirs(project, targets):
        rel = path.relative_to(project).as_posix()
        try:
            if not dir_existed.get(rel, False) and path.is_dir() and not any(path.iterdir()):
                path.rmdir()
        except OSError:
            pass
    print(f"ROLLBACK: PASS -- restored {len(targets)} target(s) from {backup}")


def apply_release(release: Release, project: Path, *, dry_run: bool) -> tuple[list[PlanItem], Path | None]:
    project = project.expanduser().resolve()
    plan, _state = build_plan(release, project)
    conflicts = [item for item in plan if item.conflict]
    if conflicts:
        raise UpgradeError("Apply blocked: %d conflict(s). Run plan and resolve them first." % len(conflicts))
    if dry_run:
        return plan, None

    state_file = state_path(project, release.component_id)
    write_items = [item for item in plan if item.writes_content]
    targets = [_resolve_inside(project, item.target) for item in write_items]
    # State is always backed up/written so adoption/no-change installs become
    # provenance-aware for the next release.
    targets.append(state_file)
    backup, _existed, _dirs = make_backup(project, release.component_id, targets)
    try:
        release_by_target = {item.target: item for item in release.files}
        for planned in write_items:
            rel = release_by_target[planned.target]
            source = _resolve_inside(release.bundle_root, rel.source)
            target = _resolve_inside(project, rel.target)
            _atomic_copy(source, target)
        _atomic_json(_new_state(release, project), state_file)
    except Exception:
        rollback(project, backup)
        raise
    return plan, backup


def plan_record(release: Release, plan: list[PlanItem]) -> dict[str, Any]:
    return {
        "release_id": release.release_id,
        "component_id": release.component_id,
        "version": release.version,
        "conflicts": sum(1 for item in plan if item.conflict),
        "changes": sum(1 for item in plan if item.writes_content),
        "items": [item.__dict__ for item in plan],
    }


def print_plan(release: Release, plan: list[PlanItem], *, as_json: bool) -> None:
    record = plan_record(release, plan)
    if as_json:
        print(json.dumps(record, indent=2, ensure_ascii=False))
        return
    print(f"SkillFoundry upgrade plan: {release.component_id} {release.version} ({release.release_id})")
    for item in plan:
        print(f" - {item.action:28} {item.target} [{item.ownership}] -- {item.reason}")
    print(f"SUMMARY: changes={record['changes']} conflicts={record['conflicts']} total={len(plan)}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SkillFoundry safe project component upgrade")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "apply"):
        p = sub.add_parser(name)
        p.add_argument("--bundle", required=True, type=Path)
        p.add_argument("--project", required=True, type=Path)
        p.add_argument("--json", action="store_true")
        if name == "apply":
            p.add_argument("--dry-run", action="store_true", help="Plan only; never write")
    rb = sub.add_parser("rollback")
    rb.add_argument("--project", required=True, type=Path)
    rb.add_argument("--backup", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "rollback":
            rollback(args.project, args.backup)
            return 0
        release = load_release(args.bundle)
        if args.command == "plan":
            plan, _ = build_plan(release, args.project)
            print_plan(release, plan, as_json=args.json)
            return 1 if any(item.conflict for item in plan) else 0
        plan, backup = apply_release(release, args.project, dry_run=args.dry_run)
        print_plan(release, plan, as_json=args.json)
        if args.dry_run:
            print("DRY-RUN: PASS -- no files written")
        else:
            print(f"APPLY: PASS -- backup={backup}")
        return 0
    except (UpgradeError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
