#!/usr/bin/env python3
"""Validate basic Draw.io XML structure without generating or rewriting it."""
from __future__ import annotations
import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def validate(path: Path, require_edges: bool = False) -> list[str]:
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
    models = []
    for diagram in diagrams:
        model = diagram.find("mxGraphModel")
        if model is not None:
            models.append(model)
    if not models:
        errors.append("no uncompressed mxGraphModel found; SkillFoundry diagram workflow expects editable XML")
        return errors
    vertices = edges = 0
    for model in models:
        graph_root = model.find("root")
        if graph_root is None:
            errors.append("mxGraphModel missing root")
            continue
        for cell in graph_root.iter("mxCell"):
            vertices += 1 if cell.get("vertex") == "1" else 0
            edges += 1 if cell.get("edge") == "1" else 0
    if vertices == 0:
        errors.append("diagram contains no vertex cells")
    if require_edges and edges == 0:
        errors.append("diagram contains no edge cells")
    return errors


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--require-edges", action="store_true")
    p.add_argument("path")
    a = p.parse_args()
    path = Path(a.path)
    errors = validate(path, a.require_edges)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {path}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
