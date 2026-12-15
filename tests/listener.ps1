$ErrorActionPreference = 'Stop'
$listener = Join-Path $PSScriptRoot '../Watchlist.ps1'
$example = 'https://example.org/list?a=1&b=2'
$script:opened = @()
function Start-Process([string]$FilePath) { $script:opened += $FilePath }
. $listener -Url $example -Test
Open-Watchlist 'noise'
Open-Watchlist 'STOCK_BUTTON https://example.net'
Open-Watchlist "STOCK_BUTTON`r"
if ($opened.Count -ne 2 -or $opened[0] -ne $example -or $opened[1] -ne $example) {
    throw 'Unexpected launch'
}
foreach ($invalid in 'file:///test', 'http://example.org', 'https://user@example.org') {
    try { & $listener -Url $invalid -Test }
    catch { if ($_.Exception.Message -like 'Use an HTTPS*') { continue }; throw }
    throw "Accepted $invalid"
}
'Listener tests passed'
