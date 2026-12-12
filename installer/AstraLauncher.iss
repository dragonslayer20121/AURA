#define MyAppName "ASTRALAUNCHER"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "ASTRALAUNCHER"
#define MyAppExeName "AstraLauncher.exe"

[Setup]
AppId={{A8E21F8A-66D0-4A31-9C83-1D47B5A0D9C1}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\ASTRALAUNCHER
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\Output
OutputBaseFilename=ASTRALAUNCHER-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\{#MyAppExeName}
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\AstraLauncher\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\games.json"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\ASTRALAUNCHER"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\ASTRALAUNCHER"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch ASTRALAUNCHER"; Flags: postinstall nowait skipifsilent
