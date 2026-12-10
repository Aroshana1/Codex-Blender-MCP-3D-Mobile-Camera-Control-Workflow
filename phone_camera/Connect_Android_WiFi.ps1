param([switch]$Reconnect)
$ErrorActionPreference='Stop'
$adb=Join-Path $PSScriptRoot 'platform-tools\adb.exe'
function Read-Endpoint([string]$Prompt) {
 $value=(Read-Host $Prompt).Trim()
 if ($value -notmatch '^([0-9]{1,3}\.){3}[0-9]{1,3}:[0-9]{1,5}$') { throw 'Use the exact IPv4:port shown on the phone, for example 192.168.8.123:37001' }
 $parts=$value.Split(':');$parsed=$null
 if (-not [System.Net.IPAddress]::TryParse($parts[0],[ref]$parsed) -or [int]$parts[1] -lt 1 -or [int]$parts[1] -gt 65535) { throw 'Invalid IP address or port' }
 return $value
}
try {
 Write-Host 'Android wireless camera connection - no USB cable needed' -ForegroundColor Cyan
 Write-Host 'Phone and PC must be on the same Wi-Fi. Enable Wireless debugging on the phone.'
 if (-not $Reconnect) {
  Write-Host 'On the phone choose Pair device with pairing code. Keep that popup open.'
  $pair=Read-Endpoint 'Enter IP address:port from the PAIRING popup'
  & $adb pair $pair
  if ($LASTEXITCODE -ne 0) { throw 'Pairing failed. Reopen the pairing popup and try again.' }
 }
 Write-Host 'Close the pairing popup. Use IP address & Port from the MAIN Wireless debugging screen.'
 $target=Read-Endpoint 'Enter the MAIN connection IP address:port (usually a different port)'
 & $adb connect $target
 if ($LASTEXITCODE -ne 0) { throw 'Wi-Fi connection failed' }
 & $adb -s $target get-state
 if ($LASTEXITCODE -ne 0) { throw 'Phone is not connected. Check the main-screen port.' }
 & $adb -s $target reverse tcp:8765 tcp:8765
 if ($LASTEXITCODE -ne 0) { throw 'Camera port forwarding failed' }
 Write-Host 'READY: Open Chrome on the phone: http://localhost:8765' -ForegroundColor Green
 Write-Host 'Open_Phone_Camera.cmd starts Blender. Enter its six-digit camera PIN in the webpage.'
 Write-Host 'Tap Connect, Enable phone aim, then Recenter aim. The pairing code and camera PIN are different.'
} catch {Write-Host $_ -ForegroundColor Red}
Read-Host 'Press Enter to close'
