"""
Configuración inicial de la empresa (RF-EMP-01 a 04) y administración de usuarios (CU-17).

Por qué la aplicación arranca VACÍA
-----------------------------------
Raya se vende a una empresa y se instala en su oficina. Al instalarla no sabe nada de
ella: ni su RFC, ni sus áreas, ni su certificado de sello. El orden en que se llena
va de lo general a lo particular, porque cada cosa necesita a la anterior:

    1. empresa (RFC, registro patronal, prima de riesgo)       <- la da de alta el Proveedor
    2. su CSD (.cer, .key y contraseña)                         <- sin esto no se puede timbrar
    3. usuarios de Dirección y Recursos Humanos                 <- el Proveedor los crea
    4. áreas, puestos y turnos                                  <- los captura RH
    5. empleados                                                <- RH, ya con todo lo anterior

Una instalación atiende a UNA empresa. Por eso registrar_empresa() se niega si ya hay una.
"""
import secrets
import string
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import psycopg
from argon2 import PasswordHasher

from raya import ajustes, almacen, cfdi
from raya.acceso import validar_contrasena
from raya.nomina import ErrorDeNomina
from raya.validaciones import rfc_valido

# Prestaciones con las que nace toda empresa: las de ley, en su mínimo legal (RF-PRE-01).
# RH las puede subir después; la base no deja bajarlas (CHECK valor_empresa >= minimo_de_ley).
PRESTACIONES_DE_LEY = [
    ("AGUINALDO", "Aguinaldo", "DIAS", Decimal(15), "AGUINALDO"),                       # art. 87 LFT
    ("PRIMA_VACACIONAL", "Prima vacacional", "PORCENTAJE", Decimal(25), "PRIMA_VACACIONAL"),  # art. 80
    ("PRIMA_DOMINICAL", "Prima dominical", "PORCENTAJE", Decimal(25), "PRIMA_DOMINICAL"),      # art. 71
]

TIPOS_DE_JORNADA = {"01": ("Diurna", Decimal(8)), "02": ("Nocturna", Decimal(7)), "03": ("Mixta", Decimal("7.5"))}


