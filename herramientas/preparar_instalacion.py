"""
Prepara la carpeta "instalacion" que viaja dentro del instalador: los scripts SQL, los
usuarios de prueba y el CSD de prueba ya listos para cargarse SIN Python.

    python herramientas/preparar_instalacion.py <carpeta_destino>

Por qué hace falta: en la computadora del cliente no hay Python (el programa va
compilado). Los pasos que en desarrollo hace un script de Python se dejan aquí
convertidos en SQL:
  * 08_usuarios_prueba.sql  usuarios de la demostración con su hash Argon2id ya calculado
                            (el hash se puede publicar: de él no se obtiene la contraseña)
  * 08_proveedor.sql        solo el usuario del proveedor, para la instalación vacía
  * 09_csd_prueba.sql       registro del CSD de prueba en la base (archivo + certificado)
y se copian los archivos del CSD de prueba y del PAC simulado.
"""
import hashlib
import shutil
import sys
from pathlib import Path

from argon2 import PasswordHasher
from cryptography import x509

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "app"))
sys.path.insert(0, str(RAIZ / "herramientas"))

SCRIPTS = ["00_crear_bases.sql", "01_nomina_esquema.sql", "02_nomina_auditoria.sql", "03_acceso_esquema.sql",
           "04_parametros_2026.sql", "05_catalogos.sql", "05b_bancos_sat.sql", "06_datos_prueba.sql",
           "07_vistas_y_permisos.sql"]
NUMERO_CSD = "00001000000700000001"
RFC = "MHT150312QK8"


def literal(texto):
    return "NULL" if texto is None else "'" + str(texto).replace("'", "''") + "'"


def usuarios_sql(usuarios, hasher):
    lineas = ["-- Usuarios de Raya con su contraseña YA convertida en hash Argon2id.",
              "-- GENERADO por herramientas/preparar_instalacion.py: no editar.", "\\connect nomina_acceso", ""]
    for correo, nombre, contrasena, rol, empresa, empleado in usuarios:
        lineas.append(
            "INSERT INTO usuario (correo, nombre, hash_contrasena, id_rol, id_empresa, id_empleado, "
            "debe_cambiar_contrasena) VALUES "
            f"({literal(correo)}, {literal(nombre)}, {literal(hasher.hash(contrasena))}, {rol}, "
            f"{empresa if empresa else 'NULL'}, {empleado if empleado else 'NULL'}, FALSE);")
    return "\n".join(lineas) + "\n"


def csd_sql(carpeta_csd):
    cer = carpeta_csd / f"{NUMERO_CSD}.cer"
    key = carpeta_csd / f"{NUMERO_CSD}.key"
    certificado = x509.load_der_x509_certificate(cer.read_bytes())
    lineas = ["-- Registra el CSD de PRUEBA de Teocintle (los archivos los copia el instalador al almacén).",
              "\\connect nomina", "BEGIN;"]
    for numero, (archivo, mime) in enumerate([(cer, "application/pkix-cert"), (key, "application/pkcs8")], start=1):
        datos = archivo.read_bytes()
        lineas.append(
            "INSERT INTO archivo (id_empresa, categoria, ruta_relativa, nombre_original, tipo_mime, tamano_bytes, "
            f"sha256) VALUES (1, 'CSD', {literal(f'{RFC}/csd/{archivo.name}')}, {literal(archivo.name)}, "
            f"{literal(mime)}, {len(datos)}, {literal(hashlib.sha256(datos).hexdigest())});")
    lineas.append(
        "INSERT INTO certificado_csd (id_empresa, numero_certificado, valido_desde, valido_hasta, id_archivo_cer, "
        f"id_archivo_key) SELECT 1, {literal(NUMERO_CSD)}, "
        f"{literal(certificado.not_valid_before_utc.replace(tzinfo=None))}, "
        f"{literal(certificado.not_valid_after_utc.replace(tzinfo=None))}, "
        f"(SELECT id_archivo FROM archivo WHERE ruta_relativa = {literal(f'{RFC}/csd/{cer.name}')}), "
        f"(SELECT id_archivo FROM archivo WHERE ruta_relativa = {literal(f'{RFC}/csd/{key.name}')});")
    lineas.append("COMMIT;")
    return "\n".join(lineas) + "\n"


