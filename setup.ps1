# Windows uchun: PowerShell'da `powershell -ExecutionPolicy Bypass -File setup.ps1`
# Ikki alohida venv yaratadi va kerakli versiyalarni o'rnatadi.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== v1env: gapiring<0.2 ==="
py -3 -m venv v1env
.\v1env\Scripts\python.exe -m pip install --upgrade pip
.\v1env\Scripts\pip.exe install "gapiring<0.2"

Write-Host "=== v2env: gapiring (oxirgi) ==="
py -3 -m venv v2env
.\v2env\Scripts\python.exe -m pip install --upgrade pip
.\v2env\Scripts\pip.exe install gapiring

Write-Host "=== Versiyalar ==="
.\v1env\Scripts\gapiring.exe --version
.\v2env\Scripts\gapiring.exe --version

Write-Host "=== Sintez ==="
.\v1env\Scripts\python.exe synth.py --version 1 --model edge
.\v1env\Scripts\python.exe synth.py --version 1 --model large --texts a
.\v2env\Scripts\python.exe synth.py --version 2 --model edge
.\v2env\Scripts\python.exe synth.py --version 2 --model large --texts a

Write-Host "=== Tayyor. Tinglash: python play.py ==="
