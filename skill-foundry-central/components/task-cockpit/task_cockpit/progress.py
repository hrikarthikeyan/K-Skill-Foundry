from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from .outlook import OutlookAdapter, OutlookError


def owner_progress_enabled(settings: dict[str, Any], owner_identity: str, current_identity: str) -> bool:
    if not bool(settings.get("progress_watcher_enabled", False)):
        return False
    owner = owner_identity.strip().lower()
    current = current_identity.strip().lower()
    return bool(owner) and owner == current


def check_progress(
    task: dict[str, Any],
    block: dict[str, Any],
    settings: dict[str, Any],
    outlook: OutlookAdapter,
    owner_identity: str,
    current_identity: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    if not owner_progress_enabled(settings, owner_identity, current_identity):
        return {"state": "disabled", "message": "Progress Watcher is owner-only and disabled for this identity."}

    now = now or datetime.now().astimezone()
    start = datetime.fromisoformat(block["start"])
    end = datetime.fromisoformat(block["end"])
    evidence = task.get("evidence") or {"kind": "none", "value": ""}
    kind = evidence.get("kind", "none")
    warning = int(settings.get("progress_warning_minutes", 10))
    minutes_left = int((end - now).total_seconds() // 60)
    total_minutes = max(1, int((end - start).total_seconds() // 60))
    elapsed_minutes = max(0, int((now - start).total_seconds() // 60))
    elapsed_ratio = elapsed_minutes / total_minutes

    observed = False
    complete = False
    detail = "No reliable automatic evidence configured."

    if kind == "file":
        path = Path(str(evidence.get("value", ""))).expanduser()
        if not path.is_absolute():
            path = Path.cwd() / path
        if path.exists():
            modified = datetime.fromtimestamp(path.stat().st_mtime, tz=now.tzinfo)
            observed = modified >= start - timedelta(minutes=2)
            detail = f"File exists; last modified {modified.isoformat(timespec='minutes')}"
        else:
            detail = "Expected file does not exist yet."
    elif kind == "sent_email":
        query = str(evidence.get("value", "")).strip()
        if query:
            try:
                message = outlook.find_sent_email(query, block["start"])
            except OutlookError as exc:
                detail = f"Email evidence unavailable: {exc}"
            else:
                if message:
                    observed = True
                    complete = True
                    detail = f"Sent email found: {message.get('subject', query)}"
                else:
                    detail = "Matching sent email not found yet."
    if complete:
        state = "complete"
        message = "Strong completion evidence found."
    elif now < start:
        state = "planned"
        message = "Block has not started."
    elif now >= end:
        state = "at_risk" if task.get("status") != "done" else "complete"
        message = "Block ended without confirmed completion." if state == "at_risk" else "Task completed."
    elif minutes_left <= warning and task.get("status") != "done":
        state = "at_risk"
        message = f"{max(0, minutes_left)} minutes remain; finish line is not confirmed."
    elif not observed and elapsed_ratio >= 0.4 and kind != "none":
        state = "needs_attention"
        message = "No expected progress evidence has been observed yet."
    elif observed:
        state = "on_track"
        message = "Expected progress evidence is active."
    else:
        state = "unknown"
        message = "Progress cannot be inferred reliably."

    return {
        "state": state,
        "message": message,
        "detail": detail,
        "minutes_left": minutes_left,
        "time_used_minutes": elapsed_minutes,
        "time_budget_minutes": total_minutes,
        "finish_line": task.get("finish_line", ""),
        "evidence_kind": kind,
    }
