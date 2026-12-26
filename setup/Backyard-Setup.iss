; Backyard-Setup.exe: small online installer. Fetches the seven parts of the game from the GitHub release one by one, checks each SHA-256, unpacks it, deletes it, goes on.
; Stopped or cut off: finished parts stay, the next start goes on with the missing ones (parts.ini). A new version fetches only parts that changed.
; Build: ISCC.exe Backyard-Setup.iss    Test against another address: Backyard-Setup.exe /BASE=http://127.0.0.1:8123/
#define Ver "1.0.0"
#define Base "https://github.com/RezAIT00/backyard/releases/download/v1.0.0/"
#ifndef MinCard
  #define MinCard 16
#endif
#ifndef Room
  #define Room 500000000
#endif
[Setup]
AppId={{6B1F3C7E-52C4-4E0B-9C39-BAC4A2D1E001}
AppName=Backyard
AppVersion={#Ver}
AppVerName=Backyard
AppPublisher=RezAIT00
AppPublisherURL=https://github.com/RezAIT00/backyard
VersionInfoVersion={#Ver}
VersionInfoDescription=Backyard Setup
OutputDir=out
OutputBaseFilename=Backyard-Setup
SetupIconFile=..\unreal\Backyard\Build\Windows\Application.ico
UninstallDisplayIcon={app}\Backyard.exe
UninstallDisplaySize=12974837166
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\Backyard
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
ArchiveExtraction=full
Compression=lzma2
SolidCompression=yes
WizardStyle=modern dynamic
WizardImageFile=side.png
WizardSmallImageFile=small.png
WizardImageFileDynamicDark=side.png
WizardSmallImageFileDynamicDark=small.png
DisableWelcomePage=no
DisableDirPage=no
DisableProgramGroupPage=yes
DisableReadyPage=yes
UsePreviousAppDir=yes
DirExistsWarning=no
CloseApplications=no
SetupLogging=yes
[Messages]
SetupAppTitle=Backyard
SetupWindowTitle=Backyard
WelcomeLabel1=Backyard
WelcomeLabel2=Get out of the armchair, open the back door and walk.%n%nSetup downloads the game (13 GB) and installs it for you. You can stop at any time and go on later.%n%nYou need a graphics card with about 15 GB of free memory.
WizardSelectDir=Choose a folder
SelectDirDesc=Where should Backyard go?
SelectDirLabel3=Setup will put the game into this folder.
SelectDirBrowseLabel=For another folder or drive, click Browse.
FinishedHeadingLabel=Backyard is ready
FinishedLabel=You can start it from the Start menu.
ClickFinish=The first start takes a little longer, because the picture is prepared for your graphics card.
[Icons]
Name: "{autoprograms}\Backyard"; Filename: "{app}\Backyard.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\Backyard"; Filename: "{app}\Backyard.exe"; WorkingDir: "{app}"; Check: WantDesktop
[Run]
Filename: "{app}\Backyard.exe"; Description: "Start Backyard now"; WorkingDir: "{app}"; Flags: postinstall nowait skipifsilent
[UninstallDelete]
Type: filesandordirs; Name: "{app}\Backyard"
Type: filesandordirs; Name: "{app}\Engine"
Type: filesandordirs; Name: "{app}\Licences"
Type: files; Name: "{app}\Backyard.exe"
Type: files; Name: "{app}\How to walk.txt"
Type: files; Name: "{app}\NOTICES.txt"
Type: files; Name: "{app}\parts.ini"
Type: dirifempty; Name: "{app}"
[Code]
const N = 7; GB = 1000000000;
type TPart = record Zip, Size: Int64; Sha, Main: String; MainSize: Int64; end;
var
  P: array[1..N] of TPart; Page: TOutputProgressWizardPage; StopButton: TNewButton; Desktop: TNewCheckBox; SpaceText: TNewStaticText;
  Stopped: Boolean; Cur: Integer; DoneBytes, AllBytes, LastTick, StartTick, StartBytes, Speed: Int64;
function GetTickCount64: Int64; external 'GetTickCount64@kernel32.dll stdcall';
function RegGetValue(Key: Cardinal; SubKey, Value: String; Flags: Cardinal; var Kind: Cardinal; var Data: Int64; var Size: Cardinal): Integer; external 'RegGetValueW@advapi32.dll stdcall';

procedure Part(K: Integer; Zip, Size: Int64; Sha, Main: String; MainSize: Int64);
begin P[K].Zip := Zip; P[K].Size := Size; P[K].Sha := Sha; P[K].Main := Main; P[K].MainSize := MainSize; end;
#include "parts.iss"

function WantDesktop: Boolean; begin Result := WizardSilent or Desktop.Checked; end;
function Gig(B: Int64): String; begin Result := IntToStr(B div GB) + '.' + IntToStr((B mod GB) div 100000000); end;

{ memory of the largest graphics card in GB as the driver writes it down, 0 = not known }
function CardMemory: Int64;
var I: Integer; Kind, Size: Cardinal; V: Int64;
begin
  Result := 0;
  for I := 0 to 15 do begin
    V := 0; Size := 8;
    if RegGetValue($80000002, 'SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\' + Format('%.4d', [I]), 'HardwareInformation.qwMemorySize', $FFFF, Kind, V, Size) = 0 then
      if (V + 536870912) div 1073741824 > Result then Result := (V + 536870912) div 1073741824;
  end;
end;

function Ready(K: Integer): Boolean;
var S: Int64;
begin
  Result := (GetIniString('parts', IntToStr(K), '', ExpandConstant('{app}\parts.ini')) = P[K].Sha) and FileSize64(ExpandConstant('{app}\') + P[K].Main, S) and (S = P[K].MainSize);
  if Result and (K = 1) then Result := FileExists(ExpandConstant('{app}\Backyard.exe'));
end;

procedure DeleteGame;
var A: String;
begin
  A := ExpandConstant('{app}\'); DelTree(A + 'Backyard', True, True, True); DelTree(A + 'Engine', True, True, True); DelTree(A + 'Licences', True, True, True);
  DeleteFile(A + 'Backyard.exe'); DeleteFile(A + 'How to walk.txt'); DeleteFile(A + 'NOTICES.txt'); DeleteFile(A + 'parts.ini'); RemoveDir(ExpandConstant('{app}'));
end;

function Left(Seconds: Int64): String;
begin
  if Seconds < 60 then Result := 'less than a minute left' else if Seconds < 5400 then Result := 'about ' + IntToStr((Seconds + 30) div 60) + ' min left' else Result := 'about ' + IntToStr(Seconds div 3600) + ' h ' + IntToStr((Seconds mod 3600) div 60) + ' min left';
end;

function OnDownload(const Url, FileName: String; const Progress, ProgressMax: Int64): Boolean;
var T: Int64; S: String;
begin
  T := GetTickCount64;
  if (T - LastTick > 250) or (Progress = P[Cur].Zip) then begin
    LastTick := T; S := '';
    if T - StartTick > 2000 then begin
      Speed := (DoneBytes + Progress - StartBytes) * 1000 div (T - StartTick);
      if Speed > 0 then S := IntToStr(Speed div 1000000) + '.' + IntToStr((Speed mod 1000000) div 100000) + ' MB/s, ' + Left((AllBytes - DoneBytes - Progress) div Speed);
    end;
    Page.SetText('Downloading ' + Gig(DoneBytes + Progress) + ' of ' + Gig(AllBytes) + ' GB', S);
    Page.SetProgress((DoneBytes + Progress) div 100000, AllBytes div 100000);
  end;
  Result := not Stopped;
end;

function OnExtract(const ArchiveName, FileName: String; const Progress, ProgressMax: Int64): Boolean;
var T: Int64;
begin
  T := GetTickCount64;
  if T - LastTick > 250 then begin LastTick := T; Page.SetProgress((DoneBytes + P[Cur].Zip) div 100000, AllBytes div 100000); end;
  Result := not Stopped;
end;

procedure StopClick(Sender: TObject); begin Stopped := True; StopButton.Enabled := False; end;

{ one part: download with new tries, check, unpack, delete. '' = good }
function Fetch(K: Integer): String;
var Z, Name: String; Try_, W: Integer; Good: Boolean;
begin
  Result := ''; Cur := K; Name := Format('Backyard-Windows-%d-of-%d.zip', [K, N]); Z := ExpandConstant('{tmp}\') + Name; Good := False;
  for Try_ := 1 to 5 do begin
    try
      DownloadTemporaryFile(ExpandConstant('{param:BASE|{#Base}}') + Name, Name, P[K].Sha, @OnDownload); Good := True;
    except
      Result := GetExceptionMessage; Log(Format('part %d, try %d: %s', [K, Try_, Result]));
    end;
    if Good or Stopped then Break;
    if Try_ < 5 then begin for W := 1 to Try_ * 15 do begin Page.SetText('The connection was lost. Trying again...', ''); if Stopped then Break; Sleep(100); end; end;
  end;
  if Stopped or not Good then Exit;
  Result := '';
  try
    Page.SetText('Unpacking part ' + IntToStr(K) + ' of ' + IntToStr(N) + '...', '');
    ForceDirectories(ExpandConstant('{app}')); DeleteIniEntry('parts', IntToStr(K), ExpandConstant('{app}\parts.ini'));
    ExtractArchive(Z, ExpandConstant('{app}'), '', True, @OnExtract);
    SetIniString('parts', IntToStr(K), P[K].Sha, ExpandConstant('{app}\parts.ini'));
    if not Ready(K) then Result := 'The unpacked files are not complete.';
  except
    Result := GetExceptionMessage; Log(Format('part %d, unpacking: %s', [K, Result]));
  end;
  DeleteFile(Z);
end;

function Need: Int64;
var K: Integer;
begin Result := 0; for K := 1 to N do if not Ready(K) then Result := Result + P[K].Size; end;

function EnoughRoom: Boolean;
var F, T, Want, TempWant: Int64; App, Tmp: String;
begin
  Result := True; Want := Need; if Want = 0 then Exit; Want := Want + {#Room}; TempWant := 1900000000;
  App := ExpandConstant('{app}'); Tmp := ExpandConstant('{tmp}');
  if CompareText(ExtractFileDrive(App), ExtractFileDrive(Tmp)) = 0 then Want := Want + TempWant
  else if GetSpaceOnDisk64(Tmp, F, T) and (F < TempWant) then begin
    SuppressibleMsgBox('Drive ' + ExtractFileDrive(Tmp) + ' needs 1.9 GB of free space while Setup is working, but only ' + Gig(F) + ' GB are free.', mbError, MB_OK, IDOK); Result := False; Exit;
  end;
  if GetSpaceOnDisk64(ExtractFileDrive(App) + '\', F, T) and (F < Want) then begin
    SuppressibleMsgBox('Backyard needs ' + Gig(Want) + ' GB of free space on drive ' + ExtractFileDrive(App) + ', but only ' + Gig(F) + ' GB are free.' + #13#10#13#10 + 'Make some room or choose another drive.', mbError, MB_OK, IDOK); Result := False;
  end;
end;

function OwnFolder(D: String): Boolean;
var R: TFindRec;
begin
  Result := True; if FileExists(AddBackslash(D) + 'parts.ini') or not DirExists(D) then Exit;
  if FindFirst(AddBackslash(D) + '*', R) then try
    repeat if (R.Name <> '.') and (R.Name <> '..') then begin Result := False; Break; end; until not FindNext(R);
  finally FindClose(R); end;
end;

function MayWrite: Boolean;
var F: String; New: Boolean;
begin
  New := not DirExists(ExpandConstant('{app}')); F := ExpandConstant('{app}\write.tmp'); Result := ForceDirectories(ExpandConstant('{app}')) and SaveStringToFile(F, 'x', False); DeleteFile(F); if New then RemoveDir(ExpandConstant('{app}'));
  if not Result then SuppressibleMsgBox('Windows does not let Setup write into this folder. Please choose another one.', mbError, MB_OK, IDOK);
end;

function GetGame: Boolean;
var K: Integer; E: String;
begin
  Result := True; if Need = 0 then Exit;
  Result := False; Stopped := False; StopButton.Enabled := True; Page.Show;
  try
    repeat
      E := ''; DoneBytes := 0; AllBytes := 0; Speed := 0;
      for K := 1 to N do AllBytes := AllBytes + P[K].Zip;
      for K := 1 to N do if Ready(K) then DoneBytes := DoneBytes + P[K].Zip;
      StartTick := GetTickCount64; StartBytes := DoneBytes; LastTick := 0;
      for K := 1 to N do if not Ready(K) then begin
        E := Fetch(K); if Stopped or (E <> '') then Break; DoneBytes := DoneBytes + P[K].Zip;
      end;
      Result := (E = '') and not Stopped;
      if Result or Stopped then Break;
    until SuppressibleMsgBox('The download stopped. Please check your internet connection.' + #13#10#13#10 + 'What is already there stays. Try again?' + #13#10#13#10 + '(' + E + ')', mbError, MB_RETRYCANCEL, IDCANCEL) <> IDRETRY;
    if Stopped and (DoneBytes > 0) and (SuppressibleMsgBox('Keep what is already downloaded (' + Gig(DoneBytes) + ' GB)?' + #13#10#13#10 + 'If you keep it, Setup goes on from there next time.', mbConfirmation, MB_YESNO, IDYES) = IDNO) then DeleteGame;
  finally
    Page.Hide;
  end;
end;

function NextButtonClick(PageID: Integer): Boolean;
var M: Int64;
begin
  Result := True;
  if (PageID = wpWelcome) and not WizardSilent then begin
    M := CardMemory;
    if (M > 0) and (M < {#MinCard}) then
      Result := MsgBox('Your graphics card has ' + IntToStr(M) + ' GB of memory. Backyard needs about 15 GB free, so it will probably not run well on this PC.' + #13#10#13#10 + 'Download it anyway?', mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES;
  end else if PageID = wpSelectDir then begin
    if not OwnFolder(WizardDirValue) then WizardForm.DirEdit.Text := AddBackslash(WizardDirValue) + 'Backyard';
    if not OwnFolder(WizardDirValue) then begin SuppressibleMsgBox('This folder already holds other files. Please choose an empty one.', mbError, MB_OK, IDOK); Result := False; Exit; end;
    Result := MayWrite and EnoughRoom and GetGame;
  end;
end;

procedure CurPageChanged(PageID: Integer);
begin if PageID = wpSelectDir then WizardForm.NextButton.Caption := SetupMessage(msgButtonInstall); end;

procedure InitializeWizard;
begin
  FillParts;
  Page := CreateOutputProgressPage('Installing Backyard', 'You can keep using your PC. Setup goes on by itself.');
  StopButton := TNewButton.Create(Page); StopButton.Parent := Page.Surface; StopButton.Caption := 'Stop'; StopButton.Width := WizardForm.CancelButton.Width; StopButton.Height := WizardForm.CancelButton.Height;
  StopButton.Left := Page.SurfaceWidth - StopButton.Width; StopButton.Top := Page.ProgressBar.Top + Page.ProgressBar.Height + ScaleY(16); StopButton.OnClick := @StopClick;
  WizardForm.DiskSpaceLabel.Caption := 'Needs 15.4 GB of free space while installing and 13 GB afterwards.';
  Desktop := TNewCheckBox.Create(WizardForm); Desktop.Parent := WizardForm.SelectDirPage; Desktop.Caption := 'Put Backyard on the desktop'; Desktop.Checked := True;
  Desktop.Left := WizardForm.DirEdit.Left; Desktop.Top := WizardForm.DirEdit.Top + WizardForm.DirEdit.Height + ScaleY(16); Desktop.Width := WizardForm.SelectDirPage.Width; Desktop.Height := ScaleY(Desktop.Height);
end;
