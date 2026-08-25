from __future__ import annotations

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any


MAX_SIGNAL_BYTES = 64 * 1024
SIGNAL_SCHEMA_VERSION = 1
VALID_CANDIDATE_TYPES = {"task", "topic", "waiting", "decision", "fyi"}


def validate_signal(data: dict[str, Any]) -> dict[str, Any]:
    if int(data.get("schema_version", 0)) != SIGNAL_SCHEMA_VERSION:
        raise ValueError("unsupported signal schema")
    source_type = str(data.get("source_type", "")).strip()
    source_id = str(data.get("source_id", "")).strip()
    raw_title = str(data.get("title", "")).strip()
    summary = str(data.get("summary", "")).strip()
    title = raw_title or summary
    candidate_type = str(data.get("candidate_type", "task"))
    if not source_type or len(source_type) > 80:
        raise ValueError("signal source_type is required")
    if not source_id or len(source_id) > 512:
        raise ValueError("signal source_id is required")
    if candidate_type not in VALID_CANDIDATE_TYPES:
        raise ValueError("signal candidate_type is invalid")
    captured_at = str(data.get("captured_at", "")).strip()
    if captured_at:
        try:
            datetime.fromisoformat(captured_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("signal captured_at must be ISO-8601") from exc
    else:
        captured_at = datetime.now().astimezone().isoformat(timespec="seconds")
    project_id = str(data.get("project_id", ""))[:256]
    project = str(data.get("project", ""))[:240]
    project_root = str(data.get("project_root", ""))[:4000]
    work_item_id = str(data.get("work_item_id", ""))[:512]
    source_ref = str(data.get("source_ref", data.get("source_url", "")))[:4000]
    provenance_ref = str(data.get("provenance_ref", ""))[:4000]
    if project_id:
        if not project_id.startswith("sfp-"):
            raise ValueError("signal project_id must use the sfp-<uuid> format")
        try:
            parsed = uuid.UUID(project_id[4:])
        except ValueError as exc:
            raise ValueError("signal project_id must use the sfp-<uuid> format") from exc
        if project_id != f"sfp-{parsed}":
            raise ValueError("signal project_id must use canonical lowercase UUID form")
        if not project_root.strip():
            raise ValueError("project-linked signal requires project_root for canonical binding")
        if not (work_item_id.strip() and source_ref.strip()):
            raise ValueError("project-linked signal requires work_item_id and an approved work-record source_ref")
        if raw_title or summary:
            raise ValueError("project-linked signal must be reference-only")
    elif project or project_root:
        raise ValueError("signal project label requires immutable project_id")
    elif work_item_id:
        raise ValueError("signal work_item_id requires immutable project_id")
    elif not title or len(title) > 500:
        raise ValueError("signal title is required")
    return {
        "schema_version": SIGNAL_SCHEMA_VERSION, "source_type": source_type, "source_id": source_id,
        "source_ref": source_ref, "captured_at": captured_at, "project_id": project_id, "project": project,
        "work_item_id": work_item_id, "title": title, "summary": summary[:4000], "candidate_type": candidate_type,
        "provenance_ref": provenance_ref, "project_root": project_root,
    }


def load_signal_file(path: str | Path) -> dict[str, Any]:
    signal_path = Path(path)
    if signal_path.is_symlink():
        raise ValueError("signal symlinks are not accepted")
    if signal_path.stat().st_size > MAX_SIGNAL_BYTES:
        raise ValueError("signal file is too large")
    try:
        data = json.loads(signal_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid signal JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("signal must be a JSON object")
    return validate_signal(data)


def signal_identity(signal: dict[str, Any]) -> str:
    scope = f"project:{signal['project_id']}" if signal.get("project_id") else "personal"
    return f"{scope}:{signal['source_type']}:{signal['source_id']}"


def move_signal(path: Path, target_dir: Path) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / path.name
    if target.exists():
        counter = 2
        while (target_dir / f"{path.stem}-{counter}{path.suffix}").exists():
            counter += 1
        target = target_dir / f"{path.stem}-{counter}{path.suffix}"
    os.replace(path, target)
    return target
