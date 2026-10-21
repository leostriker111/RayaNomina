"""
El CRUD de empleados (RF-EMPL-01..05): Alta, Consulta, Cambio y Baja.

    empleados = Empleados(sesion)
    empleados.listar("garcía")                    -> renglones para la tabla
    empleados.obtener(12)                         -> diccionario con todo el expediente
    empleados.alta({...})                         -> id nuevo (y correo de forma de pago)
    empleados.cambiar(12, {...})                  -> actualiza; si cambió el salario, deja historial
    empleados.dar_de_baja(12, fecha, "RENUNCIA")  -> baja lógica: el empleado nunca se borra

Cada método explica qué pasaría si no existiera esa regla. El SQL está escrito
completo en cada método, a propósito, para que se pueda leer.
"""
from datetime import date
from decimal import Decimal, InvalidOperation

import psycopg

from raya import ajustes, almacen, correo
from raya.calculo import Politica, factor_de_integracion, redondear
from raya.nomina import ErrorDeNomina
from raya.validaciones import clabe_valida, curp_valida, nss_valido, rfc_valido

OBLIGATORIOS = ["numero_empleado", "nombre", "primer_apellido", "rfc", "curp", "nss", "fecha_nacimiento", "sexo",
                "correo", "codigo_postal", "fecha_ingreso", "id_area", "id_puesto", "id_turno",
                "tipo_contrato", "salario_diario", "periodicidad_pago"]


