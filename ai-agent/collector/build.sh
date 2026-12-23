#!/usr/bin/env bash
# Builds dist/TG-Collect.exe (MinGW-w64) and dist/TG-Collect.msi (wixl, msitools) on Linux.
#   sudo apt install -y gcc-mingw-w64-x86-64 wixl
# On Windows use build.ps1 instead.
set -euo pipefail
cd "$(dirname "$0")/src"
mkdir -p ../dist
x86_64-w64-mingw32-windres launcher.rc -O coff -o launcher.res
x86_64-w64-mingw32-gcc -O2 -s -municode -Wall -o TG-Collect.exe launcher.c launcher.res
wixl -a x64 -o ../dist/TG-Collect.msi TG-Collect.wxs
mv TG-Collect.exe ../dist/TG-Collect.exe
cp README.txt ../dist/README.txt
rm -f launcher.res
cd ../dist && sha256sum TG-Collect.exe TG-Collect.msi | tee SHA256SUMS.txt
