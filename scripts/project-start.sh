#!/bin/sh
# Project Start Gate -- macOS bootstrap wrapper.
#
# This script's only job is to get *some* Python running so it can hand
# off to the real cross-platform checker (project_start.py). It does not
# duplicate the checker's logic. If a suitable Python already exists
# (the common case), this is a one-line handoff.
#
# If no Python interpreter exists at all, this script shows the verified
# proposed acquisition methods, asks for explicit approval, performs only
# the one approved step, then reruns the Python checker.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
CORE="${SCRIPT_DIR}/project_start.py"

find_python() {
    for candidate in python3.14 python3.13 python3.12 python3 python; do
        if command -v "$candidate" >/dev/null 2>&1; then
            echo "$candidate"
            return 0
        fi
    done
    return 1
}

PYTHON_BIN=$(find_python || true)

if [ -n "${PYTHON_BIN:-}" ]; then
    exec "$PYTHON_BIN" "$CORE" "$@"
fi

echo "No Python interpreter was found on this Mac."
echo ""
echo "Verified acquisition methods for this machine:"
if command -v brew >/dev/null 2>&1; then
    echo "  1. Homebrew (already installed on this Mac): brew install python@3.14"
    echo "     (or brew install python@3.13 if you need the pinned presentation stack today)"
fi
echo "  2. Official python.org installer (manual): https://www.python.org/downloads/"
echo ""
printf "Install Python 3.14 with Homebrew now? [y/N] "
read -r REPLY
case "$REPLY" in
    [yY]*)
        if ! command -v brew >/dev/null 2>&1; then
            echo "Homebrew is not installed. Use the official python.org installer instead:"
            echo "  https://www.python.org/downloads/"
            exit 1
        fi
        echo "Running: brew install python@3.14"
        brew install python@3.14
        ;;
    *)
        echo "No installation performed. Install Python yourself (e.g. via"
        echo "https://www.python.org/downloads/) and re-run this script."
        exit 1
        ;;
esac

PYTHON_BIN=$(find_python || true)
if [ -z "${PYTHON_BIN:-}" ]; then
    echo "Python still not found after installation. Please check the installation and re-run."
    exit 1
fi

exec "$PYTHON_BIN" "$CORE" "$@"
