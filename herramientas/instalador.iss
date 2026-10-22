; Instalador de Raya (Inno Setup 6). Lo compila herramientas\empaquetar.ps1, que le pasa
; las rutas con /D: Version, Dist (programa compilado), Instalacion (SQL y semillas),
; Icono y Salida.
;
; Decisiones:
;  * Se instala POR USUARIO (sin pedir permisos de administrador): el programa va a
;    %LOCALAPPDATA%\Programs\Raya y sus datos a %LOCALAPPDATA%\Raya.
;  * raya.ini y el almacén se copian solo si no existen: reinstalar o actualizar nunca
;    borra la configuración ni los recibos ya timbrados.
;  * Las bases de datos se crean al final, si se elige: demostración o instalación vacía.

#ifndef Version
  #define Version "1.0.0"
#endif

[Setup]
AppId={{6C1E2A37-5B0D-4E61-9C2A-5F1A0B3C7D21}
AppName=Raya · Nómina
AppVersion={#Version}
AppVerName=Raya {#Version}
AppPublisher=Raya Software (proyecto escolar, marca ficticia)
AppComments=Sistema de nómina para México: cálculo, CFDI 4.0 con complemento de nómina 1.2 y recibos.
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
LicenseFile={#Instalacion}\AVISO.txt

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "escritorio"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos:"
Name: "bd"; Description: "Crear las bases de datos ahora (necesita PostgreSQL instalado)"; GroupDescription: "Base de datos:"; Flags: unchecked
Name: "bd\demo"; Description: "Con la empresa de demostración (Teocintle Panadería, 40 empleados)"; Flags: exclusive
Name: "bd\vacia"; Description: "Vacía: la empresa se registra desde Configuración"; Flags: exclusive unchecked

[Files]
Source: "{#Dist}\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "{#Instalacion}\*"; DestDir: "{app}\instalacion"; Excludes: "almacen\*,raya.ini"; Flags: recursesubdirs ignoreversion
Source: "{#Instalacion}\raya.ini"; DestDir: "{localappdata}\Raya"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "{#Instalacion}\almacen\*"; DestDir: "{localappdata}\Raya\almacen"; Flags: recursesubdirs onlyifdoesntexist uninsneveruninstall

[Icons]
Name: "{group}\Raya"; Filename: "{app}\Raya.exe"; IconFilename: "{app}\Raya.exe"
Name: "{group}\Contraseñas de prueba"; Filename: "{app}\instalacion\CONTRASENAS_DE_PRUEBA.md"
Name: "{group}\Configuración (raya.ini)"; Filename: "{localappdata}\Raya\raya.ini"
Name: "{group}\Desinstalar Raya"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Raya"; Filename: "{app}\Raya.exe"; Tasks: escritorio

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\instalacion\instalar_bd.ps1"" -Modo Demo"; StatusMsg: "Creando las bases de datos de demostración..."; Tasks: bd\demo; Flags: waituntilterminated
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\instalacion\instalar_bd.ps1"" -Modo Vacia"; StatusMsg: "Creando las bases de datos vacías..."; Tasks: bd\vacia; Flags: waituntilterminated
Filename: "{app}\Raya.exe"; Description: "Abrir Raya"; Flags: nowait postinstall skipifsilent
