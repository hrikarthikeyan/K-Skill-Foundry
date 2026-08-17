#!/usr/bin/env python3
"""Validate the auditability contract of narrative/brand review reports."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

COMMON = (
    "review configuration",
    "executive assessment",
    "findings",
    "priority actions",
    "limitations",
)
TYPE_REQUIRED = {
    "narrative": ("review track", "storytelling"),
    "brand": ("brand source", "brand"),
}


def validate(path: Path, review_type: str) -> list[str]:
    try:
        body = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [f"cannot read report: {exc}"]
    lower = body.lower()
    errors = [f"missing required section/field: {needle}" for needle in COMMON if needle not in lower]
    errors += [f"missing required {review_type} field: {needle}" for needle in TYPE_REQUIRED[review_type] if needle not in lower]
    if not re.search(r"\b(pass|pass with fixes|fail|partial)\b", lower):
        errors.append("report does not contain an explicit review outcome")
    if "source file" not in lower and "source deck" not in lower:
        errors.append("report does not identify the reviewed source")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("review_type", choices=sorted(TYPE_REQUIRED))
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    errors = validate(args.report, args.review_type)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"PASS: {args.review_type} review report contract")
    return 0


if __name__ == "__main__":
    sys.exit(main())
