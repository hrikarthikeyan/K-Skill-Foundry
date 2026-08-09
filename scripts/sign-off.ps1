# Session sign-off -- Windows PowerShell wrapper for session_manager.py.
#
# Determines the repository root from this script's location and hands off
# to the shared Python implementation. Never contains a hardcoded personal path.

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Core = Join-Path $ScriptDir "session_manager.py"

function Find-Python {
    foreach ($candidate in @("python3.14", "python3.13", "python3.12", "python", "python3")) {
        $found = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($found) { return $found.Source }
    }
    return $null
}

$PythonBin = Find-Python
if (-not $PythonBin) {
    Write-Host "Error: Python is required but was not found on this system."
    exit 1
}

& $PythonBin $Core sign-off @args
exit $LASTEXITCODE
