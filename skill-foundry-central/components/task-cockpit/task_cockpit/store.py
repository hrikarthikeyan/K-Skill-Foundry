from __future__ import annotations

import json
import os
import shutil
import tempfile
import threading
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from typing import Any

from .models import Block, Candidate, ExternalEvent, Task
from .projects import discover_project_roots, resolve_stored_project_binding


CURRENT_SCHEMA_VERSION = 3
DEFAULT_STATE = {
    "schema_version": CURRENT_SCHEMA_VERSION,
    "tasks": [],
    "blocks": [],
    "external_events": [],
    "candidates": [],
    "processed_signals": [],
    "notification_state": {},
    "settings": {
        "work_start": "08:00",
        "work_end": "18:00",
        "default_block_minutes": 50,
        "progress_warning_minutes": 10,
        "notification_cooldown_minutes": 30,
        "progress_watcher_enabled": False,
        "outlook_mode": "local",
    },
}


class JsonStore:
    """Small atomic JSON store. Customer/task data stays outside the platform repo."""

    def __init__(self, path: str | Path, project_search_roots: list[str | Path] | None = None):
        self.path = Path(path).expanduser().resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        configured = [Path(value).expanduser().resolve() for value in (project_search_roots or [])]
        environment_root = os.environ.get("SKILLFOUNDRY_WORK_ROOT", "").strip()
        if environment_root:
            configured.append(Path(environment_root).expanduser().resolve())
        configured.extend((self.path.parent, self.path.parent.parent))
        self.project_search_roots = list(dict.fromkeys(configured))
        self.last_backup_path: Path | None = None
        if not self.path.exists():
            self.save(deepcopy(DEFAULT_STATE))

    def load(self) -> dict[str, Any]:
        with self._lock:
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError) as exc:
                raise RuntimeError(f"cannot read task cockpit state: {exc}") from exc
            data = self._normalize_state(data)
            self._validate_state(data)
            return data

    def save(self, state: dict[str, Any]) -> None:
        with self._lock:
            state = self._normalize_state(state)
            self._validate_state(state)
            self._backup_if_schema_upgrade(state)
            payload = json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
            fd, temp_name = tempfile.mkstemp(prefix=self.path.name + ".", suffix=".tmp", dir=str(self.path.parent))
            try:
                with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                    handle.write(payload)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temp_name, self.path)
            finally:
                if os.path.exists(temp_name):
                    os.unlink(temp_name)

    @contextmanager
    def transaction(self):
        """Hold one lock across a complete service read-modify-write operation."""
        with self._lock:
            yield

    def _backup_if_schema_upgrade(self, new_state: dict[str, Any]) -> None:
        if not self.path.is_file():
            return
        try:
            existing = json.loads(self.path.read_text(encoding="utf-8"))
            existing_version = int(existing.get("schema_version", 0))
        except (OSError, json.JSONDecodeError, ValueError, TypeError):
            return
        new_version = int(new_state.get("schema_version", 0))
        if existing_version <= 0 or existing_version >= new_version:
            return
        stamp = datetime.now().astimezone().strftime("%Y%m%dT%H%M%S%z")
        backup = self.path.with_name(f"{self.path.stem}.pre-v{new_version}-{stamp}.bak{self.path.suffix}")
        shutil.copy2(self.path, backup)
        self.last_backup_path = backup

    def _normalize_state(self, state: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(state, dict):
            raise ValueError("state must be an object")
        data = deepcopy(state)
        version = int(data.get("schema_version", 0))
        if version in {1, 2}:
            if _legacy_state_requires_governed_migration(data):
                raise ValueError(
                    "legacy project-linked semantic state requires governed migration; original file preserved"
                )
            data["schema_version"] = CURRENT_SCHEMA_VERSION
            data.setdefault("candidates", [])
            data.setdefault("processed_signals", [])
            data.setdefault("notification_state", {})
            data.setdefault("settings", {}).setdefault("notification_cooldown_minutes", 30)
        elif version != CURRENT_SCHEMA_VERSION:
            raise ValueError("unsupported task cockpit state schema")
        for key, default in (("tasks", []), ("blocks", []), ("external_events", []), ("candidates", []), ("processed_signals", []), ("notification_state", {}), ("settings", {})):
            data.setdefault(key, default)
        for item in data.get("tasks", []):
            if isinstance(item, dict):
                item.setdefault("work_item_id", "")
        for item in data.get("candidates", []):
            if isinstance(item, dict):
                item.setdefault("work_item_id", "")
        project_records = [
            item
            for collection in ("tasks", "candidates")
            for item in data.get(collection, [])
            if isinstance(item, dict) and str(item.get("project_id", "")).strip()
        ]
        if project_records:
            discovered = discover_project_roots(self.project_search_roots)
            for item in project_records:
                binding = resolve_stored_project_binding(
                    project_root_ref=str(item.get("project_root_ref", "")),
                    project_id=str(item.get("project_id", "")),
                    project=str(item.get("project", "")),
                    work_item_id=str(item.get("work_item_id", "")),
                    source_ref=str(item.get("source_ref", "")),
                    discovered_roots=discovered,
                )
                item.update(binding)
        return data

    @staticmethod
    def _validate_state(state: dict[str, Any]) -> None:
        if int(state.get("schema_version", 0)) != CURRENT_SCHEMA_VERSION:
            raise ValueError("unsupported task cockpit state schema")
        task_records = state.get("tasks", [])
        _require_unique_ids(task_records, "task")
        for item in task_records:
            Task.from_dict(item)
        task_ids = {item["id"] for item in task_records}
        block_records = state.get("blocks", [])
        _require_unique_ids(block_records, "block")
        for item in block_records:
            block = Block.from_dict(item)
            if block.task_id not in task_ids:
                raise ValueError(f"block {block.id} references unknown task {block.task_id}")
        external_records = state.get("external_events", [])
        _require_unique_ids(external_records, "external event")
        for item in external_records:
            ExternalEvent.from_dict(item)
        candidate_ids: set[str] = set()
        for item in state.get("candidates", []):
            candidate = Candidate.from_dict(item)
            if candidate.id in candidate_ids:
                raise ValueError(f"duplicate candidate id: {candidate.id}")
            candidate_ids.add(candidate.id)
            if candidate.converted_task_id and candidate.converted_task_id not in task_ids:
                raise ValueError(f"candidate {candidate.id} references unknown task {candidate.converted_task_id}")
        processed = state.get("processed_signals", [])
        if not isinstance(processed, list) or any(not isinstance(x, str) for x in processed):
            raise ValueError("processed_signals must be a list of strings")
        if not isinstance(state.get("notification_state", {}), dict):
            raise ValueError("notification_state must be an object")
        if not isinstance(state.get("settings", {}), dict):
            raise ValueError("settings must be an object")


def _legacy_state_requires_governed_migration(state: dict[str, Any]) -> bool:
    semantic_fields = {
        "tasks": ("title", "finish_line", "evidence"),
        "candidates": ("title", "summary"),
    }
    for collection, fields in semantic_fields.items():
        for item in state.get(collection, []):
            if not isinstance(item, dict):
                continue
            project_id = str(item.get("project_id", "") or "").strip()
            project = str(item.get("project", "") or "").strip()
            if project and not project_id:
                return True
            if project_id and any(_legacy_field_has_content(field, item.get(field)) for field in fields):
                return True
    return False


def _require_unique_ids(items: list[dict[str, Any]], label: str) -> None:
    identifiers = [str(item.get("id", "")) for item in items if isinstance(item, dict)]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError(f"duplicate {label} id")


def _nonempty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict, tuple, set)):
        return bool(value)
    return True


def _legacy_field_has_content(field: str, value: Any) -> bool:
    if field != "evidence":
        return _nonempty(value)
    if value is None:
        return False
    if not isinstance(value, dict):
        return _nonempty(value)
    return (
        str(value.get("kind", "none")).strip() not in {"", "none"}
        or bool(str(value.get("value", "")).strip())
        or bool(str(value.get("note", "")).strip())
    )
