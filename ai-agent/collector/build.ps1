# Builds dist\TG-Collect.exe and dist\TG-Collect.msi on Windows.
# Needs: MinGW-w64 (gcc + windres on PATH, e.g. winget install -e --id MSYS2.MSYS2, then pacman -S mingw-w64-x86_64-gcc)
#        WiX Toolset v3 (candle.exe / light.exe on PATH, https://wixtoolset.org)
# Sign both files with your code-signing certificate before distribution (signtool sign /a /fd SHA256 ...).
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "src")
New-Item -ItemType Directory -Force -Path ..\dist | Out-Null
& windres launcher.rc -O coff -o launcher.res
& gcc -O2 -s -municode -Wall -o TG-Collect.exe launcher.c launcher.res
& candle.exe -arch x64 -o TG-Collect.wixobj TG-Collect.wxs
& light.exe -o ..\dist\TG-Collect.msi TG-Collect.wixobj
Move-Item -Force TG-Collect.exe ..\dist\TG-Collect.exe
Copy-Item -Force README.txt ..\dist\README.txt
Remove-Item -Force launcher.res, TG-Collect.wixobj, ..\dist\TG-Collect.wixpdb -ErrorAction SilentlyContinue
Get-FileHash ..\dist\TG-Collect.exe, ..\dist\TG-Collect.msi -Algorithm SHA256 |
    ForEach-Object { "{0}  {1}" -f $_.Hash.ToLower(), (Split-Path $_.Path -Leaf) } | Tee-Object ..\dist\SHA256SUMS.txt
