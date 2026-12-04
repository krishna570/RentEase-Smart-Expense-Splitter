
[Setup]
AppId=RentEase.SmartExpenseSplitter
AppName=RentEase
AppVersion=1.0.0
AppPublisher=Krishna Solanke
AppPublisherURL=https://github.com/krishna570/RentEase-Smart-Expense-Splitter

DefaultDirName={localappdata}\Programs\RentEase
DefaultGroupName=RentEase

OutputDir=D:\MiniProjectPy\Installer
OutputBaseFilename=RentEase_Setup

SetupIconFile=D:\MiniProjectPy\RentEase.ico
WizardImageFile=D:\MiniProjectPy\Installer_Banner.png
WizardSmallImageFile=D:\MiniProjectPy\RentEase.png
UninstallDisplayIcon={app}\RentEase.exe

Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
DisableWelcomePage=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Files]
Source: "D:\MiniProjectPy\dist\RentEase.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\RentEase"; Filename: "{app}\RentEase.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\RentEase"; Filename: "{app}\RentEase.exe"; WorkingDir: "{app}"; Tasks: desktopicon
Name: "{group}\Uninstall RentEase"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\RentEase.exe"; Description: "Launch RentEase"; Flags: nowait postinstall skipifsilent
