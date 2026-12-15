param([string]$Port, [string]$Url, [switch]$Test, [switch]$DryRun)
$ErrorActionPreference = 'Stop'
$config = Join-Path $PSScriptRoot 'watchlist.txt'
if (!$Url -and (Test-Path -LiteralPath $config)) {
    $Url = Get-Content -LiteralPath $config -Raw
}
if (!$Url) { $Url = Read-Host 'Paste the HTTPS link to your saved watchlist' }
$Url = $Url.Trim()
if ($Url -notmatch '^https://[^\s"]+$' -or
    ![Uri]::IsWellFormedUriString($Url, [UriKind]::Absolute) -or
    !([Uri]$Url).Host -or ([Uri]$Url).UserInfo) {
    throw 'Use an HTTPS watchlist link without credentials.'
}

function Open-Watchlist([string]$Line) {
    if ($Line.TrimEnd([char]13) -cne 'STOCK_BUTTON') { return }
    if ($DryRun) { Write-Output 'Press detected'; return }
    Start-Process -FilePath $Url
    Write-Host 'Sent watchlist to default browser.'
}

if ($Test) { Open-Watchlist 'STOCK_BUTTON'; return }
if (!$Port) {
    Write-Host "Available ports: $([System.IO.Ports.SerialPort]::GetPortNames() -join ', ')"
    $Port = Read-Host 'Nano Matter port (e.g. COM4)'
}
if ($Port -notmatch '^COM[0-9]+$') { throw 'Enter a COM port such as COM4.' }
$serial = [System.IO.Ports.SerialPort]::new($Port, 115200)
$serial.ReadTimeout = 500
$serial.DtrEnable = $true
try {
    $serial.Open()
    $serial.DiscardInBuffer()
    Write-Host "Listening on $Port. Press Ctrl+C to stop."
    while ($true) {
        try { $line = $serial.ReadLine() }
        catch [TimeoutException] { continue }
        Open-Watchlist $line
    }
} finally {
    $serial.Dispose()
}