class Empleados:
    def __init__(self, sesion):
        self.sesion = sesion

    def _conectar(self):
        conexion = psycopg.connect(**ajustes.BASE_NOMINA)
        conexion.execute("SELECT set_config('raya.id_usuario', %s, false)", (str(self.sesion.id_usuario),))
        return conexion

    def _exigir(self, permiso):
        if not self.sesion.puede(permiso):
            raise ErrorDeNomina(f"Tu rol ({self.sesion.rol}) no tiene permiso para esto ({permiso}).")

    # ------------------------------------------------------------------ catálogos para los combos
    def catalogos(self):
        with self._conectar() as conexion:
            empresa = self.sesion.id_empresa
            return {
                "areas": conexion.execute("SELECT id_area, nombre FROM area WHERE id_empresa = %s ORDER BY nombre",
                                          (empresa,)).fetchall(),
                "puestos": conexion.execute("SELECT id_puesto, nombre, salario_minimo, salario_maximo FROM puesto "
                                            "WHERE id_empresa = %s ORDER BY nombre", (empresa,)).fetchall(),
                "turnos": conexion.execute("SELECT id_turno, nombre FROM turno WHERE id_empresa = %s ORDER BY nombre",
                                           (empresa,)).fetchall(),
                "bancos": conexion.execute("SELECT clave, nombre_corto FROM banco ORDER BY nombre_corto").fetchall(),
            }

    # ------------------------------------------------------------------ Consulta
    def listar(self, texto="", solo_activos=True):
        """RF-EMPL-03. Busca en número, nombre, RFC y área. Sin permiso de ver, no regresa nada."""
        self._exigir("EMPLEADOS_VER")
        patron = f"%{texto.strip()}%"
        with self._conectar() as conexion:
            return conexion.execute(
                "SELECT id_empleado, numero_empleado, nombre_completo, rfc, nombre_area, puesto, "
                "       salario_diario, tipo_contrato, modalidad, estatus "
                "FROM v_empleado_vigente WHERE id_empresa = %s "
                "  AND (numero_empleado ILIKE %s OR nombre_completo ILIKE %s OR rfc ILIKE %s OR nombre_area ILIKE %s) "
                "  AND (NOT %s OR estatus = 'ACTIVO') ORDER BY numero_empleado",
                (self.sesion.id_empresa, patron, patron, patron, patron, solo_activos)).fetchall()

    def obtener(self, id_empleado):
        self._exigir("EMPLEADOS_VER")
        with self._conectar() as conexion:
            fila = conexion.execute(
                "SELECT e.numero_empleado, e.nombre, e.primer_apellido, e.segundo_apellido, e.rfc, e.curp, e.nss, "
                "       e.fecha_nacimiento, e.sexo, e.correo, e.telefono, e.codigo_postal, e.domicilio, "
                "       e.estado_civil, e.fecha_ingreso, e.id_area, e.id_puesto, e.id_turno, e.estatus, "
                "       c.tipo_contrato, c.modalidad, c.fecha_fin, c.fin_modalidad, c.salario_diario, "
                "       c.periodicidad_pago, cp.metodo, cp.clave_banco, cp.clabe "
                "FROM empleado e LEFT JOIN contrato c ON c.id_empleado = e.id_empleado AND c.vigente "
                "LEFT JOIN cuenta_pago cp ON cp.id_empleado = e.id_empleado AND cp.activa "
                "WHERE e.id_empleado = %s AND e.id_empresa = %s", (id_empleado, self.sesion.id_empresa)).fetchone()
        if fila is None:
            raise ErrorDeNomina("No existe ese empleado.")
        claves = ["numero_empleado", "nombre", "primer_apellido", "segundo_apellido", "rfc", "curp", "nss",
                  "fecha_nacimiento", "sexo", "correo", "telefono", "codigo_postal", "domicilio", "estado_civil",
                  "fecha_ingreso", "id_area", "id_puesto", "id_turno", "estatus", "tipo_contrato", "modalidad",
                  "fecha_fin", "fin_modalidad", "salario_diario", "periodicidad_pago", "metodo", "clave_banco",
                  "clabe"]
        return dict(zip(claves, fila))

    # ------------------------------------------------------------------ validación
    def validar(self, datos, es_alta=True):
        """
        RF-EMPL-01/02. Regresa la LISTA de errores (vacía = todo bien), para mostrarlos
        todos juntos. Si solo se mostrara el primero, el usuario tendría que guardar
        diez veces para descubrir diez errores.
        """
        errores = []
        for campo in OBLIGATORIOS if es_alta else []:
            if not str(datos.get(campo) or "").strip():
                errores.append(f"Falta {campo.replace('_', ' ')}.")
        if datos.get("rfc") and not rfc_valido(datos["rfc"]):
            errores.append("El RFC no es válido (formato, fecha o dígito verificador).")
        if datos.get("curp") and not curp_valida(datos["curp"]):
            errores.append("La CURP no es válida (formato, fecha o dígito verificador).")
        if datos.get("nss") and not nss_valido(datos["nss"]):
            errores.append("El NSS no es válido (11 dígitos con dígito verificador).")
        salario = None
        try:
            salario = Decimal(str(datos.get("salario_diario") or "0"))
        except InvalidOperation:
            errores.append("El salario diario debe ser un número.")
        minimo = self._salario_minimo_vigente()
        if salario is not None and es_alta and salario < minimo:
            errores.append(f"El salario diario no puede ser menor al salario mínimo ({minimo} hoy; art. 90 LFT).")
        if datos.get("tipo_contrato") in ("02", "03", "04") and not datos.get("fecha_fin"):
            errores.append("Los contratos por obra, tiempo determinado o temporada necesitan fecha de término.")
        if datos.get("metodo") == "TRANSFERENCIA" and not clabe_valida(str(datos.get("clabe") or ""),
                                                                      datos.get("clave_banco")):
            errores.append("La CLABE no es válida o no corresponde al banco elegido.")
        return errores

    def _salario_minimo_vigente(self):
        """El de la zona de la empresa y del año en curso: sale de parametro_anual, no del código (R-01)."""
        with self._conectar() as conexion:
            fila = conexion.execute(
                "SELECT CASE e.zona_salarial WHEN 'FRONTERA' THEN p.salario_minimo_frontera "
                "       ELSE p.salario_minimo_general END "
                "FROM empresa e, parametro_anual p WHERE e.id_empresa = %s "
                "ORDER BY abs(p.anio - extract(year FROM current_date)) LIMIT 1",
                (self.sesion.id_empresa,)).fetchone()
        return fila[0] if fila else Decimal(0)

    # ------------------------------------------------------------------ Forma de pago
    def registrar_forma_de_pago(self, id_empleado, metodo, clave_banco, clabe, titular, evidencia):
        """
        RF-PAG-02/03. RH captura lo que el TRABAJADOR contestó al correo; la evidencia
        (fecha y texto de su respuesta) se guarda porque, si hay un pleito, la empresa
        tiene que probar que fue él quien eligió el banco (art. 101 LFT).
        """
        self._exigir("EMPLEADOS_EDITAR")
        if metodo == "TRANSFERENCIA" and not clabe_valida(clabe or "", clave_banco):
            raise ErrorDeNomina("La CLABE no es válida o no corresponde al banco elegido.")
        if not evidencia.strip():
            raise ErrorDeNomina("Hay que anotar la evidencia del consentimiento del trabajador.")
        with self._conectar() as conexion:
            conexion.execute("UPDATE cuenta_pago SET activa = FALSE WHERE id_empleado = %s AND activa", (id_empleado,))
            conexion.execute(
                "INSERT INTO cuenta_pago (id_empleado, metodo, clave_banco, clabe, titular, fecha_consentimiento, "
                "    evidencia_consentimiento) VALUES (%s, %s, %s, %s, %s, now(), %s)",
                (id_empleado, metodo, clave_banco if metodo == "TRANSFERENCIA" else None,
                 clabe if metodo == "TRANSFERENCIA" else None, titular.strip().upper(), evidencia.strip()))

    # ------------------------------------------------------------------ Alta
    def alta(self, datos):
        """
        Crea, en UNA transacción: empleado + contrato + primer renglón del historial
        salarial. Si cualquiera falla, no queda un empleado sin contrato (que la
        nómina no sabría cómo pagar). Al final se le manda el correo para que ÉL
        elija su forma de pago (art. 101 LFT): RH no la captura.
        """
        self._exigir("EMPLEADOS_EDITAR")
        errores = self.validar(datos)
        if errores:
            raise ErrorDeNomina("\n".join(errores))
        try:
            with self._conectar() as conexion:
                (id_empleado,) = conexion.execute(
                    "INSERT INTO empleado (id_empresa, numero_empleado, nombre, primer_apellido, segundo_apellido, rfc, "
                    "    curp, nss, fecha_nacimiento, sexo, correo, telefono, codigo_postal, domicilio, estado_civil, "
                    "    fecha_ingreso, id_area, id_puesto, id_turno) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
                    "RETURNING id_empleado",
                    (self.sesion.id_empresa, datos["numero_empleado"].strip().upper(), datos["nombre"].strip().upper(),
                     datos["primer_apellido"].strip().upper(), (datos.get("segundo_apellido") or "").strip().upper() or None,
                     datos["rfc"].strip().upper(), datos["curp"].strip().upper(), datos["nss"].strip(),
                     datos["fecha_nacimiento"], datos["sexo"], datos["correo"].strip().lower(),
                     datos.get("telefono") or None, datos["codigo_postal"], datos.get("domicilio") or None,
                     datos.get("estado_civil") or None, datos["fecha_ingreso"], datos["id_area"],
                     datos["id_puesto"], datos["id_turno"])).fetchone()
                salario = Decimal(str(datos["salario_diario"]))
                conexion.execute(
                    "INSERT INTO contrato (id_empleado, tipo_contrato, modalidad, fecha_inicio, fecha_fin, "
                    "    fin_modalidad, salario_diario, periodicidad_pago) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    (id_empleado, datos["tipo_contrato"], datos.get("modalidad") or "NINGUNA", datos["fecha_ingreso"],
                     datos.get("fecha_fin") or None, datos.get("fin_modalidad") or None, salario,
                     datos["periodicidad_pago"]))
                conexion.execute(
                    "INSERT INTO historial_salario (id_empleado, vigente_desde, salario_diario, sdi, motivo, "
                    "    registrado_por) VALUES (%s, %s, %s, %s, 'Alta', %s)",
                    (id_empleado, datos["fecha_ingreso"], salario, self._sdi(conexion, salario, 0),
                     self.sesion.id_usuario))
                self._correo_forma_de_pago(conexion, id_empleado, datos)
        except psycopg.errors.UniqueViolation as error:
            raise ErrorDeNomina(f"Ya existe un empleado con ese dato único ({error.diag.constraint_name}).")
        except psycopg.errors.CheckViolation as error:
            raise ErrorDeNomina(f"La base rechazó un dato ({error.diag.constraint_name}).")
        return id_empleado

    def _sdi(self, conexion, salario, anios):
        """El salario integrado con la política de la empresa (RN-30)."""
        valores = dict(conexion.execute("SELECT clave, valor_empresa FROM prestacion WHERE id_empresa = %s",
                                        (self.sesion.id_empresa,)).fetchall())
        politica = Politica(dias_aguinaldo=valores.get("AGUINALDO", Decimal(15)),
                            prima_vacacional=valores.get("PRIMA_VACACIONAL", Decimal(25)))
        return redondear(salario * factor_de_integracion(politica, anios))

    def _correo_forma_de_pago(self, conexion, id_empleado, datos):
        (empresa_nombre, rfc) = conexion.execute("SELECT coalesce(nombre_comercial, razon_social), rfc FROM empresa "
                                                 "WHERE id_empresa = %s", (self.sesion.id_empresa,)).fetchone()
        destinatario = datos["correo"].strip().lower()
        mensaje = correo.correo_forma_de_pago({"nombre": datos["nombre"], "correo": destinatario}, empresa_nombre)
        _, contenido = correo.entregar(mensaje, destinatario)
        id_eml = almacen.guardar(conexion, self.sesion.id_empresa, rfc, date.today().year, "CORREO",
                                 f"forma_pago_{datos['numero_empleado'].strip().upper()}.eml", contenido,
                                 "message/rfc822", self.sesion.id_usuario)
        conexion.execute("INSERT INTO correo (id_empleado, proposito, destinatario, asunto, estado, id_archivo_eml) "
                         "VALUES (%s, 'FORMA_PAGO', %s, %s, 'ENVIADO', %s)",
                         (id_empleado, destinatario, mensaje["Subject"], id_eml))

    # ------------------------------------------------------------------ Cambio
    def cambiar(self, id_empleado, datos):
        """
        RF-EMPL-04. Los datos personales se actualizan; el SALARIO no se sobrescribe:
        se cierra el valor anterior y se agrega un renglón nuevo al historial, porque
        el IMSS y el SAT pueden pedir cuánto ganaba el trabajador en cualquier fecha.
        Cambiar el salario exige un permiso aparte (Nóminas no lo tiene).
        """
        self._exigir("EMPLEADOS_EDITAR")
        errores = self.validar(datos, es_alta=False)
        if errores:
            raise ErrorDeNomina("\n".join(errores))
        actual = self.obtener(id_empleado)
        nuevo_salario = Decimal(str(datos.get("salario_diario") or actual["salario_diario"]))
        with self._conectar() as conexion:
            conexion.execute(
                "UPDATE empleado SET nombre = %s, primer_apellido = %s, segundo_apellido = %s, correo = %s, "
                "    telefono = %s, codigo_postal = %s, domicilio = %s, estado_civil = %s, id_area = %s, "
                "    id_puesto = %s, id_turno = %s WHERE id_empleado = %s",
                (datos["nombre"].strip().upper(), datos["primer_apellido"].strip().upper(),
                 (datos.get("segundo_apellido") or "").strip().upper() or None, datos["correo"].strip().lower(),
                 datos.get("telefono") or None, datos["codigo_postal"], datos.get("domicilio") or None,
                 datos.get("estado_civil") or None, datos["id_area"], datos["id_puesto"], datos["id_turno"],
                 id_empleado))
            if nuevo_salario != actual["salario_diario"]:
                self._exigir("SALARIOS_EDITAR")
                conexion.execute("UPDATE contrato SET salario_diario = %s WHERE id_empleado = %s AND vigente",
                                 (nuevo_salario, id_empleado))
                conexion.execute(
                    "INSERT INTO historial_salario (id_empleado, vigente_desde, salario_diario, sdi, motivo, registrado_por) "
                    "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (id_empleado, vigente_desde) DO UPDATE SET "
                    "salario_diario = EXCLUDED.salario_diario, sdi = EXCLUDED.sdi, motivo = EXCLUDED.motivo",
                    (id_empleado, date.today(), nuevo_salario, self._sdi(conexion, nuevo_salario, 1),
                     datos.get("motivo_cambio") or "Cambio de salario", self.sesion.id_usuario))

    # ------------------------------------------------------------------ Baja
    def dar_de_baja(self, id_empleado, fecha_baja, motivo):
        """
        RF-EMPL-05. BAJA LÓGICA: el renglón se queda, solo cambia su estatus. Si se
        borrara, desaparecerían sus recibos timbrados, que son evidencia fiscal por
        5 años (art. 30 CFF); la base además lo impide con ON DELETE RESTRICT.
        """
        self._exigir("EMPLEADOS_EDITAR")
        with self._conectar() as conexion:
            fila = conexion.execute(
                "UPDATE empleado SET estatus = 'BAJA', fecha_baja = %s, motivo_baja = %s "
                "WHERE id_empleado = %s AND estatus = 'ACTIVO' RETURNING id_empleado",
                (fecha_baja, motivo, id_empleado)).fetchone()
            if fila is None:
                raise ErrorDeNomina("Ese empleado ya estaba dado de baja.")
            conexion.execute("UPDATE contrato SET vigente = FALSE WHERE id_empleado = %s AND vigente", (id_empleado,))