class Configuracion:
    def __init__(self, sesion):
        self.sesion = sesion

    def _conectar(self):
        conexion = psycopg.connect(**ajustes.BASE_NOMINA)
        conexion.execute("SELECT set_config('raya.id_usuario', %s, false)", (str(self.sesion.id_usuario),))
        return conexion

    def _exigir(self, *permisos):
        if not any(self.sesion.puede(p) for p in permisos):
            raise ErrorDeNomina(f"Tu rol ({self.sesion.rol}) no puede cambiar la configuración.")

    # ------------------------------------------------------------------ empresa
    def empresa(self):
        """La empresa de esta instalación, o None si todavía no se registra."""
        with self._conectar() as conexion:
            fila = conexion.execute(
                "SELECT id_empresa, rfc, razon_social, nombre_comercial, regimen_fiscal, registro_patronal, "
                "       clase_riesgo, prima_riesgo, entidad_federativa, codigo_postal, zona_salarial, tasa_isn "
                "FROM empresa ORDER BY id_empresa LIMIT 1").fetchone()
        if fila is None:
            return None
        claves = ["id", "rfc", "razon_social", "nombre_comercial", "regimen_fiscal", "registro_patronal",
                  "clase_riesgo", "prima_riesgo", "entidad", "cp", "zona_salarial", "tasa_isn"]
        return dict(zip(claves, fila))

    def validar_empresa(self, datos):
        """Regresa TODOS los errores juntos, para que quien captura los corrija de una vez."""
        errores = []
        rfc = datos.get("rfc", "").strip().upper()
        if len(rfc) != 12 or not rfc_valido(rfc):
            errores.append("RFC: debe ser de persona moral (12 caracteres) con fecha y dígito verificador válidos.")
        if not datos.get("razon_social", "").strip():
            errores.append("Razón social: es obligatoria (tal como aparece en la Constancia de Situación Fiscal).")
        registro = datos.get("registro_patronal", "").strip().upper()
        if len(registro) != 11:
            errores.append("Registro patronal: son 11 caracteres (letra, 9 dígitos y dígito verificador).")
        if not str(datos.get("codigo_postal", "")).strip().isdigit() or len(str(datos["codigo_postal"]).strip()) != 5:
            errores.append("Código postal: 5 dígitos del domicilio fiscal (es el LugarExpedicion del CFDI).")
        try:
            clase = int(datos.get("clase_riesgo", 0))
            prima = Decimal(str(datos.get("prima_riesgo", "")))
            tasa_isn = Decimal(str(datos.get("tasa_isn", "")))
        except (ValueError, InvalidOperation):
            errores.append("Clase de riesgo, prima de riesgo y tasa del ISN deben ser números.")
            return errores
        if not 1 <= clase <= 5:
            errores.append("Clase de riesgo: del 1 al 5 (art. 73 LSS y Reglamento de clasificación de empresas).")
        if not Decimal("0.5") <= prima <= Decimal(15):
            errores.append("Prima de riesgo: entre 0.5 % y 15 % (art. 74 LSS).")
        if not Decimal(0) <= tasa_isn <= Decimal(10):
            errores.append("Tasa del impuesto sobre nómina: entre 0 % y 10 % según el estado.")
        if datos.get("zona_salarial") not in ("GENERAL", "FRONTERA"):
            errores.append("Zona salarial: GENERAL o FRONTERA (zona libre de la frontera norte).")
        return errores

    def registrar_empresa(self, datos):
        """RF-EMP-01. Empresa + prestaciones de ley en su mínimo, en una sola transacción."""
        self._exigir("EMPRESA_REGISTRAR")
        if self.empresa() is not None:
            raise ErrorDeNomina("Esta instalación ya tiene una empresa registrada. Una instalación = una empresa.")
        errores = self.validar_empresa(datos)
        if errores:
            raise ErrorDeNomina("\n".join(errores))
        with self._conectar() as conexion:
            (id_empresa,) = conexion.execute(
                "INSERT INTO empresa (rfc, razon_social, nombre_comercial, regimen_fiscal, registro_patronal, "
                "    clase_riesgo, prima_riesgo, entidad_federativa, codigo_postal, zona_salarial, tasa_isn) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_empresa",
                (datos["rfc"].strip().upper(), datos["razon_social"].strip().upper(),
                 (datos.get("nombre_comercial") or "").strip() or None, datos.get("regimen_fiscal") or "601",
                 datos["registro_patronal"].strip().upper(), int(datos["clase_riesgo"]),
                 Decimal(str(datos["prima_riesgo"])), datos["entidad"].strip().upper(),
                 str(datos["codigo_postal"]).strip(), datos["zona_salarial"], Decimal(str(datos["tasa_isn"])))
            ).fetchone()
            for clave, nombre, unidad, minimo, clave_concepto in PRESTACIONES_DE_LEY:
                conexion.execute(
                    "INSERT INTO prestacion (id_empresa, clave, nombre, unidad, valor_empresa, minimo_de_ley, "
                    "    clave_concepto) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (id_empresa, clave, nombre, unidad, minimo, minimo, clave_concepto))
        return id_empresa

    # ------------------------------------------------------------------ CSD
    def registrar_csd(self, ruta_cer, ruta_key, contrasena):
        """
        RF-EMP-03. Primero se COMPRUEBA (contraseña, par de llaves, vigencia, RFC) y solo
        si todo está bien se copian los archivos al almacén. La contraseña se usa para
        comprobar y se olvida: no se guarda en ningún lado (RNF-03).
        """
        self._exigir("EMPRESA_REGISTRAR")
        empresa = self.empresa()
        if empresa is None:
            raise ErrorDeNomina("Primero registra la empresa: el CSD tiene que ser de su RFC.")
        try:
            certificado, _ = cfdi.abrir_csd(ruta_cer, ruta_key, contrasena, empresa["rfc"])
        except cfdi.ErrorDeCfdi as error:
            raise ErrorDeNomina(str(error))
        except ValueError:
            raise ErrorDeNomina("El archivo .cer no es un certificado válido (formato DER del SAT).")
        numero = cfdi.numero_de_certificado(certificado)
        anio = date.today().year
        with self._conectar() as conexion:
            id_cer = almacen.guardar(conexion, empresa["id"], empresa["rfc"], anio, "CSD", f"{numero}.cer",
                                     Path(ruta_cer).read_bytes(), "application/pkix-cert", self.sesion.id_usuario)
            id_key = almacen.guardar(conexion, empresa["id"], empresa["rfc"], anio, "CSD", f"{numero}.key",
                                     Path(ruta_key).read_bytes(), "application/pkcs8", self.sesion.id_usuario)
            conexion.execute("UPDATE certificado_csd SET activo = FALSE WHERE id_empresa = %s", (empresa["id"],))
            conexion.execute(
                "INSERT INTO certificado_csd (id_empresa, numero_certificado, valido_desde, valido_hasta, "
                "    id_archivo_cer, id_archivo_key) VALUES (%s, %s, %s, %s, %s, %s) "
                "ON CONFLICT (numero_certificado) DO UPDATE SET activo = TRUE",
                (empresa["id"], numero, certificado.not_valid_before_utc.replace(tzinfo=None),
                 certificado.not_valid_after_utc.replace(tzinfo=None), id_cer, id_key))
        return numero

    def csd_activo(self):
        with self._conectar() as conexion:
            return conexion.execute(
                "SELECT numero_certificado, valido_desde, valido_hasta FROM certificado_csd WHERE activo").fetchone()

    # ------------------------------------------------------------------ catálogos
    def areas(self):
        with self._conectar() as conexion:
            return conexion.execute("SELECT id_area, clave, nombre, es_centro_costo FROM area ORDER BY clave").fetchall()

    def puestos(self):
        with self._conectar() as conexion:
            return conexion.execute("SELECT id_puesto, nombre, riesgo_puesto, salario_minimo, salario_maximo, "
                                    "es_direccion FROM puesto ORDER BY nombre").fetchall()

    def turnos(self):
        with self._conectar() as conexion:
            return conexion.execute("SELECT id_turno, nombre, tipo_jornada, hora_entrada, hora_salida, horas_diarias "
                                    "FROM turno ORDER BY nombre").fetchall()

    def _id_empresa(self):
        empresa = self.empresa()
        if empresa is None:
            raise ErrorDeNomina("Primero hay que registrar la empresa.")
        return empresa["id"]

    def crear_area(self, clave, nombre, es_centro_costo=True):
        self._exigir("CATALOGOS_EDITAR", "EMPRESA_REGISTRAR")
        clave, nombre = clave.strip().upper(), nombre.strip()
        if not clave or len(clave) > 10 or not nombre:
            raise ErrorDeNomina("El área necesita una clave corta (hasta 10 caracteres) y un nombre.")
        try:
            with self._conectar() as conexion:
                (id_area,) = conexion.execute(
                    "INSERT INTO area (id_empresa, clave, nombre, es_centro_costo) VALUES (%s, %s, %s, %s) "
                    "RETURNING id_area", (self._id_empresa(), clave, nombre, es_centro_costo)).fetchone()
        except psycopg.errors.UniqueViolation:
            raise ErrorDeNomina(f"Ya existe un área con la clave {clave}.")
        return id_area

    def crear_puesto(self, nombre, riesgo_puesto, salario_minimo, salario_maximo, es_direccion=False):
        """El tabulador del puesto no puede empezar debajo del salario mínimo del año (art. 90 LFT)."""
        self._exigir("CATALOGOS_EDITAR", "EMPRESA_REGISTRAR")
        try:
            minimo, maximo = Decimal(str(salario_minimo)), Decimal(str(salario_maximo))
        except InvalidOperation:
            raise ErrorDeNomina("Los salarios del tabulador deben ser números.")
        if riesgo_puesto not in ("01", "02", "03", "04", "05", "99"):
            raise ErrorDeNomina("Riesgo del puesto: clave del catálogo c_RiesgoPuesto (01 a 05, o 99).")
        if maximo < minimo:
            raise ErrorDeNomina("El salario máximo del tabulador no puede ser menor que el mínimo.")
        with self._conectar() as conexion:
            empresa = conexion.execute("SELECT zona_salarial FROM empresa WHERE id_empresa = %s",
                                       (self._id_empresa(),)).fetchone()
            fila = conexion.execute(
                "SELECT salario_minimo_general, salario_minimo_frontera FROM parametro_anual WHERE anio = %s",
                (date.today().year,)).fetchone()
            if fila is not None:
                minimo_de_ley = fila[1] if empresa[0] == "FRONTERA" else fila[0]
                if minimo < minimo_de_ley:
                    raise ErrorDeNomina(f"El tabulador empieza en {minimo}, debajo del salario mínimo "
                                        f"de {minimo_de_ley} (art. 90 LFT).")
            try:
                (id_puesto,) = conexion.execute(
                    "INSERT INTO puesto (id_empresa, nombre, riesgo_puesto, salario_minimo, salario_maximo, "
                    "    es_direccion) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id_puesto",
                    (self._id_empresa(), nombre.strip(), riesgo_puesto, minimo, maximo, es_direccion)).fetchone()
            except psycopg.errors.UniqueViolation:
                raise ErrorDeNomina(f"Ya existe el puesto «{nombre.strip()}».")
        return id_puesto

    def crear_turno(self, nombre, tipo_jornada, hora_entrada, hora_salida, horas_diarias, dia_descanso=0):
        """Las horas del turno no pueden pasar del máximo de su jornada (art. 61 LFT)."""
        self._exigir("CATALOGOS_EDITAR", "EMPRESA_REGISTRAR")
        if tipo_jornada not in TIPOS_DE_JORNADA:
            raise ErrorDeNomina("Tipo de jornada: 01 diurna, 02 nocturna o 03 mixta.")
        nombre_jornada, maximo = TIPOS_DE_JORNADA[tipo_jornada]
        try:
            horas = Decimal(str(horas_diarias))
        except InvalidOperation:
            raise ErrorDeNomina("Las horas diarias deben ser un número.")
        if not Decimal(1) <= horas <= maximo:
            raise ErrorDeNomina(f"La jornada {nombre_jornada.lower()} es de máximo {maximo} horas (art. 61 LFT).")
        try:
            with self._conectar() as conexion:
                (id_turno,) = conexion.execute(
                    "INSERT INTO turno (id_empresa, nombre, tipo_jornada, hora_entrada, hora_salida, horas_diarias, "
                    "    dia_descanso) VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id_turno",
                    (self._id_empresa(), nombre.strip(), tipo_jornada, hora_entrada, hora_salida, horas,
                     int(dia_descanso))).fetchone()
        except psycopg.errors.UniqueViolation:
            raise ErrorDeNomina(f"Ya existe el turno «{nombre.strip()}».")
        except psycopg.errors.InvalidDatetimeFormat:
            raise ErrorDeNomina("Las horas de entrada y salida van como HH:MM (por ejemplo 06:00).")
        return id_turno


class Usuarios:
    """
    CU-17. Quien administra usuarios NUNCA ve ni escribe la contraseña de otro:
    el sistema genera una temporal, se muestra UNA vez para entregarla en persona,
    y el usuario está obligado a cambiarla en su primer acceso.
    """

    def __init__(self, sesion):
        self.sesion = sesion
        self.hasher = PasswordHasher()

    def _exigir(self):
        if not self.sesion.puede("USUARIOS_ADMINISTRAR"):
            raise ErrorDeNomina("Tu rol no administra usuarios.")

    def roles(self):
        """El Proveedor puede crear cualquier rol; Dirección, todos menos el de Proveedor."""
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            filas = conexion.execute("SELECT id_rol, nombre, descripcion FROM rol ORDER BY id_rol").fetchall()
        if self.sesion.rol != "PROVEEDOR":
            filas = [f for f in filas if f[1] != "PROVEEDOR"]
        return filas

    def listar(self):
        self._exigir()
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            return conexion.execute(
                "SELECT u.id_usuario, u.correo, u.nombre, r.nombre, u.activo, u.ultimo_acceso, "
                "       u.bloqueado_hasta IS NOT NULL AND u.bloqueado_hasta > now() "
                "FROM usuario u JOIN rol r USING (id_rol) ORDER BY u.id_usuario").fetchall()

    def crear(self, correo, nombre, id_rol, id_empresa, id_empleado=None):
        """Regresa (id_usuario, contraseña temporal). La temporal no se vuelve a poder ver."""
        self._exigir()
        if id_rol not in {f[0] for f in self.roles()}:
            raise ErrorDeNomina("No puedes crear usuarios con ese rol.")
        correo = correo.strip().lower()
        if "@" not in correo or "." not in correo.split("@")[-1]:
            raise ErrorDeNomina("El correo no tiene un formato válido.")
        temporal = contrasena_temporal()
        try:
            with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
                (id_usuario,) = conexion.execute(
                    "INSERT INTO usuario (correo, nombre, hash_contrasena, id_rol, id_empresa, id_empleado, "
                    "    debe_cambiar_contrasena) VALUES (%s, %s, %s, %s, %s, %s, TRUE) RETURNING id_usuario",
                    (correo, nombre.strip(), self.hasher.hash(temporal), id_rol, id_empresa, id_empleado)
                ).fetchone()
        except psycopg.errors.UniqueViolation:
            # A propósito NO se sobrescribe: si se reusara el correo se le cambiaría la
            # contraseña a alguien que ya existe.
            raise ErrorDeNomina(f"Ya existe un usuario con el correo {correo}.")
        return id_usuario, temporal

    def restablecer(self, id_usuario):
        """Contraseña olvidada: nueva temporal, desbloqueo y cambio obligatorio. Regresa la temporal."""
        self._exigir()
        temporal = contrasena_temporal()
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            conexion.execute(
                "UPDATE usuario SET hash_contrasena = %s, debe_cambiar_contrasena = TRUE, intentos_fallidos = 0, "
                "    bloqueado_hasta = NULL WHERE id_usuario = %s", (self.hasher.hash(temporal), id_usuario))
        return temporal

    def activar(self, id_usuario, activo):
        """Baja lógica del usuario: nadie se borra, para no perder quién hizo qué en la bitácora."""
        self._exigir()
        if id_usuario == self.sesion.id_usuario and not activo:
            raise ErrorDeNomina("No puedes desactivarte a ti mismo.")
        with psycopg.connect(**ajustes.BASE_ACCESO) as conexion:
            conexion.execute("UPDATE usuario SET activo = %s WHERE id_usuario = %s", (activo, id_usuario))

    def asignar_areas(self, id_usuario, ids_areas):
        """Las áreas de un supervisor (tabla area_supervisor de la base nomina)."""
        self._exigir()
        with psycopg.connect(**ajustes.BASE_NOMINA) as conexion:
            conexion.execute("SELECT set_config('raya.id_usuario', %s, false)", (str(self.sesion.id_usuario),))
            conexion.execute("DELETE FROM area_supervisor WHERE id_usuario = %s", (id_usuario,))
            for id_area in ids_areas:
                conexion.execute("INSERT INTO area_supervisor (id_area, id_usuario) VALUES (%s, %s)",
                                 (id_area, id_usuario))


def contrasena_temporal():
    """12 caracteres al azar criptográfico (secrets, no random), con letras y números garantizados."""
    alfabeto = string.ascii_letters + string.digits
    while True:
        candidata = "".join(secrets.choice(alfabeto) for _ in range(12))
        try:
            validar_contrasena(candidata)
            return candidata
        except Exception:
            continue
