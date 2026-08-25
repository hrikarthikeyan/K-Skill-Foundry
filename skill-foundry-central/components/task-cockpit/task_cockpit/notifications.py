from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any


def notification_allowed(state: dict[str, Any], key: str, now: datetime, cooldown_minutes: int = 30) -> bool:
    last_raw = str(state.get("notification_state", {}).get(key, ""))
    if not last_raw:
        return True
    try:
        last = datetime.fromisoformat(last_raw)
    except ValueError:
        return True
    if last.tzinfo is None and now.tzinfo is not None:
        last = last.replace(tzinfo=now.tzinfo)
    return now >= last + timedelta(minutes=max(1, cooldown_minutes))


def record_notification(state: dict[str, Any], key: str, now: datetime) -> None:
    state.setdefault("notification_state", {})[key] = now.isoformat(timespec="seconds")
