$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$app = Join-Path $repoRoot "skill-foundry-central/components/task-cockpit/app.py"

if (Get-Command python3 -ErrorAction SilentlyContinue) {
    & python3 $app @args
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python $app @args
} else {
    throw "python3 or python is required but was not found."
}
exit $LASTEXITCODE
