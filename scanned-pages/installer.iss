; Builds the Windows installer with Inno Setup.
; For teachers. Personal project. Not affiliated with or endorsed by any school.
[Setup]
AppId={{6F0B6B6E-5C0E-4E2B-9E57-3D0B6B0C7A11}
AppName=Student Privacy Redactor
AppVersion={#AppVersion}
AppPublisher=Andrew Irvine
DefaultDirName={autopf}\Student Privacy Redactor
DefaultGroupName=Student Privacy Redactor
DisableProgramGroupPage=yes
; Installs for the current user only, so no administrator password is needed.
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=StudentPrivacyRedactorSetup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
LicenseFile=..\LICENSE

[Files]
Source: "..\dist\Student Privacy Redactor\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "..\redactor.html"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\pdf-redactor.html"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\NOTICE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Student Privacy Redactor (scanned pages)"; Filename: "{app}\Student Privacy Redactor.exe"
Name: "{group}\Student Privacy Redactor (typed text)"; Filename: "{app}\redactor.html"
Name: "{autodesktop}\Student Privacy Redactor"; Filename: "{app}\Student Privacy Redactor.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the desktop"

[Run]
Filename: "{app}\Student Privacy Redactor.exe"; Description: "Open Student Privacy Redactor"; Flags: nowait postinstall skipifsilent
