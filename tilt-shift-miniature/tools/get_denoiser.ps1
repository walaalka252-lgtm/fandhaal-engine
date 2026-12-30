# Optional: Intel Open Image Denoise (free, Apache 2.0) gives cleaner pictures with fewer samples. The engine works without it.
#   powershell -ExecutionPolicy Bypass -File tools\get_denoiser.ps1          only shows what would be downloaded, from where and how big it is
#   powershell -ExecutionPolicy Bypass -File tools\get_denoiser.ps1 -Yes     downloads it into engine\oidn . Ask the user first, and only run this after a clear yes
param([switch]$Yes)
$v = "2.4.1"; $f = "oidn-$v.x64.windows.zip"; $url = "https://github.com/RenderKit/oidn/releases/download/v$v/$f"
$to = Join-Path (Resolve-Path (Join-Path $PSScriptRoot "..")).Path "engine\oidn"
Write-Host "File:    $f, about 57 MB"; Write-Host "From:    $url"; Write-Host "Into:    $to (only the processor version is kept, about 60 MB)"; Write-Host "Licence: Apache 2.0"
if (-not $Yes) { Write-Host "Nothing was downloaded. After the user agreed, run this again with -Yes"; exit 0 }
$ErrorActionPreference = "Stop"; $ProgressPreference = "SilentlyContinue"; $t = Join-Path $env:TEMP ("oidn_" + [guid]::NewGuid()); New-Item -ItemType Directory $t | Out-Null
Invoke-WebRequest $url -OutFile (Join-Path $t $f); Expand-Archive (Join-Path $t $f) $t; New-Item -ItemType Directory -Force $to | Out-Null
$b = Join-Path $t "oidn-$v.x64.windows\bin"; foreach ($n in "OpenImageDenoise.dll","OpenImageDenoise_core.dll","OpenImageDenoise_device_cpu.dll","tbb*.dll") { Copy-Item (Join-Path $b $n) $to }
Remove-Item -Recurse -Force $t; Write-Host "Done. 'film info' now shows: cleaner: Open Image Denoise"
