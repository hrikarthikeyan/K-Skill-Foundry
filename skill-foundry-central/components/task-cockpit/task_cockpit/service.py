from __future__ import annotations

import uuid
from copy import deepcopy
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from functools import wraps
from zoneinfo import ZoneInfo

from .models import Block, Candidate, Evidence, ExternalEvent, Task
from .notifications import notification_allowed, record_notification
from .outlook import GraphOutlookAdapter, LocalOutlookAdapter, OutlookAdapter, OutlookError, task_block_metadata
from .progress import check_progress, owner_progress_enabled
from .projects import validate_project_binding
from .scheduler import day_capacity, find_conflicts, propose_reflow, scheduled_minutes_for_task
from .signals import load_signal_file, move_signal
from .store import JsonStore


def _project_binding_from_payload(payload: dict[str, Any]) -> dict[str, str] | None:
    """Resolve project authority only at an explicit project mutation boundary."""
    project_id = str(payload.get("project_id", "")).strip()
    project = str(payload.get("project", "")).strip()
    project_root = payload.get("project_root", "")
    if not project_id:
        if project_root:
            raise ValueError("project_root requires immutable project_id")
        return None
    if not project_root:
        raise ValueError("project-linked mutation requires project_root for canonical binding")
    return validate_project_binding(
        project_root,
        project_id=project_id,
        project=project,
        work_item_id=str(payload.get("work_item_id", "")),
        source_ref=str(payload.get("source_ref", "")),
    )


def _atomic_mutation(method):
    @wraps(method)
    def wrapped(self, *args, **kwargs):
        with self.store.transaction():
            return method(self, *args, **kwargs)
    return wrapped


