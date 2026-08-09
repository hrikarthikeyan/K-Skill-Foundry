#!/usr/bin/env python3
"""Install the governed Autodesk 2025 corporate PPT template locally.

Copies an existing .potx from an approved on-machine source into
~/.ai-native-lc/assets/corporate-ppt/2025-PPT-Template.potx.

Standard-library only. Never downloads from the network. Refuses to copy
unless --approve-copy is passed explicitly.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

ASSET_NAME = "2025-PPT-Template.potx"
TARGET_DIR = Path.home() / ".ai-native-lc" / "assets" / "corporate-ppt"
TARGET_PATH = TARGET_DIR / ASSET_NAME
MIN_SIZE_BYTES = 1_000_000

DEFAULT_CANDIDATE_SOURCES = [
    Path.home() / ".claude" / "skills" / "corporate-ppt" / "assets" / ASSET_NAME,
    Path.home() / "Desktop" / "PPT" / ASSET_NAME,
    Path.home() / "OneDrive - Autodesk" / "Desktop" / "PPT" / ASSET_NAME,
    Path.home() / "Documents" / "PPT" / ASSET_NAME,
]


def here():
    return Path(__file__).resolve().parent


def find_repo_root():
    return here().parent


def is_valid_source(path):
    candidate = Path(path).expanduser().resolve()
    if not candidate.is_file():
        return None
    if candidate.suffix.lower() != ".potx":
        return None
    try:
        if candidate.stat().st_size < MIN_SIZE_BYTES:
            return None
    except OSError:
        return None
    return candidate


def discover_source(explicit_source):
    if explicit_source:
        return is_valid_source(explicit_source)

    env_source = os.environ.get("AI_NATIVE_LC_CORPORATE_PPT_TEMPLATE_SOURCE", "").strip()
    if env_source:
        found = is_valid_source(env_source)
        if found:
            return found

    for candidate in DEFAULT_CANDIDATE_SOURCES:
        found = is_valid_source(candidate)
        if found:
            return found
    return None


def parse_args():
    parser = argparse.ArgumentParser(
        description="Copy the Autodesk 2025 corporate PPT template into the governed local asset path."
    )
    parser.add_argument(
        "--source",
        help="Explicit path to an existing 2025-PPT-Template.potx on this machine.",
    )
    parser.add_argument(
        "--approve-copy",
        action="store_true",
        help="Authorize exactly one copy into ~/.ai-native-lc/assets/corporate-ppt/.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Only report whether the governed target already exists.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.check:
        if TARGET_PATH.is_file() and TARGET_PATH.stat().st_size >= MIN_SIZE_BYTES:
            print("READY: %s" % TARGET_PATH)
            return 0
        print("NOT READY: %s" % TARGET_PATH)
        return 2

    source = discover_source(args.source)
    if source is None:
        print("No approved corporate PPT template source was found on this machine.")
        print("")
        print("Obtain %s from Autodesk brand resources, then either:" % ASSET_NAME)
        print("  1. Place it in one of these locations:")
        for candidate in DEFAULT_CANDIDATE_SOURCES:
            print("     - %s" % candidate)
        print("  2. Set AI_NATIVE_LC_CORPORATE_PPT_TEMPLATE_SOURCE to the file path")
        print("  3. Re-run with --source <path-to-potx> --approve-copy")
        return 1

    if TARGET_PATH.is_file() and TARGET_PATH.stat().st_size >= MIN_SIZE_BYTES:
        print("Already installed: %s" % TARGET_PATH)
        return 0

    if not args.approve_copy:
        print("Source found: %s" % source)
        print("Target: %s" % TARGET_PATH)
        print("Re-run with --approve-copy to perform the copy.")
        return 1

    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, TARGET_PATH)
    print("Installed: %s" % TARGET_PATH)
    print("Copied from: %s" % source)
    return 0


if __name__ == "__main__":
    sys.exit(main())
