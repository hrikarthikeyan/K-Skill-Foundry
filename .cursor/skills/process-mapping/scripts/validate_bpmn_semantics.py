#!/usr/bin/env python3
"""Small deterministic BPMN-on-Draw.io semantic safety check.

It does not pretend to prove BPMN 2.0 conformance. It catches structural defects
that are objective in the Draw.io XML and leaves methodology/notation judgment
to the existing process-mapping references and agent review.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TAG_RE = re.compile(r"<[^>]+>")


def clean(value: str | None) -> str:
    return TAG_RE.sub("", html.unescape(value or "")).strip()


def validate(path: Path) -> list[str]:
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        return [f"invalid Draw.io XML: {exc}"]

    cells = root.findall(".//mxCell")
    ids = {c.get("id") for c in cells if c.get("id")}
    vertices = [c for c in cells if c.get("vertex") == "1"]
    edges = [c for c in cells if c.get("edge") == "1"]
    errors: list[str] = []

    bpmn_vertices = [c for c in vertices if "mxgraph.bpmn" in c.get("style", "").lower()]
    if not bpmn_vertices:
        errors.append("no BPMN shapes detected")
        return errors

    labels = [clean(c.get("value")).lower() for c in bpmn_vertices]
    event_cells = [c for c in bpmn_vertices if "mxgraph.bpmn.event" in c.get("style", "").lower()]
    event_labels = [clean(c.get("value")).lower() for c in event_cells]
    if not any("start" in label for label in event_labels):
        errors.append("no start event detected")
    if not any("end" in label for label in event_labels):
        errors.append("no end event detected")

    task_cells = [c for c in bpmn_vertices if "mxgraph.bpmn.task" in c.get("style", "").lower()]
    for c in task_cells:
        if not clean(c.get("value")):
            errors.append(f"task {c.get('id', '<unknown>')} is unlabeled")

    for c in edges:
        cid = c.get("id", "<unknown>")
        source, target = c.get("source"), c.get("target")
        if not source or not target:
            errors.append(f"flow {cid} is missing source or target")
            continue
        if source not in ids or target not in ids:
            errors.append(f"flow {cid} references a missing source or target")

    if len(task_cells) == 0:
        errors.append("no BPMN task/activity detected")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("drawio", type=Path)
    args = parser.parse_args()
    errors = validate(args.drawio)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: deterministic BPMN Draw.io semantic baseline QA")
    return 0


if __name__ == "__main__":
    sys.exit(main())
