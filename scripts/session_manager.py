#!/usr/bin/env python3
"""Cross-tool session sign-in / sign-off manager for AI_Native_LC.

Standard-library only. Read-only Git calls are limited to a fixed allow-list;
this script never runs git pull, fetch, commit, or push, and never touches
the network.
"""

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

SCHEMA_VERSION = 1

ALLOWED_TOOLS = ["claude-code", "cursor", "copilot", "chatgpt", "manual"]

CREDENTIAL_PATTERNS = [
    re.compile(r"password\s*[:=]", re.IGNORECASE),
    re.compile(r"passwd\s*[:=]", re.IGNORECASE),
    re.compile(r"api[_-]?key\s*[:=]", re.IGNORECASE),
    re.compile(r"secret[_-]?key\s*[:=]", re.IGNORECASE),
    re.compile(r"access[_-]?token\s*[:=]", re.IGNORECASE),
    re.compile(r"personal[_-]?access[_-]?token", re.IGNORECASE),
    re.compile(r"-----BEGIN (RSA|OPENSSH|PGP|EC) PRIVATE KEY-----"),
    re.compile(r"authorization\s*:\s*bearer", re.IGNORECASE),
]

REQUIRED_TOP_LEVEL_FILES = [
    "START_HERE.md",
    "PROJECT_STATUS.md",
    "CURRENT_SESSION.md",
    "LATEST_HANDOFF.md",
    "SESSION_PROTOCOL.md",
    "REPOSITORY_INFO.md",
    "AGENTS.md",
    "CLAUDE.md",
]

REQUIRED_SESSION_FILES = [
    "sessions/README.md",
    "sessions/SESSION_LOG.md",
    "sessions/current-session.json",
    "sessions/templates/session-record.template.json",
    "sessions/templates/handoff.template.md",
]

REQUIRED_SCRIPTS = [
    "scripts/session_manager.py",
    "scripts/sign-in",
    "scripts/sign-off",
    "scripts/session-status",
]

WINDOWS_SCRIPT_WRAPPERS = [
    "scripts/sign-in.ps1",
    "scripts/sign-off.ps1",
    "scripts/session-status.ps1",
]

REQUIRED_TOOL_INSTRUCTION_FILES = [
    ".cursor/rules/session-continuity.mdc",
    ".github/copilot-instructions.md",
]

HANDOFF_REQUIRED_SECTIONS = [
    "Session identity",
    "Objective",
    "Completed work",
    "Files changed",
    "Decisions",
    "Tests run",
    "Risks and issues",
    "Unfinished work",
    "Exact next action",
    "Git state",
    "Notes for the next tool",
]

RECORD_REQUIRED_KEYS = [
    "schema_version",
    "session_id",
    "active",
    "tool",
    "objective",
    "started_at",
    "ended_at",
    "branch",
    "start_commit",
    "end_commit",
    "starting_git_status",
    "ending_git_status",
    "changed_files",
    "completed",
    "decisions",
    "tests",
    "risks",
    "next_actions",
    "takeover",
    "notes",
]


class SessionError(Exception):
    """Raised for expected, user-facing session-management problems."""


class SessionConflict(SessionError):
    """Raised when sign-in is refused because a session is already active."""


# --------------------------------------------------------------------------
# Repository context
# --------------------------------------------------------------------------

def find_repo_root():
    script_path = Path(__file__).resolve()
    repo_root = script_path.parent.parent
    return repo_root


def remove_tree(path):
    """Delete a directory tree, clearing read-only files when needed (Windows)."""

    def _onerror(func, target, _exc_info):
        if not os.path.exists(target):
            return
        os.chmod(target, stat.S_IWRITE)
        func(target)

    if path.exists():
        shutil.rmtree(path, onerror=_onerror)


def git_rev_parse_show_toplevel(repo_root):
    return _run_git(repo_root, ["rev-parse", "--show-toplevel"]).strip()


def git_branch_show_current(repo_root):
    return _run_git(repo_root, ["branch", "--show-current"]).strip()


def git_rev_parse_head(repo_root):
    return _run_git(repo_root, ["rev-parse", "HEAD"]).strip()


def git_status_short(repo_root):
    # Do not strip this result with .strip() at the call site: git status
    # --short uses a leading space as a meaningful part of each line's
    # status code (e.g. " M path"), and stripping the whole multi-line
    # string would eat the first line's leading space.
    return _run_git(repo_root, ["status", "--short"])


def git_log_one_oneline(repo_root):
    return _run_git(repo_root, ["log", "-1", "--oneline"]).strip()


