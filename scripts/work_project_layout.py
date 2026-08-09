#!/usr/bin/env python3
"""Shared work-project layout helpers for initializer and project context."""

from __future__ import annotations

from pathlib import Path

LAYOUT_WORK = "work"
LAYOUT_LEGACY = "legacy"


def detect_layout(project_root: Path) -> str:
    if (project_root / "Context").is_dir():
        return LAYOUT_WORK
    if (project_root / "00-engagement-charter.md").is_file():
        return LAYOUT_LEGACY
    return LAYOUT_WORK


def context_directory(project_root: Path, layout: str | None = None) -> Path:
    resolved = layout or detect_layout(project_root)
    if resolved == LAYOUT_WORK:
        return project_root / "Context"
    return project_root


def handoffs_directory(project_root: Path) -> Path:
    """Preferred portable handoff folder inside a project."""
    root = project_root.resolve()
    layout = detect_layout(root)
    if layout == LAYOUT_WORK:
        return root / "Working" / "handoffs"
    return root / "Working" / "handoffs"


def project_areas(project_root: Path) -> dict[str, str | None]:
    """Return consultant-facing area paths for an existing project."""
    root = project_root.resolve()
    layout = detect_layout(root)

    if layout == LAYOUT_WORK:
        return {
            "layout": layout,
            "project_root": str(root),
            "inbox": str(root / "Inbox") if (root / "Inbox").is_dir() else None,
            "sources": str(root / "Sources") if (root / "Sources").is_dir() else None,
            "context": str(root / "Context") if (root / "Context").is_dir() else None,
            "working": str(root / "Working") if (root / "Working").is_dir() else None,
            "handoffs": str(root / "Working" / "handoffs")
            if (root / "Working" / "handoffs").is_dir()
            else None,
            "deliverables": str(root / "Deliverables") if (root / "Deliverables").is_dir() else None,
        }

    return {
        "layout": layout,
        "project_root": str(root),
        "inbox": None,
        "sources": str(root / "sources") if (root / "sources").is_dir() else None,
        "context": str(root),
        "working": str(root / "meetings") if (root / "meetings").is_dir() else str(root),
        "deliverables": str(root / "deliverables") if (root / "deliverables").is_dir() else None,
    }
