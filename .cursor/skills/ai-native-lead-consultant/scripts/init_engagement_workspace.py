#!/usr/bin/env python3
"""Create a portable Markdown workspace for an AI-native consulting engagement.

Supports two layouts:

- work (default): consultant Work area with Inbox, Sources, Context,
  Working, and Deliverables under Work/Projects/<customer>--<initiative>/
- legacy: flat numbered context files plus meetings/, workshops/, sources/,
  deliverables/ at the project root (backward compatible)

Consultants need only supply customer and initiative names. The default
projects root (Work/Projects/ beside SkillFoundry) is inferred automatically.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Add repository scripts directory so layout helpers resolve when run directly.
_REPO_ROOT = Path(__file__).resolve().parents[4]
_SCRIPTS_DIR = _REPO_ROOT / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from work_project_layout import LAYOUT_LEGACY, LAYOUT_WORK, context_directory, detect_layout
from project_identity import ProjectIdentityError, ensure_project_identity

WORK_AREA_SEGMENTS = ("Work", "Projects")

SOURCES_CATEGORIES = (
    "Documents",
    "Presentations",
    "PDFs",
    "Transcripts",
    "Emails",
    "Data",
    "Other",
)

DELIVERABLES_CATEGORIES = (
    "Presentations",
    "Documents",
    "PDFs",
    "Diagrams",
    "Other",
)

AREA_READMES: dict[str, str] = {
    "Inbox": (
        "# Inbox\n\n"
        "Drop **anything** here first — no classification needed.\n\n"
        "Exports, uploads, ad-hoc files, and incoming material can all start "
        "in Inbox. The AI can help sort and index them later into **Sources**, "
        "**Working**, **Context**, or **Deliverables**.\n"
    ),
    "Sources": (
        "# Sources\n\n"
        "Reviewed and indexed reference material for this engagement.\n\n"
        "Subfolders are **optional hints** — file things where convenient, or "
        "leave material in **Inbox** until reviewed.\n\n"
        "Record new sources in `Context/01-source-index.md`.\n"
    ),
    "Working": (
        "# Working\n\n"
        "Drafts, intermediate analyses, meeting notes, and work in progress.\n\n"
        "Promote stable outputs to **Deliverables** when ready for review or "
        "delivery.\n"
    ),
    "Deliverables": (
        "# Deliverables\n\n"
        "Material intended to be reviewed, presented, or delivered.\n\n"
        "Subfolders are **optional destinations** — use whichever fits, or "
        "place files here directly.\n"
    ),
}


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "engagement"


def frontmatter(title: str, customer: str, initiative: str) -> str:
    return (
        f"# {title}\n\n"
        f"**Customer:** {customer}\n\n"
        f"**Initiative:** {initiative}\n\n"
        f"**Status:** Draft\n\n"
    )


def build_context_files(customer: str, initiative: str) -> dict[str, str]:
    return {
        "00-engagement-charter.md": frontmatter("Engagement Charter", customer, initiative)
        + "## Purpose and desired outcomes\n\n## Sponsor and stakeholders\n\n## Scope and non-scope\n\n## Success criteria\n\n## Current phase\n\n## Governance and constraints\n",
        "01-source-index.md": frontmatter("Source Index", customer, initiative)
        + "| Source | Type | Date | Origin | Customer/Public | Location | Relevance | Reliability notes |\n|---|---|---|---|---|---|---|---|\n",
        "02-customer-context.md": frontmatter("Customer Context", customer, initiative)
        + "## Company strategy\n\n## Industry and market context\n\n## Business model and performance\n\n## Digital initiatives\n\n## Competitors\n\n## Executive priorities\n\n## Customer terminology\n",
        "03-project-context.md": frontmatter("Project Context", customer, initiative)
        + "## Engagement history\n\n## Scope and phases\n\n## Team and responsibilities\n\n## Timeline and status\n\n## Dependencies and changes\n",
        "04-business-context.md": frontmatter("Business Context", customer, initiative)
        + "## Business goals\n\n## Initiatives\n\n## Capabilities\n\n## Processes and pain points\n\n## Root causes and constraints\n\n## Use cases\n\n## Expected business value\n",
        "05-stakeholders.md": frontmatter("Stakeholders", customer, initiative)
        + "| Stakeholder | Role | Influence | Interests | Desired outcomes | Concerns | Decision authority | Change impact | Engagement approach |\n|---|---|---|---|---|---|---|---|---|\n",
        "06-evidence-and-insights.md": frontmatter("Evidence and Insights", customer, initiative)
        + "## Evidence\n\n## Interpretations\n\n## Hypotheses\n\n## Recommendations\n\n## Source traceability\n",
        "07-decisions.md": frontmatter("Decision Log", customer, initiative)
        + "| Date | Decision | Owner | Rationale | Alternatives | Implications | Dependencies | Supersedes |\n|---|---|---|---|---|---|---|---|\n",
        "08-risks-assumptions-issues.md": frontmatter("Risks, Assumptions, and Issues", customer, initiative)
        + "| Type | Statement | Evidence | Likelihood/Confidence | Impact | Mitigation or validation | Owner | Status |\n|---|---|---|---|---|---|---|---|\n",
        "09-actions-and-open-questions.md": frontmatter("Actions and Open Questions", customer, initiative)
        + "| Type | Item | Rationale | Owner | Due | Status | Decision or outcome enabled |\n|---|---|---|---|---|---|---|\n",
        "10-value-framework.md": frontmatter("Value Framework", customer, initiative)
        + "| Outcome | Baseline | Target | KPI | Data source | Owner | Review cadence |\n|---|---:|---:|---|---|---|---|\n\n## Benefit hypotheses\n\n## Adoption measures\n\n## Value risks and dependencies\n\n## Realized results\n",
        "11-architecture-and-operating-model.md": frontmatter("Architecture and Operating Model", customer, initiative)
        + "## Business and capability view\n\n## Process and workflow view\n\n## Information and data view\n\n## Application and integration view\n\n## Governance and operating responsibilities\n\n## Change and adoption view\n\n## Architecture decisions and diagrams\n",
        "12-roadmap.md": frontmatter("Roadmap", customer, initiative)
        + "## North Star and principles\n\n## Phases and workstreams\n\n## Dependencies and decision gates\n\n## Ownership\n\n## Risks\n\n## Value milestones\n",
    }


def find_skillfoundry_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "START_HERE.md").is_file() and (parent / "skill-foundry-central").is_dir():
            return parent
    return here.parents[4]


def default_work_projects_root() -> Path:
    return find_skillfoundry_root().parent.joinpath(*WORK_AREA_SEGMENTS)


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _write_readme_if_missing(path: Path, content: str, force: bool) -> None:
    readme = path / "README.md"
    if force or not readme.exists():
        readme.write_text(content, encoding="utf-8")


def write_context_files(
    context_dir: Path,
    customer: str,
    initiative: str,
    force: bool,
) -> tuple[int, int]:
    context_dir.mkdir(parents=True, exist_ok=True)
    created = 0
    skipped = 0
    for filename, content in build_context_files(customer, initiative).items():
        path = context_dir / filename
        if path.exists() and not force:
            skipped += 1
            continue
        path.write_text(content, encoding="utf-8")
        created += 1
    return created, skipped


def create_work_layout(project_root: Path, force: bool) -> None:
    for area in ("Inbox", "Sources", "Working", "Deliverables"):
        area_dir = project_root / area
        _ensure_dir(area_dir)
        _write_readme_if_missing(area_dir, AREA_READMES[area], force)

    _ensure_dir(project_root / "Working" / "handoffs")

    for category in SOURCES_CATEGORIES:
        _ensure_dir(project_root / "Sources" / category)

    for category in DELIVERABLES_CATEGORIES:
        _ensure_dir(project_root / "Deliverables" / category)

    _ensure_dir(project_root / "Context")


def create_legacy_layout(project_root: Path) -> None:
    for directory in ("meetings", "workshops", "sources", "deliverables"):
        _ensure_dir(project_root / directory)


def create_engagement_project(
    customer: str,
    initiative: str,
    *,
    root: Path | None = None,
    layout: str = LAYOUT_WORK,
    force: bool = False,
) -> dict[str, object]:
    """Create a project and return paths and counts (for agents and maintainers)."""
    if root is not None:
        projects_root = root.expanduser().resolve()
    elif layout == LAYOUT_WORK:
        projects_root = default_work_projects_root()
    else:
        raise ValueError("--root is required when using legacy layout")

    workspace_name = f"{slugify(customer)}--{slugify(initiative)}"
    project_root = projects_root / workspace_name
    project_root.mkdir(parents=True, exist_ok=True)

    if layout == LAYOUT_WORK:
        create_work_layout(project_root, force)
    else:
        create_legacy_layout(project_root)

    context_dir = context_directory(project_root, layout)
    created, skipped = write_context_files(context_dir, customer, initiative, force)
    try:
        identity = ensure_project_identity(project_root)
    except ProjectIdentityError as exc:
        raise ValueError(str(exc)) from exc

    return {
        "layout": layout,
        "projects_root": projects_root,
        "project_root": project_root,
        "project_id": identity["project_id"],
        "identity_file": Path(identity["identity_file"]),
        "context_dir": context_dir,
        "created": created,
        "skipped": skipped,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a Markdown knowledge base for a customer engagement."
    )
    parser.add_argument(
        "--root",
        help=(
            "Parent directory for project folders. Defaults to "
            "Work/Projects/ beside the SkillFoundry repository."
        ),
    )
    parser.add_argument("--customer", required=True, help="Customer name")
    parser.add_argument("--initiative", required=True, help="Initiative or engagement name")
    parser.add_argument(
        "--layout",
        choices=(LAYOUT_WORK, LAYOUT_LEGACY),
        default=LAYOUT_WORK,
        help="Project layout: work (default) or legacy (backward compatible)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing generated Markdown files and area README files",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.root).expanduser().resolve() if args.root else None
    if root is None and args.layout == LAYOUT_LEGACY:
        print(
            "Error: --root is required when using --layout legacy.",
            file=sys.stderr,
        )
        return 1

    try:
        result = create_engagement_project(
            args.customer,
            args.initiative,
            root=root,
            layout=args.layout,
            force=args.force,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Layout: {result['layout']}")
    print(f"Projects root: {result['projects_root']}")
    print(f"Project: {result['project_root']}")
    print(f"Immutable project id: {result['project_id']}")
    print(f"Project identity: {result['identity_file']}")
    print(f"Context directory: {result['context_dir']}")
    print(f"Created or updated context files: {result['created']}")
    print(f"Skipped existing context files: {result['skipped']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
