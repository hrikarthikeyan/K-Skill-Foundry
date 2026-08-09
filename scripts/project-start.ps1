# Project Start Gate -- Windows PowerShell bootstrap wrapper.
#
# This script's only job is to get *some* Python running so it can hand
# off to the real cross-platform checker (project_start.py). It does not
# duplicate the checker's logic. If a suitable Python already exists
# (the common case), this is a one-line handoff.
#
# If no Python interpreter exists at all, this script shows the verified
# proposed acquisition method (winget, package ID verified against the
# official winget-pkgs manifest repository; falls back to the official
# python.org installer), asks for explicit approval, performs only the
# one approved step, then reruns the Python checker.
#
# Logic-tested on macOS via the shared Python core's self-test; piloted on
# Windows via the same core and these session wrappers.

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Core = Join-Path $ScriptDir "project_start.py"

function Find-Python {
    foreach ($candidate in @("python3.14", "python3.13", "python3.12", "python", "python3")) {
        $found = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($found) { return $found.Source }
    }
    return $null
}

$PythonBin = Find-Python

if ($PythonBin) {
    & $PythonBin $Core @args
    exit $LASTEXITCODE
}

Write-Host "No Python interpreter was found on this Windows machine."
Write-Host ""
Write-Host "Verified acquisition methods for this machine:"
$WingetAvailable = Get-Command winget -ErrorAction SilentlyContinue
if ($WingetAvailable) {
    Write-Host "  1. winget (verified package ID against the official winget-pkgs"
    Write-Host "     manifest repository): winget install --id Python.Python.3.14 -e"
    Write-Host "     (or Python.Python.3.13 -e if you need the pinned presentation stack today)"
}
Write-Host "  2. Official python.org installer (manual): https://www.python.org/downloads/"
Write-Host ""
$Reply = Read-Host "Install Python 3.14 with winget now? [y/N]"

if ($Reply -match '^[yY]') {
    if (-not $WingetAvailable) {
        Write-Host "winget is not available. Use the official python.org installer instead:"
        Write-Host "  https://www.python.org/downloads/"
        exit 1
    }
    Write-Host "Running: winget install --id Python.Python.3.14 -e"
    winget install --id Python.Python.3.14 -e
} else {
    Write-Host "No installation performed. Install Python yourself (e.g. via"
    Write-Host "https://www.python.org/downloads/) and re-run this script."
    exit 1
}

$PythonBin = Find-Python
if (-not $PythonBin) {
    Write-Host "Python still not found after installation. Please check the installation and re-run."
    exit 1
}

& $PythonBin $Core @args
exit $LASTEXITCODE
