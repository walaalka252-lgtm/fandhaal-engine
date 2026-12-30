#!/usr/bin/env bash
# Builds a film. Use: bash tools/build.sh path/to/film.cpp      (Mac, Linux, and Git Bash on Windows)
set -e
here="$(cd "$(dirname "$0")/.." && pwd)"; command -v cygpath >/dev/null 2>&1 && here="$(cygpath -m "$here")"
src="${1:?Give the path to film.cpp}"; out="${2:-${src%.cpp}}"
cc=""; for c in g++ clang++; do command -v $c >/dev/null 2>&1 && { cc=$c; break; }; done
[ -z "$cc" ] && { echo "No C++ compiler found. Run: bash \"$here/tools/check_setup.sh\""; exit 1; }
flags=(-std=c++17 -O3 -ffast-math -pthread -Wno-misleading-indentation "-I$here/engine"); libs=(); win=0
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) win=1; flags+=(-static); out="${out%.exe}.exe";; Linux) libs=(-ldl);; esac
probe="$out.probe"; echo 'int main(){return 0;}' > "$probe.cpp"; knows() { "$cc" "$1" "$probe.cpp" -o "$probe" >/dev/null 2>&1; }
if [ $win = 1 ] && [ "$cc" = "g++" ]; then
  # g++ on Windows can crash with AVX because of the 16-byte stack. The second switch avoids it
  if knows -Wa,-muse-unaligned-vector-move; then flags+=(-march=native -Wa,-muse-unaligned-vector-move); else flags+=(-march=x86-64-v2); fi
elif knows -march=native; then flags+=(-march=native); fi
rm -f "$probe" "$probe.exe" "$probe.cpp"
"$cc" "${flags[@]}" "$src" -o "$out" ${libs[@]+"${libs[@]}"}
echo "Built: $out"
