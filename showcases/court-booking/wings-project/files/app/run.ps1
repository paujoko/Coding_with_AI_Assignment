# Starts the court booking server. Extra arguments are passed on, e.g. .\run.ps1 --port 8080
Set-Location -Path $PSScriptRoot

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    $py = Get-Command py -ErrorAction SilentlyContinue
}
if (-not $py) {
    Write-Error "Python 3.12 or newer is required but was not found."
    exit 1
}

& $py.Source -m courtbooking @args
exit $LASTEXITCODE