def _run_git(repo_root, args):
    result = subprocess.run(
        ["git"] + args,
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    if result.returncode != 0:
        return ""
    return result.stdout.rstrip("\n")


def assert_repo_context(repo_root):
    problems = []
    if not (repo_root / ".git").is_dir():
        problems.append("No top-level .git directory found.")
    if not (repo_root / "REPOSITORY_INFO.md").is_file():
        problems.append("REPOSITORY_INFO.md is missing.")
    if not (repo_root / "START_HERE.md").is_file():
        problems.append("START_HERE.md is missing.")

    toplevel = git_rev_parse_show_toplevel(repo_root)
    if not toplevel:
        problems.append("git rev-parse --show-toplevel did not return a result.")
    else:
        try:
            if Path(toplevel).resolve() != repo_root.resolve():
                problems.append(
                    "Git root (%s) does not match the expected repository root (%s)."
                    % (toplevel, repo_root)
                )
        except OSError:
            problems.append("Could not resolve the Git root path.")

    if problems:
        raise SessionError(
            "This does not look like the AI_Native_LC repository:\n- "
            + "\n- ".join(problems)
        )


# --------------------------------------------------------------------------
# Small utilities
# --------------------------------------------------------------------------

def now_local():
    return datetime.now().astimezone()


def iso_now():
    return now_local().isoformat(timespec="seconds")


def atomic_write_text(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=path.name + ".", suffix=".tmp", dir=str(path.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp_name, str(path))
    finally:
        if os.path.exists(tmp_name):
            os.remove(tmp_name)


def read_text_or(path, default=""):
    path = Path(path)
    if path.is_file():
        return path.read_text(encoding="utf-8")
    return default


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump_json(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def safe_session_id(tool, moment):
    # tool is always drawn from ALLOWED_TOOLS, never raw user input, so this
    # can never be used for path traversal.
    return "%s-%s" % (moment.strftime("%Y%m%d-%H%M%S"), tool)


def split_list_field(value):
    if not value:
        return []
    parts = re.split(r"[;\n]+", value)
    return [p.strip() for p in parts if p.strip()]


def scan_for_credentials(text_fields):
    for field_name, value in text_fields.items():
        if not value:
            continue
        for pattern in CREDENTIAL_PATTERNS:
            if pattern.search(value):
                raise SessionError(
                    "Refusing to record the '%s' field: it looks like it may "
                    "contain a password, token, or credential. Remove any "
                    "secrets and try again. Session records must never "
                    "contain authentication information." % field_name
                )


def is_within(path, root):
    try:
        Path(path).resolve().relative_to(Path(root).resolve())
        return True
    except ValueError:
        return False


# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------

class SessionPaths:
    """All file locations the session manager reads or writes.

    A normal run points at the real top-level files. The self-test builds a
    SessionPaths pointing entirely inside sessions/.tmp/, so it never touches
    real session state.
    """

    def __init__(self, repo_root, base_dir=None, sessions_dir=None):
        self.repo_root = repo_root
        base_dir = base_dir or repo_root
        sessions_dir = sessions_dir or (repo_root / "sessions")
        self.current_session_md = base_dir / "CURRENT_SESSION.md"
        self.latest_handoff_md = base_dir / "LATEST_HANDOFF.md"
        self.current_session_json = sessions_dir / "current-session.json"
        self.session_log_md = sessions_dir / "SESSION_LOG.md"
        self.archive_dir = sessions_dir / "archive"
        self.templates_dir = repo_root / "sessions" / "templates"


def default_paths(repo_root):
    return SessionPaths(repo_root)


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

def render_current_session_md_inactive():
    return (
        "# Current Session\n\n"
        "Status: No active session\n\n"
        "To start work, tell the active AI tool:\n\n"
        '"Sign me in. My objective is: [objective]."\n'
    )


def render_current_session_md_active(record):
    return (
        "# Current Session\n\n"
        "Status: Active\n\n"
        "- Tool: {tool}\n"
        "- Objective: {objective}\n"
        "- Started: {started_at}\n"
        "- Branch: {branch}\n"
        "- Starting commit: {start_commit}\n\n"
        "To sign off, tell the active AI tool:\n\n"
        '"Sign me off and prepare the handoff."\n'
    ).format(**record)


def render_handoff_md(record):
    def bullets(items):
        items = items or []
        if not items:
            return "- (none recorded)\n"
        return "".join("- %s\n" % item for item in items)

    takeover = record.get("takeover") or {}
    takeover_note = ""
    if takeover.get("occurred"):
        takeover_note = "\n_Note: this session took over from %s. Reason: %s_\n" % (
            takeover.get("previous_tool"),
            takeover.get("reason"),
        )

    return (
        "# Handoff — {session_id}\n"
        "{takeover_note}\n"
        "## Session identity\n\n"
        "- Tool: {tool}\n"
        "- Session ID: {session_id}\n"
        "- Started: {started_at}\n"
        "- Ended: {ended_at}\n\n"
        "## Objective\n\n"
        "{objective}\n\n"
        "## Completed work\n\n"
        "{completed}\n"
        "## Files changed\n\n"
        "{changed_files}\n"
        "## Decisions\n\n"
        "{decisions}\n"
        "## Tests run\n\n"
        "{tests}\n"
        "## Risks and issues\n\n"
        "{risks}\n"
        "## Unfinished work\n\n"
        "{unfinished}\n"
        "## Exact next action\n\n"
        "{next_actions}\n"
        "## Git state\n\n"
        "- Branch: {branch}\n"
        "- Starting commit: {start_commit}\n"
        "- Ending commit: {end_commit}\n"
        "- Git status at sign-off:\n\n```\n{ending_git_status}\n```\n\n"
        "## Notes for the next tool\n\n"
        "{notes}\n"
    ).format(
        session_id=record["session_id"],
        takeover_note=takeover_note,
        tool=record["tool"],
        started_at=record["started_at"],
        ended_at=record["ended_at"],
        objective=record["objective"],
        completed=bullets(record["completed"]),
        changed_files=bullets(record["changed_files"]),
        decisions=bullets(record["decisions"]),
        tests=bullets(record["tests"]),
        risks=bullets(record["risks"]),
        unfinished="Not separately recorded for this session — see 'Exact next action' below.\n",
        next_actions=bullets(record["next_actions"]),
        branch=record["branch"],
        start_commit=record["start_commit"],
        end_commit=record["end_commit"],
        ending_git_status=record["ending_git_status"] or "(clean)",
        notes=record.get("notes") or "(none)",
    )


# --------------------------------------------------------------------------
# Core operations (used by both the CLI and the self-test, via SessionPaths)
# --------------------------------------------------------------------------

def core_sign_in(repo_root, paths, tool, objective, resume, takeover, reason):
    if tool not in ALLOWED_TOOLS:
        raise SessionError(
            "Unsafe or unrecognized tool name '%s'. Allowed values: %s."
            % (tool, ", ".join(ALLOWED_TOOLS))
        )
    if not objective or not objective.strip() or len(objective.strip()) < 3:
        raise SessionError("An objective is required and must be meaningful text.")

    current = load_json(paths.current_session_json)

    if current.get("active"):
        active_tool = current.get("tool")
        if tool == active_tool:
            if resume:
                return {"resumed": True, "record": current}
            raise SessionConflict(
                "A session for '%s' is already active. Use --resume to "
                "continue it, or sign off first." % active_tool
            )
        else:
            if not (takeover and reason and reason.strip()):
                raise SessionConflict(
                    "An active session already belongs to %s. Sign off that "
                    "session first, or explicitly approve a takeover."
                    % active_tool
                )

    moment = now_local()
    session_id = safe_session_id(tool, moment)
    record = {
        "schema_version": SCHEMA_VERSION,
        "active": True,
        "session_id": session_id,
        "tool": tool,
        "objective": objective.strip(),
        "started_at": moment.isoformat(timespec="seconds"),
        "branch": git_branch_show_current(repo_root) or None,
        "start_commit": git_rev_parse_head(repo_root) or None,
        "starting_git_status": git_status_short(repo_root),
        "takeover": {
            "occurred": bool(current.get("active")),
            "previous_tool": current.get("tool") if current.get("active") else None,
            "reason": reason.strip() if (current.get("active") and reason) else None,
        },
    }

    atomic_write_text(paths.current_session_json, dump_json(record))
    atomic_write_text(paths.current_session_md, render_current_session_md_active(record))

    return {"resumed": False, "record": record}


def core_status(repo_root, paths):
    current = load_json(paths.current_session_json)
    status = dict(current)
    status["current_commit"] = git_rev_parse_head(repo_root) or None
    status["current_git_status"] = git_status_short(repo_root)
    status["latest_handoff"] = read_text_or(
        paths.latest_handoff_md, "No completed handoff has been recorded yet.\n"
    )
    return status


def core_sign_off(repo_root, paths, fields):
    current = load_json(paths.current_session_json)
    if not current.get("active"):
        raise SessionError("No active session to sign off.")

    scan_for_credentials(fields)

    moment = now_local()
    ending_status = git_status_short(repo_root)
    changed_files = [
        line[3:].strip() if len(line) > 3 else line.strip()
        for line in ending_status.splitlines()
        if line.strip()
    ]

    record = {
        "schema_version": SCHEMA_VERSION,
        "session_id": current["session_id"],
        "active": False,
        "tool": current["tool"],
        "objective": current["objective"],
        "started_at": current["started_at"],
        "ended_at": moment.isoformat(timespec="seconds"),
        "branch": git_branch_show_current(repo_root) or current.get("branch"),
        "start_commit": current.get("start_commit"),
        "end_commit": git_rev_parse_head(repo_root) or None,
        "starting_git_status": current.get("starting_git_status", ""),
        "ending_git_status": ending_status,
        "changed_files": changed_files,
        "completed": split_list_field(fields.get("completed", "")),
        "decisions": split_list_field(fields.get("decisions", "")),
        "tests": split_list_field(fields.get("tests", "")),
        "risks": split_list_field(fields.get("risks", "")),
        "next_actions": split_list_field(fields.get("next", "")),
        "takeover": current.get(
            "takeover", {"occurred": False, "previous_tool": None, "reason": None}
        ),
        "notes": (fields.get("summary") or "").strip(),
    }

    date_str = moment.strftime("%Y-%m-%d")
    year_str = moment.strftime("%Y")
    archive_subdir = paths.archive_dir / year_str / date_str
    if not is_within(archive_subdir, paths.archive_dir):
        raise SessionError("Refusing to write outside the archive directory.")

    archive_json_path = archive_subdir / (record["session_id"] + ".json")
    archive_md_path = archive_subdir / (record["session_id"] + ".md")

    handoff_text = render_handoff_md(record)

    atomic_write_text(archive_json_path, dump_json(record))
    atomic_write_text(archive_md_path, handoff_text)
    atomic_write_text(paths.latest_handoff_md, handoff_text)
    atomic_write_text(paths.current_session_md, render_current_session_md_inactive())
    atomic_write_text(
        paths.current_session_json,
        dump_json(
            {
                "schema_version": SCHEMA_VERSION,
                "active": False,
                "session_id": None,
                "tool": None,
                "objective": None,
                "started_at": None,
                "branch": None,
                "start_commit": None,
            }
        ),
    )
    _append_session_log_row(paths.session_log_md, record, archive_md_path, paths.archive_dir)

    return {
        "record": record,
        "archive_json": str(archive_json_path),
        "archive_md": str(archive_md_path),
    }


def _append_session_log_row(session_log_path, record, archive_md_path, archive_dir):
    existing = read_text_or(session_log_path)
    try:
        rel_archive = Path(archive_md_path).resolve().relative_to(
            Path(archive_dir).resolve()
        )
        archive_display = "sessions/archive/" + str(rel_archive).replace(os.sep, "/")
    except ValueError:
        archive_display = str(archive_md_path)

    row = "| {session} | {tool} | {started} | {ended} | {objective} | {result} | {archive} |\n".format(
        session=record["session_id"],
        tool=record["tool"],
        started=record["started_at"],
        ended=record["ended_at"],
        objective=record["objective"].replace("|", "/"),
        result="Signed off",
        archive=archive_display,
    )
    if existing.endswith("\n") or existing == "":
        new_content = existing + row
    else:
        new_content = existing + "\n" + row
    atomic_write_text(session_log_path, new_content)


# --------------------------------------------------------------------------
# CLI: sign-in
# --------------------------------------------------------------------------

def cmd_sign_in(args, repo_root):
    paths = default_paths(repo_root)
    outcome = core_sign_in(
        repo_root,
        paths,
        tool=args.tool,
        objective=args.objective,
        resume=args.resume,
        takeover=args.takeover,
        reason=args.reason,
    )
    record = outcome["record"]
    if outcome["resumed"]:
        print("Resuming existing session for '%s'." % record["tool"])
    else:
        print("Signed in.")
    print("Session ID:      %s" % record["session_id"])
    print("Tool:            %s" % record["tool"])
    print("Objective:       %s" % record["objective"])
    print("Started:         %s" % record["started_at"])
    print("Branch:          %s" % record["branch"])
    print("Starting commit: %s" % record["start_commit"])
    if record.get("takeover", {}).get("occurred"):
        print(
            "Takeover from:   %s (reason: %s)"
            % (record["takeover"]["previous_tool"], record["takeover"]["reason"])
        )
    if record.get("starting_git_status"):
        print("\nWarning: the working tree already has uncommitted changes:")
        print(record["starting_git_status"])
    print("\n--- Previous handoff ---\n")
    print(read_text_or(paths.latest_handoff_md, "No completed handoff has been recorded yet.\n"))
    return 0


# --------------------------------------------------------------------------
# CLI: status
# --------------------------------------------------------------------------

def cmd_status(args, repo_root):
    paths = default_paths(repo_root)
    status = core_status(repo_root, paths)
    if status.get("active"):
        print("Status:          Active")
        print("Session ID:      %s" % status.get("session_id"))
        print("Tool:            %s" % status.get("tool"))
        print("Objective:       %s" % status.get("objective"))
        print("Started:         %s" % status.get("started_at"))
        print("Branch:          %s" % status.get("branch"))
        print("Starting commit: %s" % status.get("start_commit"))
    else:
        print("Status:          No active session")
    print("Current commit:  %s" % status.get("current_commit"))
    current_status = status.get("current_git_status") or "(clean)"
    print("Working tree:    %s" % current_status)
    print("\n--- Latest handoff ---\n")
    print(status.get("latest_handoff"))
    return 0


# --------------------------------------------------------------------------
# CLI: sign-off
# --------------------------------------------------------------------------

def _prompt_if_missing(value, prompt_text):
    if value is not None:
        return value
    if not sys.stdin.isatty():
        return ""
    try:
        return input(prompt_text)
    except EOFError:
        return ""


def cmd_sign_off(args, repo_root):
    paths = default_paths(repo_root)

    fields = {
        "summary": _prompt_if_missing(args.summary, "Summary: "),
        "completed": _prompt_if_missing(args.completed, "Completed work: "),
        "decisions": _prompt_if_missing(args.decisions, "Decisions made: "),
        "tests": _prompt_if_missing(
            args.tests, "Tests actually run and their results: "
        ),
        "risks": _prompt_if_missing(args.risks, "Risks or issues: "),
        "next": _prompt_if_missing(args.next, "Exact next action: "),
    }

    print(
        "Reminder: do not put secrets, tokens, passwords, or credentials in "
        "these notes.\n"
    )

    outcome = core_sign_off(repo_root, paths, fields)
    record = outcome["record"]

    print("Signed off session %s (%s)." % (record["session_id"], record["tool"]))
    print("\nFiles written:")
    for p in [
        paths.latest_handoff_md,
        paths.current_session_md,
        paths.current_session_json,
        paths.session_log_md,
        outcome["archive_json"],
        outcome["archive_md"],
    ]:
        print("  - %s" % p)
    if record["changed_files"]:
        print("\nProject files with uncommitted changes at sign-off:")
        for f in record["changed_files"]:
            print("  - %s" % f)
    else:
        print("\nNo uncommitted project changes were present at sign-off.")

    print(
        "\nThis command did not create a commit and did not push anything. "
        "To publish this handoff, show the project owner the changed files "
        "above, get explicit approval, then create a normal commit and push."
    )
    return 0


# --------------------------------------------------------------------------
# CLI: validate
# --------------------------------------------------------------------------

def cmd_validate(args, repo_root):
    checks = []

    def check(description, ok, detail=""):
        checks.append((description, ok, detail))

    for rel in REQUIRED_TOP_LEVEL_FILES + REQUIRED_SESSION_FILES + REQUIRED_SCRIPTS + REQUIRED_TOOL_INSTRUCTION_FILES:
        p = repo_root / rel
        check("Required file exists: %s" % rel, p.exists())

    check("Archive directory exists", (repo_root / "sessions" / "archive").is_dir())

    json_targets = [repo_root / "sessions" / "current-session.json",
                     repo_root / "sessions" / "templates" / "session-record.template.json"]
    archive_dir = repo_root / "sessions" / "archive"
    if archive_dir.is_dir():
        json_targets.extend(sorted(archive_dir.rglob("*.json")))
    for jf in json_targets:
        if jf.exists():
            try:
                json.loads(jf.read_text(encoding="utf-8"))
                check("Valid JSON: %s" % jf.relative_to(repo_root), True)
            except (ValueError, OSError) as exc:
                check("Valid JSON: %s" % jf.relative_to(repo_root), False, str(exc))

    template_json = repo_root / "sessions" / "templates" / "session-record.template.json"
    if template_json.exists():
        try:
            data = json.loads(template_json.read_text(encoding="utf-8"))
            missing = [k for k in RECORD_REQUIRED_KEYS if k not in data]
            check("Session record template has required keys", not missing, str(missing))
        except (ValueError, OSError) as exc:
            check("Session record template has required keys", False, str(exc))

    handoff_template = repo_root / "sessions" / "templates" / "handoff.template.md"
    if handoff_template.exists():
        text = handoff_template.read_text(encoding="utf-8")
        missing_sections = [s for s in HANDOFF_REQUIRED_SECTIONS if s not in text]
        check("Handoff template has required sections", not missing_sections, str(missing_sections))

    for rel in REQUIRED_SCRIPTS[1:]:
        p = repo_root / rel
        check("Wrapper executable: %s" % rel, p.exists() and os.access(str(p), os.X_OK))

    if os.name == "nt":
        for rel in WINDOWS_SCRIPT_WRAPPERS:
            p = repo_root / rel
            check("Windows wrapper exists: %s" % rel, p.is_file())

    archive_dir_resolved = (repo_root / "sessions" / "archive")
    check(
        "Archive path is inside the repository",
        is_within(archive_dir_resolved, repo_root),
    )

    current_session_path = repo_root / "sessions" / "current-session.json"
    if current_session_path.exists():
        try:
            data = json.loads(current_session_path.read_text(encoding="utf-8"))
            required_keys = ["schema_version", "active", "session_id", "tool", "objective", "started_at", "branch", "start_commit"]
            missing = [k for k in required_keys if k not in data]
            ok = not missing and isinstance(data.get("active"), bool)
            if data.get("active"):
                for k in ["session_id", "tool", "objective", "started_at", "branch", "start_commit"]:
                    if data.get(k) in (None, ""):
                        ok = False
            check("current-session.json structure is valid", ok, str(missing))
        except (ValueError, OSError) as exc:
            check("current-session.json structure is valid", False, str(exc))

    nested_git = []
    tmp_root = repo_root / "sessions" / ".tmp"
    for path in repo_root.rglob(".git"):
        if path == repo_root / ".git":
            continue
        if is_within(path, tmp_root):
            continue
        if ".git" in path.relative_to(repo_root).parts[:-1]:
            continue
        nested_git.append(str(path.relative_to(repo_root)))
    check("No nested .git directory exists", not nested_git, str(nested_git))

    credential_hits = []
    scan_targets = [
        repo_root / "CURRENT_SESSION.md",
        repo_root / "LATEST_HANDOFF.md",
        repo_root / "sessions" / "current-session.json",
        repo_root / "sessions" / "SESSION_LOG.md",
    ]
    if archive_dir.is_dir():
        scan_targets.extend(archive_dir.rglob("*"))
    for f in scan_targets:
        if f.is_file():
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for i, line in enumerate(text.splitlines(), start=1):
                for pattern in CREDENTIAL_PATTERNS:
                    if pattern.search(line):
                        credential_hits.append("%s:%d" % (f.relative_to(repo_root), i))
    check("No credential-like patterns in session files", not credential_hits, str(credential_hits))

    toplevel = git_rev_parse_show_toplevel(repo_root)
    try:
        git_root_ok = bool(toplevel) and Path(toplevel).resolve() == repo_root.resolve()
    except OSError:
        git_root_ok = False
    check("Git root matches repository root", git_root_ok, toplevel)

    all_ok = True
    for description, ok, detail in checks:
        mark = "PASS" if ok else "FAIL"
        if not ok:
            all_ok = False
        line = "[%s] %s" % (mark, description)
        if detail and not ok:
            line += " -- %s" % detail
        print(line)

    print("\nOverall: %s" % ("PASS" if all_ok else "FAIL"))
    return 0 if all_ok else 1


# --------------------------------------------------------------------------
# CLI: self-test
# --------------------------------------------------------------------------

def _extract_markdown_section(text, heading):
    """Return the body of a '## <heading>' section (up to the next '## '
    heading), for exact-content assertions in self-test -- checking that a
    heading exists is not enough to catch a mislabeled section body."""
    marker = "## " + heading
    start = text.find(marker)
    if start == -1:
        return None
    body_start = start + len(marker)
    next_heading = text.find("\n## ", body_start)
    body = text[body_start:] if next_heading == -1 else text[body_start:next_heading]
    return body.strip("\n")


def _build_fake_git_repo_with_known_changes(base_dir):
    """Build an isolated, throwaway git repository outside AI_Native_LC
    with a deterministic git-status shape: one modified tracked file whose
    name sorts first (leading-space status code, e.g. ' M ...') and one
    untracked file whose name sorts second ('?? ...'). This reproduces the
    exact leading-space-on-the-first-line condition the historical
    changed-file-parsing bug depended on, without touching the real
    repository's working tree. Removed by the caller when done."""
    repo = base_dir / "fake-repo"
    repo.mkdir(parents=True, exist_ok=True)

    def run(args):
        subprocess.run(
            ["git"] + args,
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
        )

    run(["init", "-b", "main"])
    run(["config", "user.email", "selftest@example.invalid"])
    run(["config", "user.name", "selftest"])
    tracked = repo / "a_tracked_file.txt"
    tracked.write_text("original\n", encoding="utf-8")
    run(["add", "a_tracked_file.txt"])
    run(["commit", "-m", "init"])
    tracked.write_text("original\nmodified\n", encoding="utf-8")
    (repo / "z_new_file.txt").write_text("new\n", encoding="utf-8")
    return repo


def _run_git_in_repo(repo_path, args):
    subprocess.run(
        ["git"] + args,
        cwd=str(repo_path),
        capture_output=True,
        text=True,
        timeout=10,
        check=True,
    )


def cmd_self_test(args, repo_root):
    tmp_root = repo_root / "sessions" / ".tmp"
    tmp_root.mkdir(parents=True, exist_ok=True)
    for stale in tmp_root.glob("selftest-*"):
        remove_tree(stale)
    sandbox = tmp_root / ("selftest-" + now_local().strftime("%Y%m%d%H%M%S%f"))
    results = []

    def record(name, ok, detail=""):
        results.append((name, ok, detail))
        mark = "PASS" if ok else "FAIL"
        line = "[%s] %s" % (mark, name)
        if detail and not ok:
            line += " -- %s" % detail
        print(line)

    try:
        sandbox_sessions_dir = sandbox / "sessions"
        (sandbox_sessions_dir / "archive").mkdir(parents=True, exist_ok=True)
        paths = SessionPaths(repo_root, base_dir=sandbox, sessions_dir=sandbox_sessions_dir)

        atomic_write_text(
            paths.current_session_json,
            dump_json(
                {
                    "schema_version": SCHEMA_VERSION,
                    "active": False,
                    "session_id": None,
                    "tool": None,
                    "objective": None,
                    "started_at": None,
                    "branch": None,
                    "start_commit": None,
                }
            ),
        )
        atomic_write_text(paths.current_session_md, render_current_session_md_inactive())
        atomic_write_text(
            paths.latest_handoff_md,
            "# Latest Handoff\n\nNo completed handoff has been recorded yet.\n",
        )
        atomic_write_text(
            paths.session_log_md,
            "# Session Log\n\n| Session | Tool | Started | Ended | Objective | Result | Archive |\n|---|---|---|---|---|---|---|\n",
        )
        record("Sandbox created under sessions/.tmp/", True)

        outcome = core_sign_in(
            repo_root, paths, tool="manual", objective="Self-test sign-in", resume=False, takeover=False, reason=None
        )
        record(
            "Simulated sign-in",
            outcome["record"]["active"] is True and outcome["record"]["tool"] == "manual",
        )

        status = core_status(repo_root, paths)
        record("Status reflects active session", status.get("active") is True and status.get("tool") == "manual")

        conflict_ok = False
        try:
            core_sign_in(
                repo_root, paths, tool="cursor", objective="Should be refused", resume=False, takeover=False, reason=None
            )
        except SessionConflict:
            conflict_ok = True
        record("Refuses a second simultaneous session", conflict_ok)

        takeover_outcome = core_sign_in(
            repo_root, paths, tool="cursor", objective="Approved takeover", resume=False, takeover=True, reason="self-test takeover"
        )
        record(
            "Approved takeover succeeds",
            takeover_outcome["record"]["tool"] == "cursor"
            and takeover_outcome["record"]["takeover"]["occurred"] is True,
        )

        signoff_outcome = core_sign_off(
            repo_root,
            paths,
            {
                "summary": "Self-test sign-off",
                "completed": "Ran automated self-test",
                "decisions": "None",
                "tests": "session_manager self-test executed",
                "risks": "None identified",
                "next": "None (self-test only)",
            },
        )
        record("Sign-off completes", signoff_outcome["record"]["active"] is False)

        archive_json = Path(signoff_outcome["archive_json"])
        archive_md = Path(signoff_outcome["archive_md"])
        record("Archive JSON created", archive_json.is_file())
        record("Archive Markdown created", archive_md.is_file())

        try:
            parsed = json.loads(archive_json.read_text(encoding="utf-8"))
            record("Archive JSON parses and has expected keys", "session_id" in parsed and "tool" in parsed)
        except (ValueError, OSError) as exc:
            record("Archive JSON parses and has expected keys", False, str(exc))

        md_text = archive_md.read_text(encoding="utf-8")
        missing_sections = [s for s in HANDOFF_REQUIRED_SECTIONS if s not in md_text]
        record("Archive Markdown has required sections", not missing_sections, str(missing_sections))

        # --- Regression: archive path must not double "archive/archive"
        # and must match the exact expected relative path (bug: d3fe179).
        session_log_text = read_text_or(paths.session_log_md)
        expected_archive_display = "sessions/archive/" + str(
            archive_md.relative_to(paths.archive_dir)
        ).replace(os.sep, "/")
        record(
            "Session log records the correct, non-doubled archive path",
            "archive/archive" not in session_log_text
            and expected_archive_display in session_log_text,
            "expected %r in session log" % expected_archive_display,
        )

        # --- Regression: "Unfinished work" must have the exact expected
        # content, and must not be mislabeled with other sections' text
        # (bug: d3fe179).
        unfinished_body = _extract_markdown_section(md_text, "Unfinished work")
        expected_unfinished = (
            "Not separately recorded for this session — see 'Exact next action' below."
        )
        record(
            "Unfinished work section has the exact expected content",
            unfinished_body == expected_unfinished,
            "got %r" % unfinished_body,
        )
        record(
            "Unfinished work is not mislabeled with the sign-off summary",
            unfinished_body != signoff_outcome["record"]["notes"],
        )
        record(
            "Unfinished work is not mislabeled with completed-work text",
            unfinished_body not in signoff_outcome["record"]["completed"],
        )

        # --- Regression: changed-file parsing must not lose the first
        # character of the first changed filename when the first git
        # status line has a leading space (bug: d3fe179). Uses an
        # isolated, throwaway git repo outside AI_Native_LC so the
        # expected filenames are fully deterministic.
        fake_repo = None
        try:
            fake_repo = _build_fake_git_repo_with_known_changes(sandbox)
            cf_signin = core_sign_in(
                fake_repo,
                paths,
                tool="manual",
                objective="Self-test changed-file parsing",
                resume=False,
                takeover=False,
                reason=None,
            )
            record(
                "Changed-file regression: sign-in against fake repo succeeds",
                cf_signin["record"]["active"] is True,
            )
            cf_signoff = core_sign_off(
                fake_repo,
                paths,
                {
                    "summary": "Self-test changed-file parsing",
                    "completed": "N/A",
                    "decisions": "N/A",
                    "tests": "N/A",
                    "risks": "N/A",
                    "next": "N/A",
                },
            )
            record(
                "Changed-file regression: sign-off records exact expected filenames",
                cf_signoff["record"]["changed_files"] == ["a_tracked_file.txt", "z_new_file.txt"],
                "got %r" % cf_signoff["record"]["changed_files"],
            )

            _run_git_in_repo(fake_repo, ["checkout", "main"])
            cf_signin_on_branch = core_sign_in(
                fake_repo,
                paths,
                tool="manual",
                objective="Self-test branch-refresh regression",
                resume=False,
                takeover=False,
                reason=None,
            )
            record(
                "Branch refresh regression: sign-in on tracked branch succeeds",
                cf_signin_on_branch["record"]["active"] is True,
            )
            _run_git_in_repo(fake_repo, ["checkout", "-b", "post-signin-branch"])
            cf_signoff = core_sign_off(
                fake_repo,
                paths,
                {
                    "summary": "Self-test branch refresh regression",
                    "completed": "N/A",
                    "decisions": "N/A",
                    "tests": "N/A",
                    "risks": "N/A",
                    "next": "N/A",
                },
            )
            record(
                "Branch refresh regression: sign-off records post-sign-in branch",
                cf_signoff["record"]["branch"] == "post-signin-branch",
                "got %r" % cf_signoff["record"]["branch"],
            )
        finally:
            if fake_repo is not None and fake_repo.exists():
                remove_tree(fake_repo)

        final_current = load_json(paths.current_session_json)
        record("Sandbox session reset to inactive after sign-off", final_current.get("active") is False)

        real_paths = default_paths(repo_root)
        real_current = load_json(real_paths.current_session_json)
        record(
            "Real current-session.json untouched by self-test",
            real_current.get("session_id") is None or "selftest" not in str(real_current.get("session_id")),
        )

    finally:
        if sandbox.exists():
            remove_tree(sandbox)
        record("Temporary sandbox removed", not sandbox.exists())

    all_ok = all(ok for _, ok, _ in results)
    print("\nOverall: %s" % ("PASS" if all_ok else "FAIL"))
    return 0 if all_ok else 1


# --------------------------------------------------------------------------
# Argument parsing
# --------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        description="Cross-tool session sign-in / sign-off manager for AI_Native_LC."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_in = sub.add_parser("sign-in", help="Start or resume a work session.")
    p_in.add_argument("--tool", required=True, choices=ALLOWED_TOOLS)
    p_in.add_argument("--objective", required=True)
    p_in.add_argument("--resume", action="store_true")
    p_in.add_argument("--takeover", action="store_true")
    p_in.add_argument("--reason", default=None)

    sub.add_parser("status", help="Show the current session status.")

    p_off = sub.add_parser("sign-off", help="End the active session and prepare a handoff.")
    p_off.add_argument("--summary", default=None)
    p_off.add_argument("--completed", default=None)
    p_off.add_argument("--decisions", default=None)
    p_off.add_argument("--tests", default=None)
    p_off.add_argument("--risks", default=None)
    p_off.add_argument("--next", default=None)

    sub.add_parser("validate", help="Validate the session-continuity setup.")
    sub.add_parser("self-test", help="Run an isolated self-test using sessions/.tmp/.")

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    repo_root = find_repo_root()
    try:
        assert_repo_context(repo_root)
    except SessionError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 2

    try:
        if args.command == "sign-in":
            return cmd_sign_in(args, repo_root)
        if args.command == "status":
            return cmd_status(args, repo_root)
        if args.command == "sign-off":
            return cmd_sign_off(args, repo_root)
        if args.command == "validate":
            return cmd_validate(args, repo_root)
        if args.command == "self-test":
            return cmd_self_test(args, repo_root)
    except SessionError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    sys.exit(main())
