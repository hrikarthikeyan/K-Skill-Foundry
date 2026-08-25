from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any
import uuid


VALID_TASK_STATUS = {"inbox", "todo", "doing", "waiting", "done", "cancelled"}
VALID_BLOCK_STATUS = {"planned", "completed", "released"}
VALID_PRIORITY = {"low", "normal", "high", "critical"}
VALID_EVIDENCE_KIND = {"none", "file", "sent_email"}
VALID_CANDIDATE_TYPE = {"task", "topic", "waiting", "decision", "fyi"}
VALID_REVIEW_STATUS = {"pending", "accepted", "ignored"}


def _validate_project_id(value: str) -> None:
    if not value:
        return
    if not value.startswith("sfp-"):
        raise ValueError("project_id must use the sfp-<uuid> format")
    try:
        parsed = uuid.UUID(value[4:])
    except ValueError as exc:
        raise ValueError("project_id must use the sfp-<uuid> format") from exc
    if value != f"sfp-{parsed}":
        raise ValueError("project_id must use canonical lowercase UUID form")


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


@dataclass
class Evidence:
    kind: str = "none"
    value: str = ""
    note: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "Evidence":
        data = data or {}
        kind = str(data.get("kind", "none"))
        if kind not in VALID_EVIDENCE_KIND:
            kind = "none"
        return cls(kind=kind, value=str(data.get("value", "")), note=str(data.get("note", "")))


@dataclass
class Task:
    id: str
    title: str
    project: str = ""
    project_id: str = ""
    work_item_id: str = ""
    project_root_ref: str = ""
    status: str = "todo"
    priority: str = "normal"
    due_date: str = ""
    estimate_minutes: int = 50
    remaining_minutes: int = 50
    finish_line: str = ""
    source: str = "manual"
    source_ref: str = ""
    provenance_ref: str = ""
    evidence: Evidence = field(default_factory=Evidence)
    created_at: str = field(default_factory=_now_iso)
    updated_at: str = field(default_factory=_now_iso)

    def validate(self) -> None:
        if not self.id.strip():
            raise ValueError("task id is required")
        if self.project and not self.project_id:
            raise ValueError("project label requires immutable project_id")
        if self.project_id:
            _validate_project_id(self.project_id)
            if not self.project_root_ref.strip():
                raise ValueError("project-linked task requires canonical project_root_ref")
            if not (self.work_item_id.strip() or self.source_ref.strip() or self.provenance_ref.strip()):
                raise ValueError("project-linked task requires a stable work/source reference")
            if self.title.strip() or self.finish_line.strip() or _evidence_has_content(self.evidence):
                raise ValueError("project-linked task state must be reference/execution-only")
        elif self.work_item_id.strip():
            raise ValueError("work_item_id requires immutable project_id")
        elif self.project_root_ref.strip():
            raise ValueError("project_root_ref requires immutable project_id")
        elif not self.title.strip():
            raise ValueError("personal task title is required")
        if self.status not in VALID_TASK_STATUS:
            raise ValueError(f"invalid task status: {self.status}")
        if self.priority not in VALID_PRIORITY:
            raise ValueError(f"invalid priority: {self.priority}")
        if self.estimate_minutes < 0 or self.remaining_minutes < 0:
            raise ValueError("task minutes cannot be negative")
        if self.evidence.kind not in VALID_EVIDENCE_KIND:
            raise ValueError(f"invalid evidence kind: {self.evidence.kind}")

    @property
    def display_title(self) -> str:
        return self.title.strip() or self.work_item_id.strip() or self.id

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        task = cls(
            id=str(data["id"]),
            title=str(data.get("title", "")),
            project=str(data.get("project", "")),
            project_id=str(data.get("project_id", "")),
            work_item_id=str(data.get("work_item_id", "")),
            project_root_ref=str(data.get("project_root_ref", "")),
            status=str(data.get("status", "todo")),
            priority=str(data.get("priority", "normal")),
            due_date=str(data.get("due_date", "")),
            estimate_minutes=int(data.get("estimate_minutes", 50)),
            remaining_minutes=int(data.get("remaining_minutes", data.get("estimate_minutes", 50))),
            finish_line=str(data.get("finish_line", "")),
            source=str(data.get("source", "manual")),
            source_ref=str(data.get("source_ref", "")),
            provenance_ref=str(data.get("provenance_ref", "")),
            evidence=Evidence.from_dict(data.get("evidence")),
            created_at=str(data.get("created_at", _now_iso())),
            updated_at=str(data.get("updated_at", _now_iso())),
        )
        task.validate()
        return task


