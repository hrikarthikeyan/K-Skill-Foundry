#!/usr/bin/env python3
"""Manage SkillFoundry Draw.io diagram-control metadata and visible title block.

The embedded mxfile attributes are the machine-readable source of truth. The visible
`sf-diagram-control` cell must mirror View, Prepared for, creator/reviewer, timestamps, and version. New governed diagrams start at V0.00;
material revisions increment by one sequence step: V0.00 -> V0.01 -> ... -> V0.99 -> V1.00.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

SCHEMA = "skillfoundry.diagram-control.v2"
ZERO_REVIEW_AT = "000000 - 00"
DEFAULT_REVIEWED_BY = "No Name"
CONTROL_ID = "sf-diagram-control"
VERSION_RE = re.compile(r"^[Vv](\d+)\.(\d{1,2})$")
STAMP_RE = re.compile(r"^\d{6} - \d{2}$")


def now_stamp() -> str:
    return dt.datetime.now().astimezone().strftime("%d%m%y - %H")


def valid_real_stamp(value: str) -> bool:
    if not STAMP_RE.fullmatch(value):
        return False
    try:
        dt.datetime.strptime(value, "%d%m%y - %H")
        return True
    except ValueError:
        return False


def parse_version(value: str) -> int:
    """Return integer sequence. Legacy V1.2 normalizes to sequence 102 / V1.02."""
    m = VERSION_RE.fullmatch((value or "").strip())
    if not m:
        raise ValueError(f"invalid version {value!r}; expected V<major>.<00-99>")
    major = int(m.group(1))
    minor_text = m.group(2)
    minor = int(minor_text)
    if minor > 99:
        raise ValueError(f"minor version out of range in {value!r}")
    return major * 100 + minor


def format_version(sequence: int) -> str:
    if sequence < 0:
        raise ValueError("version sequence cannot be negative")
    return f"V{sequence // 100}.{sequence % 100:02d}"


def git_user_name(cwd: Path) -> str | None:
    try:
        cp = subprocess.run(
            ["git", "config", "user.name"], cwd=cwd, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False,
        )
        name = cp.stdout.strip()
        return name or None
    except Exception:
        return None


def resolve_created_by(explicit: str | None, cwd: Path) -> str:
    candidates = [
        explicit,
        os.environ.get("SKILLFOUNDRY_CONSULTANT_NAME"),
        os.environ.get("SF_CONSULTANT_NAME"),
        git_user_name(cwd),
    ]
    for candidate in candidates:
        if candidate and candidate.strip() and candidate.strip().lower() != "no name":
            return candidate.strip()
    raise ValueError(
        "creator identity is unresolved. Pass --created-by or set "
        "SKILLFOUNDRY_CONSULTANT_NAME. Do not invent a creator name."
    )


def load(path: Path) -> tuple[ET.ElementTree, ET.Element, ET.Element, ET.Element]:
    tree = ET.parse(path)
    root = tree.getroot()
    if root.tag != "mxfile":
        raise ValueError("Draw.io root must be <mxfile>")
    diagram = root.find("diagram")
    if diagram is None:
        raise ValueError("Draw.io file contains no <diagram>")
    model = diagram.find("mxGraphModel")
    if model is None:
        raise ValueError("SkillFoundry requires editable/uncompressed mxGraphModel")
    graph_root = model.find("root")
    if graph_root is None:
        raise ValueError("mxGraphModel contains no <root>")
    return tree, root, model, graph_root


def find_control(graph_root: ET.Element) -> ET.Element | None:
    for cell in graph_root.iter("mxCell"):
        if cell.get("id") == CONTROL_ID:
            return cell
    return None


def control_value(root: ET.Element) -> str:
    return (
        "DIAGRAM CONTROL\n"
        f"View: {root.get('sfViewName', '')}\n"
        f"Prepared for: {root.get('sfPreparedFor', '')}\n"
        f"Created by: {root.get('sfCreatedBy', '')}\n"
        f"Reviewed by: {root.get('sfReviewedBy', DEFAULT_REVIEWED_BY)}\n"
        f"Created at: {root.get('sfCreatedAt', '')}\n"
        f"Reviewed at: {root.get('sfReviewedAt', ZERO_REVIEW_AT)}\n"
        f"Version: {root.get('sfVersion', '')}"
    )


def ensure_control(model: ET.Element, graph_root: ET.Element, root: ET.Element) -> tuple[ET.Element, bool]:
    cell = find_control(graph_root)
    inserted = False
    if cell is None:
        page_width = float(model.get("pageWidth") or 1600)
        x = max(10.0, page_width - 345.0)
        cell = ET.SubElement(
            graph_root,
            "mxCell",
            {
                "id": CONTROL_ID,
                "value": "",
                "style": (
                    "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;"
                    "strokeColor=#6A6A6A;strokeWidth=1.2;align=left;verticalAlign=middle;"
                    "fontFamily=Artifakt Element;fontSize=9;fontColor=#303030;"
                    "spacingLeft=10;spacingRight=8;spacingTop=6;"
                ),
                "vertex": "1",
                "parent": "1",
            },
        )
        ET.SubElement(
            cell,
            "mxGeometry",
            {"x": f"{x:g}", "y": "12", "width": "325", "height": "108", "as": "geometry"},
        )
        inserted = True
    else:
        geom = cell.find("mxGeometry")
        if geom is not None:
            try:
                if float(geom.get("height") or 0) < 108:
                    geom.set("height", "108")
                if float(geom.get("width") or 0) < 325:
                    geom.set("width", "325")
            except ValueError:
                pass
    cell.set("value", control_value(root))
    return cell, inserted


def infer_existing_sequence(root: ET.Element, graph_root: ET.Element) -> int | None:
    raw_seq = root.get("sfVersionSequence")
    if raw_seq is not None:
        try:
            seq = int(raw_seq)
            if seq >= 0:
                return seq
        except ValueError:
            pass
    raw_ver = root.get("sfVersion")
    if raw_ver:
        try:
            return parse_version(raw_ver)
        except ValueError:
            pass
    # Migration helper for legacy visible versions such as v1.2.
    for cell in graph_root.iter("mxCell"):
        value = cell.get("value") or ""
        m = re.search(r"\b[Vv](\d+)\.(\d{1,2})\b", value)
        if m:
            try:
                return parse_version(m.group(0))
            except ValueError:
                continue
    return None


def visible_legacy_version(graph_root: ET.Element) -> str | None:
    for cell in graph_root.iter("mxCell"):
        value = cell.get("value") or ""
        m = re.search(r"\b[Vv](\d+)\.(\d{1,2})\b", value)
        if m:
            return m.group(0)
    return None


def initialize(
    root: ET.Element, model: ET.Element, graph_root: ET.Element, created_by: str, at: str,
    view_name: str, prepared_for: str,
) -> bool:
    changed = False
    if not valid_real_stamp(at):
        raise ValueError(f"invalid creation stamp {at!r}; expected DDMMYY - HH")
    view_name = (root.get("sfViewName") or view_name or "").strip()
    prepared_for = (root.get("sfPreparedFor") or prepared_for or "").strip()
    if not view_name:
        raise ValueError("view name is unresolved. Pass --view or set SKILLFOUNDRY_VIEW_NAME; do not invent a viewpoint name.")
    if not prepared_for:
        raise ValueError("Prepared for is unresolved. Pass --prepared-for or set SKILLFOUNDRY_PREPARED_FOR; do not invent a customer/viewer/company name.")
    defaults = {
        "sfMetadataSchema": SCHEMA,
        "sfArtifactId": root.get("sfArtifactId") or str(uuid.uuid4()),
        "sfViewName": view_name,
        "sfPreparedFor": prepared_for,
        "sfCreatedBy": root.get("sfCreatedBy") or created_by,
        "sfCreatedAt": root.get("sfCreatedAt") or at,
        "sfReviewedBy": root.get("sfReviewedBy") or DEFAULT_REVIEWED_BY,
        "sfReviewedAt": root.get("sfReviewedAt") or ZERO_REVIEW_AT,
    }
    had_embedded_version = bool(root.get("sfVersion") or root.get("sfVersionSequence"))
    legacy_source = None if had_embedded_version else visible_legacy_version(graph_root)
    sequence = infer_existing_sequence(root, graph_root)
    if sequence is None:
        sequence = 0
    defaults["sfVersionSequence"] = str(sequence)
    defaults["sfVersion"] = format_version(sequence)
    defaults["sfPreviousVersion"] = root.get("sfPreviousVersion") or ""
    if legacy_source and sequence > 0:
        defaults["sfVersionMigratedFrom"] = root.get("sfVersionMigratedFrom") or legacy_source
    defaults["sfLastModifiedAt"] = root.get("sfLastModifiedAt") or at
    for key, value in defaults.items():
        if root.get(key) != value:
            root.set(key, value)
            changed = True
    _, inserted = ensure_control(model, graph_root, root)
    return changed or inserted


def bump(root: ET.Element, model: ET.Element, graph_root: ET.Element, at: str) -> tuple[str, str]:
    if root.get("sfMetadataSchema") != SCHEMA:
        raise ValueError("diagram control metadata is not initialized; run init first")
    if not valid_real_stamp(at):
        raise ValueError(f"invalid update stamp {at!r}; expected DDMMYY - HH")
    current = infer_existing_sequence(root, graph_root)
    if current is None:
        raise ValueError("cannot determine current version sequence")
    old_version = format_version(current)
    new_sequence = current + 1
    new_version = format_version(new_sequence)
    root.set("sfPreviousVersion", old_version)
    root.set("sfVersionSequence", str(new_sequence))
    root.set("sfVersion", new_version)
    root.set("sfLastModifiedAt", at)
    ensure_control(model, graph_root, root)
    return old_version, new_version


def review(root: ET.Element, model: ET.Element, graph_root: ET.Element, reviewer: str, at: str) -> None:
    if root.get("sfMetadataSchema") != SCHEMA:
        raise ValueError("diagram control metadata is not initialized; run init first")
    reviewer = (reviewer or "").strip()
    if not reviewer or reviewer.lower() == "no name":
        raise ValueError("reviewer must be a resolved human name")
    if not valid_real_stamp(at):
        raise ValueError(f"invalid review stamp {at!r}; expected DDMMYY - HH")
    root.set("sfReviewedBy", reviewer)
    root.set("sfReviewedAt", at)
    ensure_control(model, graph_root, root)


def write_tree(tree: ET.ElementTree, path: Path) -> None:
    ET.indent(tree, space="  ")
    tree.write(path, encoding="utf-8", xml_declaration=False)


def check(root: ET.Element, model: ET.Element, graph_root: ET.Element) -> list[str]:
    errors: list[str] = []
    required = [
        "sfMetadataSchema", "sfArtifactId", "sfViewName", "sfPreparedFor", "sfCreatedBy", "sfCreatedAt",
        "sfReviewedBy", "sfReviewedAt", "sfVersion", "sfVersionSequence", "sfLastModifiedAt",
    ]
    for key in required:
        if root.get(key) in (None, ""):
            errors.append(f"missing embedded metadata attribute {key}")
    if root.get("sfMetadataSchema") not in (None, SCHEMA):
        errors.append(f"unsupported sfMetadataSchema {root.get('sfMetadataSchema')!r}")
    view_name = (root.get("sfViewName") or "").strip()
    prepared_for = (root.get("sfPreparedFor") or "").strip()
    if not view_name:
        errors.append("sfViewName must identify the governed architecture view")
    if not prepared_for:
        errors.append("sfPreparedFor must identify the intended customer/viewer/company")
    created_by = (root.get("sfCreatedBy") or "").strip()
    if not created_by or created_by.lower() == "no name":
        errors.append("sfCreatedBy must resolve to the consultant/creator name")
    created_at = root.get("sfCreatedAt") or ""
    if not valid_real_stamp(created_at):
        errors.append("sfCreatedAt must be a real DDMMYY - HH timestamp")
    reviewed_by = (root.get("sfReviewedBy") or "").strip()
    reviewed_at = root.get("sfReviewedAt") or ""
    if reviewed_by == DEFAULT_REVIEWED_BY:
        if reviewed_at != ZERO_REVIEW_AT:
            errors.append("unreviewed diagram must use Reviewed at: 000000 - 00")
    else:
        if not valid_real_stamp(reviewed_at):
            errors.append("reviewed diagram must use a real DDMMYY - HH review timestamp")
    try:
        seq = int(root.get("sfVersionSequence") or "-1")
        expected = format_version(seq)
        if root.get("sfVersion") != expected:
            errors.append(f"sfVersion {root.get('sfVersion')!r} does not match sfVersionSequence {seq} ({expected})")
        prev = (root.get("sfPreviousVersion") or "").strip()
        if seq == 0 and prev:
            errors.append("V0.00 must not have sfPreviousVersion")
        if seq > 0 and not prev and not (root.get("sfVersionMigratedFrom") or "").strip():
            errors.append("version sequence > 0 requires sfPreviousVersion unless this is an explicitly recorded legacy migration")
        elif seq > 0 and prev and parse_version(prev) != seq - 1:
            errors.append("sfPreviousVersion must be exactly one sequence step behind sfVersion")
    except Exception as exc:
        errors.append(f"invalid version metadata: {exc}")
    if not valid_real_stamp(root.get("sfLastModifiedAt") or ""):
        errors.append("sfLastModifiedAt must be a real DDMMYY - HH timestamp")

    control = find_control(graph_root)
    if control is None:
        errors.append(f"missing visible top-right {CONTROL_ID} block")
    else:
        value = (control.get("value") or "").replace("\r", "")
        expected_lines = [
            "DIAGRAM CONTROL",
            f"View: {root.get('sfViewName', '')}",
            f"Prepared for: {root.get('sfPreparedFor', '')}",
            f"Created by: {root.get('sfCreatedBy', '')}",
            f"Reviewed by: {root.get('sfReviewedBy', '')}",
            f"Created at: {root.get('sfCreatedAt', '')}",
            f"Reviewed at: {root.get('sfReviewedAt', '')}",
            f"Version: {root.get('sfVersion', '')}",
        ]
        for line in expected_lines:
            if line.lower() not in value.lower():
                errors.append(f"visible diagram control does not match embedded metadata: missing {line!r}")
        geom = control.find("mxGeometry")
        if geom is None:
            errors.append("diagram control block has no geometry")
        else:
            try:
                page_w = float(model.get("pageWidth") or 1600)
                page_h = float(model.get("pageHeight") or 1000)
                x = float(geom.get("x") or 0)
                y = float(geom.get("y") or 0)
                w = float(geom.get("width") or 0)
                if x + w < page_w * 0.82 or y > page_h * 0.20:
                    errors.append("diagram control block must remain in the top-right segment")
            except ValueError:
                errors.append("diagram control geometry is not numeric")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="initialize embedded control metadata and visible block")
    p_init.add_argument("path")
    p_init.add_argument("--created-by")
    p_init.add_argument("--view", help="governed view name; may also come from SKILLFOUNDRY_VIEW_NAME")
    p_init.add_argument("--prepared-for", help="customer/viewer/company; may also come from SKILLFOUNDRY_PREPARED_FOR")
    p_init.add_argument("--at", help="DDMMYY - HH; defaults to local current hour")

    p_bump = sub.add_parser("bump", help="increment version for one material content revision")
    p_bump.add_argument("path")
    p_bump.add_argument("--at", help="DDMMYY - HH; defaults to local current hour")

    p_review = sub.add_parser("review", help="record human review; does not bump content version")
    p_review.add_argument("path")
    p_review.add_argument("--reviewed-by", required=True)
    p_review.add_argument("--at", help="DDMMYY - HH; defaults to local current hour")
    p_review.add_argument("--bump", action="store_true", help="also bump if the review includes a material diagram edit")

    p_check = sub.add_parser("check", help="validate embedded/visible control metadata parity")
    p_check.add_argument("path")

    p_show = sub.add_parser("show", help="print embedded diagram-control metadata")
    p_show.add_argument("path")

    args = ap.parse_args()
    path = Path(args.path).resolve()
    try:
        tree, root, model, graph_root = load(path)
        if args.cmd == "init":
            at = args.at or now_stamp()
            creator = resolve_created_by(args.created_by, path.parent)
            view_name = (args.view or os.environ.get("SKILLFOUNDRY_VIEW_NAME") or os.environ.get("SF_VIEW_NAME") or root.get("sfViewName") or "").strip()
            prepared_for = (args.prepared_for or os.environ.get("SKILLFOUNDRY_PREPARED_FOR") or os.environ.get("SF_PREPARED_FOR") or root.get("sfPreparedFor") or "").strip()
            changed = initialize(root, model, graph_root, creator, at, view_name, prepared_for)
            write_tree(tree, path)
            print(f"PASS: initialized diagram control ({root.get('sfVersion')}); changed={str(changed).lower()}")
            if find_control(graph_root) is not None:
                print("NOTE: inspect the reserved top-right segment for visual overlap after migrating an existing diagram.")
        elif args.cmd == "bump":
            old, new = bump(root, model, graph_root, args.at or now_stamp())
            write_tree(tree, path)
            print(f"PASS: version {old} -> {new}")
        elif args.cmd == "review":
            if args.bump:
                old, new = bump(root, model, graph_root, args.at or now_stamp())
                print(f"Version bumped for material review edit: {old} -> {new}")
            review(root, model, graph_root, args.reviewed_by, args.at or now_stamp())
            write_tree(tree, path)
            print(f"PASS: review recorded by {root.get('sfReviewedBy')} at {root.get('sfReviewedAt')}")
        elif args.cmd == "check":
            errors = check(root, model, graph_root)
            if errors:
                for error in errors:
                    print(f"ERROR: {error}", file=sys.stderr)
                return 1
            print(f"PASS: diagram control metadata {root.get('sfVersion')} ({root.get('sfArtifactId')})")
        elif args.cmd == "show":
            for key in (
                "sfMetadataSchema", "sfArtifactId", "sfViewName", "sfPreparedFor", "sfCreatedBy", "sfCreatedAt",
                "sfReviewedBy", "sfReviewedAt", "sfVersion", "sfVersionSequence",
                "sfPreviousVersion", "sfVersionMigratedFrom", "sfLastModifiedAt",
            ):
                print(f"{key}={root.get(key, '')}")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
