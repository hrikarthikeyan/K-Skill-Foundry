$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
python "$ScriptDir\sf_upgrade.py" @args
exit $LASTEXITCODE
