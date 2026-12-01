; Build with build_companion_release.ps1 -IncludeInstaller.
[Setup]
AppId=EDHF.AllianceCommunityDeposits.EDMC
AppName=Alliance Community Deposits for EDMC
AppVersion={#PluginVersion}
VersionInfoVersion={#PluginVersion}.0
AppPublisher=ED Hotspots Finder
DefaultDirName={code:DefaultPluginDirectory}
DisableDirPage=no
DisableProgramGroupPage=yes
DirExistsWarning=no
UsePreviousAppDir=no
PrivilegesRequired=lowest
SetupArchitecture=x86
SetupMutex=EDHF.AllianceCommunityDeposits.Setup
Uninstallable=no
CreateUninstallRegKey=no
CloseApplications=no
RestartApplications=no
OutputDir={#OutputDirectory}
OutputBaseFilename={#SetupName}
Compression=lzma2
WizardStyle=modern

[Files]
Source: "{#PayloadDirectory}\*"; DestDir: "{tmp}\EDHFPayload"; Flags: dontcopy

[Code]
const
  LegacyPackage = 'EDHF_Community_Navigator';
  CurrentPackage = '{#PluginPackage}';
  AttributeReparsePoint = $400;
  InvalidFileAttributes = $FFFFFFFF;

type
  TProcessEntry = record
    Size, Usage, ProcessId, DefaultHeapId, ModuleId, Threads,
      ParentProcessId, BasePriority, Flags: LongWord;
    ExeName: array[0..259] of AnsiChar;
  end;

var
  DetectionWarning: String;
  InitialDestination, InitialDestinationCaption: String;
  DetectedDestination: String;

function WinGetFileAttributes(Path: String): LongWord;
  external 'GetFileAttributesW@kernel32.dll stdcall';

function AbsoluteDrivePath(Value: String): Boolean;
begin
  Result := (Length(Value) >= 3) and (Copy(Value, 2, 2) = ':\');
end;

function ReadEdmcPathString(Value: String; var Path: String): Boolean;
var
  Quote, Character: Char;
  I: Integer;
  Tail: String;
begin
  Result := False;
  Path := '';
  Value := Trim(Value);
  if Length(Value) < 2 then
    Exit;
  Quote := Value[1];
  if (Quote <> '"') and (Quote <> #39) then
    Exit;
  I := 2;
  while I <= Length(Value) do begin
    Character := Value[I];
    if Character = Quote then begin
      Tail := Trim(Copy(Value, I + 1, MaxInt));
      Result := (Tail = '') or (Copy(Tail, 1, 1) = '#');
      Exit;
    end;
    if (Quote = '"') and (Character = '\') then begin
      I := I + 1;
      if I > Length(Value) then
        Exit;
      Character := Value[I];
      { TOML basic strings from EDMC escape Windows path separators. }
      if (Character <> '\') and (Character <> '"') then
        Exit;
    end;
    Path := Path + Character;
    I := I + 1;
  end;
end;

function ReadEdmcTomlPath(const ConfigFile: String; var Path: String): Boolean;
var
  RawText: AnsiString;
  Text: String;
  Lines: TArrayOfString;
  Line, TableName, Key: String;
  I, EqualsAt: Integer;
  SawSettings, SawPath: Boolean;
begin
  Result := False;
  Path := '';
  SawSettings := False;
  SawPath := False;
  if not LoadStringFromFile(ConfigFile, RawText) then
    Exit;
  Text := Utf8Decode(RawText);
  Lines := StringSplit(Text, [#10], stAll);

  { Recognise the simple [settings] form emitted by EDMC. A general TOML
    document (e.g. multiline strings, quoted or dotted keys) needs review. }
  for I := 0 to GetArrayLength(Lines) - 1 do begin
    Line := Trim(Lines[I]);
    if (Line = '') or (Copy(Line, 1, 1) = '#') then
      Continue;
    if (Pos('"' + '"' + '"', Line) > 0) or (Pos(#39#39#39, Line) > 0) then
      Exit;
    if Copy(Line, 1, 1) = '[' then begin
      if Line = '[settings]' then begin
        if SawSettings then
          Exit;
        SawSettings := True;
        TableName := 'settings';
      end else
        TableName := '';
      Continue;
    end;
    EqualsAt := Pos('=', Line);
    if EqualsAt = 0 then
      Continue; { EDMC can emit multiline arrays of settings. }
    Key := Trim(Copy(Line, 1, EqualsAt - 1));
    if (TableName = 'settings') and (Key = 'plugin_dir') then begin
      if SawPath or not ReadEdmcPathString(Copy(Line, EqualsAt + 1, MaxInt), Path) then
        Exit;
      SawPath := True;
    end else if Pos('plugin_dir', Key) > 0 then
      Exit;
  end;
  Result := SawSettings;
end;

function DefaultPluginDirectory(Param: String): String;
var
  LocalData, ConfigFile, Configured: String;
begin
  DetectionWarning := '';
  DetectedDestination := '';
  LocalData := GetEnv('LOCALAPPDATA');
  if not AbsoluteDrivePath(LocalData) then
    LocalData := ExpandConstant('{localappdata}');
  Result := AddBackslash(LocalData) + 'EDMarketConnector\plugins';
  ConfigFile := AddBackslash(LocalData) + 'EDMarketConnector\config.toml';
  Configured := '';
  if FileExists(ConfigFile) or DirExists(ConfigFile) then begin
    if not ReadEdmcTomlPath(ConfigFile, Configured) then begin
      DetectionWarning := 'Setup could not read the EDMC plugin path reliably. The default folder is shown.';
      Exit;
    end;
    { We recognise EDMC's path entry, rather than validate the complete TOML. }
    if Configured = '' then
      DetectionWarning := 'No custom folder was found in EDMC config.toml. The default folder is shown.'
    else
      DetectionWarning := 'This folder was detected in EDMC config.toml.';
  end else if RegQueryStringValue(HKCU, 'Software\Marginal\EDMarketConnector', 'plugin_dir', Configured) then begin
    if Configured = '' then
      DetectionWarning := 'No custom folder was found in the EDMC legacy configuration. The default folder is shown.'
    else
      DetectionWarning := 'This folder was detected in the EDMC legacy configuration.';
  end;

  if Configured = '' then
    Exit;
  if AbsoluteDrivePath(Configured) and DirExists(Configured) then begin
    Result := Configured;
    DetectedDestination := Configured;
  end else
    DetectionWarning := 'The configured EDMC folder is unavailable. The default folder is shown.';
end;

function ComparableDestination(Path: String): String;
begin
  Path := Trim(Path);
  StringChangeEx(Path, '/', '\', True);
  if AbsoluteDrivePath(Path) then
    Path := ExpandFileName(Path);
  Result := RemoveBackslashUnlessRoot(Path);
end;

procedure DestinationChanged(Sender: TObject);
begin
  if CompareText(ComparableDestination(WizardForm.DirEdit.Text), InitialDestination) = 0 then
    WizardForm.SelectDirLabel.Caption := InitialDestinationCaption
  else
    WizardForm.SelectDirLabel.Caption :=
      'Custom destination selected. Make sure this is the folder containing your EDMC plugins.';
end;

procedure InitializeWizard;
begin
  InitialDestination := ComparableDestination(DefaultPluginDirectory(''));
  if DetectionWarning <> '' then
    InitialDestinationCaption := DetectionWarning + ' You can change the destination below.'
  else
    InitialDestinationCaption :=
      'Setup uses the EDMC configuration or the default plugin folder. You can change the destination below.';
  WizardForm.DirEdit.OnChange := @DestinationChanged;
  DestinationChanged(WizardForm.DirEdit);
end;

function CreateProcessSnapshot(Flags, ProcessId: LongWord): THandle;
  external 'CreateToolhelp32Snapshot@kernel32.dll stdcall';
function ProcessFirst(Snapshot: THandle; var Entry: TProcessEntry): LongWord;
  external 'Process32First@kernel32.dll stdcall';
function ProcessNext(Snapshot: THandle; var Entry: TProcessEntry): LongWord;
  external 'Process32Next@kernel32.dll stdcall';
function CloseSnapshot(Snapshot: THandle): LongWord;
  external 'CloseHandle@kernel32.dll stdcall';

function EdmcClosed(var ErrorMessage: String): Boolean;
var
  Snapshot: THandle;
  Entry: TProcessEntry;
  I: Integer;
  Name: String;
begin
  Result := False;
  ErrorMessage := 'Setup could not check running processes. Close EDMarketConnector and try again.';
  Snapshot := CreateProcessSnapshot(2, 0);
  if Snapshot = THandle($FFFFFFFF) then
    Exit;
  try
    { PROCESSENTRY32 (ANSI), for the 32-bit Setup process. }
    Entry.Size := 296;
    if ProcessFirst(Snapshot, Entry) = 0 then
      Exit;
    repeat
      Name := '';
      for I := 0 to 259 do begin
        if Entry.ExeName[I] = #0 then
          Break;
        Name := Name + Entry.ExeName[I];
      end;
      if (CompareText(Name, 'EDMarketConnector.exe') = 0) or
         (CompareText(Name, 'EDMC.exe') = 0) then begin
        ErrorMessage := 'Close EDMarketConnector completely, including its tray icon, and try again.';
        Exit;
      end;
    until ProcessNext(Snapshot, Entry) = 0;

    if DLLGetLastError = 18 then begin
      ErrorMessage := '';
      Result := True;
    end;
  finally
    CloseSnapshot(Snapshot);
  end;
end;

function IsReparsePoint(Path: String): Boolean;
var
  Attributes: LongWord;
begin
  Attributes := WinGetFileAttributes(Path);
  Result := (Attributes <> InvalidFileAttributes) and ((Attributes and AttributeReparsePoint) <> 0);
end;

function IsCompanionCode(Path, PackageName: String): Boolean;
var
  Source: AnsiString;
begin
  Result := False;
  Path := AddBackslash(Path) + 'load.py';
  if IsReparsePoint(Path) then
    Exit;
  if not LoadStringFromFile(Path, Source) then
    Exit;
  Result := (Pos('from ' + PackageName + '.api_credentials import', String(Source)) > 0) and
    (Pos('def plugin_start3(', String(Source)) > 0);
end;

function ExistingCompanionIsSafe(Path, PackageName: String): Boolean;
begin
  Result := False;
  if IsReparsePoint(Path) then
    Exit;
  if DirExists(Path) then
    Result := IsCompanionCode(Path, PackageName)
  else
    Result := not FileExists(Path);
end;

function OtherCompanionDirectory(Plugins: String): String;
var
  Entry: TFindRec;
  Path: String;
begin
  Result := '';
  if not FindFirst(AddBackslash(Plugins) + '*', Entry) then
    Exit;
  try
    repeat
      if ((Entry.Attributes and FILE_ATTRIBUTE_DIRECTORY) <> 0) and
         (Copy(Entry.Name, 1, 1) <> '.') and (Copy(Entry.Name, 1, 1) <> '_') and
         (CompareText(Entry.Name, LegacyPackage) <> 0) and
         (CompareText(Entry.Name, CurrentPackage) <> 0) then begin
        Path := AddBackslash(Plugins) + Entry.Name;
        if not IsReparsePoint(Path) then
          if IsCompanionCode(Path, LegacyPackage) or IsCompanionCode(Path, CurrentPackage) then begin
            Result := Path;
            Exit;
          end;
      end;
    until not FindNext(Entry);
  finally
    FindClose(Entry);
  end;
end;

function ValidateDestination(Plugins: String): String;
var
  Path, Parent: String;
begin
  Result := '';
  if (Length(Plugins) < 4) or (Copy(Plugins, 2, 2) <> ':\') then begin
    Result := 'Choose a plugin directory on a local Windows drive.';
    Exit;
  end;
  Parent := ExtractFileDir(Plugins);
  if (Parent = '') or (CompareText(Parent, Plugins) = 0) then begin
    Result := 'Choose the EDMC plugin directory rather than a drive root.';
    Exit;
  end;
  Path := Plugins;
  while Path <> '' do begin
    if IsReparsePoint(Path) then begin
      Result := 'Choose an EDMC plugin path without junctions or symbolic links.';
      Exit;
    end;
    if (CompareText(ExtractFileName(Path), LegacyPackage) = 0) or
       (CompareText(ExtractFileName(Path), CurrentPackage) = 0) or
       FileExists(AddBackslash(Path) + 'load.py') then begin
      Result := 'Choose the folder that contains EDMC plugins, rather than an individual plugin folder.';
      Exit;
    end;
    Parent := ExtractFileDir(Path);
    if CompareText(Path, Parent) = 0 then
      Break;
    Path := Parent;
  end;

  if DirExists(AddBackslash(Plugins) + LegacyPackage + '.disabled') or
     DirExists(AddBackslash(Plugins) + CurrentPackage + '.disabled') or
     IsReparsePoint(AddBackslash(Plugins) + LegacyPackage + '.disabled') or
     IsReparsePoint(AddBackslash(Plugins) + CurrentPackage + '.disabled') then
    Result := 'A disabled companion is present. Move it to a backup outside the plugin directory before installing.'
  else if not ExistingCompanionIsSafe(AddBackslash(Plugins) + LegacyPackage, LegacyPackage) then
    Result := 'The legacy companion path is occupied by unrecognized files. Inspect it before continuing.'
  else if not ExistingCompanionIsSafe(AddBackslash(Plugins) + CurrentPackage, CurrentPackage) then
    Result := 'The destination companion path is occupied by unrecognized files. Inspect it before continuing.'
  else begin
    Path := OtherCompanionDirectory(Plugins);
    if Path <> '' then
      Result := 'Another companion copy was found. Move it outside the plugin directory before installing:' + #13#10 + Path;
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  ErrorMessage: String;
begin
  Result := True;
  if CurPageID = wpSelectDir then begin
    ErrorMessage := ValidateDestination(RemoveBackslashUnlessRoot(WizardDirValue));
    Result := ErrorMessage = '';
    if not Result then
      SuppressibleMsgBox(ErrorMessage, mbError, MB_OK, IDOK);
  end;
end;

function CreateWorkspace(Plugins: String): String;
var
  Prefix, Candidate: String;
  Suffix: Integer;
begin
  Prefix := AddBackslash(ExtractFileDir(Plugins)) + 'EDHF-companion-backup-' +
    GetDateTimeString('yyyymmdd-hhnnss', #0, #0);
  for Suffix := 1 to 100 do begin
    Candidate := Prefix + '-' + IntToStr(Suffix);
    if CreateDir(Candidate) then begin
      Result := Candidate;
      Exit;
    end;
    if not DirExists(Candidate) then
      Break;
  end;
  RaiseException('Could not create a staging and backup folder beside the EDMC plugin directory.');
end;

procedure StagePayload(Destination: String);
var
  Source: String;
  LoadSource: AnsiString;
  Entry: TFindRec;
begin
  Source := ExpandConstant('{tmp}\EDHFPayload\');
  if not CreateDir(Destination) then
    RaiseException('Could not stage the new companion.');
  if not FindFirst(Source + '*', Entry) then
    RaiseException('Setup payload is missing.');
  try
    repeat
      if (Entry.Attributes and FILE_ATTRIBUTE_DIRECTORY) = 0 then
        if not CopyFile(Source + Entry.Name, AddBackslash(Destination) + Entry.Name, True) then
          RaiseException('Could not stage ' + Entry.Name + '.');
    until not FindNext(Entry);
  finally
    FindClose(Entry);
  end;
  Log('Validating staged companion.');
  if not ExistingCompanionIsSafe(Destination, CurrentPackage) or
     not LoadStringFromFile(AddBackslash(Destination) + 'load.py', LoadSource) or
     (Pos('VERSION = "{#PluginVersion}"', String(LoadSource)) = 0) then
    RaiseException('The staged companion name or version could not be verified.');
end;

function MoveDirectory(Source, Destination: String): LongWord;
  external 'MoveFileW@kernel32.dll stdcall';

function MoveCompanion(Source, Destination: String): Boolean;
var
  Attempt, ErrorCode: Integer;
begin
  Result := False;
  for Attempt := 1 to 8 do begin
    if MoveDirectory(Source, Destination) <> 0 then begin
      Result := True;
      Exit;
    end;
    ErrorCode := DLLGetLastError;
    if (ErrorCode <> 5) and (ErrorCode <> 32) and (ErrorCode <> 33) then
      Break;
    if Attempt < 8 then
      Sleep(100);
  end;
  Log('Could not move ' + Source + ' to ' + Destination + ' (Windows error ' +
    IntToStr(ErrorCode) + ').');
end;

procedure ParkCompanion(Path, Backup: String; var Moved: Boolean);
begin
  if DirExists(Path) then begin
    if not MoveCompanion(Path, Backup) then
      RaiseException('Could not move the companion to its backup: ' + Path);
    Moved := True;
  end;
end;

procedure ActivateCompanion(Plugins: String);
var
  Workspace, Staged, OldPath, NewPath, OldBackup, NewBackup, ErrorMessage: String;
  OldMoved, NewMoved, RestoreFailed: Boolean;
begin
  Log('Creating companion workspace.');
  Workspace := CreateWorkspace(Plugins);
  Staged := AddBackslash(Workspace) + 'staged';
  OldPath := AddBackslash(Plugins) + LegacyPackage;
  NewPath := AddBackslash(Plugins) + CurrentPackage;
  OldBackup := AddBackslash(Workspace) + LegacyPackage;
  NewBackup := AddBackslash(Workspace) + CurrentPackage;
  OldMoved := False;
  NewMoved := False;
  try
    Log('Staging companion payload.');
    StagePayload(Staged);
    ErrorMessage := ValidateDestination(Plugins);
    if ErrorMessage <> '' then
      RaiseException(ErrorMessage);
    if not EdmcClosed(ErrorMessage) then
      RaiseException(ErrorMessage);
    Log('Backing up installed companions.');
    ParkCompanion(OldPath, OldBackup, OldMoved);
    ParkCompanion(NewPath, NewBackup, NewMoved);
    if not MoveCompanion(Staged, NewPath) then
      RaiseException('Could not activate the new companion.');
  except
    ErrorMessage := GetExceptionMessage;
    Log('Companion activation failed: ' + ErrorMessage);
    RestoreFailed := False;
    if NewMoved then
      if not MoveCompanion(NewBackup, NewPath) then
        RestoreFailed := True;
    if OldMoved then
      if not MoveCompanion(OldBackup, OldPath) then
        RestoreFailed := True;
    if RestoreFailed then
      RaiseException(ErrorMessage + #13#10 +
        'Automatic recovery could not restore every folder. Keep EDMC closed. Review the backup at:' + #13#10 + Workspace);
    DelTree(Staged, True, True, True);
    RemoveDir(Workspace);
    RaiseException(ErrorMessage + #13#10 + 'Any companion folders moved by Setup have been restored.');
  end;

  { Workspace was created exclusively by this activation. Never enumerate or
    remove other EDHF-companion-backup folders. Cleanup is outside the rollback
    block: the new companion is already active and the old files may now be
    partially deleted if Windows prevents complete cleanup. }
  Log('New companion activated. Removing temporary workspace: ' + Workspace);
  if not DelTree(Workspace, True, True, True) then begin
    Log('Temporary companion workspace could not be completely removed: ' + Workspace);
    SuppressibleMsgBox(
      'The companion was installed successfully, but temporary installation files could not be completely removed:' + #13#10 +
      Workspace + #13#10 +
      'Close any application using these files and remove this temporary folder manually.',
      mbInformation, MB_OK, IDOK);
  end;
end;


function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Plugins: String;
  CreatedPlugins: Boolean;
begin
  Plugins := RemoveBackslashUnlessRoot(WizardDirValue);
  if WizardSilent and (ExpandConstant('{param:DIR|}') = '') and
     ((DetectedDestination = '') or not DirExists(Plugins) or
      (CompareText(ComparableDestination(Plugins), ComparableDestination(DetectedDestination)) <> 0)) then begin
    Result := 'Specify /DIR for an unattended install after verifying the EDMC plugin directory.';
    Exit;
  end;
  Result := ValidateDestination(Plugins);
  if Result <> '' then
    Exit;
  if not EdmcClosed(Result) then
    Exit;

  CreatedPlugins := False;
  try
    ExtractTemporaryFiles('{tmp}\EDHFPayload\*');
    if not DirExists(Plugins) then begin
      if not ForceDirectories(Plugins) then
        RaiseException('Could not create the selected EDMC plugin directory.');
      CreatedPlugins := True;
    end;
    ActivateCompanion(Plugins);
  except
    Result := GetExceptionMessage;
    if CreatedPlugins then
      RemoveDir(Plugins);
  end;
end;
