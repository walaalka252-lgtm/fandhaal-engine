#!/usr/bin/env bash
# Checks what this skill needs and prints the exact install line for anything that is missing. It installs nothing by itself.
ok=1; os="$(uname -s)"; have() { command -v "$1" >/dev/null 2>&1; }
if have g++ || have clang++; then echo "C++ compiler: yes ($( (g++ --version 2>/dev/null || clang++ --version) | head -1))"; else ok=0; echo "C++ compiler: MISSING"; case "$os" in Darwin) echo "  install:  xcode-select --install";; Linux) echo "  install:  sudo apt install g++";; *) echo "  install:  winget install -e --id BrechtSanders.WinLibs.POSIX.UCRT   (then close and reopen Claude)";; esac; fi
if have ffmpeg; then echo "ffmpeg: yes ($(ffmpeg -version | head -1 | cut -c1-40))"; else ok=0; echo "ffmpeg: MISSING"; case "$os" in Darwin) echo "  install:  brew install ffmpeg";; Linux) echo "  install:  sudo apt install ffmpeg";; *) echo "  install:  winget install -e --id Gyan.FFmpeg   (then close and reopen Claude)";; esac; fi
n="$( (nproc || sysctl -n hw.ncpu || echo 4) 2>/dev/null | head -1)"; echo "Processor threads: $n"
[ $ok = 1 ] && echo "Ready." || echo "Not ready yet. Ask the user before installing anything."
