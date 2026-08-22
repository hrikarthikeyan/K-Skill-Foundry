#!/usr/bin/env python3
"""Active consultant project context for AI_Native_LC.

Tracks which customer project is currently open. This is separate from
session_manager.py, which tracks SkillFoundry sign-in/sign-off.

User-specific state lives outside Git at ~/.ai-native-lc/work-context.json.
No customer content is stored — only paths, ids, and activation metadata.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from work_project_layout import detect_layout, project_areas
from project_identity import (
    ProjectIdentityError,
    ensure_project_identity,
    find_duplicate_project_id,
)

SCHEMA_VERSION = 1
STATE_PATH = Path.home() / ".ai-native-lc" / "work-context.json"
MAX_RECENT = 10

QUERY_STOPWORDS = {
    "a",
    "an",
    "the",
    "my",
    "open",
    "on",
    "to",
    "for",
    "work",
    "continue",
    "switch",
    "project",
    "engagement",
    "yesterday",
    "yesterdays",
    "today",
    "please",
    "am",
    "i",
    "what",
    "which",
    "is",
    "are",
    "doing",
    "working",
    "current",
    "active",
}


class ProjectContextError(Exception):
    """Expected, user-facing project-context problem."""


def find_repo_root() -> Path:
    script_path = Path(__file__).resolve()
    return script_path.parent.parent


def load_init_module():
    path = (
        find_repo_root()
        / ".cursor/skills/ai-native-lead-consultant/scripts/init_engagement_workspace.py"
    )
    spec = importlib.util.spec_from_file_location("init_engagement_workspace", path)
    if spec is None or spec.loader is None:
        raise ProjectContextError("Could not load engagement workspace initializer.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def default_work_root() -> Path:
    init = load_init_module()
    return init.default_work_projects_root()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_state() -> dict:
    if not STATE_PATH.is_file():
        return {"schema_version": SCHEMA_VERSION, "work_root": None, "active_project": None, "recent_projects": []}
    data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ProjectContextError("Unsupported work-context schema version: %s" % data.get("schema_version"))
    return data


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    tmp.replace(STATE_PATH)


def resolve_work_root(state: dict, override: str | None = None) -> Path:
    if override:
        return Path(override).expanduser().resolve()
    if state.get("work_root"):
        return Path(state["work_root"]).expanduser().resolve()
    root = default_work_root()
    state["work_root"] = str(root)
    return root


def list_project_dirs(work_root: Path) -> list[Path]:
    if not work_root.is_dir():
        return []
    return sorted(
        [p for p in work_root.iterdir() if p.is_dir() and not p.name.startswith(".")],
        key=lambda p: p.name.lower(),
    )


def read_charter_labels(project_root: Path) -> tuple[str | None, str | None]:
    layout = detect_layout(project_root)
    context_dir = project_root / "Context" if layout == "work" else project_root
    charter = context_dir / "00-engagement-charter.md"
    if not charter.is_file():
        return None, None
    text = charter.read_text(encoding="utf-8")
    customer = _extract_field(text, "Customer")
    initiative = _extract_field(text, "Initiative")
    return customer, initiative


def _extract_field(text: str, label: str) -> str | None:
    match = re.search(rf"\*\*{re.escape(label)}:\*\*\s*(.+)", text)
    if not match:
        return None
    return match.group(1).strip()


def tokenize_query(query: str) -> list[str]:
    lowered = query.lower()
    lowered = re.sub(r"['’]s\b", "", lowered)
    tokens = re.split(r"[^a-z0-9]+", lowered)
    return [t for t in tokens if t and t not in QUERY_STOPWORDS]


def score_project(project_dir: Path, tokens: list[str]) -> int:
    if not tokens:
        return 0
    slug = project_dir.name.lower()
    customer, initiative = read_charter_labels(project_dir)
    haystacks = [slug]
    if customer:
        haystacks.append(customer.lower())
    if initiative:
        haystacks.append(initiative.lower())
    blob = " ".join(haystacks)
    score = 0
    for token in tokens:
        if token in slug:
            score += 10
        if token in blob:
            score += 5
    if slug == "-".join(tokens) or slug.replace("--", "-") == "-".join(tokens):
        score += 20
    return score


def resolve_project(work_root: Path, query: str | None) -> Path:
    projects = list_project_dirs(work_root)
    if not projects:
        raise ProjectContextError("No projects found under %s" % work_root)

    if not query or not query.strip():
        raise ProjectContextError("A project name or query is required.")

    normalized = query.strip()
    if normalized.lower() in {"continue", "continue yesterday", "continue yesterday's project", "yesterday", "yesterday's project"}:
        raise ProjectContextError("Use 'project-context continue' without a name to resume the recent project.")

    tokens = tokenize_query(normalized)
    if not tokens:
        raise ProjectContextError("Could not understand the project name from: %r" % query)

    scored = [(score_project(p, tokens), p) for p in projects]
    scored = [item for item in scored if item[0] > 0]
    if not scored:
        raise ProjectContextError(
            "No project matched %r. Run 'project-context list' to see available projects." % query
        )

    scored.sort(key=lambda item: (-item[0], item[1].name.lower()))
    best_score = scored[0][0]
    best = [p for s, p in scored if s == best_score]
    if len(best) > 1:
        names = ", ".join(p.name for p in best)
        raise ProjectContextError("Multiple projects matched %r: %s" % (query, names))
    return best[0]


def make_project_record(project_root: Path) -> dict:
    root = project_root.expanduser().resolve()
    customer, initiative = read_charter_labels(root)
    try:
        identity = ensure_project_identity(root)
    except ProjectIdentityError as exc:
        raise ProjectContextError(str(exc)) from exc
    return {
        # ``id`` remains the human-readable folder slug for backwards compatibility.
        "id": root.name,
        "project_id": identity["project_id"],
        "identity_file": identity["identity_file"],
        "path": str(root),
        "customer": customer,
        "initiative": initiative,
        "layout": detect_layout(root),
        "activated_at": utc_now_iso(),
        "areas": project_areas(root),
    }


def assert_state_identity(entry: dict, record: dict) -> None:
    saved = entry.get("project_id")
    if saved and saved != record["project_id"]:
        raise ProjectContextError(
            "Active-project identity changed for %s: state has %s but folder has %s. "
            "Refusing to continue across project identities."
            % (record["path"], saved, record["project_id"])
        )


def active_record_from_state(state: dict) -> dict | None:
    active = state.get("active_project")
    if not active:
        return None
    path = Path(active.get("path") or "")
    if not path.is_dir():
        return None
    record = make_project_record(path)
    assert_state_identity(active, record)
    return record


def activate_project(state: dict, project_root: Path) -> dict:
    record = make_project_record(project_root)
    duplicate = find_duplicate_project_id(Path(record["path"]), record["project_id"])
    if duplicate is not None:
        raise ProjectContextError(
            "Duplicate immutable project identity %s found in both %s and %s. "
            "Refusing activation until the duplicate project is deliberately re-identified."
            % (record["project_id"], record["path"], duplicate)
        )
    state["active_project"] = {
        "id": record["id"],
        "project_id": record["project_id"],
        "path": record["path"],
        "customer": record["customer"],
        "initiative": record["initiative"],
        "layout": record["layout"],
        "activated_at": record["activated_at"],
    }
    recent = [
        r
        for r in state.get("recent_projects", [])
        if r.get("project_id") != record["project_id"] and r.get("id") != record["id"]
    ]
    recent.insert(
        0,
        {
            "id": record["id"],
            "project_id": record["project_id"],
            "path": record["path"],
            "activated_at": record["activated_at"],
        },
    )
    state["recent_projects"] = recent[:MAX_RECENT]
    save_state(state)
    return record


def cmd_open(query: str, work_root_override: str | None = None) -> int:
    state = load_state()
    work_root = resolve_work_root(state, work_root_override)
    project_root = resolve_project(work_root, query)
    record = activate_project(state, project_root)
    print_project_summary(record)
    return 0


def cmd_continue(work_root_override: str | None = None) -> int:
    state = load_state()
    work_root = resolve_work_root(state, work_root_override)
    active = state.get("active_project")
    if active and Path(active.get("path") or "").is_dir():
        current = active_record_from_state(state)
        if current is None:
            raise ProjectContextError("Active project could not be resolved.")
        record = activate_project(state, Path(current["path"]))
        print("Resumed active project.")
        print_project_summary(record)
        return 0

    recent = state.get("recent_projects") or []
    if not recent:
        raise ProjectContextError("No recent project to continue.")

    for entry in recent:
        path = Path(entry["path"])
        if path.is_dir():
            candidate = make_project_record(path)
            assert_state_identity(entry, candidate)
            record = activate_project(state, path)
            print("Continued most recent project.")
            print_project_summary(record)
            return 0

    raise ProjectContextError("Recent project folders no longer exist under %s" % work_root)


def cmd_status(work_root_override: str | None = None) -> int:
    state = load_state()
    work_root = resolve_work_root(state, work_root_override)
    print("Work root: %s" % work_root)
    print("State file: %s" % STATE_PATH)

    active = state.get("active_project")
    if not active:
        print("Active project: none")
        return 0

    path = Path(active["path"])
    if not path.is_dir():
        print("Active project: %s (folder missing)" % active.get("id"))
        return 1

    record = active_record_from_state(state)
    if record is None:
        print("Active project: %s (could not resolve)" % active.get("id"))
        return 1
    print("Active project: yes")
    print_project_summary(record)
    return 0


def cmd_list(work_root_override: str | None = None) -> int:
    state = load_state()
    work_root = resolve_work_root(state, work_root_override)
    active_id = (state.get("active_project") or {}).get("id")
    projects = list_project_dirs(work_root)
    if not projects:
        print("No projects under %s" % work_root)
        return 0

    for project in projects:
        customer, initiative = read_charter_labels(project)
        marker = "*" if project.name == active_id else " "
        label = project.name
        if customer or initiative:
            label += " — %s / %s" % (customer or "?", initiative or "?")
        print("%s %s" % (marker, label))
    return 0


def cmd_clear() -> int:
    state = load_state()
    state["active_project"] = None
    save_state(state)
    print("Active project cleared.")
    return 0


def print_project_summary(record: dict) -> None:
    print("Project: %s" % record["id"])
    print("Immutable project id: %s" % record["project_id"])
    if record.get("customer") or record.get("initiative"):
        print("Customer: %s" % (record.get("customer") or "(unknown)"))
        print("Initiative: %s" % (record.get("initiative") or "(unknown)"))
    print("Layout: %s" % record.get("layout"))
    print("Project root: %s" % record["areas"]["project_root"])
    for key in ("inbox", "sources", "context", "working", "handoffs", "deliverables"):
        value = record["areas"].get(key)
        if value:
            print("%s: %s" % (key.capitalize(), value))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage the active consultant project (outside Git)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_open = sub.add_parser("open", help="Open or switch to a project by name.")
    p_open.add_argument("query", help="Customer, initiative, or project name phrase")
    p_open.add_argument("--work-root", default=None)

    p_switch = sub.add_parser("switch", help="Alias for open.")
    p_switch.add_argument("query")
    p_switch.add_argument("--work-root", default=None)

    p_continue = sub.add_parser("continue", help="Resume active or most recent project.")
    p_continue.add_argument("--work-root", default=None)

    p_status = sub.add_parser("status", help="Show the active project and area paths.")
    p_status.add_argument("--work-root", default=None)

    p_list = sub.add_parser("list", help="List projects under the Work root.")
    p_list.add_argument("--work-root", default=None)

    sub.add_parser("clear", help="Clear the active project without deleting files.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command in {"open", "switch"}:
            return cmd_open(args.query, args.work_root)
        if args.command == "continue":
            return cmd_continue(args.work_root)
        if args.command == "status":
            return cmd_status(args.work_root)
        if args.command == "list":
            return cmd_list(args.work_root)
        if args.command == "clear":
            return cmd_clear()
    except ProjectContextError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    sys.exit(main())