@dataclass
class Candidate:
    id: str
    title: str
    candidate_type: str = "task"
    source_type: str = "manual"
    source_id: str = ""
    source_ref: str = ""
    captured_at: str = field(default_factory=_now_iso)
    project: str = ""
    project_id: str = ""
    work_item_id: str = ""
    project_root_ref: str = ""
    suggested_due_date: str = ""
    suggested_priority: str = "normal"
    suggested_effort_minutes: int = 0
    review_status: str = "pending"
    provenance_ref: str = ""
    summary: str = ""
    converted_task_id: str = ""

    def validate(self) -> None:
        if not self.id.strip():
            raise ValueError("candidate id is required")
        if self.project and not self.project_id:
            raise ValueError("candidate project label requires immutable project_id")
        if self.project_id:
            _validate_project_id(self.project_id)
            if not self.project_root_ref.strip():
                raise ValueError("project-linked candidate requires canonical project_root_ref")
            if not (self.work_item_id.strip() or self.source_ref.strip() or self.provenance_ref.strip()):
                raise ValueError("project-linked candidate requires a stable work/source reference")
            if self.title.strip() or self.summary.strip():
                raise ValueError("project-linked candidate state must be reference-only")
        elif self.work_item_id.strip():
            raise ValueError("candidate work_item_id requires immutable project_id")
        elif self.project_root_ref.strip():
            raise ValueError("candidate project_root_ref requires immutable project_id")
        elif not self.title.strip():
            raise ValueError("personal candidate title is required")
        if self.candidate_type not in VALID_CANDIDATE_TYPE:
            raise ValueError(f"invalid candidate type: {self.candidate_type}")
        if self.review_status not in VALID_REVIEW_STATUS:
            raise ValueError(f"invalid review status: {self.review_status}")
        if self.suggested_priority not in VALID_PRIORITY:
            raise ValueError(f"invalid suggested priority: {self.suggested_priority}")
        if self.suggested_effort_minutes < 0:
            raise ValueError("candidate effort cannot be negative")
        if len(self.source_type) > 80 or len(self.source_id) > 512:
            raise ValueError("candidate source identity exceeds supported size")
        if len(self.project) > 240 or len(self.project_id) > 256:
            raise ValueError("candidate project identity exceeds supported size")
        if len(self.project_root_ref) > 4000:
            raise ValueError("candidate project root reference exceeds supported size")
        if len(self.provenance_ref) > 4000 or len(self.suggested_due_date) > 32:
            raise ValueError("candidate provenance/due date exceeds supported size")
        if len(self.title) > 500 or len(self.summary) > 4000 or len(self.source_ref) > 4000:
            raise ValueError("candidate text exceeds supported size")
        try:
            datetime.fromisoformat(self.captured_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("candidate captured_at must be ISO-8601") from exc

    @property
    def source_identity(self) -> str:
        if not self.source_id.strip():
            return ""
        scope = f"project:{self.project_id}" if self.project_id else "personal"
        return f"{scope}:{self.source_type}:{self.source_id.strip()}"

    @property
    def display_title(self) -> str:
        return self.title.strip() or self.work_item_id.strip() or self.id

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Candidate":
        candidate = cls(
            id=str(data["id"]), title=str(data.get("title", "")),
            candidate_type=str(data.get("candidate_type", "task")),
            source_type=str(data.get("source_type", "manual")), source_id=str(data.get("source_id", "")),
            source_ref=str(data.get("source_ref", "")), captured_at=str(data.get("captured_at", _now_iso())),
            project=str(data.get("project", "")), project_id=str(data.get("project_id", "")),
            work_item_id=str(data.get("work_item_id", "")),
            project_root_ref=str(data.get("project_root_ref", "")),
            suggested_due_date=str(data.get("suggested_due_date", "")),
            suggested_priority=str(data.get("suggested_priority", "normal")),
            suggested_effort_minutes=int(data.get("suggested_effort_minutes", 0) or 0),
            review_status=str(data.get("review_status", "pending")),
            provenance_ref=str(data.get("provenance_ref", "")), summary=str(data.get("summary", "")),
            converted_task_id=str(data.get("converted_task_id", "")),
        )
        candidate.validate()
        return candidate


def _evidence_has_content(evidence: Evidence) -> bool:
    return evidence.kind != "none" or bool(evidence.value.strip()) or bool(evidence.note.strip())


@dataclass
class Block:
    id: str
    task_id: str
    start: str
    end: str
    status: str = "planned"
    outlook_event_id: str = ""
    locked: bool = False
    note: str = ""

    def validate(self) -> None:
        if self.status not in VALID_BLOCK_STATUS:
            raise ValueError(f"invalid block status: {self.status}")
        start = datetime.fromisoformat(self.start)
        end = datetime.fromisoformat(self.end)
        if end <= start:
            raise ValueError("block end must be after start")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Block":
        block = cls(
            id=str(data["id"]),
            task_id=str(data["task_id"]),
            start=str(data["start"]),
            end=str(data["end"]),
            status=str(data.get("status", "planned")),
            outlook_event_id=str(data.get("outlook_event_id", "")),
            locked=bool(data.get("locked", False)),
            note=str(data.get("note", "")),
        )
        block.validate()
        return block


@dataclass
class ExternalEvent:
    id: str
    subject: str
    start: str
    end: str
    tentative: bool = False
    source: str = "outlook"

    def validate(self) -> None:
        if datetime.fromisoformat(self.end) <= datetime.fromisoformat(self.start):
            raise ValueError("event end must be after start")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ExternalEvent":
        event = cls(
            id=str(data["id"]),
            subject=str(data.get("subject", "Meeting")),
            start=str(data["start"]),
            end=str(data["end"]),
            tentative=bool(data.get("tentative", False)),
            source=str(data.get("source", "outlook")),
        )
        event.validate()
        return event
