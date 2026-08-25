from __future__ import annotations

import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from project_identity import (
    ProjectIdentityError,
    find_duplicate_project_id,
    read_project_identity as read_canonical_project_identity,
)
from sf_work_intelligence import WorkIntelligenceError, validate_approved_work_record


class ProjectBindingError(ValueError):
    """Raised when a Task Cockpit project reference is not authoritative."""


def read_project_identity(project_root: str | Path) -> dict[str, str]:
    root = Path(project_root).expanduser().resolve()
    try:
        identity = read_canonical_project_identity(root)
    except ProjectIdentityError as exc:
        raise ValueError(str(exc)) from exc
    if identity is None:
        raise ValueError("project identity file not found")
    return {"project_id": str(identity["project_id"]), "project": str(identity["project_slug_at_creation"])}


def validate_project_binding(
    project_root: str | Path,
    *,
    project_id: str = "",
    project: str = "",
    work_item_id: str,
    source_ref: str,
) -> dict[str, str]:
    """Return a canonical project/work binding or fail before state mutation."""
    root = Path(project_root).expanduser().resolve()
    identity = read_project_identity(root)
    duplicate = find_duplicate_project_id(root, identity["project_id"])
    if duplicate is not None:
        raise ProjectBindingError(
            f"duplicate immutable project identity found at {root} and {duplicate}"
        )
    requested_id = project_id.strip()
    requested_label = project.strip()
    if requested_id and requested_id != identity["project_id"]:
        raise ProjectBindingError("project_id does not match the canonical project root identity")
    if requested_label and requested_label != identity["project"]:
        raise ProjectBindingError("project label does not match the canonical project root identity")
    item_id = work_item_id.strip()
    if not item_id:
        raise ProjectBindingError("project binding requires a canonical work_item_id")
    raw_ref = source_ref.strip()
    if not raw_ref:
        raise ProjectBindingError("project binding requires an approved work-record source_ref")
    reference = Path(raw_ref)
    if reference.is_absolute() or any(part == ".." for part in reference.parts):
        raise ProjectBindingError("project work-record source_ref must be a contained relative path")
    resolved = (root / reference).resolve()
    approved_root = (root / "Context" / "work-intelligence" / "approved").resolve()
    try:
        resolved.relative_to(approved_root)
    except ValueError as exc:
        raise ProjectBindingError("project work-record source_ref is outside approved Work Intelligence") from exc
    if not resolved.is_file() or resolved.suffix.lower() != ".json":
        raise ProjectBindingError("project work-record source_ref must resolve to an approved JSON record")
    try:
        raw_record = json.loads(resolved.read_text(encoding="utf-8"))
        record = validate_approved_work_record(raw_record, root)
    except (OSError, json.JSONDecodeError, WorkIntelligenceError) as exc:
        raise ProjectBindingError(f"project work-record source_ref is not a valid approved record: {exc}") from exc
    if record["project_id"] != identity["project_id"]:
        raise ProjectBindingError("approved work record project_id does not match the canonical project root identity")
    if record["item"]["item_id"] != item_id:
        raise ProjectBindingError("approved work record does not match work_item_id")
    return {
        "project_id": identity["project_id"],
        "project": identity["project"],
        "work_item_id": item_id,
        "source_ref": resolved.relative_to(root).as_posix(),
        "project_root_ref": str(root),
    }


def discover_project_roots(search_roots: list[str | Path]) -> list[Path]:
    """Discover identity-bearing project roots without creating a registry."""
    discovered: set[Path] = set()
    for raw_root in search_roots:
        search_root = Path(raw_root).expanduser().resolve()
        if not search_root.is_dir():
            continue
        for marker in search_root.glob("**/.skillfoundry/project.json"):
            candidate = marker.parent.parent.resolve()
            try:
                candidate.relative_to(search_root)
                identity = read_project_identity(candidate)
            except (ValueError, OSError):
                continue
            if identity:
                discovered.add(candidate)
    return sorted(discovered, key=lambda path: str(path).lower())


def resolve_stored_project_binding(
    *,
    project_root_ref: str,
    project_id: str,
    project: str,
    work_item_id: str,
    source_ref: str,
    discovered_roots: list[Path],
) -> dict[str, str]:
    """Reconnect derived state to exactly one canonical project authority."""
    requested_id = project_id.strip()
    if not requested_id:
        raise ProjectBindingError("stored project binding requires immutable project_id")

    candidates: set[Path] = set()
    raw_ref = project_root_ref.strip()
    if raw_ref:
        referenced = Path(raw_ref).expanduser().resolve()
        if referenced.exists():
            identity = read_project_identity(referenced)
            if identity["project_id"] != requested_id:
                raise ProjectBindingError(
                    "stored project_root_ref does not match immutable project_id"
                )
            candidates.add(referenced)

    for root in discovered_roots:
        try:
            identity = read_project_identity(root)
        except ValueError:
            continue
        if identity["project_id"] == requested_id:
            candidates.add(root)

    if not candidates:
        raise ProjectBindingError(
            "stored project binding cannot resolve a canonical project root"
        )
    if len(candidates) != 1:
        locations = ", ".join(str(path) for path in sorted(candidates))
        raise ProjectBindingError(
            f"stored project binding is ambiguous across duplicate identities: {locations}"
        )
    return validate_project_binding(
        candidates.pop(),
        project_id=requested_id,
        project=project,
        work_item_id=work_item_id,
        source_ref=source_ref,
    )
