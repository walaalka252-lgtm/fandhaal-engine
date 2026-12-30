#!/usr/bin/env bash
# Optional: Intel Open Image Denoise (free, Apache 2.0) gives cleaner pictures with fewer samples. The engine works without it.
#   bash tools/get_denoiser.sh          only shows what would be downloaded, from where and how big it is
#   bash tools/get_denoiser.sh --yes    downloads it into engine/oidn/ . Ask the user first, and only run this after a clear yes
set -e
v=2.4.1; here="$(cd "$(dirname "$0")/.." && pwd)"; to="$here/engine/oidn"; os="$(uname -s)"
case "$os" in Darwin) [ "$(uname -m)" = "arm64" ] && f="oidn-$v.arm64.macos.tar.gz" || f="oidn-$v.x86_64.macos.tar.gz"; mb=52;; Linux) f="oidn-$v.x86_64.linux.tar.gz"; mb=65;; *) f="oidn-$v.x64.windows.zip"; mb=57;; esac
url="https://github.com/RenderKit/oidn/releases/download/v$v/$f"
echo "File:   $f, about $mb MB"; echo "From:   $url"; echo "Into:   $to (only the processor version is kept, about 60 MB)"; echo "Licence: Apache 2.0"
[ "$1" = "--yes" ] || { echo "Nothing was downloaded. After the user agreed, run: bash tools/get_denoiser.sh --yes"; exit 0; }
t="$(mktemp -d)"; curl -L --fail -o "$t/$f" "$url"
case "$f" in *.zip) unzip -q "$t/$f" -d "$t";; *) tar -xzf "$t/$f" -C "$t";; esac
mkdir -p "$to"; d="$t/${f%.tar.gz}"; d="${d%.zip}"
if [ -d "$d/bin" ] && ls "$d"/bin/*.dll >/dev/null 2>&1; then cp "$d"/bin/OpenImageDenoise.dll "$d"/bin/OpenImageDenoise_core.dll "$d"/bin/OpenImageDenoise_device_cpu.dll "$d"/bin/tbb*.dll "$to/"; else cp -P "$d"/lib/libOpenImageDenoise.* "$d"/lib/libOpenImageDenoise_core.* "$d"/lib/libOpenImageDenoise_device_cpu.* "$d"/lib/libtbb* "$to/"; fi
[ "$os" = Darwin ] && xattr -dr com.apple.quarantine "$to" 2>/dev/null || true
rm -rf "$t"; echo "Done. 'film info' now shows: cleaner: Open Image Denoise"
