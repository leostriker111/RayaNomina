"""
El camino de una semana de nómina (el mismo que impone el trigger tg_periodo_transicion):

    ABIERTO ──calcular──► CALCULADO ──autorizar──► AUTORIZADO ──pagar──► PAGADO
       ▲                     │
       └──reabrir/rechazar───┘

Cada paso es UNA transacción: o se hace completo o no se hace nada.
"""
import uuid
from datetime import date, timedelta
from decimal import Decimal

from raya import bd, calculo, consultas, documentos


class ErrorDeNomina(Exception):
    """Algo impide el paso; el texto es el que ve el usuario."""


def lunes_de(fecha):
    return fecha - timedelta(days=fecha.weekday())


def abrir_siguiente_semana(id_usuario, hoy=None):
    """
    Abre la semana que sigue a la última que existe (o la de hoy si no hay ninguna).
    Lunes a domingo; se paga el lunes siguiente. El número es la semana ISO del año.
    Solo puede haber una semana abierta a la vez para no mezclar incidencias.
    """
    if bd.consultar_uno(consultas.SEMANA_ABIERTA):
        raise ErrorDeNomina("Ya hay una semana abierta. Calcúlela y páguela antes de abrir otra.")
    ultima = bd.consultar_uno(consultas.ULTIMA_SEMANA)
    inicio = ultima["fecha_inicio"] + timedelta(days=7) if ultima else lunes_de(hoy or date.today())
    anio_iso, semana_iso, _ = inicio.isocalendar()
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.ABRIR_SEMANA, {"anio": anio_iso, "numero": semana_iso, "fecha_inicio": inicio,
                                             "fecha_fin": inicio + timedelta(days=6),
                                             "fecha_pago": inicio + timedelta(days=7)})
        return cur.fetchone()["id_periodo"]


def dias_habiles_antes_de(ingreso, inicio):
    """Lunes a sábado de la semana que pasaron antes de que la persona ingresara."""
    return Decimal(sum(1 for i in range(6) if inicio + timedelta(days=i) < ingreso))


def calcular(id_periodo, id_usuario):
    """
    Calcula (o recalcula) todos los recibos de la semana. Regresa la lista de avisos.
    Antes exige que no quede ninguna incidencia sin revisar: si no, se pagaría de menos o de más.
    """
    semana = bd.consultar_uno(consultas.SEMANA_POR_ID, {"id_periodo": id_periodo})
    if semana["estado"] not in ("ABIERTO", "CALCULADO"):
        raise ErrorDeNomina(f"La semana está {semana['estado']}: ya no se puede calcular.")
    pendientes = bd.consultar_uno(consultas.CONTAR_INCIDENCIAS_SIN_REVISAR, {"id_periodo": id_periodo})["count"]
    if pendientes:
        raise ErrorDeNomina(f"Hay {pendientes} incidencia(s) sin revisar. RH debe aprobarlas o rechazarlas primero.")

    empleados = bd.consultar(consultas.EMPLEADOS_PARA_CALCULAR, {"fecha_fin": semana["fecha_fin"]})
    if not empleados:
        raise ErrorDeNomina("No hay empleados activos para esta semana.")
    incidencias = {f["id_empleado"]: f for f in bd.consultar(consultas.INCIDENCIAS_APROBADAS_POR_EMPLEADO,
                                                                {"id_periodo": id_periodo})}
    descuentos = {}
    for d in bd.consultar(consultas.DESCUENTOS_ACTIVOS):
        descuentos.setdefault(d["id_empleado"], []).append(
            calculo.Descuento(d["id_descuento"], d["tipo"], d["monto_semanal"], d["saldo"]))

    avisos = []
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.BORRAR_RENGLONES_DE_LA_SEMANA, {"id_periodo": id_periodo})
        cur.execute(consultas.BORRAR_RECIBOS_DE_LA_SEMANA, {"id_periodo": id_periodo})
        for e in empleados:
            inc = incidencias.get(e["id_empleado"], {})
            datos_semana = calculo.Semana(
                fecha_inicio=semana["fecha_inicio"],
                faltas=inc.get("faltas", Decimal(0)),
                incapacidad=inc.get("incapacidad", Decimal(0)),
                horas_extra=inc.get("horas_extra", Decimal(0)),
                dias_sin_contrato=dias_habiles_antes_de(e["fecha_ingreso"], semana["fecha_inicio"]))
            trabajador = calculo.Trabajador(e["salario_diario"], e["fecha_ingreso"], e["sindicalizado"])
            recibo = calculo.calcular_recibo(trabajador, datos_semana, descuentos.get(e["id_empleado"], []))

            cur.execute(consultas.INSERTAR_RECIBO, {
                "dias_pagados": recibo.dias_pagados, "salario_diario": recibo.salario_diario, "sbc": recibo.sbc,
                "total_percepciones": recibo.percepciones, "total_deducciones": recibo.deducciones,
                "neto": recibo.neto, "id_empleado": e["id_empleado"], "id_periodo": id_periodo})
            id_recibo = cur.fetchone()["id_recibo"]
            for r in recibo.renglones:
                cur.execute(consultas.INSERTAR_RENGLON, {"id_recibo": id_recibo, "clave": r.clave, "importe": r.importe,
                                                          "exento": r.exento, "detalle": r.detalle,
                                                          "id_descuento": r.id_descuento})
            avisos.extend(f"{e['numero_empleado']} {e['nombre']}: {a}" for a in recibo.avisos
                          if not a.startswith(("ISR:", "IMSS:")))
        cur.execute(consultas.MARCAR_CALCULADA, {"id_periodo": id_periodo})
    return avisos


