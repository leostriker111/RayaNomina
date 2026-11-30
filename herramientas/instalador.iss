; Instalador de Raya 2.0 + brModelo edición CASE (Inno Setup 6).
; Lo compila herramientas\empaquetar.ps1, que le pasa con /D: Version, Raiz, Dist, Icono, Salida.
;
;  * Se instala POR USUARIO (sin permisos de administrador) en %LOCALAPPDATA%\Programs.
;  * La base de datos se crea al final si se elige (necesita PostgreSQL 16+).
;  * Mismo AppId que la 1.0: instalar encima reemplaza la versión anterior.

[Setup]
AppId={{6C1E2A37-5B0D-4E61-9C2A-5F1A0B3C7D21}
AppName=Raya · Nómina
AppVersion={#Version}
AppVerName=Raya {#Version}
AppPublisher=Proyecto escolar 4NV40 (marca ficticia)
DefaultDirName={localappdata}\Programs\Raya
DefaultGroupName=Raya
PrivilegesRequired=lowest
OutputDir={#Salida}
OutputBaseFilename=Raya-{#Version}-instalador
SetupIconFile={#Icono}
UninstallDisplayIcon={app}\Raya.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "escritorio"; Description: "Accesos directos en el escritorio"; GroupDescription: "Accesos:"
Name: "bd"; Description: "Crear la base de datos raya ahora (necesita PostgreSQL)"; GroupDescription: "Base de datos:"
Name: "bd\demo"; Description: "Con la demostración (Teocintle Panadería, 40 empleados)"; Flags: exclusive
Name: "bd\vacia"; Description: "Vacía"; Flags: exclusive unchecked

[Files]
Source: "{#Dist}\Raya\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "{#Dist}\brModeloCASE\*"; DestDir: "{localappdata}\Programs\brModeloCASE"; Flags: recursesubdirs ignoreversion
Source: "{#Raiz}\case\brModelo\Ajuda.brMh"; DestDir: "{localappdata}\Programs\brModeloCASE\app"; Flags: ignoreversion
Source: "{#Raiz}\case\brModelo\Template.brMt"; DestDir: "{localappdata}\Programs\brModeloCASE\app"; Flags: ignoreversion
Source: "{#Raiz}\case\mcp\brmodelo_mcp.py"; DestDir: "{localappdata}\Programs\brModeloCASE\mcp"; Flags: ignoreversion
Source: "{#Raiz}\case\raya_conceptual.xml"; DestDir: "{localappdata}\Programs\brModeloCASE\modelos"; Flags: ignoreversion
Source: "{#Raiz}\bd\*.sql"; DestDir: "{app}\bd"; Flags: ignoreversion
Source: "{#Raiz}\herramientas\crear_base.ps1"; DestDir: "{app}\herramientas"; Flags: ignoreversion
Source: "{#Raiz}\CONTRASENAS_DE_PRUEBA.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Raya"; Filename: "{app}\Raya.exe"
Name: "{group}\brModelo CASE"; Filename: "{localappdata}\Programs\brModeloCASE\brModeloCASE.exe"
Name: "{group}\Contraseñas de prueba"; Filename: "{app}\CONTRASENAS_DE_PRUEBA.md"
Name: "{group}\Desinstalar Raya"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Raya"; Filename: "{app}\Raya.exe"; Tasks: escritorio
Name: "{autodesktop}\brModelo CASE"; Filename: "{localappdata}\Programs\brModeloCASE\brModeloCASE.exe"; Tasks: escritorio

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\Programs\brModeloCASE"

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\herramientas\crear_base.ps1"" -Demo -CarpetaBd ""{app}\bd"""; StatusMsg: "Creando la base de datos con la demostración..."; Tasks: bd\demo; Flags: waituntilterminated
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\herramientas\crear_base.ps1"" -CarpetaBd ""{app}\bd"""; StatusMsg: "Creando la base de datos vacía..."; Tasks: bd\vacia; Flags: waituntilterminated
Filename: "{app}\Raya.exe"; Description: "Abrir Raya"; Flags: nowait postinstall skipifsilent