class TaskCockpitService:
    def __init__(
        self,
        store: JsonStore,
        timezone: str = "Europe/Berlin",
        owner_identity: str = "",
        current_identity: str = "",
        outlook_adapter: OutlookAdapter | None = None,
    ):
        self.store = store
        self.timezone = timezone
        self.owner_identity = owner_identity
        self.current_identity = current_identity
        self.outlook_adapter = outlook_adapter

    def outlook(self, state: dict[str, Any] | None = None) -> OutlookAdapter:
        state = state or self.store.load()
        if self.outlook_adapter is not None:
            return self.outlook_adapter
        mode = str(state.get("settings", {}).get("outlook_mode", "local"))
        return GraphOutlookAdapter() if mode == "graph" else LocalOutlookAdapter()

    def state(self) -> dict[str, Any]:
        state = self.store.load()
        for item in state.get("tasks", []):
            item["display_title"] = _display_title(item)
        for item in state.get("candidates", []):
            item["display_title"] = _display_title(item)
        state["derived"] = self._derived(state)
        return state

    @_atomic_mutation
    def add_task(self, payload: dict[str, Any]) -> dict[str, Any]:
        state = self.store.load()
        task = self._build_task(payload)
        if any(item.get("id") == task.id for item in state["tasks"]):
            raise ValueError(f"task id already exists: {task.id}")
        state["tasks"].append(task.to_dict())
        self.store.save(state)
        return task.to_dict()

    def _build_task(self, payload: dict[str, Any]) -> Task:
        binding = _project_binding_from_payload(payload)
        estimate = _positive_int(payload.get("estimate_minutes", 50), 50)
        task = Task(
            id=payload.get("id") or f"TASK-{uuid.uuid4().hex[:8].upper()}",
            title=str(payload.get("title", "")).strip(),
            project=binding["project"] if binding else str(payload.get("project", "")).strip(),
            project_id=binding["project_id"] if binding else str(payload.get("project_id", "")).strip(),
            work_item_id=binding["work_item_id"] if binding else str(payload.get("work_item_id", "")).strip(),
            project_root_ref=binding["project_root_ref"] if binding else str(payload.get("project_root_ref", "")).strip(),
            status=str(payload.get("status", "todo")),
            priority=str(payload.get("priority", "normal")),
            due_date=str(payload.get("due_date", "")),
            estimate_minutes=estimate,
            remaining_minutes=_positive_int(payload.get("remaining_minutes", estimate), estimate),
            finish_line=str(payload.get("finish_line", "")).strip(),
            source=str(payload.get("source", "manual")),
            source_ref=binding["source_ref"] if binding else str(payload.get("source_ref", "")),
            provenance_ref=str(payload.get("provenance_ref", "")),
            evidence=Evidence.from_dict(payload.get("evidence")),
        )
        task.validate()
        return task

    @_atomic_mutation
    def update_task(self, task_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        state = self.store.load()
        index = _find_index(state["tasks"], task_id)
        current = deepcopy(state["tasks"][index])
        binding_fields = {"project", "project_id", "work_item_id", "source_ref", "provenance_ref", "project_root", "project_root_ref"}
        if current.get("project_id") and binding_fields.intersection(payload):
            raise ValueError("project task identity and references are immutable after creation")
        if not current.get("project_id") and {"project", "project_id", "work_item_id", "project_root"}.intersection(payload):
            raise ValueError("project binding may only be established through a canonical project-bound create operation")
        allowed = {
            "title", "project", "project_id", "status", "priority", "due_date", "estimate_minutes",
            "remaining_minutes", "finish_line", "source", "source_ref", "provenance_ref", "evidence",
        }
        for key, value in payload.items():
            if key in allowed:
                current[key] = value
        current["updated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
        task = Task.from_dict(current)
        state["tasks"][index] = task.to_dict()
        self.store.save(state)
        return task.to_dict()

    # Candidate Inbox: source signals remain review items until owner acceptance.
    @_atomic_mutation
    def add_candidate(self, payload: dict[str, Any]) -> dict[str, Any]:
        state = self.store.load()
        candidate = self._build_candidate(payload)
        duplicate = self._find_candidate_by_source(state, candidate.source_identity)
        if duplicate:
            return {"candidate": duplicate, "duplicate": True}
        if any(item.get("id") == candidate.id for item in state["candidates"]):
            raise ValueError(f"candidate id already exists: {candidate.id}")
        state["candidates"].append(candidate.to_dict())
        self.store.save(state)
        return {"candidate": candidate.to_dict(), "duplicate": False}

    def _build_candidate(self, payload: dict[str, Any]) -> Candidate:
        binding = _project_binding_from_payload(payload)
        candidate = Candidate(
            id=str(payload.get("id") or f"CAND-{uuid.uuid4().hex[:8].upper()}"),
            title=str(payload.get("title", "")).strip(), candidate_type=str(payload.get("candidate_type", "task")),
            source_type=str(payload.get("source_type", "manual")), source_id=str(payload.get("source_id", "")),
            source_ref=binding["source_ref"] if binding else str(payload.get("source_ref", "")),
            captured_at=str(payload.get("captured_at") or datetime.now().astimezone().isoformat(timespec="seconds")),
            project=binding["project"] if binding else str(payload.get("project", "")),
            project_id=binding["project_id"] if binding else str(payload.get("project_id", "")),
            work_item_id=binding["work_item_id"] if binding else str(payload.get("work_item_id", "")),
            project_root_ref=binding["project_root_ref"] if binding else str(payload.get("project_root_ref", "")),
            suggested_due_date=str(payload.get("suggested_due_date", "")),
            suggested_priority=str(payload.get("suggested_priority", "normal")),
            suggested_effort_minutes=_positive_int(payload.get("suggested_effort_minutes", 0), 0),
            review_status=str(payload.get("review_status", "pending")),
            provenance_ref=str(payload.get("provenance_ref", "")), summary=str(payload.get("summary", "")),
            converted_task_id=str(payload.get("converted_task_id", "")),
        )
        candidate.validate()
        return candidate

    @staticmethod
    def _find_candidate_by_source(state: dict[str, Any], source_identity: str) -> dict[str, Any] | None:
        if not source_identity:
            return None
        for item in state.get("candidates", []):
            if Candidate.from_dict(item).source_identity == source_identity:
                return item
        return None

    @_atomic_mutation
    def reclassify_candidate(self, candidate_id: str, candidate_type: str) -> dict[str, Any]:
        state = self.store.load()
        index = _find_index(state["candidates"], candidate_id)
        candidate = Candidate.from_dict(state["candidates"][index])
        if candidate.review_status != "pending":
            raise ValueError("reviewed candidate cannot be reclassified")
        candidate.candidate_type = candidate_type
        candidate.validate()
        state["candidates"][index] = candidate.to_dict()
        self.store.save(state)
        return candidate.to_dict()

    @_atomic_mutation
    def ignore_candidate(self, candidate_id: str) -> dict[str, Any]:
        state = self.store.load()
        index = _find_index(state["candidates"], candidate_id)
        candidate = Candidate.from_dict(state["candidates"][index])
        if candidate.review_status == "accepted":
            raise ValueError("accepted candidate cannot be ignored")
        candidate.review_status = "ignored"
        state["candidates"][index] = candidate.to_dict()
        self.store.save(state)
        return candidate.to_dict()

    @_atomic_mutation
    def accept_candidate(self, candidate_id: str, overrides: dict[str, Any] | None = None) -> dict[str, Any]:
        overrides = overrides or {}
        state = self.store.load()
        index = _find_index(state["candidates"], candidate_id)
        candidate = Candidate.from_dict(state["candidates"][index])
        if candidate.review_status == "ignored":
            raise ValueError("ignored candidate cannot be accepted")
        if candidate.review_status == "accepted":
            return {"candidate": candidate.to_dict(), "task": _find_optional(state["tasks"], candidate.converted_task_id), "idempotent": True}
        task_dict: dict[str, Any] | None = None
        if candidate.candidate_type in {"task", "waiting"}:
            if candidate.project_id:
                _reject_project_semantic_overrides(overrides)
                supplied_root = str(overrides.get("project_root", "")).strip()
                if supplied_root and Path(supplied_root).expanduser().resolve() != Path(candidate.project_root_ref).resolve():
                    raise ValueError("project_root override does not match the candidate's canonical project root")
            effort = _positive_int(overrides.get("estimate_minutes", candidate.suggested_effort_minutes or 50), 50)
            task = self._build_task({
                "title": "" if candidate.project_id else overrides.get("title", candidate.title),
                "project": candidate.project if candidate.project_id else overrides.get("project", candidate.project),
                "project_id": candidate.project_id, "work_item_id": candidate.work_item_id,
                "status": "waiting" if candidate.candidate_type == "waiting" else "todo",
                "priority": overrides.get("priority", candidate.suggested_priority),
                "due_date": overrides.get("due_date", candidate.suggested_due_date),
                "estimate_minutes": effort, "remaining_minutes": effort,
                "finish_line": "" if candidate.project_id else overrides.get("finish_line", ""),
                "source": candidate.source_type,
                "source_ref": candidate.source_ref or candidate.source_id, "provenance_ref": candidate.provenance_ref,
                "evidence": {"kind": "none"} if candidate.project_id else overrides.get("evidence", {"kind": "none"}),
                "project_root": candidate.project_root_ref if candidate.project_id else "",
            })
            state["tasks"].append(task.to_dict())
            candidate.converted_task_id = task.id
            task_dict = task.to_dict()
        candidate.review_status = "accepted"
        state["candidates"][index] = candidate.to_dict()
        self.store.save(state)
        return {"candidate": candidate.to_dict(), "task": task_dict, "idempotent": False}

    @_atomic_mutation
    def associate_candidate_project(
        self,
        candidate_id: str,
        project_root: str | Path,
        work_item_id: str = "",
        source_ref: str = "",
    ) -> dict[str, Any]:
        state = self.store.load()
        index = _find_index(state["candidates"], candidate_id)
        candidate = Candidate.from_dict(state["candidates"][index])
        if candidate.review_status != "pending":
            raise ValueError("project association is only editable while candidate is pending")
        binding = validate_project_binding(
            project_root,
            work_item_id=work_item_id,
            source_ref=source_ref,
        )
        if not candidate.provenance_ref.strip() and candidate.source_ref.strip():
            candidate.provenance_ref = candidate.source_ref
        candidate.project_id, candidate.project = binding["project_id"], binding["project"]
        candidate.work_item_id = binding["work_item_id"]
        candidate.source_ref = binding["source_ref"]
        candidate.project_root_ref = binding["project_root_ref"]
        candidate.title = ""
        candidate.summary = ""
        candidate.validate()
        state["candidates"][index] = candidate.to_dict()
        self.store.save(state)
        return candidate.to_dict()

    @_atomic_mutation
    def ingest_signals(self, signals_dir: str | Path | None = None) -> dict[str, Any]:
        root = Path(signals_dir).expanduser().resolve() if signals_dir else self.store.path.parent / "Signals"
        root.mkdir(parents=True, exist_ok=True)
        processed_dir, rejected_dir = root / "Processed", root / "Rejected"
        created: list[dict[str, Any]] = []
        duplicates: list[str] = []
        rejected: list[dict[str, str]] = []
        for path in sorted(root.glob("*.json")):
            try:
                signal = load_signal_file(path)
                candidate = self._build_candidate(signal)
            except Exception as exc:
                target = move_signal(path, rejected_dir)
                target.with_suffix(target.suffix + ".reason.txt").write_text(
                    f"Rejected by Task Cockpit signal validation: {type(exc).__name__}: {exc}\n", encoding="utf-8"
                )
                rejected.append({"file": target.name, "reason": str(exc)})
                continue
            state = self.store.load()
            identity = candidate.source_identity
            existing = {Candidate.from_dict(item).source_identity for item in state.get("candidates", [])}
            processed = set(state.get("processed_signals", []))
            if identity in existing or identity in processed:
                duplicates.append(identity)
            else:
                state["candidates"].append(candidate.to_dict())
                created.append(candidate.to_dict())
            processed.add(identity)
            state["processed_signals"] = sorted(processed)
            self.store.save(state)
            move_signal(path, processed_dir)
        return {"created": created, "duplicates": duplicates, "rejected": rejected}

    def import_outlook_message(self, message_id: str) -> dict[str, Any]:
        state = self.store.load()
        self._require_outlook_mail_connection(state)
        message = self.outlook(state).get_message(message_id)
        if not message:
            raise OutlookError("Outlook message is unavailable through the approved connection")
        return self._add_outlook_candidate(message)

    def import_flagged_outlook(self, limit: int = 20) -> dict[str, Any]:
        state = self.store.load()
        self._require_outlook_mail_connection(state)
        candidates, created, duplicates = [], 0, 0
        for message in self.outlook(state).list_flagged_messages(limit):
            result = self._add_outlook_candidate(message)
            candidates.append(result["candidate"])
            created += int(not result["duplicate"])
            duplicates += int(result["duplicate"])
        return {"created": created, "duplicates": duplicates, "candidates": candidates}

    def _require_outlook_mail_connection(self, state: dict[str, Any]) -> None:
        if self.outlook_adapter is None and state.get("settings", {}).get("outlook_mode") != "graph":
            raise OutlookError("Outlook mail import requires an existing approved Graph connection")

    def _add_outlook_candidate(self, message: dict[str, Any]) -> dict[str, Any]:
        sender = (((message.get("from") or {}).get("emailAddress") or {}).get("name") or "")
        received = str(message.get("receivedDateTime", ""))
        summary = f"Email from {sender}" if sender else "Outlook email"
        if received:
            summary += f" received {received}"
        return self.add_candidate({
            "title": str(message.get("subject") or "Outlook email action"), "candidate_type": "task",
            "source_type": "outlook_email", "source_id": str(message.get("id", "")),
            "source_ref": str(message.get("webLink", "")),
            "captured_at": received or datetime.now().astimezone().isoformat(timespec="seconds"),
            "summary": summary, "provenance_ref": str(message.get("webLink", "")),
        })

    @_atomic_mutation
    def create_block(self, payload: dict[str, Any], publish: bool = True) -> dict[str, Any]:
        state = self.store.load()
        task = _find(state["tasks"], str(payload["task_id"]))
        block = Block(
            id=payload.get("id") or f"BLOCK-{uuid.uuid4().hex[:8].upper()}",
            task_id=task["id"],
            start=str(payload["start"]),
            end=str(payload["end"]),
            status="planned",
            locked=bool(payload.get("locked", False)),
        )
        block.validate()
        if any(item.get("id") == block.id for item in state["blocks"]):
            raise ValueError(f"block id already exists: {block.id}")
        replay = next((
            item for item in state["blocks"]
            if item.get("task_id") == block.task_id
            and item.get("start") == block.start
            and item.get("end") == block.end
            and item.get("status") == "planned"
        ), None)
        if replay is not None:
            return replay
        state["blocks"].append(block.to_dict())
        if task.get("status") == "inbox":
            task["status"] = "todo"
        self.store.save(state)
        if publish:
            try:
                block.outlook_event_id = self.outlook(state).create_task_block(_task_execution_view(task), block.to_dict())
            except OutlookError as exc:
                state["blocks"][-1]["note"] = f"Outlook create failed; local block retained: {exc}"
                self.store.save(state)
                raise
            state["blocks"][-1] = block.to_dict()
            self.store.save(state)
        return block.to_dict()

    @_atomic_mutation
    def update_block(self, block_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        state = self.store.load()
        index = _find_index(state["blocks"], block_id)
        current = deepcopy(state["blocks"][index])
        for key in ("start", "end", "locked"):
            if key in payload:
                current[key] = payload[key]
        block = Block.from_dict(current)
        task = _find(state["tasks"], block.task_id)
        state["blocks"][index] = block.to_dict()
        self.store.save(state)
        if block.outlook_event_id:
            try:
                self.outlook(state).update_task_block(block.outlook_event_id, _task_execution_view(task), block.to_dict())
            except OutlookError as exc:
                state["blocks"][index]["note"] = f"Remote Outlook update failed; local block retained: {exc}"
                self.store.save(state)
                raise
        return block.to_dict()

    @_atomic_mutation
    def release_block(self, block_id: str, reflow: bool = False) -> dict[str, Any]:
        state = self.store.load()
        index = _find_index(state["blocks"], block_id)
        block = state["blocks"][index]
        block["status"] = "released"
        state["blocks"][index] = block
        self.store.save(state)
        if block.get("outlook_event_id"):
            try:
                self.outlook(state).delete_event(block["outlook_event_id"])
            except OutlookError:
                # Preserve local work/task state even if remote cleanup fails.
                block["note"] = "Remote Outlook delete failed; verify calendar manually."
        state["blocks"][index] = block
        self.store.save(state)
        result: dict[str, Any] = {"block": block}
        if reflow:
            result["reflow"] = self.reflow(apply=False)
        return result

    @_atomic_mutation
    def complete_block(self, block_id: str, outcome: str, actual_minutes: int | None = None) -> dict[str, Any]:
        if outcome not in {"done", "partial", "blocked", "not_started"}:
            raise ValueError("invalid block outcome")
        state = self.store.load()
        block_index = _find_index(state["blocks"], block_id)
        block = state["blocks"][block_index]
        task_index = _find_index(state["tasks"], block["task_id"])
        task = state["tasks"][task_index]
        start, end = datetime.fromisoformat(block["start"]), datetime.fromisoformat(block["end"])
        planned = int((end - start).total_seconds() // 60)
        worked = max(0, min(actual_minutes if actual_minutes is not None else planned, planned))
        block["status"] = "completed"
        if outcome == "done":
            task["remaining_minutes"] = 0
            task["status"] = "done"
        elif outcome == "partial":
            task["remaining_minutes"] = max(0, int(task.get("remaining_minutes", 0)) - worked)
            task["status"] = "todo" if task["remaining_minutes"] else "done"
        elif outcome == "blocked":
            task["status"] = "waiting"
        elif outcome == "not_started":
            task["status"] = "todo"
        task["updated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
        state["blocks"][block_index] = block
        state["tasks"][task_index] = task
        self.store.save(state)
        return {"block": block, "task": task}

    @_atomic_mutation
    def add_external_event(self, payload: dict[str, Any]) -> dict[str, Any]:
        state = self.store.load()
        event = ExternalEvent(
            id=payload.get("id") or f"MEETING-{uuid.uuid4().hex[:8].upper()}",
            subject=str(payload.get("subject", "Meeting")),
            start=str(payload["start"]),
            end=str(payload["end"]),
            tentative=bool(payload.get("tentative", False)),
            source=str(payload.get("source", "outlook")),
        )
        event.validate()
        if any(item.get("id") == event.id for item in state["external_events"]):
            raise ValueError(f"external event id already exists: {event.id}")
        state["external_events"].append(event.to_dict())
        self.store.save(state)
        return event.to_dict()

    @_atomic_mutation
    def delete_external_event(self, event_id: str) -> dict[str, Any]:
        state = self.store.load()
        index = _find_index(state["external_events"], event_id)
        event = state["external_events"].pop(index)
        self.store.save(state)
        return event

    @_atomic_mutation
    def reflow(self, apply: bool = False, start_from: str | None = None) -> dict[str, Any]:
        state = self.store.load()
        tz = ZoneInfo(self.timezone)
        now = datetime.fromisoformat(start_from) if start_from else datetime.now(tz)
        tasks = [Task.from_dict(x) for x in state["tasks"]]
        blocks = [Block.from_dict(x) for x in state["blocks"]]
        events = [ExternalEvent.from_dict(x) for x in state["external_events"]]
        settings = state["settings"]
        result = propose_reflow(
            tasks,
            blocks,
            events,
            timezone=self.timezone,
            work_start=settings.get("work_start", "08:00"),
            work_end=settings.get("work_end", "18:00"),
            start_from=now,
            days=3,
        )
        if apply:
            created = []
            for proposal in result["proposals"]:
                created.append(self.create_block({
                    "task_id": proposal["task_id"],
                    "start": proposal["start"],
                    "end": proposal["end"],
                }, publish=True))
            result["created_blocks"] = created
        return result

    def progress_for_block(self, block_id: str, now: str | None = None) -> dict[str, Any]:
        state = self.store.load()
        block = _find(state["blocks"], block_id)
        task = _find(state["tasks"], block["task_id"])
        when = datetime.fromisoformat(now) if now else datetime.now().astimezone()
        return check_progress(
            task,
            block,
            state["settings"],
            self.outlook(state),
            self.owner_identity,
            self.current_identity,
            when,
        )

    @_atomic_mutation
    def progress_notification(self, block_id: str, now: str | None = None) -> dict[str, Any]:
        state = self.store.load()
        block = _find(state["blocks"], block_id)
        task = _find(state["tasks"], block["task_id"])
        when = datetime.fromisoformat(now) if now else datetime.now().astimezone()
        progress = check_progress(
            task, block, state["settings"], self.outlook(state),
            self.owner_identity, self.current_identity, when,
        )
        if progress.get("state") not in {"needs_attention", "at_risk"}:
            return {"notify": False, "progress": progress}
        key = f"{block_id}:{progress['state']}"
        cooldown = int(state.get("settings", {}).get("notification_cooldown_minutes", 30))
        if not notification_allowed(state, key, when, cooldown):
            return {"notify": False, "progress": progress, "reason": "cooldown"}
        record_notification(state, key, when)
        self.store.save(state)
        return {"notify": True, "progress": progress}

    def end_of_day(self, day_value: str | None = None) -> dict[str, Any]:
        state = self.store.load()
        tz = ZoneInfo(self.timezone)
        target_day = date.fromisoformat(day_value) if day_value else datetime.now(tz).date()
        unfinished = [task for task in state["tasks"] if task.get("status") not in {"done", "cancelled"} and int(task.get("remaining_minutes", 0)) > 0]
        next_day = target_day + timedelta(days=1)
        start = datetime.combine(next_day, _parse_time(state["settings"].get("work_start", "08:00")), tzinfo=tz)
        reflow = self.reflow(apply=False, start_from=start.isoformat(timespec="seconds"))
        return {
            "date": target_day.isoformat(),
            "unfinished_tasks": [{"id": task["id"], "title": _display_title(task), "remaining_minutes": task["remaining_minutes"]} for task in unfinished],
            "remaining_minutes": sum(int(task.get("remaining_minutes", 0)) for task in unfinished),
            "next_plan": reflow,
        }

    @_atomic_mutation
    def refresh_graph_calendar(self, start: str, end: str) -> dict[str, Any]:
        state = self.store.load()
        if state["settings"].get("outlook_mode") != "graph":
            return {"refreshed": False, "reason": "outlook_mode is local"}
        raw_events = self.outlook(state).list_events(start, end)
        events: list[dict[str, Any]] = []
        remote_blocks: dict[str, dict[str, Any]] = {}
        remote_blocks_by_local_id: dict[str, dict[str, Any]] = {}
        local_block_keys = {
            (str(block.get("task_id", "")), str(block.get("id", "")))
            for block in state["blocks"]
        }
        for raw in raw_events:
            metadata = task_block_metadata(raw)
            metadata_key = (str((metadata or {}).get("TASK_ID", "")), str((metadata or {}).get("BLOCK_ID", "")))
            if metadata and metadata_key in local_block_keys:
                remote_blocks[str(raw["id"])] = raw
                remote_blocks_by_local_id[metadata_key[1]] = raw
                continue
            if bool(raw.get("isCancelled", False)) or str(raw.get("showAs", "")).lower() == "free":
                continue
            status = ((raw.get("responseStatus") or {}).get("response") or "").lower()
            tentative = status in {"tentativelyaccepted", "notresponded"}
            events.append(ExternalEvent(
                id=str(raw["id"]),
                subject=str(raw.get("subject") or "Meeting"),
                start=_graph_datetime(raw.get("start") or {}, self.timezone),
                end=_graph_datetime(raw.get("end") or {}, self.timezone),
                tentative=tentative,
                source="outlook-graph",
            ).to_dict())
        moved = 0
        released = 0
        recovered = 0
        adapter = self.outlook(state)
        for block in state["blocks"]:
            event_id = str(block.get("outlook_event_id", ""))
            if block.get("status") != "planned":
                continue
            if not event_id:
                recovered_raw = remote_blocks_by_local_id.get(str(block.get("id", "")))
                if recovered_raw is None:
                    continue
                event_id = str(recovered_raw["id"])
                block["outlook_event_id"] = event_id
                recovered += 1
            raw = remote_blocks.get(event_id)
            if raw is None:
                raw = adapter.get_event(event_id)
            if raw is None or bool(raw.get("isCancelled", False)):
                block["status"] = "released"
                block["note"] = "Outlook block was deleted or cancelled; task retained."
                released += 1
                continue
            new_start = _graph_datetime(raw.get("start") or {}, self.timezone)
            new_end = _graph_datetime(raw.get("end") or {}, self.timezone)
            if block["start"] != new_start or block["end"] != new_end:
                block["start"] = new_start
                block["end"] = new_end
                moved += 1
        state["external_events"] = events
        self.store.save(state)
        return {"refreshed": True, "count": len(events), "moved_blocks": moved, "released_blocks": released, "recovered_blocks": recovered}

    def _derived(self, state: dict[str, Any]) -> dict[str, Any]:
        tasks = [Task.from_dict(x) for x in state["tasks"]]
        blocks = [Block.from_dict(x) for x in state["blocks"]]
        events = [ExternalEvent.from_dict(x) for x in state["external_events"]]
        conflicts = find_conflicts(blocks, events)
        now = datetime.now().astimezone()
        scheduled = {
            task.id: scheduled_minutes_for_task(task.id, blocks, now)
            for task in tasks
        }
        settings = state["settings"]
        capacity = day_capacity(
            now.date(), timezone=self.timezone,
            work_start=settings.get("work_start", "08:00"), work_end=settings.get("work_end", "18:00"),
            blocks=blocks, events=events,
        )
        active_remaining = sum(task.remaining_minutes for task in tasks if task.status not in {"done", "cancelled", "waiting"})
        capacity["active_remaining_minutes"] = active_remaining
        capacity["unscheduled_minutes"] = max(0, active_remaining - capacity["planned_task_minutes"])
        capacity["over_capacity_minutes"] = max(0, active_remaining - capacity["work_capacity_minutes"])
        return {
            "conflicts": conflicts,
            "scheduled_minutes": scheduled,
            "progress_watcher_available": owner_progress_enabled(
                state.get("settings", {}), self.owner_identity, self.current_identity
            ),
            "pending_candidate_count": sum(1 for item in state.get("candidates", []) if item.get("review_status") == "pending"),
            "today_capacity": capacity,
        }


def _positive_int(value: Any, default: int) -> int:
    try:
        value = int(value)
    except (TypeError, ValueError):
        return default
    return value if value >= 0 else default


def _display_title(item: dict[str, Any]) -> str:
    return str(item.get("title") or item.get("work_item_id") or item.get("id") or "Project work item")


def _task_execution_view(task: dict[str, Any]) -> dict[str, Any]:
    view = dict(task)
    view["title"] = _display_title(task)
    return view


def _reject_project_semantic_overrides(overrides: dict[str, Any]) -> None:
    evidence = overrides.get("evidence") or {}
    if str(overrides.get("title", "")).strip() or str(overrides.get("finish_line", "")).strip():
        raise ValueError("project-linked candidate accepts execution fields only")
    if isinstance(evidence, dict) and (
        str(evidence.get("kind", "none")) != "none"
        or str(evidence.get("value", "")).strip()
        or str(evidence.get("note", "")).strip()
    ):
        raise ValueError("project-linked candidate accepts execution fields only")


def _find(items: list[dict[str, Any]], item_id: str) -> dict[str, Any]:
    return items[_find_index(items, item_id)]


def _find_optional(items: list[dict[str, Any]], item_id: str) -> dict[str, Any] | None:
    if not item_id:
        return None
    for item in items:
        if item.get("id") == item_id:
            return item
    return None


def _find_index(items: list[dict[str, Any]], item_id: str) -> int:
    for index, item in enumerate(items):
        if item.get("id") == item_id:
            return index
    raise KeyError(f"item not found: {item_id}")


def _graph_datetime(value: dict[str, Any], timezone: str) -> str:
    raw = str(value.get("dateTime", ""))
    if raw.endswith("Z"):
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(ZoneInfo(timezone)).isoformat(timespec="seconds")
    parsed = datetime.fromisoformat(raw)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=ZoneInfo(timezone))
    return parsed.isoformat(timespec="seconds")


def _parse_time(value: str):
    from datetime import time
    hour, minute = [int(part) for part in value.split(":", 1)]
    return time(hour, minute)
