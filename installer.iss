#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{6F0B1C7E-9A52-4E8B-9C3D-2B7A1F4D8E10}
AppName=lila
AppVersion={#AppVersion}
AppPublisher=YSC - Francisco Espindola
AppCopyright=(c) 2026 YSC - Francisco Espindola
DefaultDirName={localappdata}\Programs\lila
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=.
OutputBaseFilename=lila-setup
SetupIconFile=codigo\lila.ico
UninstallDisplayIcon={app}\lila.exe
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
CloseApplications=no
RestartApplications=no
ShowLanguageDialog=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
es.InstallFFmpeg=Instalar ffmpeg (necesario para las descargas)
en.InstallFFmpeg=Install ffmpeg (required for downloads)
es.CloseLila=Cerrá lila antes de continuar.
en.CloseLila=Please close lila before continuing.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"
Name: "ffmpeg"; Description: "{cm:InstallFFmpeg}"; Check: not WizardSilent

[Files]
Source: "lila.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\lila"; Filename: "{app}\lila.exe"
Name: "{autodesktop}\lila"; Filename: "{app}\lila.exe"; Tasks: desktopicon

[Run]
Filename: "{cmd}"; Parameters: "/c winget install --id Gyan.FFmpeg -e"; Tasks: ffmpeg
Filename: "{app}\lila.exe"; Description: "{cm:LaunchProgram,lila}"; Flags: nowait postinstall skipifsilent
Filename: "{app}\lila.exe"; Parameters: "--updated --no-window"; Flags: nowait; Check: WizardSilent

[UninstallDelete]
Type: files; Name: "{app}\lila.old.exe"
Type: files; Name: "{app}\lila.new.exe"

[Code]
function IsLocked(Path: String): Boolean;
var
  Stream: TFileStream;
begin
  Result := False;
  if not FileExists(Path) then
    Exit;
  try
    Stream := TFileStream.Create(Path, fmOpenReadWrite or fmShareDenyNone);
    Stream.Free;
  except
    Result := True;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Exe: String;
  Tries: Integer;
begin
  Result := '';
  Exe := ExpandConstant('{app}\lila.exe');
  Tries := 0;
  while IsLocked(Exe) and (Tries < 60) do
  begin
    Sleep(500);
    Tries := Tries + 1;
  end;
  if IsLocked(Exe) then
    Result := CustomMessage('CloseLila');
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Folder, Conf: String;
begin
  if CurStep = ssPostInstall then
  begin
    Folder := ExpandConstant('{userappdata}\lila');
    Conf := Folder + '\ajustes.json';
    if not FileExists(Conf) then
    begin
      ForceDirectories(Folder);
      SaveStringToFile(Conf, '{"lang": "' + ActiveLanguage + '"}', False);
    end;
  end;
end;
