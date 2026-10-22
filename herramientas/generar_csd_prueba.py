"""
Genera certificados de sello digital (CSD) DE PRUEBA con el mismo formato que los del SAT,
y los registra en la base:

    python herramientas/generar_csd_prueba.py

Qué crea
--------
1. Una "autoridad certificadora de pruebas" (AC) que hace el papel del SAT.
2. El CSD de la empresa Teocintle (RFC MHT150312QK8), firmado por esa AC:
     almacen/MHT150312QK8/csd/<numero>.cer   certificado en DER, como el del SAT
     almacen/MHT150312QK8/csd/<numero>.key   llave privada PKCS#8 cifrada con contraseña
   Contraseña de la llave de prueba: 12345678a  (la misma convención que usa el SAT
   en sus certificados públicos de prueba). La app la PIDE al timbrar: no se guarda.
3. El certificado del PAC simulado (el que pone el "sello del SAT" en el timbre):
     almacen/_pac_pruebas/pac.cer y pac.key (sin contraseña: es el servidor)

Cómo guarda el SAT el número de certificado
-------------------------------------------
El número de 20 dígitos (NoCertificado) va dentro del número de serie del
certificado, escrito como TEXTO: "00001000000700000001" se guarda como los bytes
ASCII 0x30 0x30 0x30 ... y ese número hexadecimal es el serial. Para leerlo se hace
lo inverso: serial -> hexadecimal -> texto.

Nada de esto tiene validez fiscal. Los certificados dicen "PRUEBAS" en su nombre.
"""
import hashlib
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import psycopg
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

RAIZ = Path(__file__).resolve().parent.parent
ALMACEN = RAIZ / "almacen"
RFC = "MHT150312QK8"
RAZON_SOCIAL = "MOLINOS Y HORNOS TEOCINTLE"
CONTRASENA_PRUEBA = b"12345678a"
NUMERO_EMPRESA = "00001000000700000001"
NUMERO_PAC = "00001000000799999999"


def serial_desde_numero(numero_20_digitos):
    """'00001000000700000001' -> entero cuyo hexadecimal son los bytes ASCII del texto."""
    return int(numero_20_digitos.encode("ascii").hex(), 16)


def nombre(cn, rfc=None, unidad=None):
    atributos = [x509.NameAttribute(NameOID.COMMON_NAME, cn),
                 x509.NameAttribute(NameOID.ORGANIZATION_NAME, cn)]
    if rfc:
        atributos.append(x509.NameAttribute(NameOID.X500_UNIQUE_IDENTIFIER, f"{rfc} / "))
    if unidad:
        atributos.append(x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, unidad))
    atributos.append(x509.NameAttribute(NameOID.COUNTRY_NAME, "MX"))
    return x509.Name(atributos)


def certificado(sujeto, llave_publica, emisor, llave_emisor, serial, es_ac=False):
    ahora = datetime.now(timezone.utc)
    constructor = (x509.CertificateBuilder()
                   .subject_name(sujeto).issuer_name(emisor)
                   .public_key(llave_publica).serial_number(serial)
                   .not_valid_before(ahora - timedelta(days=1))
                   .not_valid_after(ahora + timedelta(days=4 * 365))       # el SAT da 4 años
                   .add_extension(x509.BasicConstraints(ca=es_ac, path_length=None), critical=True))
    if not es_ac:
        constructor = constructor.add_extension(
            x509.KeyUsage(digital_signature=True, content_commitment=True, key_encipherment=False,
                          data_encipherment=False, key_agreement=False, key_cert_sign=False, crl_sign=False,
                          encipher_only=False, decipher_only=False), critical=True)
    return constructor.sign(llave_emisor, hashes.SHA256())