def exigir_estado(id_periodo, estado, accion):
    """Revisa el estado ANTES de intentar el paso, para dar un mensaje claro (la base también lo impide)."""
    semana = bd.consultar_uno(consultas.SEMANA_POR_ID, {"id_periodo": id_periodo})
    if semana["estado"] != estado:
        raise ErrorDeNomina(f"Solo se puede {accion} una semana {estado.lower()}; esta está {semana['estado'].lower()}.")


def reabrir(id_periodo, id_usuario, motivo=None):
    """
    CALCULADO -> ABIERTO. Lo hace Nóminas para corregir algo, o Dirección al rechazar
    (entonces el motivo es obligatorio). Se borran los recibos: hay que volver a calcular.
    """
    exigir_estado(id_periodo, "CALCULADO", "reabrir")
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.BORRAR_RENGLONES_DE_LA_SEMANA, {"id_periodo": id_periodo})
        cur.execute(consultas.BORRAR_RECIBOS_DE_LA_SEMANA, {"id_periodo": id_periodo})
        cur.execute(consultas.REABRIR_SEMANA, {"id_periodo": id_periodo, "motivo": motivo})


def autorizar(id_periodo, id_usuario):
    """CALCULADO -> AUTORIZADO. Desde aquí los recibos ya no se pueden cambiar (trigger)."""
    exigir_estado(id_periodo, "CALCULADO", "autorizar")
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.AUTORIZAR_SEMANA, {"id_periodo": id_periodo, "id_usuario": id_usuario})


def pagar(id_periodo, id_usuario):
    """
    AUTORIZADO -> PAGADO, en una transacción:
      1. "timbra" cada recibo: un UUID como el que daría el SAT (aquí es simulado);
      2. marca la semana como pagada;
      3. apaga los préstamos que ya llegaron a cero.
    Después, fuera de la transacción, genera los PDF, el archivo para cada banco y los
    correos (en el buzón de prueba). Regresa la carpeta de los archivos.
    """
    exigir_estado(id_periodo, "AUTORIZADO", "pagar")
    recibos = bd.consultar(consultas.RECIBOS_DE_LA_SEMANA, {"id_periodo": id_periodo})
    with bd.transaccion(id_usuario) as cur:
        for r in recibos:
            if r["uuid_timbre"] is None:
                cur.execute(consultas.TIMBRAR_RECIBO, {"id_recibo": r["id_recibo"], "uuid": uuid.uuid4()})
        cur.execute(consultas.MARCAR_PAGADA, {"id_periodo": id_periodo})
        cur.execute(consultas.APAGAR_DESCUENTOS_LIQUIDADOS)
    return documentos.entregar_semana(id_periodo)
