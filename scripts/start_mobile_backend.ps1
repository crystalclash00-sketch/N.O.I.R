# N.O.I.R. Mobile LAN backend launcher
# Run this script on the Windows PC that hosts N.O.I.R.
# Use only on a trusted private Wi-Fi network. Traffic on this LAN endpoint is HTTP.

$ErrorActionPreference = "Stop"
$Port = 8001
$RuleName = "N.O.I.R. Mobile LAN Backend (Private Wi-Fi)"

$principal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "Please reopen PowerShell as Administrator, then run this script again." -ForegroundColor Yellow
    exit 1
}

$profiles = Get-NetConnectionProfile | Where-Object { $_.IPv4Connectivity -ne "Disconnected" }
if (-not ($profiles | Where-Object { $_.NetworkCategory -eq "Private" })) {
    Write-Host "No active Private network profile was found. Set your trusted home Wi-Fi to Private in Windows Settings first." -ForegroundColor Red
    exit 1
}

$repoRoot = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = "$repoRoot\src;$repoRoot"
Set-Location $repoRoot
python -c "import uvicorn, noir.api.app" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Python dependencies are missing. Install N.O.I.R. from the repository setup guide first." -ForegroundColor Red
    exit 1
}

python -c "import faster_whisper" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Android voice input uses local Whisper on this PC. The optional speech package is not installed." -ForegroundColor Yellow
    $installSpeech = Read-Host "Install the speech extra now? This downloads additional Python packages. (Y/N)"
    if ($installSpeech -match "^(Y|YES)$") {
        python -m pip install -e ".[speech]"
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Speech package installation failed. Text chat still works; Android microphone transcription will not." -ForegroundColor Red
        }
    } else {
        Write-Host "Continuing without Whisper. Android text chat works; microphone transcription will be unavailable." -ForegroundColor Yellow
    }
}

$privateProfile = $profiles | Where-Object { $_.NetworkCategory -eq "Private" } | Select-Object -First 1
$addresses = Get-NetIPAddress -AddressFamily IPv4 -InterfaceIndex $privateProfile.InterfaceIndex |
    Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254.*" -and $_.AddressState -eq "Preferred" }
$address = $addresses | Select-Object -First 1
if (-not $address) {
    Write-Host "No usable IPv4 LAN address was found." -ForegroundColor Red
    exit 1
}

Get-NetFirewallRule -DisplayName $RuleName -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -DisplayName $RuleName -Direction Inbound -Action Allow -Protocol TCP -LocalPort $Port -Profile Private -RemoteAddress LocalSubnet | Out-Null

Write-Host ""
Write-Host "N.O.I.R. mobile backend is starting." -ForegroundColor Cyan
Write-Host "On your Android phone (same trusted Wi-Fi), set the API URL to:" -ForegroundColor Green
Write-Host "  http://$($address.IPAddress):$Port" -ForegroundColor White
Write-Host "Use a restricted Android device key generated in N.O.I.R. Settings on the PC." -ForegroundColor Green
Write-Host "Do not use this HTTP endpoint on public/shared Wi-Fi or forward port $Port to the internet." -ForegroundColor Yellow
Write-Host "For remote access away from home, use a private HTTPS mesh VPN such as Tailscale." -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the mobile backend." -ForegroundColor Gray
Write-Host ""

try {
    python -m backend.desktop_sidecar --host 0.0.0.0 --port $Port
}
finally {
    Get-NetFirewallRule -DisplayName $RuleName -ErrorAction SilentlyContinue | Remove-NetFirewallRule
    Write-Host "N.O.I.R. mobile LAN firewall rule removed." -ForegroundColor Gray
}
