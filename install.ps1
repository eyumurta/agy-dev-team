param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$InstallerArgs
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCmd) {
    $PythonCmd = Get-Command py -ErrorAction SilentlyContinue
}
if (-not $PythonCmd) {
    Write-Error "Python 3.9+ bulunamadi. Lutfen Python kurun ve tekrar deneyin."
    exit 1
}

& $PythonCmd.Source (Join-Path $ScriptDir "install.py") @InstallerArgs
exit $LASTEXITCODE
