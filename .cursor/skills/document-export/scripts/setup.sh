#!/bin/sh
# document-export skill -- setup check / installation plan wrapper.
#
# Thin delegation to the shared Project Start Gate checker
# (scripts/project_start.py). Duplicates no logic. Check-only by default;
# never installs anything without --install --approve-install, and even
# then only performs the plan project_start.py itself shows first.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SKILL_DIR=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SKILL_DIR/../../.." && pwd)

if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON_BIN=python
else
    echo "Error: python3 or python is required but was not found on this system." >&2
    exit 1
fi

exec "$PYTHON_BIN" "$REPO_ROOT/scripts/project_start.py" \
    --manifest "$SKILL_DIR/prerequisites.json" \
    "$@"
