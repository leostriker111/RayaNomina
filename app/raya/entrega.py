"""
Del periodo autorizado al recibo en el correo del trabajador (fin del proceso P3):

    entrega = Entrega(sesion)
    entrega.dispersar(id)                 AUTORIZADO -> PAGADO     (archivos para el banco)
    entrega.timbrar(id, contraseña_csd)   PAGADO -> TIMBRADO       (CFDI, PAC, PDF y correo)
    entrega.cerrar(id)                    TIMBRADO -> CERRADO

La contraseña de la llave del CSD se pide cada vez y no se guarda (RNF-03).
"""
from datetime import datetime
from decimal import Decimal

import psycopg
from lxml import etree

from raya import ajustes, almacen, cfdi, correo, recibo_pdf
from raya.nomina import ErrorDeNomina
from raya.pac_simulado import PacSimulado


class Entrega:
    def __init__(self, sesion, pac=None):
        self.sesion = sesion
        self.pac = pac or PacSimulado()         # para usar un PAC real, se pasa otro objeto con timbrar()

    def _conectar(self):
        conexion = psycopg.connect(**ajustes.BASE_NOMINA)
        conexion.execute("SELECT set_config('raya.id_usuario', %s, false)", (str(self.sesion.id_usuario),))
        return conexion

    def _exigir(self, permiso):
        if not self.sesion.puede(permiso):
            raise ErrorDeNomina(f"Tu rol ({self.sesion.rol}) no tiene permiso para esto ({permiso}).")

    def _empresa(self, conexion):
        fila = conexion.execute("SELECT id_empresa, rfc, razon_social, registro_patronal, codigo_postal, "
                                "entidad_federativa FROM empresa WHERE id_empresa = %s",
                                (self.sesion.id_empresa,)).fetchone()
        return dict(zip(["id", "rfc", "razon_social", "registro_patronal", "cp", "entidad"], fila))

    def _periodo(self, conexion, id_periodo, estado_requerido):
        fila = conexion.execute("SELECT anio, fecha_inicio, fecha_fin, fecha_pago, dias_pago, estado, "
                                "periodicidad_pago, tipo_nomina FROM periodo WHERE id_periodo = %s AND id_empresa = %s",
                                (id_periodo, self.sesion.id_empresa)).fetchone()
        if fila is None:
            raise ErrorDeNomina("No existe ese periodo.")
        periodo = dict(zip(["anio", "inicio", "fin", "fecha_pago", "dias", "estado", "periodicidad", "tipo_nomina"],
                           fila))
        if periodo["estado"] != estado_requerido:
            raise ErrorDeNomina(f"El periodo está {periodo['estado']}; para esto debe estar {estado_requerido}.")
        return periodo

    # ------------------------------------------------------------------ dispersión
    def dispersar(self, id_periodo):
        """
        RF-AUT-03. Un archivo de texto de ancho fijo por banco (y un listado para
        quienes cobran en efectivo). Formato simulado: cada banco real tiene el suyo.
            CLABE(18) | importe en centavos (15, con ceros) | nombre (40) | referencia (10)
        """
        self._exigir("NOMINA_TIMBRAR")
        with self._conectar() as conexion:
            empresa = self._empresa(conexion)
            periodo = self._periodo(conexion, id_periodo, "AUTORIZADO")
            pagos = conexion.execute(
                "SELECT cp.clave_banco, cp.clabe, cp.metodo, e.numero_empleado, "
                "       upper(e.nombre || ' ' || e.primer_apellido || ' ' || coalesce(e.segundo_apellido, '')), r.neto "
                "FROM recibo r JOIN empleado e USING (id_empleado) "
                "JOIN cuenta_pago cp ON cp.id_empleado = e.id_empleado AND cp.activa "
                "WHERE r.id_periodo = %s AND r.neto > 0 ORDER BY cp.clave_banco NULLS LAST, e.numero_empleado",
                (id_periodo,)).fetchall()
            por_banco = {}
            for banco, clabe, metodo, numero, nombre, neto in pagos:
                por_banco.setdefault(banco if metodo == "TRANSFERENCIA" else None, []).append((clabe, numero, nombre, neto))
            for banco, renglones in por_banco.items():
                texto = self._layout(banco, renglones, id_periodo)
                nombre_archivo = f"dispersion_P{id_periodo}_{banco or 'EFECTIVO'}.txt"
                id_archivo = almacen.guardar(conexion, empresa["id"], empresa["rfc"], periodo["anio"], "DISPERSION",
                                             nombre_archivo, texto.encode("utf-8"), "text/plain",
                                             self.sesion.id_usuario)
                conexion.execute(
                    "INSERT INTO dispersion (id_periodo, clave_banco, numero_registros, importe_total, id_archivo) "
                    "VALUES (%s, %s, %s, %s, %s) ON CONFLICT (id_periodo, clave_banco) DO UPDATE SET "
                    "numero_registros = EXCLUDED.numero_registros, importe_total = EXCLUDED.importe_total, "
                    "id_archivo = EXCLUDED.id_archivo",
                    (id_periodo, banco, len(renglones), sum(r[3] for r in renglones), id_archivo))
            conexion.execute("UPDATE periodo SET estado = 'PAGADO' WHERE id_periodo = %s", (id_periodo,))
        return {banco or "EFECTIVO": len(renglones) for banco, renglones in por_banco.items()}

    def _layout(self, banco, renglones, id_periodo):
        lineas = []
        total = Decimal(0)
        for clabe, numero, nombre, neto in renglones:
            centavos = int(neto * 100)
            total += neto
            if banco is None:
                lineas.append(f"{numero:<10}{nombre[:40]:<40}{neto:>15,.2f}   FIRMA: ____________")
            else:
                lineas.append(f"{clabe}{centavos:015d}{nombre[:40]:<40}{('P' + str(id_periodo)):<10}")
        lineas.append(f"TOTAL {len(renglones)} REGISTROS {total:,.2f}")
        return "\n".join(lineas) + "\n"

    # ------------------------------------------------------------------ timbrado
    def timbrar(self, id_periodo, contrasena_csd):
        """
        RF-CFD-01..05, RF-REC-01..03. Por cada recibo sin CFDI vigente: armar, sellar,
        timbrar, guardar XML y PDF en el almacén y enviar el correo. Si el PAC rechaza
        uno, se guarda el error y se sigue con los demás; el periodo pasa a TIMBRADO
        solo cuando todos quedaron timbrados.
        """
        self._exigir("NOMINA_TIMBRAR")
        resumen = {"timbrados": 0, "rechazados": []}
        with self._conectar() as conexion:
            empresa = self._empresa(conexion)
            periodo = self._periodo(conexion, id_periodo, "PAGADO")
            certificado, llave = self._abrir_csd(conexion, empresa, contrasena_csd)
            pendientes = conexion.execute(
                "SELECT r.id_recibo FROM recibo r WHERE r.id_periodo = %s AND NOT EXISTS "
                "(SELECT 1 FROM cfdi c WHERE c.id_recibo = r.id_recibo AND c.estado = 'TIMBRADO') ORDER BY 1",
                (id_periodo,)).fetchall()
            for (id_recibo,) in pendientes:
                exito, detalle = self._timbrar_recibo(conexion, empresa, periodo, id_recibo, certificado, llave)
                if exito:
                    resumen["timbrados"] += 1
                else:
                    resumen["rechazados"].append(detalle)
                conexion.commit()          # cada recibo queda guardado aunque otro falle
            if not resumen["rechazados"]:
                conexion.execute("UPDATE periodo SET estado = 'TIMBRADO' WHERE id_periodo = %s", (id_periodo,))
        return resumen

    def _abrir_csd(self, conexion, empresa, contrasena):
        fila = conexion.execute(
            "SELECT a1.ruta_relativa, a2.ruta_relativa FROM certificado_csd c "
            "JOIN archivo a1 ON a1.id_archivo = c.id_archivo_cer JOIN archivo a2 ON a2.id_archivo = c.id_archivo_key "
            "WHERE c.id_empresa = %s AND c.activo", (empresa["id"],)).fetchone()
        if fila is None:
            raise ErrorDeNomina("La empresa no tiene un CSD activo. Lo registra el proveedor.")
        try:
            return cfdi.abrir_csd(ajustes.ALMACEN / fila[0], ajustes.ALMACEN / fila[1], contrasena, empresa["rfc"])
        except cfdi.ErrorDeCfdi as error:
            raise ErrorDeNomina(str(error))

    def _datos_del_recibo(self, conexion, id_recibo):
        fila = conexion.execute(
            "SELECT e.id_empleado, e.numero_empleado, upper(e.nombre || ' ' || e.primer_apellido || "
            "       coalesce(' ' || e.segundo_apellido, '')), e.rfc, e.curp, e.nss, e.codigo_postal, e.correo, "
            "       e.fecha_ingreso, a.nombre, p.nombre, p.riesgo_puesto, t.tipo_jornada, c.tipo_contrato, "
            "       c.periodicidad_pago, cp.metodo, cp.clabe, b.nombre_corto, r.dias_pagados, r.salario_diario, "
            "       r.sdi, r.sbc, r.total_percepciones, r.total_deducciones, r.neto "
            "FROM recibo r JOIN empleado e USING (id_empleado) JOIN area a ON a.id_area = e.id_area "
            "JOIN puesto p ON p.id_puesto = e.id_puesto JOIN turno t ON t.id_turno = e.id_turno "
            "JOIN contrato c ON c.id_empleado = e.id_empleado AND c.vigente "
            "LEFT JOIN cuenta_pago cp ON cp.id_empleado = e.id_empleado AND cp.activa "
            "LEFT JOIN banco b ON b.clave = cp.clave_banco WHERE r.id_recibo = %s", (id_recibo,)).fetchone()
        claves = ["id_empleado", "numero", "nombre", "rfc", "curp", "nss", "cp", "correo", "fecha_ingreso", "area",
                  "puesto", "riesgo", "jornada", "contrato", "periodicidad", "metodo", "clabe", "banco", "dias",
                  "salario_diario", "sdi", "sbc", "percepciones", "deducciones", "neto"]
        datos = dict(zip(claves, fila))
        datos["conceptos"] = conexion.execute(
            "SELECT tipo, clave, nombre, clave_sat, importe_gravado, importe_exento, cantidad "
            "FROM v_recibo_detalle WHERE id_recibo = %s ORDER BY tipo, clave", (id_recibo,)).fetchall()
        return datos

    def _timbrar_recibo(self, conexion, empresa, periodo, id_recibo, certificado, llave):
        d = self._datos_del_recibo(conexion, id_recibo)
        (folio,) = conexion.execute("SELECT coalesce(max(folio), 0) + 1 FROM cfdi WHERE serie = 'NOM'").fetchone()
        semanas = (periodo["fin"] - d["fecha_ingreso"]).days // 7
        percepciones, deducciones, subsidio = [], [], Decimal(0)
        for tipo, clave, nombre, clave_sat, gravado, exento, cantidad in d["conceptos"]:
            if tipo == "PERCEPCION" and gravado + exento > 0:
                horas = None
                if clave == "HORAS_EXTRA_DOBLES":
                    horas = ("01", cantidad)
                if clave == "HORAS_EXTRA_TRIPLES":
                    horas = ("02", cantidad)
                percepciones.append((clave_sat, clave, nombre, gravado, exento, horas))
            elif tipo == "DEDUCCION" and gravado + exento > 0:
                deducciones.append((clave_sat, clave, nombre, gravado + exento))
            elif tipo == "OTRO_PAGO" and clave == "SUBSIDIO_EMPLEO":
                subsidio = cantidad or Decimal(0)
        fecha_emision = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        datos_cfdi = cfdi.DatosCfdi(
            serie="NOM", folio=folio, fecha=fecha_emision, lugar_expedicion=empresa["cp"],
            emisor_rfc=empresa["rfc"], emisor_nombre=empresa["razon_social"],
            registro_patronal=empresa["registro_patronal"], receptor_rfc=d["rfc"], receptor_nombre=d["nombre"],
            receptor_cp=d["cp"], curp=d["curp"], nss=d["nss"], fecha_ingreso=d["fecha_ingreso"].isoformat(),
            antiguedad=f"P{semanas}W", tipo_contrato=d["contrato"], tipo_jornada=d["jornada"],
            numero_empleado=d["numero"], departamento=d["area"], puesto=d["puesto"],
            riesgo_puesto=str(int(d["riesgo"])),
            # Extraordinaria (aguinaldo, PTU): el SAT pide TipoNomina E con periodicidad 99 "otra"
            periodicidad="99" if periodo["tipo_nomina"] == "E" else d["periodicidad"],
            tipo_nomina=periodo["tipo_nomina"],
            clabe=d["clabe"] if d["metodo"] == "TRANSFERENCIA" else None, sbc=d["sbc"], sdi=d["sdi"],
            entidad=empresa["entidad"], fecha_pago=periodo["fecha_pago"].isoformat(),
            fecha_inicial=periodo["inicio"].isoformat(), fecha_final=periodo["fin"].isoformat(),
            dias_pagados=d["dias"], percepciones=percepciones, deducciones=deducciones, subsidio_causado=subsidio)
        arbol = cfdi.sellar(cfdi.armar_comprobante(datos_cfdi), certificado, llave)
        resultado = self.pac.timbrar(cfdi.a_bytes(arbol))
        numero_cert = arbol.getroot().get("NoCertificado")
        if not resultado.exito:
            conexion.execute(
                "INSERT INTO cfdi (id_recibo, folio, fecha_emision, numero_certificado, estado, codigo_error, mensaje_error) "
                "VALUES (%s, %s, %s, %s, 'RECHAZADO', %s, %s)",
                (id_recibo, folio, fecha_emision, numero_cert, resultado.codigo, resultado.mensaje[:400]))
            return False, f"{d['numero']}: {resultado.codigo} {resultado.mensaje}"

        nombre_base = f"NOM-{folio}_{d['rfc']}_{resultado.uuid}"
        id_xml = almacen.guardar(conexion, empresa["id"], empresa["rfc"], periodo["anio"], "CFDI_XML",
                                 nombre_base + ".xml", resultado.xml, "application/xml", self.sesion.id_usuario)
        pdf = recibo_pdf.generar(self._datos_pdf(empresa, periodo, d, datos_cfdi, arbol, resultado))
        id_pdf = almacen.guardar(conexion, empresa["id"], empresa["rfc"], periodo["anio"], "RECIBO_PDF",
                                 nombre_base + ".pdf", pdf, "application/pdf", self.sesion.id_usuario)
        (id_cfdi,) = conexion.execute(
            "INSERT INTO cfdi (id_recibo, folio, uuid, fecha_emision, fecha_timbrado, numero_certificado, "
            "                  numero_certificado_sat, estado, id_archivo_xml, id_archivo_pdf) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, 'TIMBRADO', %s, %s) RETURNING id_cfdi",
            (id_recibo, folio, resultado.uuid, fecha_emision, resultado.fecha_timbrado, numero_cert,
             resultado.numero_certificado_sat, id_xml, id_pdf)).fetchone()
        self._enviar(conexion, empresa, periodo, d, resultado, pdf, nombre_base, id_cfdi)
        return True, resultado.uuid

    def _datos_pdf(self, empresa, periodo, d, datos_cfdi, arbol, resultado):
        timbre = etree.fromstring(resultado.xml).find(f".//{{{cfdi.NS_TFD}}}TimbreFiscalDigital")
        sello = arbol.getroot().get("Sello")
        total = arbol.getroot().get("Total")
        forma_pago = "Efectivo"
        if d["metodo"] == "TRANSFERENCIA":
            forma_pago = f"{d['banco']} ****{d['clabe'][-4:]}"
        return {
            "serie_folio": f"NOM-{datos_cfdi.folio}", "fecha_emision": datos_cfdi.fecha.replace("T", " "),
            "empresa": empresa,
            "trabajador": {"nombre": d["nombre"], "numero": d["numero"], "rfc": d["rfc"], "curp": d["curp"],
                           "nss": d["nss"], "puesto": d["puesto"], "area": d["area"],
                           "fecha_ingreso": d["fecha_ingreso"].strftime("%d/%m/%Y"),
                           "salario_diario": f"{d['salario_diario']:,.2f}", "sdi": f"{d['sdi']:,.2f}"},
            "periodo": {"inicio": periodo["inicio"].strftime("%d/%m/%Y"), "fin": periodo["fin"].strftime("%d/%m/%Y"),
                        "fecha_pago": periodo["fecha_pago"].strftime("%d/%m/%Y"), "dias": f"{d['dias']:g}"},
            "percepciones": [(p[0], p[2], p[3], p[4]) for p in datos_cfdi.percepciones],
            "deducciones": [(x[0], x[2], x[3]) for x in datos_cfdi.deducciones],
            "total_percepciones": d["percepciones"], "total_deducciones": d["deducciones"], "neto": d["neto"],
            "forma_pago": forma_pago,
            "timbre": {"uuid": resultado.uuid, "fecha": resultado.fecha_timbrado.replace("T", " "),
                       "certificado_emisor": arbol.getroot().get("NoCertificado"),
                       "certificado_sat": resultado.numero_certificado_sat,
                       "sello_cfd": sello, "sello_sat": timbre.get("SelloSAT"),
                       "url_verificacion": ("https://verificacfdi.facturaelectronica.sat.gob.mx/default.aspx"
                                            f"?id={resultado.uuid}&re={empresa['rfc']}&rr={d['rfc']}"
                                            f"&tt={total}&fe={sello[-8:]}")},
        }

    def _enviar(self, conexion, empresa, periodo, d, resultado, pdf, nombre_base, id_cfdi):
        mensaje = correo.correo_de_recibo(
            {"nombre": d["nombre"], "correo": d["correo"]},
            {"inicio": periodo["inicio"].strftime("%d/%m/%Y"), "fin": periodo["fin"].strftime("%d/%m/%Y"),
             "fecha_pago": periodo["fecha_pago"].strftime("%d/%m/%Y")},
            d["neto"], resultado.uuid, pdf, resultado.xml, nombre_base)
        try:
            modo, datos, llego_a = correo.entregar(mensaje, d["correo"])
            estado = "ENVIADO"
        except OSError:
            # Sin red o SMTP caído: el recibo YA está timbrado; el correo se marca con error para reenviarlo
            modo, datos, llego_a, estado = "REAL", bytes(mensaje), d["correo"], "ERROR"
        id_eml = almacen.guardar(conexion, empresa["id"], empresa["rfc"], periodo["anio"], "CORREO",
                                 nombre_base + ".eml", datos, "message/rfc822", self.sesion.id_usuario)
        conexion.execute("INSERT INTO correo (id_empleado, id_cfdi, proposito, destinatario, asunto, estado, modo, "
                         "    entregado_a, id_archivo_eml) VALUES (%s, %s, 'RECIBO', %s, %s, %s, %s, %s, %s)",
                         (d["id_empleado"], id_cfdi, d["correo"], mensaje["Subject"], estado, modo, llego_a, id_eml))

    def cerrar(self, id_periodo):
        self._exigir("NOMINA_TIMBRAR")
        with self._conectar() as conexion:
            self._periodo(conexion, id_periodo, "TIMBRADO")
            conexion.execute("UPDATE periodo SET estado = 'CERRADO' WHERE id_periodo = %s", (id_periodo,))
