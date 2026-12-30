# Builds a film. Use:  powershell -ExecutionPolicy Bypass -File tools\build.ps1 path\to\film.cpp
param([Parameter(Mandatory=$true)][string]$Source)
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path -replace '\\','/'
$cc = @("g++","clang++") | Where-Object { Get-Command $_ -ErrorAction SilentlyContinue } | Select-Object -First 1
if (-not $cc) { Write-Host "No C++ compiler found. Run tools\check_setup.ps1"; exit 1 }
$out = [IO.Path]::ChangeExtension($Source, ".exe")
$flags = @("-std=c++17","-O3","-march=native","-ffast-math","-Wno-misleading-indentation","-I$root/engine")
if ($cc -eq "g++") {
  $flags += @("-static","-pthread")
  # g++ on Windows can crash with AVX because of the 16-byte stack. This switch avoids it; very old versions do not know it
  $probe = Join-Path $env:TEMP "ht_probe_$PID.cpp"; Set-Content $probe "int main(){return 0;}"
  $ErrorActionPreference = "SilentlyContinue"; & $cc "-Wa,-muse-unaligned-vector-move" $probe -o "$probe.exe" 2>$null; $known = ($LASTEXITCODE -eq 0); $ErrorActionPreference = "Continue"
  if ($known) { $flags += "-Wa,-muse-unaligned-vector-move" } else { $flags = $flags | ForEach-Object { if ($_ -eq "-march=native") { "-march=x86-64-v2" } else { $_ } } }
}
& $cc @flags $Source -o $out
if ($LASTEXITCODE -eq 0) { Write-Host "Built: $out" } else { exit 1 }
