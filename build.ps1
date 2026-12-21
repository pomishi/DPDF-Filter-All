# Builds dist\DPDF Filter\ (PyInstaller) and Output\DPDF-Filter-Setup.exe (Inno Setup 6).
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) { py -3.12 -m venv .venv }
.venv\Scripts\python -m pip install -q -r requirements.txt pyinstaller
# download the model once so it can be bundled
.venv\Scripts\python -c "import dpdfnet; dpdfnet.download('dpdfnet2_48khz_hr')"
$model = "$env:LOCALAPPDATA\dpdfnet\models\dpdfnet2_48khz_hr.onnx"
.venv\Scripts\pyinstaller --noconfirm --clean --windowed --name "DPDF Filter" --icon icon.ico `
  --add-data "$model;models" `
  --exclude-module librosa --exclude-module numba --exclude-module llvmlite `
  --exclude-module sklearn --exclude-module scipy --exclude-module torch dpdf_filter.py
$iscc = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup 6 not found: winget install JRSoftware.InnoSetup" }
& $iscc -Q installer.iss
"Built Output\DPDF-Filter-Setup.exe"
