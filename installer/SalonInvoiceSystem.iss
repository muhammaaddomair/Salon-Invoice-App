[Setup]
AppName=Salon Invoice System
AppVersion=1.0.0
AppPublisher=TechSaws
DefaultDirName={autopf}\Salon Invoice System
DefaultGroupName=Salon Invoice System
DisableProgramGroupPage=no
OutputDir=..\dist\installer_setup
OutputBaseFilename=SalonInvoiceSystemSetup
Compression=lzma
SolidCompression=yes

[Tasks]
Name: "desktopicon"; Description: "Create a &Desktop icon"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "..\dist\installer\Salon Invoice System\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Salon Invoice System"; Filename: "{app}\Salon Invoice System.exe"
Name: "{commondesktop}\Salon Invoice System"; Filename: "{app}\Salon Invoice System.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Salon Invoice System.exe"; Description: "Launch Salon Invoice System"; Flags: nowait postinstall skipifsilent
