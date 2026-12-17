$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$code = Join-Path $root "codigo"
$work = Join-Path $env:TEMP "lila-build"

py -m pip install --quiet -r (Join-Path $root "requirements.txt")
if ($LASTEXITCODE -ne 0) { exit 1 }

$version = [regex]::Match((Get-Content "$code\app.py" -Raw), 'VERSION = "(\d+\.\d+\.\d+)"').Groups[1].Value
New-Item -ItemType Directory -Force $work | Out-Null
(Get-Content "$code\version.txt" -Raw).Replace("0, 0, 0, 0", ($version.Replace(".", ", ") + ", 0")).Replace("0.0.0", $version) |
  Set-Content "$work\version.txt" -Encoding utf8

py -m PyInstaller --noconfirm --onefile --windowed --name lila `
  --icon "$code\lila.ico" `
  --version-file "$work\version.txt" `
  --add-data "$code\ui;ui" `
  --collect-submodules yt_dlp `
  --distpath "$work\dist" --workpath "$work\work" --specpath "$work" `
  "$code\app.py"
if ($LASTEXITCODE -ne 0) { exit 1 }

Copy-Item "$work\dist\lila.exe" (Join-Path $root "lila.exe") -Force
Write-Host "lila.exe $version"

$iscc = @(
  "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
  "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
  "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($iscc) {
  & $iscc /Q "/DAppVersion=$version" (Join-Path $root "installer.iss")
  if ($LASTEXITCODE -ne 0) { exit 1 }
  Write-Host "lila-setup.exe $version"
} else {
  Write-Warning "Inno Setup 6 no esta instalado: no se genero lila-setup.exe"
}

$names = @("lila.exe")
if ($iscc) { $names += "lila-setup.exe" }
$files = @{}
foreach ($name in $names) {
  $files[$name] = (Get-FileHash (Join-Path $root $name) -Algorithm SHA256).Hash.ToLower()
}
[IO.File]::WriteAllText((Join-Path $root "latest.json"), (@{ version = $version; files = $files } | ConvertTo-Json))
Write-Host "latest.json $version"
