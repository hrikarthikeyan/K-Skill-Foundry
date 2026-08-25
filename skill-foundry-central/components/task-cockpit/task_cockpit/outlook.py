from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from typing import Any


MARKER = "SF_TASK_COCKPIT_BLOCK"


class OutlookError(RuntimeError):
    pass


class OutlookAdapter:
    def create_task_block(self, task: dict[str, Any], block: dict[str, Any]) -> str:
        raise NotImplementedError

    def delete_event(self, event_id: str) -> None:
        raise NotImplementedError

    def update_task_block(self, event_id: str, task: dict[str, Any], block: dict[str, Any]) -> None:
        raise NotImplementedError

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        return None

    def list_events(self, start: str, end: str) -> list[dict[str, Any]]:
        return []

    def find_sent_email(self, subject_query: str, since: str) -> dict[str, Any] | None:
        return None

    def get_message(self, message_id: str) -> dict[str, Any] | None:
        return None

    def list_flagged_messages(self, limit: int = 20) -> list[dict[str, Any]]:
        return []


class LocalOutlookAdapter(OutlookAdapter):
    """No-network adapter used for demo/tests. State already contains the blocks."""

    def create_task_block(self, task: dict[str, Any], block: dict[str, Any]) -> str:
        return f"local-{block['id']}"

    def delete_event(self, event_id: str) -> None:
        return None

    def update_task_block(self, event_id: str, task: dict[str, Any], block: dict[str, Any]) -> None:
        return None


class GraphOutlookAdapter(OutlookAdapter):
    """Connection-first Graph adapter. It never acquires or stores credentials.

    An already-approved host must provide a short-lived bearer token via the
    configured environment variable. This candidate deliberately does not
    implement OAuth, token caching, or refresh logic.
    """

    def __init__(self, token_env: str = "SKILLFOUNDRY_GRAPH_ACCESS_TOKEN", base_url: str = "https://graph.microsoft.com/v1.0"):
        self.token_env = token_env
        self.base_url = base_url.rstrip("/")

    def _token(self) -> str:
        token = os.environ.get(self.token_env, "").strip()
        if not token:
            raise OutlookError(f"Graph token missing: set {self.token_env} from an approved connection")
        return token

    def _request(self, method: str, path: str, payload: dict | None = None) -> Any:
        url = path if path.startswith("http") else self.base_url + path
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data, method=method)
        request.add_header("Authorization", f"Bearer {self._token()}")
        request.add_header("Accept", "application/json")
        if payload is not None:
            request.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                body = response.read()
                if not body:
                    return None
                return json.loads(body.decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise OutlookError(f"Graph request failed ({exc.code}): {detail}") from exc
        except urllib.error.URLError as exc:
            raise OutlookError(f"Graph connection failed: {exc.reason}") from exc

    @staticmethod
    def _event_payload(task: dict[str, Any], block: dict[str, Any]) -> dict[str, Any]:
        start = datetime.fromisoformat(block["start"])
        end = datetime.fromisoformat(block["end"])
        metadata = f"{MARKER}\nTASK_ID={task['id']}\nBLOCK_ID={block['id']}"
        finish = task.get("finish_line", "").strip()
        if finish:
            metadata += f"\nFINISH_LINE={finish}"
        return {
            "subject": task["title"],
            "body": {"contentType": "text", "content": metadata},
            "start": {"dateTime": start.replace(tzinfo=None).isoformat(timespec="seconds"), "timeZone": _graph_tz(start)},
            "end": {"dateTime": end.replace(tzinfo=None).isoformat(timespec="seconds"), "timeZone": _graph_tz(end)},
            "showAs": "busy",
            "sensitivity": "private",
            "isReminderOn": True,
            "reminderMinutesBeforeStart": 5,
        }

    def create_task_block(self, task: dict[str, Any], block: dict[str, Any]) -> str:
        result = self._request("POST", "/me/events", self._event_payload(task, block))
        if not result or not result.get("id"):
            raise OutlookError("Graph created an event without an id")
        return str(result["id"])

    def delete_event(self, event_id: str) -> None:
        safe_id = urllib.parse.quote(event_id, safe="")
        self._request("DELETE", f"/me/events/{safe_id}")

    def update_task_block(self, event_id: str, task: dict[str, Any], block: dict[str, Any]) -> None:
        safe_id = urllib.parse.quote(event_id, safe="")
        self._request("PATCH", f"/me/events/{safe_id}", self._event_payload(task, block))

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        safe_id = urllib.parse.quote(event_id, safe="")
        try:
            return self._request("GET", f"/me/events/{safe_id}?$select=id,subject,start,end,showAs,isCancelled,responseStatus,body")
        except OutlookError as exc:
            if "(404)" in str(exc):
                return None
            raise

    def list_events(self, start: str, end: str) -> list[dict[str, Any]]:
        query = urllib.parse.urlencode({
            "startDateTime": start,
            "endDateTime": end,
            "$select": "id,subject,start,end,showAs,isCancelled,responseStatus,body",
            "$orderby": "start/dateTime",
        })
        result = self._request("GET", f"/me/calendarView?{query}") or {}
        return list(result.get("value", []))

    def get_message(self, message_id: str) -> dict[str, Any] | None:
        safe_id = urllib.parse.quote(message_id, safe="")
        query = urllib.parse.urlencode({"$select": "id,subject,from,receivedDateTime,webLink,flag"})
        result = self._request("GET", f"/me/messages/{safe_id}?{query}")
        return result if isinstance(result, dict) else None

    def list_flagged_messages(self, limit: int = 20) -> list[dict[str, Any]]:
        top = max(1, min(int(limit), 50))
        query = urllib.parse.urlencode({
            "$filter": "flag/flagStatus eq 'flagged'",
            "$select": "id,subject,from,receivedDateTime,webLink,flag",
            "$top": str(top),
            "$orderby": "receivedDateTime desc",
        })
        result = self._request("GET", f"/me/mailFolders/inbox/messages?{query}") or {}
        return [item for item in result.get("value", []) if isinstance(item, dict)]

    def find_sent_email(self, subject_query: str, since: str) -> dict[str, Any] | None:
        search = f'"subject:{subject_query}"'
        query = urllib.parse.urlencode({
            "$search": search,
            "$select": "id,subject,sentDateTime,webLink",
            "$top": "10",
        })
        result = self._request("GET", f"/me/mailFolders/sentitems/messages?{query}") or {}
        since_dt = datetime.fromisoformat(since)
        for message in result.get("value", []):
            sent_raw = message.get("sentDateTime")
            if not sent_raw:
                continue
            sent = datetime.fromisoformat(sent_raw.replace("Z", "+00:00"))
            if sent >= since_dt.astimezone(sent.tzinfo):
                return message
        return None


def _graph_tz(value: datetime) -> str:
    # Graph accepts Windows TZ names. Europe/Berlin is the expected owner pilot.
    name = getattr(value.tzinfo, "key", "") or ""
    if name == "Europe/Berlin":
        return "W. Europe Standard Time"
    return "UTC"


def task_block_metadata(event: dict[str, Any]) -> dict[str, str] | None:
    body = str((event.get("body") or {}).get("content", ""))
    if MARKER not in body:
        return None
    metadata: dict[str, str] = {}
    for line in body.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            metadata[key.strip()] = value.strip()
    if not metadata.get("TASK_ID") or not metadata.get("BLOCK_ID"):
        return None
    return metadata
