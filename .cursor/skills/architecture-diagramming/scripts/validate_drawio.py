#!/usr/bin/env python3
"""Validate governed SkillFoundry Draw.io structure and selected architecture semantics.

Default validate() behavior remains backward compatible. Governed architecture workflows
should use the strict CLI flags documented in SKILL.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TAG_RE = re.compile(r"<[^>]+>")
CONTROL_ID = "sf-diagram-control"
CONTROL_SCHEMA = "skillfoundry.diagram-control.v2"
ZERO_REVIEW_AT = "000000 - 00"
STAMP_RE = re.compile(r"^\d{6} - \d{2}$")
VERSION_RE = re.compile(r"^V(\d+)\.(\d{2})$")

REL_TYPES = {
    "access", "aggregation", "assignment", "association", "composition", "flow",
    "influence", "realization", "serving", "specialization", "triggering",
}


def _text(value: str | None) -> str:
    return TAG_RE.sub("", html.unescape(value or "")).strip()


def _style_dict(style: str | None) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in (style or "").split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k] = v
    return out


def _relation_label(value: str | None) -> str | None:
    txt = _text(value).lower()
    # Prefer explicit parenthetical notation: "something (access)".
    for rel in REL_TYPES:
        if re.search(rf"\({re.escape(rel)}\)", txt) or txt == rel or txt.endswith(" " + rel):
            return rel
    return None


def _is_archimate(cell: ET.Element) -> bool:
    return "mxgraph.archimate3" in (cell.get("style") or "")


def _app_type(cell: ET.Element) -> str | None:
    return _style_dict(cell.get("style")).get("appType")


def _is_passive(cell: ET.Element) -> bool:
    s = _style_dict(cell.get("style"))
    return s.get("appType") == "passive" or s.get("techType") == "artifact" or "artifact" in (cell.get("style") or "").lower()


def _is_grouping(cell: ET.Element) -> bool:
    return _style_dict(cell.get("style")).get("appType") == "grouping"


def _visible_text(vertices: list[ET.Element]) -> str:
    return " ".join(_text(c.get("value")) for c in vertices)


def _valid_real_stamp(value: str) -> bool:
    if not STAMP_RE.fullmatch(value or ""):
        return False
    try:
        dt.datetime.strptime(value, "%d%m%y - %H")
        return True
    except ValueError:
        return False

def _float(value: str | None, default: float = 0.0) -> float:
    try:
        return float(value) if value not in (None, "") else default
    except (TypeError, ValueError):
        return default


def _geometry_rect(cell: ET.Element) -> tuple[float, float, float, float] | None:
    geom = cell.find("mxGeometry")
    if geom is None:
        return None
    return (
        _float(geom.get("x")), _float(geom.get("y")),
        _float(geom.get("width")), _float(geom.get("height")),
    )


def _absolute_rect(cell: ET.Element, all_cells: dict[str, ET.Element]) -> tuple[float, float, float, float] | None:
    rect = _geometry_rect(cell)
    if rect is None:
        return None
    x, y, w, h = rect
    parent = cell.get("parent")
    seen: set[str] = set()
    while parent and parent not in {"0", "1"} and parent in all_cells and parent not in seen:
        seen.add(parent)
        p = all_cells[parent]
        pr = _geometry_rect(p)
        if pr:
            x += pr[0]
            y += pr[1]
        parent = p.get("parent")
    return x, y, w, h


def _is_ancestor(ancestor_id: str, cell: ET.Element, all_cells: dict[str, ET.Element]) -> bool:
    parent = cell.get("parent")
    seen: set[str] = set()
    while parent and parent in all_cells and parent not in seen:
        if parent == ancestor_id:
            return True
        seen.add(parent)
        parent = all_cells[parent].get("parent")
    return False


def _rect_intersection_area(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    iw = max(0.0, min(ax + aw, bx + bw) - max(ax, bx))
    ih = max(0.0, min(ay + ah, by + bh) - max(ay, by))
    return iw * ih


def _text_bearing(cell: ET.Element) -> bool:
    return bool(_text(cell.get("value")))


def _is_thin_line(cell: ET.Element) -> bool:
    rect = _geometry_rect(cell)
    style = (cell.get("style") or "").lower()
    return bool(rect and (rect[2] <= 2 or rect[3] <= 2) and ("shape=line" in style or "stroke" in style))


def _estimate_text_overflow(cell: ET.Element, all_cells: dict[str, ET.Element]) -> str | None:
    """Conservative text-fit heuristic; render review remains authoritative."""
    value = _text(cell.get("value"))
    rect = _absolute_rect(cell, all_cells)
    if not value or not rect:
        return None
    _, _, width, height = rect
    if width <= 0 or height <= 0:
        return None
    style = _style_dict(cell.get("style"))
    font_size = _float(style.get("fontSize"), 12.0)
    # Keep the heuristic intentionally tolerant to avoid rejecting valid Draw.io wrapping.
    usable_w = max(8.0, width - 16.0)
    chars_per_line = max(4, int(usable_w / max(4.0, font_size * 0.53)))
    logical_lines = value.replace("\r", "").split("\n")
    estimated_lines = 0
    for line in logical_lines:
        line = line.strip()
        estimated_lines += max(1, (len(line) + chars_per_line - 1) // chars_per_line)
    required_h = estimated_lines * font_size * 1.20 + 8.0
    if required_h > height * 1.10:
        return f"estimated text height {required_h:.0f}px exceeds box height {height:.0f}px"
    return None


def _side_point(rect: tuple[float, float, float, float], x_frac: float, y_frac: float) -> tuple[float, float]:
    x, y, w, h = rect
    return x + w * x_frac, y + h * y_frac


def _segment_intersects_rect(
    p1: tuple[float, float], p2: tuple[float, float], rect: tuple[float, float, float, float], margin: float = 1.5,
) -> bool:
    """Axis-aligned segment/rectangle test used for governed orthogonal connectors."""
    x, y, w, h = rect
    left, right = x - margin, x + w + margin
    top, bottom = y - margin, y + h + margin
    x1, y1 = p1
    x2, y2 = p2
    if abs(x1 - x2) < 1e-6:  # vertical
        xv = x1
        lo, hi = sorted((y1, y2))
        return left < xv < right and max(lo, top) < min(hi, bottom)
    if abs(y1 - y2) < 1e-6:  # horizontal
        yv = y1
        lo, hi = sorted((x1, x2))
        return top < yv < bottom and max(lo, left) < min(hi, right)
    # Governed orthogonal connectors should not reach here; treat bbox crossing conservatively.
    minx, maxx = sorted((x1, x2)); miny, maxy = sorted((y1, y2))
    return max(minx, left) < min(maxx, right) and max(miny, top) < min(maxy, bottom)


def _edge_route(edge: ET.Element, all_cells: dict[str, ET.Element]) -> tuple[list[tuple[float, float]], list[str]]:
    """Return explicit orthogonal route points and structural errors/warnings."""
    issues: list[str] = []
    src = all_cells.get(edge.get("source", ""))
    tgt = all_cells.get(edge.get("target", ""))
    if src is None or tgt is None:
        return [], issues
    sr = _absolute_rect(src, all_cells)
    tr = _absolute_rect(tgt, all_cells)
    if not sr or not tr:
        return [], issues
    style = _style_dict(edge.get("style"))
    if style.get("edgeStyle") != "orthogonalEdgeStyle":
        issues.append("connector must use orthogonalEdgeStyle")
        return [], issues

    def frac(name: str, default: float) -> float:
        return _float(style.get(name), default)

    ex, ey = frac("exitX", 0.5), frac("exitY", 0.5)
    ix, iy = frac("entryX", 0.5), frac("entryY", 0.5)
    # Perpendicular attachment means the attachment is on a side, not floating in the shape interior.
    exit_on_side = min(abs(ex), abs(ex - 1.0), abs(ey), abs(ey - 1.0)) < 1e-6
    entry_on_side = min(abs(ix), abs(ix - 1.0), abs(iy), abs(iy - 1.0)) < 1e-6
    if not exit_on_side:
        issues.append("source connector attachment must be on a shape side (exitX/exitY)")
    if not entry_on_side:
        issues.append("target arrow attachment must be on a shape side (entryX/entryY)")

    start = _side_point(sr, ex, ey)
    end = _side_point(tr, ix, iy)
    points: list[tuple[float, float]] = [start]
    geom = edge.find("mxGeometry")
    if geom is not None:
        arr = geom.find("Array[@as='points']")
        if arr is not None:
            for pt in arr.findall("mxPoint"):
                points.append((_float(pt.get("x")), _float(pt.get("y"))))
    points.append(end)

    # Each stored segment must be axis-aligned.
    for a, b in zip(points, points[1:]):
        if abs(a[0] - b[0]) > 1e-6 and abs(a[1] - b[1]) > 1e-6:
            issues.append("stored connector route contains a diagonal segment")
            break

    # Arrow must approach/leave perpendicular to the touched side.
    def expected_axis(xf: float, yf: float) -> str:
        if abs(xf) < 1e-6 or abs(xf - 1.0) < 1e-6:
            return "horizontal"
        if abs(yf) < 1e-6 or abs(yf - 1.0) < 1e-6:
            return "vertical"
        return "unknown"

    if len(points) >= 2:
        first_axis = "vertical" if abs(points[0][0] - points[1][0]) < 1e-6 else "horizontal" if abs(points[0][1] - points[1][1]) < 1e-6 else "diagonal"
        last_axis = "vertical" if abs(points[-2][0] - points[-1][0]) < 1e-6 else "horizontal" if abs(points[-2][1] - points[-1][1]) < 1e-6 else "diagonal"
        if expected_axis(ex, ey) != "unknown" and first_axis != expected_axis(ex, ey):
            issues.append("connector leaves source tangentially; first segment must be perpendicular to source side")
        if expected_axis(ix, iy) != "unknown" and last_axis != expected_axis(ix, iy):
            issues.append("arrow approaches target tangentially; final segment must be perpendicular to target side")
    return points, issues


def _point_on_route(points: list[tuple[float, float]], fraction: float) -> tuple[tuple[float, float], str]:
    fraction = min(1.0, max(0.0, fraction))
    segs = []
    total = 0.0
    for a, b in zip(points, points[1:]):
        length = abs(b[0] - a[0]) + abs(b[1] - a[1])
        segs.append((a, b, length))
        total += length
    if total <= 1e-6:
        return points[0], "horizontal"
    target = total * fraction
    walked = 0.0
    for a, b, length in segs:
        if walked + length >= target and length > 0:
            rem = target - walked
            if abs(a[0] - b[0]) < 1e-6:
                y = a[1] + (1 if b[1] >= a[1] else -1) * rem
                return (a[0], y), "vertical"
            x = a[0] + (1 if b[0] >= a[0] else -1) * rem
            return (x, a[1]), "horizontal"
        walked += length
    a, b, _ = segs[-1]
    return b, "vertical" if abs(a[0] - b[0]) < 1e-6 else "horizontal"


def _edge_label_rect(edge: ET.Element, route: list[tuple[float, float]]) -> tuple[float, float, float, float] | None:
    value = _text(edge.get("value"))
    if not value or len(route) < 2:
        return None
    geom = edge.find("mxGeometry")
    rel_x = _float(geom.get("x"), 0.0) if geom is not None else 0.0
    offset = _float(geom.get("y"), 0.0) if geom is not None else 0.0
    # Draw.io edge-label x is relative from -1 (source) to +1 (target).
    center, axis = _point_on_route(route, (rel_x + 1.0) / 2.0)
    style = _style_dict(edge.get("style"))
    font_size = _float(style.get("fontSize"), 9.0)
    lines = value.replace("\r", "").split("\n")
    width = min(360.0, max(24.0, max(len(line) for line in lines) * font_size * 0.56 + 8.0))
    height = max(16.0, len(lines) * font_size * 1.35 + 4.0)
    cx, cy = center
    if axis == "horizontal":
        cy += offset
    else:
        cx += offset
    return cx - width / 2.0, cy - height / 2.0, width, height


def _layout_errors(
    vertices: list[ET.Element], edges: list[ET.Element], all_cells: dict[str, ET.Element],
    page_width: float | None = None, page_height: float | None = None,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    # Text-box / object collision. Ancestor containment is intentional; unrelated overlap is not.
    for i, a in enumerate(vertices):
        ar = _absolute_rect(a, all_cells)
        if not ar or not _text_bearing(a):
            continue
        overflow = _estimate_text_overflow(a, all_cells)
        if overflow:
            errors.append(f"{a.get('id')}: text may be unreadable: {overflow}")
        for b in vertices[i + 1:]:
            br = _absolute_rect(b, all_cells)
            if not br:
                continue
            aid, bid = a.get("id", ""), b.get("id", "")
            if _is_ancestor(aid, b, all_cells) or _is_ancestor(bid, a, all_cells):
                continue
            if _is_thin_line(a) or _is_thin_line(b):
                continue
            area = _rect_intersection_area(ar, br)
            if area <= 2.0:
                continue
            # Flag if either object carries text; this catches text-text and text-shape collisions.
            if _text_bearing(a) or _text_bearing(b):
                errors.append(f"visual overlap: {aid} overlaps {bid}; text/objects must not collide")

    # Connector geometry and line-through-text checks.
    for edge in edges:
        eid = edge.get("id", "<unknown>")
        route, issues = _edge_route(edge, all_cells)
        for issue in issues:
            errors.append(f"{eid}: {issue}")
        if len(route) < 2:
            warnings.append(f"{eid}: connector route is not explicit enough for deterministic line/text collision checking")
            continue
        src_id, tgt_id = edge.get("source", ""), edge.get("target", "")
        for cell in vertices:
            cid = cell.get("id", "")
            if cid in {src_id, tgt_id} or not _text_bearing(cell):
                continue
            # Ignore descendants of the source/target because the line begins/ends within those logical containers.
            if _is_ancestor(src_id, cell, all_cells) or _is_ancestor(tgt_id, cell, all_cells):
                continue
            rect = _absolute_rect(cell, all_cells)
            if not rect:
                continue
            if any(_segment_intersects_rect(a, b, rect) for a, b in zip(route, route[1:])):
                errors.append(f"{eid}: connector crosses text box {cid}; reroute to preserve readability")
                break

    # Edge-label readability: keep labels inside the page and out of object text areas.
    page_w, page_h = page_width, page_height
    if page_w is None or page_h is None:
        top_level_rects = [_absolute_rect(c, all_cells) for c in vertices if c.get("parent") == "1"]
        if top_level_rects:
            page_w = page_w or max((r[0] + r[2] for r in top_level_rects if r), default=0.0) + 20.0
            page_h = page_h or max((r[1] + r[3] for r in top_level_rects if r), default=0.0) + 20.0
    label_rects: list[tuple[str, tuple[float, float, float, float]]] = []
    for edge in edges:
        route, _ = _edge_route(edge, all_cells)
        er = _edge_label_rect(edge, route)
        if not er:
            continue
        eid = edge.get("id", "<unknown>")
        label_rects.append((eid, er))
        if page_w and (er[0] < 0 or er[0] + er[2] > page_w):
            errors.append(f"{eid}: relationship label extends outside the visible page/canvas")
        if page_h and (er[1] < 0 or er[1] + er[3] > page_h):
            errors.append(f"{eid}: relationship label extends outside the visible page/canvas")
        for cell in vertices:
            rect = _absolute_rect(cell, all_cells)
            if not rect or not _text_bearing(cell) or _is_thin_line(cell):
                continue
            if _rect_intersection_area(er, rect) > 4.0:
                errors.append(f"{eid}: relationship label overlaps readable object/text {cell.get('id')}; move/shorten the label or reroute the edge")
                break
    for i, (aid, ar) in enumerate(label_rects):
        for bid, br in label_rects[i + 1:]:
            if _rect_intersection_area(ar, br) > 4.0:
                errors.append(f"relationship labels overlap: {aid} and {bid}")

    # Numbering requires a self-explanatory reading guide.
    numbered = any(re.search(r"(?:^|\s)[1-9]\s{1,2}\w", _text(c.get("value"))) for c in vertices + edges)
    if numbered:
        guide = next((c for c in vertices if c.get("id") == "sf-how-to-read"), None)
        guide_text = _text(guide.get("value")) if guide is not None else ""
        low = guide_text.lower()
        if guide is None or "how to read" not in low or not any(tok in guide_text for tok in ("1 → 9", "1->9", "1–9", "1-9")):
            errors.append("numbered diagram requires a visible HOW TO READ guide explaining the 1→9 sequence")
        if guide is not None and not any(term in low for term in ("narrative", "sequence", "journey")):
            errors.append("HOW TO READ guide must explain that numbering represents the narrative/sequence")
        if guide is not None and "archimate" not in low and "notation" not in low and "semantic" not in low:
            errors.append("HOW TO READ guide must distinguish numbering from formal notation/relationship semantics")
    return errors, warnings


def _diagram_control_errors(root: ET.Element, models: list[ET.Element], vertices: list[ET.Element]) -> list[str]:
    errors: list[str] = []
    required = [
        "sfMetadataSchema", "sfArtifactId", "sfViewName", "sfPreparedFor", "sfCreatedBy", "sfCreatedAt",
        "sfReviewedBy", "sfReviewedAt", "sfVersion", "sfVersionSequence", "sfLastModifiedAt",
    ]
    for key in required:
        if not (root.get(key) or "").strip():
            errors.append(f"diagram control metadata missing embedded {key}")
    if root.get("sfMetadataSchema") and root.get("sfMetadataSchema") != CONTROL_SCHEMA:
        errors.append(f"unsupported diagram-control metadata schema {root.get('sfMetadataSchema')!r}")

    view_name = (root.get("sfViewName") or "").strip()
    prepared_for = (root.get("sfPreparedFor") or "").strip()
    if not view_name:
        errors.append("View must identify the governed architecture view")
    if not prepared_for:
        errors.append("Prepared for must identify the intended customer/viewer/company")
    creator = (root.get("sfCreatedBy") or "").strip()
    if creator.lower() == "no name":
        errors.append("Created by must resolve to the consultant/creator name; 'No Name' is not allowed")
    created_at = root.get("sfCreatedAt") or ""
    if created_at and not _valid_real_stamp(created_at):
        errors.append("Created at must use a real DDMMYY - HH timestamp")

    reviewed_by = (root.get("sfReviewedBy") or "").strip()
    reviewed_at = root.get("sfReviewedAt") or ""
    if reviewed_by == "No Name":
        if reviewed_at != ZERO_REVIEW_AT:
            errors.append("unreviewed diagram must use Reviewed at: 000000 - 00")
    elif reviewed_by:
        if not _valid_real_stamp(reviewed_at):
            errors.append("named reviewer requires a real DDMMYY - HH Reviewed at timestamp")

    version = root.get("sfVersion") or ""
    m = VERSION_RE.fullmatch(version)
    try:
        seq = int(root.get("sfVersionSequence") or "-1")
    except ValueError:
        seq = -1
    if not m:
        errors.append("Version must use V<major>.<two digits>, for example V0.00")
    elif seq < 0:
        errors.append("sfVersionSequence must be a non-negative integer")
    else:
        expected = f"V{seq // 100}.{seq % 100:02d}"
        if version != expected:
            errors.append(f"visible/embedded version sequence mismatch: {version} != {expected}")
        prev = (root.get("sfPreviousVersion") or "").strip()
        if seq == 0 and prev:
            errors.append("V0.00 must not have sfPreviousVersion")
        if seq > 0 and not prev and not (root.get("sfVersionMigratedFrom") or "").strip():
            errors.append("version sequence > 0 requires sfPreviousVersion unless this is an explicitly recorded legacy migration")
        elif seq > 0 and prev:
            pm = VERSION_RE.fullmatch(prev)
            if not pm:
                errors.append("sfPreviousVersion must use V<major>.<two digits>")
            else:
                pseq = int(pm.group(1)) * 100 + int(pm.group(2))
                if pseq != seq - 1:
                    errors.append("sfPreviousVersion must be exactly one sequence step behind sfVersion")
    last_modified = root.get("sfLastModifiedAt") or ""
    if last_modified and not _valid_real_stamp(last_modified):
        errors.append("sfLastModifiedAt must use a real DDMMYY - HH timestamp")

    control = next((v for v in vertices if v.get("id") == CONTROL_ID), None)
    if control is None:
        errors.append("diagram missing mandatory top-right DIAGRAM CONTROL segment")
        return errors
    control_text = _text(control.get("value")).replace("\r", "")
    expected_lines = [
        "DIAGRAM CONTROL",
        f"View: {view_name}",
        f"Prepared for: {prepared_for}",
        f"Created by: {creator}",
        f"Reviewed by: {reviewed_by}",
        f"Created at: {created_at}",
        f"Reviewed at: {reviewed_at}",
        f"Version: {version}",
    ]
    normalized = re.sub(r"\s+", " ", control_text).lower()
    for line in expected_lines:
        if re.sub(r"\s+", " ", line).lower() not in normalized:
            errors.append(f"visible DIAGRAM CONTROL does not match embedded metadata: missing {line!r}")

    geom = control.find("mxGeometry")
    model = models[0] if models else None
    if geom is None or model is None:
        errors.append("DIAGRAM CONTROL requires geometry in an editable mxGraphModel")
    else:
        try:
            page_w = float(model.get("pageWidth") or 1600)
            page_h = float(model.get("pageHeight") or 1000)
            x = float(geom.get("x") or 0)
            y = float(geom.get("y") or 0)
            width = float(geom.get("width") or 0)
            if x + width < page_w * 0.82 or y > page_h * 0.20:
                errors.append("DIAGRAM CONTROL must remain in the top-right segment")
        except ValueError:
            errors.append("DIAGRAM CONTROL geometry must be numeric")
    return errors


def _metadata_errors(root: ET.Element, models: list[ET.Element], vertices: list[ET.Element]) -> list[str]:
    text = _visible_text(vertices)
    low = text.lower()
    errors = []
    if "legend" not in low:
        errors.append("diagram metadata missing legend")
    if not re.search(r"\bcolou?r\s+(?:key|legend)\b", low):
        errors.append("diagram metadata missing COLOR KEY / COLOR LEGEND")
    if "scope" not in low:
        errors.append("diagram metadata missing scope")
    if not any(k in low for k in ("status:", "draft", "validated", "conceptual", "reference architecture", "target", "current state", "as-is", "to-be")):
        errors.append("diagram metadata missing architecture status/state")
    if not any(k in low for k in ("maintainer", "owner", "architecture")):
        errors.append("diagram metadata missing maintainer/owner role")
    errors.extend(_diagram_control_errors(root, models, vertices))
    return errors


def validate_detailed(
    path: Path,
    require_edges: bool = False,
    require_labeled_edges: bool = False,
    require_scope_label: bool = False,
    require_metadata: bool = False,
    profile: str = "generic",
    max_archimate_concepts: int = 40,
    warn_archimate_concepts: int = 20,
    require_visual_layout: bool = False,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if path.suffix.lower() != ".drawio":
        errors.append("file extension must be .drawio")
    try:
        root = ET.parse(path).getroot()
    except Exception as exc:
        return [f"XML parse failed: {exc}"], warnings
    if root.tag != "mxfile":
        errors.append(f"root element must be mxfile, got {root.tag!r}")
    diagrams = root.findall("diagram")
    if not diagrams:
        errors.append("mxfile contains no diagram element")
        return errors, warnings

    models = [m for d in diagrams if (m := d.find("mxGraphModel")) is not None]
    if not models:
        errors.append("no uncompressed mxGraphModel found; SkillFoundry diagram workflow expects editable XML")
        return errors, warnings

    vertices: list[ET.Element] = []
    edges: list[ET.Element] = []
    ids: set[str] = set()
    duplicates: set[str] = set()
    all_cells: dict[str, ET.Element] = {}
    for model in models:
        graph_root = model.find("root")
        if graph_root is None:
            errors.append("mxGraphModel missing root")
            continue
        cells = list(graph_root.iter("mxCell"))
        for c in cells:
            cid = c.get("id")
            if cid:
                if cid in ids:
                    duplicates.add(cid)
                ids.add(cid)
                all_cells[cid] = c
        vertices.extend(c for c in cells if c.get("vertex") == "1")
        edges.extend(c for c in cells if c.get("edge") == "1")

    if duplicates:
        errors.append("duplicate mxCell ids: " + ", ".join(sorted(duplicates)))
    if not vertices:
        errors.append("diagram contains no vertex cells")
    if require_edges and not edges:
        errors.append("diagram contains no edge cells")

    if require_edges or require_labeled_edges or profile != "generic":
        for edge in edges:
            eid = edge.get("id", "<unknown>")
            source, target = edge.get("source"), edge.get("target")
            if require_labeled_edges and not _text(edge.get("value")):
                errors.append(f"edge {eid} has no relationship label")
            if not source or not target:
                errors.append(f"edge {eid} is missing source or target")
                continue
            if source not in ids or target not in ids:
                errors.append(f"edge {eid} references a missing source or target")
                continue

    if require_scope_label:
        visible = _visible_text(vertices).lower()
        if not any(word in visible for word in ("architecture", "capability", "stakeholder", "data", "uml", "archimate", "context", "overview", "operating model")):
            errors.append("diagram has no obvious architecture scope/title label")
    if require_metadata:
        errors.extend(_metadata_errors(root, models, vertices))
    if require_visual_layout:
        page_width = _float(models[0].get("pageWidth"), 0.0) if models else None
        page_height = _float(models[0].get("pageHeight"), 0.0) if models else None
        layout_errors, layout_warnings = _layout_errors(vertices, edges, all_cells, page_width, page_height)
        errors.extend(layout_errors)
        warnings.extend(layout_warnings)

    if profile.startswith("archimate"):
        visible = _visible_text(vertices)
        for pat in (r"ArchiMate\s*(?:®)?\s*4\.0", r"\bC260\b", r"\bi260\.pdf\b"):
            if re.search(pat, visible, re.I):
                errors.append(f"diagram contains unapproved ArchiMate standard claim matching {pat!r}")

        concepts = [c for c in vertices if _is_archimate(c)]
        if len(concepts) > max_archimate_concepts:
            errors.append(f"ArchiMate concept count {len(concepts)} exceeds hard readability ceiling {max_archimate_concepts}")
        elif len(concepts) > warn_archimate_concepts:
            warnings.append(f"ArchiMate concept count {len(concepts)} exceeds executive-view target {warn_archimate_concepts}")

        strict = profile == "archimate-strict"
        for edge in edges:
            src = all_cells.get(edge.get("source", ""))
            tgt = all_cells.get(edge.get("target", ""))
            if src is None or tgt is None:
                continue
            label = _text(edge.get("value"))
            rel = _relation_label(edge.get("value"))
            custom = "custom" in label.lower()
            if strict and custom:
                errors.append(f"edge {edge.get('id')} uses declared custom notation in strict ArchiMate profile")
            if not rel:
                # A labeled custom relationship is allowed in informed mode, but must say it is custom.
                if strict:
                    errors.append(f"edge {edge.get('id')} has no recognized ArchiMate relationship type")
                elif label and not custom:
                    warnings.append(f"edge {edge.get('id')} is not a recognized ArchiMate relationship; mark it custom or use a valid relationship")
                continue

            bad = False
            reason = ""
            if rel in {"flow", "triggering"} and (_is_passive(src) or _is_passive(tgt) or _is_grouping(src) or _is_grouping(tgt)):
                bad, reason = True, f"{rel} should not treat passive structure or Grouping as executable behavior/active flow endpoint"
            elif rel == "access":
                if _is_passive(src) or _is_grouping(src):
                    bad, reason = True, "access source should be active structure/behavior, not passive structure/Grouping"
                elif _is_archimate(tgt) and not _is_passive(tgt):
                    bad, reason = True, "access target should be passive structure"
            elif rel in {"serving", "realization"} and (_is_grouping(src) or _is_passive(src)):
                bad, reason = True, f"{rel} source should not be passive structure/Grouping"
            if bad:
                msg = f"edge {edge.get('id')} semantic issue: {reason}"
                (errors if strict else warnings).append(msg)

        # Heuristic, intentionally warning-only: product/tool names used as Application Interface.
        for c in vertices:
            if _app_type(c) == "interface":
                name = _text(c.get("value"))
                low = name.lower()
                if not any(tok in low for tok in ("interface", " api", "api ", "endpoint", " ui", "portal", "channel", "access point")):
                    warnings.append(f"{c.get('id')}: {name!r} is typed Application Interface; verify it is a point of access rather than an application/tool")

    return errors, warnings


def validate(
    path: Path,
    require_edges: bool = False,
    require_labeled_edges: bool = False,
    require_scope_label: bool = False,
    require_metadata: bool = False,
    profile: str = "generic",
    require_visual_layout: bool = False,
) -> list[str]:
    errors, _ = validate_detailed(
        path,
        require_edges=require_edges,
        require_labeled_edges=require_labeled_edges,
        require_scope_label=require_scope_label,
        require_metadata=require_metadata,
        profile=profile,
        require_visual_layout=require_visual_layout,
    )
    return errors


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--require-edges", action="store_true")
    p.add_argument("--require-labeled-edges", action="store_true")
    p.add_argument("--require-scope-label", action="store_true")
    p.add_argument("--require-metadata", action="store_true")
    p.add_argument("--require-visual-layout", action="store_true", help="enforce governed geometry/readability/orthogonal connector checks")
    p.add_argument("--profile", choices=("generic", "archimate-informed", "archimate-strict"), default="generic")
    p.add_argument("--warn-archimate-concepts", type=int, default=20)
    p.add_argument("--max-archimate-concepts", type=int, default=40)
    p.add_argument("path")
    a = p.parse_args()
    errors, warnings = validate_detailed(
        Path(a.path), a.require_edges, a.require_labeled_edges, a.require_scope_label,
        a.require_metadata, a.profile, a.max_archimate_concepts, a.warn_archimate_concepts, a.require_visual_layout,
    )
    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {a.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
