#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from task_cockpit.service import TaskCockpitService
from task_cockpit.ownership import StateFileOwnership, StateFileOwnershipError
from task_cockpit.store import JsonStore


ROOT = Path(__file__).resolve().parent
WEB_ROOT = ROOT / "web"


def default_data_path() -> Path:
    override = os.environ.get("SKILLFOUNDRY_TASK_COCKPIT_DATA", "").strip()
    if override:
        return Path(override).expanduser()
    work_override = os.environ.get("SKILLFOUNDRY_WORK_ROOT", "").strip()
    work_root = Path(work_override).expanduser() if work_override else ROOT.parents[3] / "Work"
    return work_root / "_TaskCockpit" / "state.json"


class Handler(BaseHTTPRequestHandler):
    server_version = "SkillFoundryTaskCockpit/0.2"

    @property
    def service(self) -> TaskCockpitService:
        return self.server.service  # type: ignore[attr-defined]

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("[task-cockpit] " + fmt % args + "\n")

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        try:
            if path == "/api/state":
                return self._json(self.service.state())
            if path.startswith("/api/progress/"):
                block_id = path.rsplit("/", 1)[-1]
                return self._json(self.service.progress_for_block(block_id))
            if path == "/api/health":
                return self._json({"ok": True, "version": "0.2.0"})
            return self._static(path)
        except Exception as exc:  # Boundary: report controlled error, do not expose traceback.
            return self._error(exc)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            payload = self._body_json()
            if path.startswith("/api/progress-notification/"):
                block_id = path.rsplit("/", 1)[-1]
                return self._json(self.service.progress_notification(block_id, payload.get("now")))
            if path == "/api/tasks":
                return self._json(self.service.add_task(payload), HTTPStatus.CREATED)
            if path == "/api/candidates":
                return self._json(self.service.add_candidate(payload), HTTPStatus.CREATED)
            if path.startswith("/api/candidates/") and path.endswith("/accept"):
                return self._json(self.service.accept_candidate(path.split("/")[3], payload))
            if path.startswith("/api/candidates/") and path.endswith("/ignore"):
                return self._json(self.service.ignore_candidate(path.split("/")[3]))
            if path.startswith("/api/candidates/") and path.endswith("/reclassify"):
                return self._json(self.service.reclassify_candidate(path.split("/")[3], str(payload["candidate_type"])))
            if path == "/api/signals/ingest":
                return self._json(self.service.ingest_signals())
            if path == "/api/outlook/import-message":
                return self._json(self.service.import_outlook_message(str(payload["message_id"])))
            if path == "/api/outlook/import-flagged":
                return self._json(self.service.import_flagged_outlook(int(payload.get("limit", 20))))
            if path == "/api/eod":
                return self._json(self.service.end_of_day(payload.get("date")))
            if path == "/api/blocks":
                return self._json(self.service.create_block(payload), HTTPStatus.CREATED)
            if path.startswith("/api/blocks/") and path.endswith("/release"):
                block_id = path.split("/")[3]
                return self._json(self.service.release_block(block_id, reflow=bool(payload.get("reflow", False))))
            if path.startswith("/api/blocks/") and path.endswith("/complete"):
                block_id = path.split("/")[3]
                return self._json(self.service.complete_block(block_id, str(payload.get("outcome", "partial")), payload.get("actual_minutes")))
            if path == "/api/reflow":
                return self._json(self.service.reflow(apply=bool(payload.get("apply", False)), start_from=payload.get("start_from")))
            if path == "/api/external-events":
                return self._json(self.service.add_external_event(payload), HTTPStatus.CREATED)
            if path == "/api/graph/refresh":
                return self._json(self.service.refresh_graph_calendar(str(payload["start"]), str(payload["end"])))
            return self._json({"error": "not found"}, HTTPStatus.NOT_FOUND)
        except Exception as exc:
            return self._error(exc)

    def do_PATCH(self) -> None:
        path = urlparse(self.path).path
        try:
            payload = self._body_json()
            if path.startswith("/api/tasks/"):
                task_id = path.rsplit("/", 1)[-1]
                return self._json(self.service.update_task(task_id, payload))
            if path.startswith("/api/blocks/"):
                block_id = path.rsplit("/", 1)[-1]
                return self._json(self.service.update_block(block_id, payload))
            return self._json({"error": "not found"}, HTTPStatus.NOT_FOUND)
        except Exception as exc:
            return self._error(exc)

    def do_DELETE(self) -> None:
        path = urlparse(self.path).path
        try:
            if path.startswith("/api/external-events/"):
                event_id = path.rsplit("/", 1)[-1]
                return self._json(self.service.delete_external_event(event_id))
            return self._json({"error": "not found"}, HTTPStatus.NOT_FOUND)
        except Exception as exc:
            return self._error(exc)

    def _body_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length > 1_000_000:
            raise ValueError("request body too large")
        raw = self.rfile.read(length) if length else b"{}"
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object")
        return data

    def _json(self, data, status: int = HTTPStatus.OK) -> None:
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def _error(self, exc: Exception) -> None:
        status = HTTPStatus.BAD_REQUEST if isinstance(exc, (ValueError, KeyError)) else HTTPStatus.INTERNAL_SERVER_ERROR
        self._json({"error": str(exc)}, status)

    def _static(self, path: str) -> None:
        rel = "index.html" if path in {"", "/"} else path.lstrip("/")
        target = (WEB_ROOT / rel).resolve()
        if WEB_ROOT.resolve() not in target.parents and target != WEB_ROOT.resolve():
            return self._json({"error": "invalid path"}, HTTPStatus.BAD_REQUEST)
        if not target.is_file():
            target = WEB_ROOT / "index.html"
        data = target.read_bytes()
        content_type, _ = mimetypes.guess_type(str(target))
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)


def main() -> int:
    parser = argparse.ArgumentParser(description="SkillFoundry Task Cockpit candidate")
    parser.add_argument("--host", default="127.0.0.1", help="bind host; keep loopback unless explicitly approved")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--data", type=Path, default=default_data_path())
    parser.add_argument("--timezone", default="Europe/Berlin")
    parser.add_argument("--owner-identity", default=os.environ.get("SKILLFOUNDRY_TASK_COCKPIT_OWNER_IDENTITY", ""))
    parser.add_argument("--current-identity", default=os.environ.get("SKILLFOUNDRY_TASK_COCKPIT_CURRENT_IDENTITY", ""))
    args = parser.parse_args()
    if args.host not in {"127.0.0.1", "localhost", "::1"}:
        print("Refusing non-loopback bind. This owner pilot is local-only.", file=sys.stderr)
        return 2
    ownership = StateFileOwnership(args.data)
    try:
        ownership.acquire()
    except StateFileOwnershipError as exc:
        print(f"Refusing to start Task Cockpit: {exc}", file=sys.stderr)
        return 3
    server: ThreadingHTTPServer | None = None
    try:
        store = JsonStore(args.data)
        service = TaskCockpitService(
            store,
            timezone=args.timezone,
            owner_identity=args.owner_identity,
            current_identity=args.current_identity,
        )
        server = ThreadingHTTPServer((args.host, args.port), Handler)
        server.service = service  # type: ignore[attr-defined]
        print(f"SkillFoundry Task Cockpit: http://{args.host}:{args.port}")
        print(f"Data: {store.path}")
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if server is not None:
            server.server_close()
        ownership.release()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
