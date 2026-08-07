#!/usr/bin/env python3
"""Create a portable Markdown workspace for an AI-native consulting engagement."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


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


def build_files(customer: str, initiative: str) -> dict[str, str]:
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a Markdown knowledge base for a customer engagement."
    )
    parser.add_argument("--root", required=True, help="Parent directory for the workspace")
    parser.add_argument("--customer", required=True, help="Customer name")
    parser.add_argument("--initiative", required=True, help="Initiative or engagement name")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing generated Markdown files",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    workspace_name = f"{slugify(args.customer)}--{slugify(args.initiative)}"
    workspace = Path(args.root).expanduser().resolve() / workspace_name
    workspace.mkdir(parents=True, exist_ok=True)

    for directory in ("meetings", "workshops", "sources", "deliverables"):
        (workspace / directory).mkdir(exist_ok=True)

    created = 0
    skipped = 0
    for filename, content in build_files(args.customer, args.initiative).items():
        path = workspace / filename
        if path.exists() and not args.force:
            skipped += 1
            continue
        path.write_text(content, encoding="utf-8")
        created += 1

    print(f"Workspace: {workspace}")
    print(f"Created or updated files: {created}")
    print(f"Skipped existing files: {skipped}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