def main():
    llave_ac = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    nombre_ac = nombre("AC DE PRUEBAS RAYA (SIMULA AL SAT) - SIN VALIDEZ")
    cert_ac = certificado(nombre_ac, llave_ac.public_key(), nombre_ac, llave_ac, 1, es_ac=True)

    llave_empresa = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    cert_empresa = certificado(nombre(RAZON_SOCIAL, RFC, "PRUEBAS"), llave_empresa.public_key(), nombre_ac,
                               llave_ac, serial_desde_numero(NUMERO_EMPRESA))
    llave_pac = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    cert_pac = certificado(nombre("PAC SIMULADO RAYA - SIN VALIDEZ"), llave_pac.public_key(), nombre_ac,
                           llave_ac, serial_desde_numero(NUMERO_PAC))

    carpeta = ALMACEN / RFC / "csd"
    carpeta.mkdir(parents=True, exist_ok=True)
    archivo_cer = carpeta / f"{NUMERO_EMPRESA}.cer"
    archivo_key = carpeta / f"{NUMERO_EMPRESA}.key"
    archivo_cer.write_bytes(cert_empresa.public_bytes(serialization.Encoding.DER))
    archivo_key.write_bytes(llave_empresa.private_bytes(
        serialization.Encoding.DER, serialization.PrivateFormat.PKCS8,
        serialization.BestAvailableEncryption(CONTRASENA_PRUEBA)))

    carpeta_pac = ALMACEN / "_pac_pruebas"
    carpeta_pac.mkdir(parents=True, exist_ok=True)
    (carpeta_pac / "pac.cer").write_bytes(cert_pac.public_bytes(serialization.Encoding.DER))
    (carpeta_pac / "pac.key").write_bytes(llave_pac.private_bytes(
        serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    (carpeta_pac / "ac_pruebas.cer").write_bytes(cert_ac.public_bytes(serialization.Encoding.DER))

    registrar_en_base(cert_empresa, archivo_cer, archivo_key)
    print("CSD de prueba:", archivo_cer.relative_to(RAIZ), "y", archivo_key.relative_to(RAIZ))
    print("PAC de prueba:", (carpeta_pac / "pac.cer").relative_to(RAIZ))


def registrar_archivo(conexion, ruta, categoria, mime):
    datos = ruta.read_bytes()
    (id_archivo,) = conexion.execute(
        "INSERT INTO archivo (id_empresa, categoria, ruta_relativa, nombre_original, tipo_mime, tamano_bytes, sha256) "
        "VALUES (1, %s, %s, %s, %s, %s, %s) "
        "ON CONFLICT (ruta_relativa) DO UPDATE SET tamano_bytes = EXCLUDED.tamano_bytes, sha256 = EXCLUDED.sha256 "
        "RETURNING id_archivo",
        (categoria, ruta.relative_to(ALMACEN).as_posix(), ruta.name, mime, len(datos),
         hashlib.sha256(datos).hexdigest())).fetchone()
    return id_archivo


def registrar_en_base(cert, archivo_cer, archivo_key):
    try:
        conexion = psycopg.connect(dbname="nomina", user="postgres", host="localhost", connect_timeout=5)
    except psycopg.OperationalError:
        print("PostgreSQL apagado: los archivos se crearon, pero no se registraron en la base.")
        return
    with conexion:
        id_cer = registrar_archivo(conexion, archivo_cer, "CSD", "application/pkix-cert")
        id_key = registrar_archivo(conexion, archivo_key, "CSD", "application/pkcs8")
        conexion.execute("UPDATE certificado_csd SET activo = FALSE WHERE id_empresa = 1")
        conexion.execute(
            "INSERT INTO certificado_csd (id_empresa, numero_certificado, valido_desde, valido_hasta, "
            "                             id_archivo_cer, id_archivo_key) VALUES (1, %s, %s, %s, %s, %s) "
            "ON CONFLICT (numero_certificado) DO UPDATE SET valido_desde = EXCLUDED.valido_desde, "
            "    valido_hasta = EXCLUDED.valido_hasta, activo = TRUE",
            (NUMERO_EMPRESA, cert.not_valid_before_utc.replace(tzinfo=None),
             cert.not_valid_after_utc.replace(tzinfo=None), id_cer, id_key))


if __name__ == "__main__":
    sys.exit(main())
