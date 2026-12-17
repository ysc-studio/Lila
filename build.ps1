$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$code = Join-Path $root "codigo"
$work = Join-Path $env:TEMP "lila-build"

py -m pip install --quiet -r (Join-Path $root "requirements.txt")
if ($LASTEXITCODE -ne 0) { exit 1 }

py -m PyInstaller --noconfirm --onefile --windowed --name lila `
  --icon "$code\lila.ico" `
  --version-file "$code\version.txt" `
  --add-data "$code\ui;ui" `
  --collect-submodules yt_dlp `
  --distpath "$work\dist" --workpath "$work\work" --specpath "$work" `
  "$code\app.py"
if ($LASTEXITCODE -ne 0) { exit 1 }

Copy-Item "$work\dist\lila.exe" (Join-Path $root "lila.exe") -Force
Write-Host "lila.exe"
