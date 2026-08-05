#!/bin/sh
# brand-presentation skill -- setup check / installation plan wrapper.
#
# Thin delegation to the shared Project Start Gate checker
# (scripts/project_start.py). Duplicates no logic. Check-only by default;
# never installs anything without --install --approve-install, and even
# then only performs the plan project_start.py itself shows first.
set -eu

SKILL_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SKILL_DIR/../../../.." && pwd)

exec python3 "$REPO_ROOT/scripts/project_start.py" \
    --manifest "$SKILL_DIR/prerequisites.json" \
    "$@"
