# Start Fairshare. Optional: $env:PORT (use exactly this port), $env:FAIRSHARE_DATA (data file path).
# Without PORT the program tries 8000 to 8009 and prints the address it uses.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$data = if ($env:FAIRSHARE_DATA) { $env:FAIRSHARE_DATA } else { Join-Path $PSScriptRoot "fairshare_data.json" }
$extra = @()
if ($env:PORT) { $extra += @("--port", $env:PORT) }

if (Get-Command python -ErrorAction SilentlyContinue) {
    & python -m fairshare @extra --data $data @args
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -m fairshare @extra --data $data @args
} else {
    Write-Error "Python 3.12 or newer is required but was not found."
    exit 1
}
exit $LASTEXITCODE
