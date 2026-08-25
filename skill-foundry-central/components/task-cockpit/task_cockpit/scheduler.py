from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Iterable
from zoneinfo import ZoneInfo

from .models import Block, ExternalEvent, Task


PRIORITY_RANK = {"critical": 0, "high": 1, "normal": 2, "low": 3}


@dataclass(frozen=True)
class Slot:
    start: datetime
    end: datetime

    @property
    def minutes(self) -> int:
        return int((self.end - self.start).total_seconds() // 60)


def overlaps(start_a: datetime, end_a: datetime, start_b: datetime, end_b: datetime) -> bool:
    return start_a < end_b and start_b < end_a


def parse_hhmm(value: str) -> time:
    hour, minute = [int(part) for part in value.split(":", 1)]
    return time(hour=hour, minute=minute)


def _dt(value: str) -> datetime:
    return datetime.fromisoformat(value)


def scheduled_minutes_for_task(task_id: str, blocks: Iterable[Block], from_time: datetime | None = None) -> int:
    total = 0
    for block in blocks:
        if block.task_id != task_id or block.status != "planned":
            continue
        start, end = _dt(block.start), _dt(block.end)
        if from_time and end <= from_time:
            continue
        if from_time and start < from_time < end:
            start = from_time
        total += max(0, int((end - start).total_seconds() // 60))
    return total


def find_conflicts(blocks: Iterable[Block], events: Iterable[ExternalEvent]) -> list[dict]:
    result: list[dict] = []
    for event in events:
        if event.tentative:
            continue
        es, ee = _dt(event.start), _dt(event.end)
        for block in blocks:
            if block.status != "planned":
                continue
            bs, be = _dt(block.start), _dt(block.end)
            if overlaps(bs, be, es, ee):
                overlap_start = max(bs, es)
                overlap_end = min(be, ee)
                result.append({
                    "block_id": block.id,
                    "task_id": block.task_id,
                    "event_id": event.id,
                    "event_subject": event.subject,
                    "overlap_minutes": int((overlap_end - overlap_start).total_seconds() // 60),
                })
    return result


def free_slots(
    target_day: date,
    timezone: str,
    work_start: str,
    work_end: str,
    blocks: Iterable[Block],
    events: Iterable[ExternalEvent],
    from_time: datetime | None = None,
) -> list[Slot]:
    tz = ZoneInfo(timezone)
    start = datetime.combine(target_day, parse_hhmm(work_start), tzinfo=tz)
    end = datetime.combine(target_day, parse_hhmm(work_end), tzinfo=tz)
    if from_time:
        local_from = from_time.astimezone(tz)
        if local_from.date() == target_day:
            start = max(start, local_from)
    if start >= end:
        return []

    busy: list[tuple[datetime, datetime]] = []
    for block in blocks:
        if block.status != "planned":
            continue
        bs, be = _dt(block.start).astimezone(tz), _dt(block.end).astimezone(tz)
        if bs.date() == target_day or be.date() == target_day:
            busy.append((max(bs, start), min(be, end)))
    for event in events:
        if event.tentative:
            continue
        es, ee = _dt(event.start).astimezone(tz), _dt(event.end).astimezone(tz)
        if es.date() == target_day or ee.date() == target_day:
            busy.append((max(es, start), min(ee, end)))

    busy = [(s, e) for s, e in busy if e > s]
    busy.sort()
    merged: list[tuple[datetime, datetime]] = []
    for s, e in busy:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))

    slots: list[Slot] = []
    cursor = start
    for s, e in merged:
        if s > cursor:
            slots.append(Slot(cursor, s))
        cursor = max(cursor, e)
    if cursor < end:
        slots.append(Slot(cursor, end))
    return slots


def task_sort_key(task: Task, today: date) -> tuple:
    if task.due_date:
        try:
            due = date.fromisoformat(task.due_date)
            due_days = (due - today).days
        except ValueError:
            due_days = 9999
    else:
        due_days = 9999
    return (due_days, PRIORITY_RANK.get(task.priority, 2), task.created_at, task.id)


def propose_reflow(
    tasks: list[Task],
    blocks: list[Block],
    events: list[ExternalEvent],
    *,
    timezone: str,
    work_start: str,
    work_end: str,
    start_from: datetime,
    days: int = 3,
    max_chunk_minutes: int = 60,
    min_chunk_minutes: int = 25,
) -> dict:
    """Transparent first-fit planner: deadline, priority, then created order."""
    tz = ZoneInfo(timezone)
    start_from = start_from.astimezone(tz)
    task_map = {task.id: task for task in tasks}
    candidates: list[tuple[Task, int]] = []
    for task in tasks:
        if task.status in {"done", "cancelled", "waiting"} or task.remaining_minutes <= 0:
            continue
        already_future = scheduled_minutes_for_task(task.id, blocks, start_from)
        missing = max(0, task.remaining_minutes - already_future)
        if missing:
            candidates.append((task, missing))
    candidates.sort(key=lambda item: task_sort_key(item[0], start_from.date()))

    planned_busy = list(blocks)
    proposals: list[dict] = []
    unscheduled: list[dict] = []

    for task, missing in candidates:
        remaining = missing
        for day_offset in range(days):
            day = start_from.date() + timedelta(days=day_offset)
            day_from = start_from if day_offset == 0 else None
            slots = free_slots(day, timezone, work_start, work_end, planned_busy, events, from_time=day_from)
            for slot in slots:
                if remaining <= 0:
                    break
                available = slot.minutes
                if available < min_chunk_minutes:
                    continue
                chunk = min(remaining, max_chunk_minutes, available)
                if remaining > max_chunk_minutes and chunk < min_chunk_minutes:
                    continue
                start = slot.start
                end = start + timedelta(minutes=chunk)
                block_id = f"proposal-{task.id}-{len(proposals)+1}"
                proposal = {
                    "id": block_id,
                    "task_id": task.id,
                    "task_title": task.display_title,
                    "start": start.isoformat(timespec="seconds"),
                    "end": end.isoformat(timespec="seconds"),
                    "minutes": chunk,
                    "reason": _reason(task, start_from.date()),
                }
                proposals.append(proposal)
                planned_busy.append(Block(id=block_id, task_id=task.id, start=proposal["start"], end=proposal["end"]))
                remaining -= chunk
            if remaining <= 0:
                break
        if remaining > 0:
            unscheduled.append({"task_id": task.id, "task_title": task.display_title, "minutes": remaining})

    return {
        "proposals": proposals,
        "unscheduled": unscheduled,
        "fit": len(unscheduled) == 0,
    }


def _reason(task: Task, today: date) -> str:
    if task.due_date:
        try:
            due = date.fromisoformat(task.due_date)
            if due <= today:
                return "due today / overdue"
            if (due - today).days == 1:
                return "due tomorrow"
        except ValueError:
            pass
    if task.priority in {"critical", "high"}:
        return f"{task.priority} priority"
    return "next available slot"


def day_capacity(
    target_day: date,
    *,
    timezone: str,
    work_start: str,
    work_end: str,
    blocks: Iterable[Block],
    events: Iterable[ExternalEvent],
) -> dict:
    """Report daily capacity; tentative events remain visible but non-destructive."""
    tz = ZoneInfo(timezone)
    day_start = datetime.combine(target_day, parse_hhmm(work_start), tzinfo=tz)
    day_end = datetime.combine(target_day, parse_hhmm(work_end), tzinfo=tz)
    total_minutes = max(0, int((day_end - day_start).total_seconds() // 60))
    meeting_ranges: list[tuple[datetime, datetime]] = []
    for event in events:
        if event.tentative:
            continue
        start, end = _dt(event.start).astimezone(tz), _dt(event.end).astimezone(tz)
        clipped = (max(day_start, start), min(day_end, end))
        if clipped[1] > clipped[0]:
            meeting_ranges.append(clipped)
    meeting_ranges.sort()
    merged: list[tuple[datetime, datetime]] = []
    for start, end in meeting_ranges:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    meeting_minutes = sum(int((end - start).total_seconds() // 60) for start, end in merged)
    planned_work_minutes = 0
    for block in blocks:
        if block.status != "planned":
            continue
        start, end = _dt(block.start).astimezone(tz), _dt(block.end).astimezone(tz)
        clipped_start, clipped_end = max(day_start, start), min(day_end, end)
        if clipped_end > clipped_start:
            planned_work_minutes += int((clipped_end - clipped_start).total_seconds() // 60)
    return {
        "date": target_day.isoformat(),
        "work_window_minutes": total_minutes,
        "confirmed_meeting_minutes": meeting_minutes,
        "work_capacity_minutes": max(0, total_minutes - meeting_minutes),
        "planned_task_minutes": planned_work_minutes,
        "unallocated_minutes": sum(slot.minutes for slot in free_slots(target_day, timezone, work_start, work_end, blocks, events)),
    }
