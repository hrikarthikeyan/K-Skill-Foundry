#!/usr/bin/env bash
set -euo pipefail
PACK_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(pwd)"
if [[ ! -d "$ROOT/.cursor/skills" || ! -f "$ROOT/skill-foundry-central/catalog/capabilities.yaml" ]]; then
  echo "ERROR: Run this from the SkillFoundry repository root." >&2
  exit 2
fi
if [[ -n "${UPSTREAM_COMMIT:-}" ]]; then
  COMMIT="$UPSTREAM_COMMIT"
else
  COMMIT="$(git ls-remote https://git.autodesk.com/isaace/CursorTemplateDevelopment refs/heads/main | awk '{print $1}')"
fi
if [[ -z "$COMMIT" ]]; then
  echo "ERROR: Could not resolve upstream main commit." >&2
  exit 3
fi
echo "Upstream commit: $COMMIT"
python3 "$PACK_DIR/apply_integration.py" --root "$ROOT" --upstream-commit "$COMMIT"
./scripts/onboarding-sync
python3 "$PACK_DIR/verify_wave1.py" --root "$ROOT"
echo
echo "--- git status --short ---"
git status --short
echo
echo "--- git diff --stat ---"
git diff --stat
echo
echo "WAVE1 APPLY/VERIFY COMPLETE - DO NOT COMMIT YET"
