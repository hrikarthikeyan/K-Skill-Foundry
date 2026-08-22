$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
python "$ScriptDir\sf_version.py" @args
exit $LASTEXITCODE
