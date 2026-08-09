#!/usr/bin/env python3
"""Shared artifact output paths for artifact-producing skills.

Contract: active project -> standard Deliverables subdirectories.
Reads ~/.ai-native-lc/work-context.json only — no coupling to any skill.

If no active project exists, callers must not guess a customer location.
Use require_active_project() or resolve_artifact_path() and handle
ArtifactOutputError, or ask the user to open/create a project or pass an
explicit output path.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from work_project_layout import LAYOUT_LEGACY, LAYOUT_WORK, detect_layout

WORK_CONTEXT_PATH = Path.home() / ".ai-native-lc" / "work-context.json"
WORK_CONTEXT_SCHEMA = 1

ARTIFACT_PRESENTATION = "presentation"
ARTIFACT_DOCUMENT = "document"
ARTIFACT_PDF = "pdf"
ARTIFACT_DIAGRAM = "diagram"
ARTIFACT_OTHER = "other"

ARTIFACT_TYPES = (
    ARTIFACT_PRESENTATION,
    ARTIFACT_DOCUMENT,
    ARTIFACT_PDF,
    ARTIFACT_DIAGRAM,
    ARTIFACT_OTHER,
)

# Subfolder names under Deliverables/ (work layout) or deliverables/ (legacy).
ARTIFACT_SUBFOLDERS: dict[str, str] = {
    ARTIFACT_PRESENTATION: "Presentations",
    ARTIFACT_DOCUMENT: "Documents",
    ARTIFACT_PDF: "PDFs",
    ARTIFACT_DIAGRAM: "Diagrams",
    ARTIFACT_OTHER: "Other",
}

NO_ACTIVE_PROJECT_GUIDANCE = """\
No active consultant project is set.

Either:
  1. Open or create a project (e.g. ./scripts/project-context open "<name>")
  2. Ask the user to select or create a project before saving artifacts
  3. Use an explicit output path the user chose (skill-specific flag)

Artifact-producing skills must not guess a customer output location."""


class ArtifactOutputError(Exception):
    """Expected failure: no active project or invalid artifact request."""


def _sanitize_filename(name: str) -> str:
    cleaned = name.strip().replace("\\", "/").split("/")[-1]
    if not cleaned or cleaned in {".", ".."}:
        raise ArtifactOutputError("Filename must be a plain file name, not a path.")
    if re.search(r"[^\w.\- ()]", cleaned):
        raise ArtifactOutputError("Filename contains unsupported characters: %r" % cleaned)
    return cleaned


def load_active_project_path() -> Path | None:
    """Return the active project root from work-context, or None."""
    if not WORK_CONTEXT_PATH.is_file():
        return None
    data = json.loads(WORK_CONTEXT_PATH.read_text(encoding="utf-8"))
    if data.get("schema_version") != WORK_CONTEXT_SCHEMA:
        return None
    active = data.get("active_project")
    if not active:
        return None
    path = Path(active["path"]).expanduser()
    if not path.is_dir():
        return None
    return path.resolve()


def require_active_project() -> Path:
    path = load_active_project_path()
    if path is None:
        raise ArtifactOutputError(NO_ACTIVE_PROJECT_GUIDANCE)
    return path


def deliverables_root(project_root: Path) -> Path:
    layout = detect_layout(project_root)
    if layout == LAYOUT_WORK:
        return project_root / "Deliverables"
    if layout == LAYOUT_LEGACY:
        return project_root / "deliverables"
    return project_root / "Deliverables"


def artifact_output_directory(project_root: Path, artifact_type: str) -> Path:
    if artifact_type not in ARTIFACT_SUBFOLDERS:
        raise ArtifactOutputError(
            "Unknown artifact type %r. Expected one of: %s"
            % (artifact_type, ", ".join(ARTIFACT_TYPES))
        )
    subfolder = ARTIFACT_SUBFOLDERS[artifact_type]
    return deliverables_root(project_root) / subfolder


def resolve_artifact_path(
    artifact_type: str,
    filename: str,
    *,
    project_root: Path | None = None,
    create_dirs: bool = True,
) -> Path:
    """Resolve a full output file path for an artifact type."""
    root = project_root.resolve() if project_root else require_active_project()
    safe_name = _sanitize_filename(filename)
    out_dir = artifact_output_directory(root, artifact_type)
    if create_dirs:
        out_dir.mkdir(parents=True, exist_ok=True)
    return (out_dir / safe_name).resolve()


def list_deliverable_directories(*, project_root: Path | None = None) -> dict[str, str]:
    root = project_root if project_root else require_active_project()
    return {
        artifact_type: str(artifact_output_directory(root, artifact_type))
        for artifact_type in ARTIFACT_TYPES
    }


def cmd_resolve(args: argparse.Namespace) -> int:
    try:
        root = Path(args.project_root).expanduser().resolve() if args.project_root else None
        path = resolve_artifact_path(args.artifact_type, args.filename, project_root=root)
        print(path)
        return 0
    except ArtifactOutputError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1


def cmd_dirs(args: argparse.Namespace) -> int:
    try:
        root = Path(args.project_root).expanduser().resolve() if args.project_root else None
        if root is None:
            root = require_active_project()
        else:
            root = root.resolve()
        mapping = list_deliverable_directories(project_root=root)
        print("Project: %s" % root)
        for artifact_type, directory in mapping.items():
            print("%s: %s" % (artifact_type, directory))
        return 0
    except ArtifactOutputError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1


def cmd_check(args: argparse.Namespace) -> int:
    try:
        root = load_active_project_path()
        if root is None:
            raise ArtifactOutputError(NO_ACTIVE_PROJECT_GUIDANCE)
        artifact_output_directory(root, args.artifact_type)
        print("OK: active project %s" % root.name)
        return 0
    except ArtifactOutputError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Resolve standard deliverable output paths for artifact-producing skills."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_resolve = sub.add_parser("resolve", help="Print full output path for an artifact file.")
    p_resolve.add_argument(
        "artifact_type",
        choices=ARTIFACT_TYPES,
        help="presentation, document, pdf, diagram, or other",
    )
    p_resolve.add_argument(
        "-f",
        "--filename",
        required=True,
        help="output file name only (e.g. Executive Summary.pptx)",
    )
    p_resolve.add_argument(
        "--project-root",
        help="override active project (maintainers/tests only)",
    )
    p_resolve.set_defaults(func=cmd_resolve)

    p_dirs = sub.add_parser("dirs", help="List standard deliverable directories for active project.")
    p_dirs.add_argument("--project-root", help="override active project (maintainers/tests only)")
    p_dirs.set_defaults(func=cmd_dirs)

    p_check = sub.add_parser("check", help="Exit 0 when active project can receive this artifact type.")
    p_check.add_argument("artifact_type", choices=ARTIFACT_TYPES)
    p_check.set_defaults(func=cmd_check)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
