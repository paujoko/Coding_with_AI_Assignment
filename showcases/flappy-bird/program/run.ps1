# Start the local Flappy Bird server on Windows PowerShell.
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$python = Get-Command python -ErrorAction SilentlyContinue
if ($python) {
    & $python.Source -m flappy @args
    exit $LASTEXITCODE
}

$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) {
    & $py.Source -3 -m flappy @args
    exit $LASTEXITCODE
}

Write-Error "Python 3 not found. Install Python 3.12 or newer."
exit 1
