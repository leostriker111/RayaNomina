"""
El ciclo de un periodo de nómina contra la base de datos: leer lo que el motor
necesita, llamar al motor (calculo.py) y guardar los recibos; y mover el periodo
por sus estados (ver diagrama de estados E1).

    nomina = Nomina(sesion)
    nomina.calcular(id_periodo)          ABIERTO / RECHAZADO / CALCULADO -> CALCULADO
    nomina.enviar_a_autorizacion(id)     CALCULADO -> EN_AUTORIZACION
    nomina.autorizar(id) / rechazar(id)  EN_AUTORIZACION -> AUTORIZADO / RECHAZADO

Cada método revisa el permiso de la sesión ANTES de tocar la base: si la pantalla
olvidara esconder un botón, de todos modos no se podría.
"""
import calendar
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

import psycopg

from raya import ajustes
from raya.calculo import (VERSION_DEL_MOTOR, Credito, Incidencias, Parametros, Politica, RangoCesantia,
                          RenglonTarifa, Trabajador, calcular_aguinaldo, calcular_ptu, calcular_recibo,
                          repartir_ptu)


class ErrorDeNomina(Exception):
    """Algo impide continuar; el texto es el que ve el usuario."""


class Nomina:
    def __init__(self, sesion):
        self.sesion = sesion

    # ------------------------------------------------------------------ conexión
    def _conectar(self):
        """
        Abre la conexión y le dice a la base quién está trabajando, para que los
        triggers de auditoría anoten al usuario de la app y no solo a 'raya_app'.
        """
        conexion = psycopg.connect(**ajustes.BASE_NOMINA)
        conexion.execute("SELECT set_config('raya.id_usuario', %s, false)", (str(self.sesion.id_usuario),))
        return conexion

    def _exigir(self, permiso):
        if not self.sesion.puede(permiso):
            raise ErrorDeNomina(f"Tu rol ({self.sesion.rol}) no tiene permiso para esto ({permiso}).")

    # ------------------------------------------------------------------ consultas
    def periodos(self):
        with self._conectar() as conexion:
            return conexion.execute(
                "SELECT id_periodo, periodicidad_pago, anio, numero, fecha_inicio, fecha_fin, fecha_pago, estado, "
                "       clase_extraordinaria "
                "FROM periodo WHERE id_empresa = %s ORDER BY fecha_pago DESC, periodicidad_pago",
                (self.sesion.id_empresa,)).fetchall()

    def resumen(self, id_periodo):
        """Totales del periodo para la pantalla de autorización (RF-AUT-01)."""
        with self._conectar() as conexion:
            return conexion.execute(
                "SELECT count(*), coalesce(sum(total_percepciones), 0), coalesce(sum(total_deducciones), 0), "
                "       coalesce(sum(neto), 0), coalesce(sum(costo_patronal), 0) "
                "FROM recibo WHERE id_periodo = %s", (id_periodo,)).fetchone()

    def recibos(self, id_periodo):
        with self._conectar() as conexion:
            return conexion.execute(
                "SELECT r.id_recibo, e.numero_empleado, e.nombre || ' ' || e.primer_apellido, a.clave, "
                "       r.dias_pagados, r.total_percepciones, r.total_deducciones, r.neto "
                "FROM recibo r JOIN empleado e ON e.id_empleado = r.id_empleado "
                "JOIN area a ON a.id_area = e.id_area "
                "WHERE r.id_periodo = %s ORDER BY e.numero_empleado", (id_periodo,)).fetchall()

    def conceptos_del_recibo(self, id_recibo):
        with self._conectar() as conexion:
            return conexion.execute(
                "SELECT tipo, clave, nombre, importe_gravado, importe_exento, importe, detalle "
                "FROM v_recibo_detalle WHERE id_recibo = %s "
                "ORDER BY array_position(ARRAY['PERCEPCION','OTRO_PAGO','DEDUCCION','PATRONAL'], tipo), clave",
                (id_recibo,)).fetchall()

    def mis_recibos(self):
        """
        RF-REC-04 · CU-19. El empleado ve SOLO sus recibos timbrados: el filtro es el
        id_empleado de SU sesión, no un dato que venga de la pantalla (así nadie puede
        pedir los recibos de otro cambiando un número).
        """
        self._exigir("RECIBOS_PROPIOS")
        if self.sesion.id_empleado is None:
            raise ErrorDeNomina("Tu usuario no está ligado a un empleado.")
        with self._conectar() as conexion:
            return conexion.execute(
                "SELECT c.id_cfdi, p.fecha_inicio, p.fecha_fin, p.fecha_pago, r.total_percepciones, "
                "       r.total_deducciones, r.neto, c.uuid, pdf.ruta_relativa, xml.ruta_relativa "
                "FROM recibo r JOIN periodo p ON p.id_periodo = r.id_periodo "
                "JOIN cfdi c ON c.id_recibo = r.id_recibo AND c.estado = 'TIMBRADO' "
                "LEFT JOIN archivo pdf ON pdf.id_archivo = c.id_archivo_pdf "
                "LEFT JOIN archivo xml ON xml.id_archivo = c.id_archivo_xml "
                "WHERE r.id_empleado = %s AND p.fecha_pago >= current_date - INTERVAL '5 years' "
                "ORDER BY p.fecha_pago DESC", (self.sesion.id_empleado,)).fetchall()

    # ------------------------------------------------------------------ cálculo
    def calcular(self, id_periodo):
        """
        RF-CAL-01. Calcula de nuevo TODOS los recibos del periodo. Se borran los
        anteriores dentro de la misma transacción: si algo falla a la mitad, no queda
        un periodo con la mitad de los recibos (o todo o nada).
        Regresa la lista de avisos (horas de más, descuentos diferidos...).
        """
        self._exigir("NOMINA_CALCULAR")
        avisos = []
        with self._conectar() as conexion:
            periodo = self._periodo(conexion, id_periodo)
            if periodo["estado"] not in ("ABIERTO", "CALCULADO", "RECHAZADO"):
                raise ErrorDeNomina(f"El periodo está {periodo['estado']}: ya no se puede recalcular.")
            parametros = self._parametros(conexion, periodo)
            conexion.execute("DELETE FROM recibo_concepto WHERE id_recibo IN "
                             "(SELECT id_recibo FROM recibo WHERE id_periodo = %s)", (id_periodo,))
            conexion.execute("DELETE FROM recibo WHERE id_periodo = %s", (id_periodo,))
            if periodo["tipo_nomina"] == "E":
                avisos = self._calcular_extraordinaria(conexion, periodo, parametros)
            else:
                avisos = self._calcular_ordinaria(conexion, periodo, parametros)
            # RNF-11: con qué se calculó, para poder reproducirlo años después
            calculado_con = (f"motor {VERSION_DEL_MOTOR}; parámetros {periodo['anio']}; UMA {parametros.uma_diaria}; "
                             f"SM {parametros.salario_minimo}; {datetime.now():%Y-%m-%d %H:%M}")
            conexion.execute("UPDATE periodo SET estado = 'CALCULADO', motivo_rechazo = NULL, calculado_con = %s "
                             "WHERE id_periodo = %s", (calculado_con, id_periodo))
        return avisos

    def _calcular_ordinaria(self, conexion, periodo, parametros):
        """El sueldo del periodo de cada trabajador activo de esa periodicidad, con sus incidencias."""
        avisos = []
        incidencias = self._incidencias(conexion, periodo)
        for trabajador_bd in self._trabajadores(conexion, periodo):
            trabajador = self._armar_trabajador(conexion, trabajador_bd, periodo)
            recibo = calcular_recibo(trabajador, periodo["dias_pago"],
                                     incidencias.get(trabajador_bd["id_empleado"], Incidencias()), parametros)
            self._guardar_recibo(conexion, periodo["id_periodo"], trabajador_bd["id_empleado"], recibo)
            for aviso in recibo.avisos:
                avisos.append(f"{trabajador_bd['numero_empleado']} {trabajador_bd['nombre']}: {aviso}")
        conexion.execute("UPDATE incidencia SET id_periodo = %s WHERE estado = 'APROBADA' "
                         "AND fecha BETWEEN %s AND %s AND id_empleado IN "
                         "(SELECT id_empleado FROM recibo WHERE id_periodo = %s)",
                         (periodo["id_periodo"], periodo["fecha_inicio"], periodo["fecha_fin"], periodo["id_periodo"]))
        return avisos

    def _calcular_extraordinaria(self, conexion, periodo, parametros):
        """
        RF-CAL-02 y RF-CAL-12. Aguinaldo o PTU de TODOS los trabajadores activos (semanales y
        quincenales), según los días que trabajaron dentro del año del periodo.
        PTU: no participan directores ni gerentes generales (art. 127-I LFT) ni los eventuales
        con menos de 60 días en el año (art. 127-VII).
        """
        avisos = []
        filas = conexion.execute(
            "SELECT e.id_empleado, e.numero_empleado, e.nombre || ' ' || e.primer_apellido, e.id_puesto, "
            "       e.fecha_ingreso, c.salario_diario, t.horas_diarias, c.sindicalizado, p.es_direccion, "
            "       c.tipo_contrato "
            "FROM empleado e JOIN contrato c ON c.id_empleado = e.id_empleado AND c.vigente "
            "JOIN turno t ON t.id_turno = e.id_turno JOIN puesto p ON p.id_puesto = e.id_puesto "
            "WHERE e.id_empresa = %s AND e.estatus = 'ACTIVO' AND e.fecha_ingreso <= %s ORDER BY e.numero_empleado",
            (self.sesion.id_empresa, periodo["fecha_fin"])).fetchall()
        claves = ["id_empleado", "numero_empleado", "nombre", "id_puesto", "fecha_ingreso", "salario_diario",
                  "horas_jornada", "sindicalizado", "es_direccion", "tipo_contrato"]
        trabajadores = [dict(zip(claves, fila)) for fila in filas]
        for datos in trabajadores:
            desde = max(datos["fecha_ingreso"], periodo["fecha_inicio"])
            datos["dias"] = (periodo["fecha_fin"] - desde).days + 1

        if periodo["clase_extraordinaria"] == "AGUINALDO":
            for datos in trabajadores:
                trabajador = self._armar_trabajador(conexion, datos, periodo)
                recibo = calcular_aguinaldo(trabajador, datos["dias"], parametros)
                self._guardar_recibo(conexion, periodo["id_periodo"], datos["id_empleado"], recibo)
            return avisos

        participantes = {}
        for datos in trabajadores:
            if datos["es_direccion"]:
                avisos.append(f"{datos['numero_empleado']} {datos['nombre']}: puesto de dirección, no participa "
                              "en la PTU (art. 127-I LFT)")
            elif datos["tipo_contrato"] in ("02", "03", "04") and datos["dias"] < 60:
                avisos.append(f"{datos['numero_empleado']} {datos['nombre']}: eventual con {datos['dias']} días, "
                              "menos de 60 (art. 127-VII LFT)")
            else:
                participantes[datos["id_empleado"]] = (datos["dias"], datos["salario_diario"])
        reparto = repartir_ptu(periodo["monto_ptu"], participantes)
        for datos in trabajadores:
            if datos["id_empleado"] not in reparto:
                continue
            importe, detalle = reparto[datos["id_empleado"]]
            trabajador = self._armar_trabajador(conexion, datos, periodo)
            recibo = calcular_ptu(trabajador, importe, datos["dias"], detalle, parametros)
            self._guardar_recibo(conexion, periodo["id_periodo"], datos["id_empleado"], recibo)
        return avisos

    # ------------------------------------------------------------------ abrir periodos
    def abrir_periodo(self, periodicidad):
        """
        RF-CAL-01. Abre el periodo ordinario que sigue al último de esa periodicidad:
          semanal (02)   7 días; se paga el sábado (un día antes de terminar la semana)
          quincenal (04) del 1 al 15 o del 16 al fin de mes; se paga el último día
        El número vuelve a 1 al cambiar de año. Necesita los parámetros legales de ese año.
        """
        self._exigir("NOMINA_CALCULAR")
        if periodicidad not in ("02", "04"):
            raise ErrorDeNomina("La periodicidad ordinaria es 02 (semanal) o 04 (quincenal).")
        with self._conectar() as conexion:
            ultimo = conexion.execute(
                "SELECT anio, numero, fecha_fin FROM periodo WHERE id_empresa = %s AND periodicidad_pago = %s "
                "ORDER BY fecha_fin DESC LIMIT 1", (self.sesion.id_empresa, periodicidad)).fetchone()
            if ultimo is None:
                hoy = date.today()
                inicio = hoy - timedelta(days=hoy.weekday()) if periodicidad == "02" else hoy.replace(
                    day=1 if hoy.day <= 15 else 16)
            else:
                inicio = ultimo[2] + timedelta(days=1)
            if periodicidad == "02":
                fin, dias = inicio + timedelta(days=6), 7
                pago = fin - timedelta(days=1)
            else:
                fin = inicio.replace(day=15) if inicio.day == 1 else _ultimo_dia_del_mes(inicio)
                dias, pago = 15, fin
            anio = pago.year
            numero = ultimo[1] + 1 if ultimo is not None and ultimo[0] == anio else 1
            if conexion.execute("SELECT 1 FROM parametro_anual WHERE anio = %s", (anio,)).fetchone() is None:
                raise ErrorDeNomina(f"Faltan los parámetros legales de {anio} (UMA, salario mínimo, tarifas). "
                                    "Los carga soporte de Raya.")
            (id_periodo,) = conexion.execute(
                "INSERT INTO periodo (id_empresa, periodicidad_pago, anio, numero, fecha_inicio, fecha_fin, "
                "    fecha_pago, dias_pago) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_periodo",
                (self.sesion.id_empresa, periodicidad, anio, numero, inicio, fin, pago, dias)).fetchone()
        return id_periodo

    def abrir_extraordinaria(self, clase, fecha_pago, monto_ptu=None):
        """
        Nómina extraordinaria (CFDI con TipoNomina E y periodicidad 99):
          AGUINALDO  años calendario de la fecha de pago (se paga antes del 20 de diciembre)
          PTU        ejercicio ANTERIOR a la fecha de pago (se reparte a más tardar en mayo);
                     monto_ptu = 10 % de la renta gravable de la empresa en ese ejercicio
        """
        self._exigir("NOMINA_CALCULAR")
        if clase not in ("AGUINALDO", "PTU"):
            raise ErrorDeNomina("La nómina extraordinaria es de AGUINALDO o de PTU.")
        if clase == "PTU":
            try:
                monto_ptu = Decimal(str(monto_ptu))
            except (InvalidOperation, TypeError):
                raise ErrorDeNomina("Escribe el monto de PTU a repartir (10 % de la renta gravable).")
            if monto_ptu <= 0:
                raise ErrorDeNomina("El monto de PTU debe ser mayor que cero.")
        else:
            monto_ptu = None
        anio = fecha_pago.year
        ejercicio = anio if clase == "AGUINALDO" else anio - 1
        inicio, fin = date(ejercicio, 1, 1), date(ejercicio, 12, 31)
        with self._conectar() as conexion:
            if conexion.execute("SELECT 1 FROM parametro_anual WHERE anio = %s", (anio,)).fetchone() is None:
                raise ErrorDeNomina(f"Faltan los parámetros legales de {anio}.")
            (numero,) = conexion.execute(
                "SELECT coalesce(max(numero), 0) + 1 FROM periodo WHERE id_empresa = %s AND periodicidad_pago = '99' "
                "AND anio = %s", (self.sesion.id_empresa, anio)).fetchone()
            (id_periodo,) = conexion.execute(
                "INSERT INTO periodo (id_empresa, tipo_nomina, clase_extraordinaria, monto_ptu, periodicidad_pago, "
                "    anio, numero, fecha_inicio, fecha_fin, fecha_pago, dias_pago) "
                "VALUES (%s, 'E', %s, %s, '99', %s, %s, %s, %s, %s, %s) RETURNING id_periodo",
                (self.sesion.id_empresa, clase, monto_ptu, anio, numero, inicio, fin, fecha_pago,
                 (fin - inicio).days + 1)).fetchone()
        return id_periodo

    def _periodo(self, conexion, id_periodo):
        fila = conexion.execute(
            "SELECT id_periodo, periodicidad_pago, anio, fecha_inicio, fecha_fin, fecha_pago, dias_pago, estado, "
            "       tipo_nomina, clase_extraordinaria, monto_ptu "
            "FROM periodo WHERE id_periodo = %s AND id_empresa = %s",
            (id_periodo, self.sesion.id_empresa)).fetchone()
        if fila is None:
            raise ErrorDeNomina("No existe ese periodo.")
        claves = ["id_periodo", "periodicidad_pago", "anio", "fecha_inicio", "fecha_fin", "fecha_pago",
                  "dias_pago", "estado", "tipo_nomina", "clase_extraordinaria", "monto_ptu"]
        return dict(zip(claves, fila))

    def _parametros(self, conexion, periodo):
        """Arma los Parametros del motor con las tablas del año y la UMA vigente en la fecha de pago."""
        anual = conexion.execute(
            "SELECT p.salario_minimo_general, p.salario_minimo_frontera, p.horas_extra_dobles_max, "
            "       p.horas_extra_triples_max, p.subsidio_porcentaje_uma, p.subsidio_tope_ingreso, "
            "       p.tope_sbc_en_umas, e.zona_salarial, e.prima_riesgo, e.tasa_isn "
            "FROM parametro_anual p, empresa e WHERE p.anio = %s AND e.id_empresa = %s",
            (periodo["anio"], self.sesion.id_empresa)).fetchone()
        if anual is None:
            raise ErrorDeNomina(f"No hay parámetros legales cargados para {periodo['anio']}.")
        (sm_general, sm_frontera, dobles, triples, subsidio_pct, subsidio_tope, tope_sbc,
         zona, prima_riesgo, tasa_isn) = anual
        uma = conexion.execute("SELECT diaria, mensual, anual FROM valor_uma WHERE vigente_desde <= %s "
                               "ORDER BY vigente_desde DESC LIMIT 1", (periodo["fecha_pago"],)).fetchone()
        tarifa = [RenglonTarifa(*fila) for fila in conexion.execute(
            "SELECT limite_inferior, limite_superior, cuota_fija, porcentaje_excedente FROM tarifa_isr "
            "WHERE anio = %s ORDER BY limite_inferior", (periodo["anio"],))]
        cuotas = {ramo: (base, patron, obrero) for ramo, base, patron, obrero in conexion.execute(
            "SELECT ramo, base, porcentaje_patron, porcentaje_obrero FROM cuota_imss WHERE anio = %s",
            (periodo["anio"],))}
        cesantia = [RangoCesantia(*fila) for fila in conexion.execute(
            "SELECT hasta_veces, unidad, porcentaje_patron FROM cuota_cesantia WHERE anio = %s ORDER BY renglon",
            (periodo["anio"],))]
        return Parametros(
            uma_diaria=uma[0], uma_mensual=uma[1], uma_anual=uma[2],
            salario_minimo=sm_frontera if zona == "FRONTERA" else sm_general,
            horas_extra_dobles_max=dobles, horas_extra_triples_max=triples,
            subsidio_porcentaje_uma=subsidio_pct, subsidio_tope_ingreso=subsidio_tope,
            tope_sbc_en_umas=tope_sbc, tarifa_mensual=tarifa, cuotas_imss=cuotas, cesantia=cesantia,
            prima_riesgo=prima_riesgo, tasa_isn=tasa_isn)

    def _trabajadores(self, conexion, periodo):
        """Activos de la periodicidad del periodo, contratados antes de que termine."""
        filas = conexion.execute(
            "SELECT e.id_empleado, e.numero_empleado, e.nombre || ' ' || e.primer_apellido, e.id_puesto, "
            "       e.fecha_ingreso, c.salario_diario, t.horas_diarias, c.sindicalizado "
            "FROM empleado e JOIN contrato c ON c.id_empleado = e.id_empleado AND c.vigente "
            "JOIN turno t ON t.id_turno = e.id_turno "
            "WHERE e.id_empresa = %s AND e.estatus = 'ACTIVO' AND c.periodicidad_pago = %s "
            "  AND e.fecha_ingreso <= %s ORDER BY e.numero_empleado",
            (self.sesion.id_empresa, periodo["periodicidad_pago"], periodo["fecha_fin"])).fetchall()
        claves = ["id_empleado", "numero_empleado", "nombre", "id_puesto", "fecha_ingreso", "salario_diario",
                  "horas_jornada", "sindicalizado"]
        return [dict(zip(claves, fila)) for fila in filas]

    def _armar_trabajador(self, conexion, datos, periodo):
        """
        Resuelve la política de prestaciones de ESTE trabajador. Gana la más
        específica: empresa < puesto < empleado (RF-PRE-02).
        """
        valores = {}
        for clave, valor in conexion.execute(
                "SELECT clave, valor_empresa FROM prestacion WHERE id_empresa = %s", (self.sesion.id_empresa,)):
            valores[clave] = valor
        for clave, valor in conexion.execute(
                "SELECT p.clave, pp.valor FROM prestacion_puesto pp JOIN prestacion p USING (id_prestacion) "
                "WHERE pp.id_puesto = %s", (datos["id_puesto"],)):
            valores[clave] = valor
        for clave, valor in conexion.execute(
                "SELECT p.clave, pe.valor FROM prestacion_empleado pe JOIN prestacion p USING (id_prestacion) "
                "WHERE pe.id_empleado = %s AND pe.vigente_desde <= %s", (datos["id_empleado"], periodo["fecha_fin"])):
            valores[clave] = valor
        politica = Politica(
            dias_aguinaldo=valores.get("AGUINALDO", Decimal(15)),
            prima_vacacional=valores.get("PRIMA_VACACIONAL", Decimal(25)),
            prima_dominical=valores.get("PRIMA_DOMINICAL", Decimal(25)),
            vales_despensa_mensual=valores.get("VALES_DESPENSA", Decimal(0)),
            fondo_ahorro=valores.get("FONDO_AHORRO", Decimal(0)),
            premio_puntualidad=valores.get("PREMIO_PUNTUALIDAD", Decimal(0)),
            premio_asistencia=valores.get("PREMIO_ASISTENCIA", Decimal(0)),
            comision=valores.get("COMISION", Decimal(0)),
            cuota_sindical=valores.get("CUOTA_SINDICAL", Decimal(0)))
        creditos = [Credito(*fila) for fila in conexion.execute(
            "SELECT tipo, forma_descuento, valor, saldo FROM credito "
            "WHERE id_empleado = %s AND activo AND fecha_inicio <= %s", (datos["id_empleado"], periodo["fecha_fin"]))]
        anios = _anios_cumplidos(datos["fecha_ingreso"], periodo["fecha_fin"])
        return Trabajador(salario_diario=datos["salario_diario"], horas_jornada=datos["horas_jornada"],
                          anios_servicio=anios, politica=politica, creditos=creditos,
                          sindicalizado=datos["sindicalizado"])

    def _incidencias(self, conexion, periodo):
        """Suma por trabajador las incidencias APROBADAS dentro de las fechas del periodo."""
        por_empleado = defaultdict(Incidencias)
        filas = conexion.execute(
            "SELECT id_empleado, clave_tipo, cantidad, monto FROM incidencia "
            "WHERE estado = 'APROBADA' AND fecha BETWEEN %s AND %s",
            (periodo["fecha_inicio"], periodo["fecha_fin"])).fetchall()
        for id_empleado, tipo, cantidad, monto in filas:
            inc = por_empleado[id_empleado]
            if tipo == "FALTA":
                inc.faltas += cantidad
            elif tipo == "INCAPACIDAD":
                inc.incapacidad += cantidad
            elif tipo == "PERMISO_SIN_GOCE":
                inc.permiso_sin_goce += cantidad
            elif tipo == "RETARDO":
                inc.retardos += int(cantidad)
            elif tipo == "HORAS_EXTRA":
                inc.horas_extra += cantidad
            elif tipo == "VACACIONES":
                inc.vacaciones += cantidad
            elif tipo == "DOMINGO_TRABAJADO":
                inc.domingos_trabajados += int(cantidad)
            elif tipo == "FESTIVO_TRABAJADO":
                inc.festivos_trabajados += int(cantidad)
            elif tipo == "COMISION_VENTA":
                inc.ventas += monto or Decimal(0)
            # RETARDO y DANO no cambian el cálculo directo: el daño se cobra como crédito
        # Regla de la entrevista (pregunta 25): 3 retardos equivalen a 1 falta
        for inc in por_empleado.values():
            inc.faltas += inc.retardos // 3
        return por_empleado

    def _guardar_recibo(self, conexion, id_periodo, id_empleado, recibo):
        costo = recibo.total("PATRONAL")
        (id_recibo,) = conexion.execute(
            "INSERT INTO recibo (id_periodo, id_empleado, dias_pagados, salario_diario, sdi, sbc, "
            "                    total_percepciones, total_deducciones, total_otros_pagos, neto, costo_patronal) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_recibo",
            (id_periodo, id_empleado, recibo.dias_pagados, recibo.salario_diario, recibo.sdi, recibo.sbc,
             recibo.total("PERCEPCION"), recibo.total("DEDUCCION"), recibo.total("OTRO_PAGO"),
             recibo.neto, costo)).fetchone()
        for c in _juntar_repetidos(recibo.conceptos):
            conexion.execute(
                "INSERT INTO recibo_concepto (id_recibo, clave_concepto, importe_gravado, importe_exento, cantidad, detalle) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (id_recibo, c.clave, c.gravado, c.exento, c.cantidad, c.detalle or c.clave))

    # ------------------------------------------------------------------ estados
    def enviar_a_autorizacion(self, id_periodo):
        self._exigir("NOMINA_CALCULAR")
        self._cambiar_estado(id_periodo, de=("CALCULADO",), a="EN_AUTORIZACION")

    def autorizar(self, id_periodo):
        """RF-AUT-02. Desde aquí el trigger de la base impide tocar los recibos."""
        self._exigir("NOMINA_AUTORIZAR")
        with self._conectar() as conexion:
            fila = conexion.execute(
                "UPDATE periodo SET estado = 'AUTORIZADO', autorizado_por = %s, autorizado_en = now() "
                "WHERE id_periodo = %s AND estado = 'EN_AUTORIZACION' RETURNING id_periodo",
                (self.sesion.id_usuario, id_periodo)).fetchone()
        if fila is None:
            raise ErrorDeNomina("Solo se puede autorizar un periodo que está EN_AUTORIZACION.")

    def rechazar(self, id_periodo, motivo):
        self._exigir("NOMINA_AUTORIZAR")
        if not motivo.strip():
            raise ErrorDeNomina("Para rechazar hay que escribir el motivo.")
        with self._conectar() as conexion:
            fila = conexion.execute(
                "UPDATE periodo SET estado = 'RECHAZADO', motivo_rechazo = %s "
                "WHERE id_periodo = %s AND estado = 'EN_AUTORIZACION' RETURNING id_periodo",
                (motivo.strip(), id_periodo)).fetchone()
        if fila is None:
            raise ErrorDeNomina("Solo se puede rechazar un periodo que está EN_AUTORIZACION.")

    def marcar(self, id_periodo, de, a, permiso="NOMINA_TIMBRAR"):
        """Para PAGADO, TIMBRADO y CERRADO, que siguen la misma regla de 'de dónde a dónde'."""
        self._exigir(permiso)
        self._cambiar_estado(id_periodo, de=de, a=a)

    def _cambiar_estado(self, id_periodo, de, a):
        with self._conectar() as conexion:
            fila = conexion.execute(
                "UPDATE periodo SET estado = %s WHERE id_periodo = %s AND estado = ANY(%s) RETURNING id_periodo",
                (a, id_periodo, list(de))).fetchone()
        if fila is None:
            raise ErrorDeNomina(f"El periodo no está en {' o '.join(de)}: no puede pasar a {a}.")


def _juntar_repetidos(conceptos):
    """
    Un trabajador puede tener dos créditos del mismo tipo (dos FONACOT). En el recibo
    van en un solo renglón por concepto (la llave de recibo_concepto es recibo + concepto),
    así que se suman y se juntan sus explicaciones.
    """
    juntos = {}
    for c in conceptos:
        if c.clave not in juntos:
            juntos[c.clave] = c
            continue
        anterior = juntos[c.clave]
        anterior.gravado += c.gravado
        anterior.exento += c.exento
        anterior.detalle = f"{anterior.detalle} + {c.detalle}"
    return list(juntos.values())


def _ultimo_dia_del_mes(fecha):
    return fecha.replace(day=calendar.monthrange(fecha.year, fecha.month)[1])


def _anios_cumplidos(desde, hasta):
    anios = hasta.year - desde.year
    if (hasta.month, hasta.day) < (desde.month, desde.day):
        anios -= 1
    return max(anios, 0)
