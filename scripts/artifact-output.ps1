# Wrapper for artifact_output.py
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Args
)

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir

if (Get-Command python3 -ErrorAction SilentlyContinue) {
    $PythonBin = "python3"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $PythonBin = "python"
} else {
    Write-Error "python3 or python is required but was not found on this system."
    exit 1
}

& $PythonBin (Join-Path $RepoRoot "scripts/artifact_output.py") @Args
