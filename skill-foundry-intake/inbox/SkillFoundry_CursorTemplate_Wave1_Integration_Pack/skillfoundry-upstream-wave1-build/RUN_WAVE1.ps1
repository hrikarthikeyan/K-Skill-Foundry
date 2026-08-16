$ErrorActionPreference = "Stop"
$PackDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = (Get-Location).Path
if (-not (Test-Path (Join-Path $Root ".cursor/skills")) -or -not (Test-Path (Join-Path $Root "skill-foundry-central/catalog/capabilities.yaml"))) {
  throw "Run this from the SkillFoundry repository root."
}
if ($env:UPSTREAM_COMMIT) {
  $Commit = $env:UPSTREAM_COMMIT
} else {
  $Line = git ls-remote https://git.autodesk.com/isaace/CursorTemplateDevelopment refs/heads/main
  if (-not $Line) { throw "Could not resolve upstream main commit." }
  $Commit = ($Line -split "\s+")[0]
}
Write-Host "Upstream commit: $Commit"
python3 (Join-Path $PackDir "apply_integration.py") --root $Root --upstream-commit $Commit
& ./scripts/onboarding-sync
python3 (Join-Path $PackDir "verify_wave1.py") --root $Root
Write-Host "`n--- git status --short ---"
git status --short
Write-Host "`n--- git diff --stat ---"
git diff --stat
Write-Host "`nWAVE1 APPLY/VERIFY COMPLETE - DO NOT COMMIT YET"