def main():
    destino = Path(sys.argv[1])
    if destino.exists():
        shutil.rmtree(destino)
    (destino / "sql").mkdir(parents=True)
    for nombre in SCRIPTS:
        shutil.copy2(RAIZ / "bd" / nombre, destino / "sql" / nombre)

    # La lista de usuarios de la demostración es la misma que usa el desarrollo
    from usuarios_prueba import USUARIOS
    hasher = PasswordHasher()
    (destino / "sql" / "08_usuarios_prueba.sql").write_text(usuarios_sql(USUARIOS, hasher), encoding="utf-8")
    (destino / "sql" / "08_proveedor.sql").write_text(usuarios_sql(USUARIOS[:1], hasher), encoding="utf-8")

    carpeta_csd = RAIZ / "almacen" / RFC / "csd"
    (destino / "sql" / "09_csd_prueba.sql").write_text(csd_sql(carpeta_csd), encoding="utf-8")

    # Semillas del almacén: el CSD de prueba (para la demo) y el certificado del PAC simulado
    semilla = destino / "almacen"
    shutil.copytree(carpeta_csd, semilla / RFC / "csd")
    shutil.copytree(RAIZ / "almacen" / "_pac_pruebas", semilla / "_pac_pruebas")
    # Copia aparte del CSD, para subirlo a mano desde Configuración en una instalación vacía
    shutil.copytree(carpeta_csd, destino / "csd_de_prueba")
    shutil.copy2(RAIZ / "herramientas" / "instalar_bd.ps1", destino / "instalar_bd.ps1")
    shutil.copy2(RAIZ / "CONTRASENAS_DE_PRUEBA.md", destino / "CONTRASENAS_DE_PRUEBA.md")
    shutil.copy2(RAIZ / "herramientas" / "raya.ini.ejemplo", destino / "raya.ini")
    (destino / "AVISO.txt").write_text(AVISO, encoding="utf-8-sig")       # con BOM: Inno lo lee bien
    print("Instalación preparada en", destino)


AVISO = """RAYA · SISTEMA DE NÓMINA
Aviso antes de instalar

1. Proyecto académico. Raya fue desarrollado como proyecto de la asignatura Administración
   de Bases de Datos (UPIICSA, IPN). "Raya Software" y "Molinos y Hornos Teocintle, S.A. de
   C.V." son marcas FICTICIAS; cualquier parecido con empresas reales es coincidencia.

2. Sin validez fiscal. Los certificados de sello digital y el proveedor de timbrado (PAC)
   que trae esta versión son SIMULADOS. Los CFDI que genera llevan la leyenda "SIN VALIDEZ
   FISCAL" y no deben presentarse ante el SAT ni entregarse como comprobantes reales.

3. Datos de prueba. Los empleados de la demostración son ficticios: sus RFC, CURP, NSS y
   CLABE tienen formato válido pero no corresponden a ninguna persona.

4. Datos personales. Si se capturan datos reales, quien los capture es responsable de
   tratarlos conforme a la Ley Federal de Protección de Datos Personales en Posesión de los
   Particulares: avisar al titular, usarlos solo para la nómina y resguardarlos. Raya guarda
   las contraseñas solo como hash Argon2id y no las puede mostrar a nadie.

5. Requisitos. Windows 10 u 11 y PostgreSQL 16 o más reciente en la misma computadora o en
   la red. El instalador puede crear las bases de datos al terminar.

Al continuar, aceptas usar esta versión con fines de evaluación y aprendizaje.
"""


if __name__ == "__main__":
    main()
