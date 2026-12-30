# Checks what this skill needs and prints the exact install line for anything that is missing. It installs nothing by itself.
$ok = $true
$cc = @("g++","clang++") | Where-Object { Get-Command $_ -ErrorAction SilentlyContinue } | Select-Object -First 1
if ($cc) { Write-Host "C++ compiler: yes ($cc)" } else { $ok = $false; Write-Host "C++ compiler: MISSING"; Write-Host "  install:  winget install -e --id BrechtSanders.WinLibs.POSIX.UCRT   (then close and reopen Claude)" }
if (Get-Command ffmpeg -ErrorAction SilentlyContinue) { Write-Host "ffmpeg: yes" } else { $ok = $false; Write-Host "ffmpeg: MISSING"; Write-Host "  install:  winget install -e --id Gyan.FFmpeg   (then close and reopen Claude)" }
Write-Host "Processor threads: $env:NUMBER_OF_PROCESSORS"
if ($ok) { Write-Host "Ready." } else { Write-Host "Not ready yet. Ask the user before installing anything." }
