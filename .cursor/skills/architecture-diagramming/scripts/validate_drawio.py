#!/usr/bin/env python3
"""Validate SkillFoundry Draw.io structure without generating or rewriting it."""
from __future__ import annotations

import argparse
import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TAG_RE = re.compile(r"<[^>]+>")


def _text(value: str | None) -> str:
    return TAG_RE.sub("", html.unescape(value or "")).strip()


def validate(
    path: Path,
    require_edges: bool = False,
    require_labeled_edges: bool = False,
    require_scope_label: bool = False,
) -> list[str]:
    errors: list[str] = []
    if path.suffix.lower() != ".drawio":
        errors.append("file extension must be .drawio")
    try:
        root = ET.parse(path).getroot()
    except Exception as exc:
        return [f"XML parse failed: {exc}"]
    if root.tag != "mxfile":
        errors.append(f"root element must be mxfile, got {root.tag!r}")
    diagrams = root.findall("diagram")
    if not diagrams:
        errors.append("mxfile contains no diagram element")
        return errors

    models = [m for d in diagrams if (m := d.find("mxGraphModel")) is not None]
    if not models:
        errors.append("no uncompressed mxGraphModel found; SkillFoundry diagram workflow expects editable XML")
        return errors

    vertices: list[ET.Element] = []
    edges: list[ET.Element] = []
    ids: set[str] = set()
    for model in models:
        graph_root = model.find("root")
        if graph_root is None:
            errors.append("mxGraphModel missing root")
            continue
        cells = list(graph_root.iter("mxCell"))
        ids.update(c.get("id") for c in cells if c.get("id"))
        vertices.extend(c for c in cells if c.get("vertex") == "1")
        edges.extend(c for c in cells if c.get("edge") == "1")

    if not vertices:
        errors.append("diagram contains no vertex cells")
    if require_edges and not edges:
        errors.append("diagram contains no edge cells")

    if require_labeled_edges:
        for edge in edges:
            eid = edge.get("id", "<unknown>")
            source, target = edge.get("source"), edge.get("target")
            if not source or not target:
                errors.append(f"edge {eid} is missing source or target")
            elif source not in ids or target not in ids:
                errors.append(f"edge {eid} references a missing source or target")
            if not _text(edge.get("value")):
                errors.append(f"edge {eid} has no relationship label")

    if require_scope_label:
        visible = " ".join(_text(c.get("value")) for c in vertices).lower()
        if not any(word in visible for word in ("architecture", "capability", "stakeholder", "data", "uml", "archimate", "context", "overview")):
            errors.append("diagram has no obvious architecture scope/title label")
    return errors


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--require-edges", action="store_true")
    p.add_argument("--require-labeled-edges", action="store_true")
    p.add_argument("--require-scope-label", action="store_true")
    p.add_argument("path")
    a = p.parse_args()
    path = Path(a.path)
    errors = validate(path, a.require_edges, a.require_labeled_edges, a.require_scope_label)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
