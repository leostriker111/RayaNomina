"""
Incidencias de la semana: faltas, incapacidades y horas extra.

El camino de una incidencia:  CAPTURADA (la pone el supervisor) -> APROBADA o RECHAZADA (RH).
Quien la capturó no puede revisarla: lo impide la base (CHECK) y aquí se avisa antes.
Solo las APROBADAS entran al cálculo, y solo se pueden tocar mientras la semana está ABIERTA
(lo impide el trigger tg_incidencia_valida).
"""
from decimal import Decimal

from raya import bd, consultas

TIPOS = {"FALTA": "días", "INCAPACIDAD": "días", "HORAS_EXTRA": "horas"}


def capturar(id_periodo, id_empleado, tipo, cantidad, id_usuario):
    cantidad = Decimal(str(cantidad))
    if tipo in ("FALTA", "INCAPACIDAD") and cantidad != cantidad.to_integral_value():
        raise ValueError("Las faltas y la incapacidad se capturan en días completos.")
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.CAPTURAR_INCIDENCIA, {"id_periodo": id_periodo, "id_empleado": id_empleado,
                                                    "tipo": tipo, "cantidad": cantidad, "id_usuario": id_usuario})
        if cur.fetchone() is None:
            raise ValueError("Esa incidencia ya fue aprobada por RH. Para corregirla, RH primero debe rechazarla.")


def aprobar(incidencia, id_usuario):
    if incidencia["id_usuario_captura"] == id_usuario:
        raise ValueError("No puede aprobar una incidencia que usted capturó: debe revisarla otra persona.")
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.APROBAR_INCIDENCIA, {"id_incidencia": incidencia["id_incidencia"], "id_usuario": id_usuario})


def rechazar(incidencia, comentario, id_usuario):
    if not comentario.strip():
        raise ValueError("Escriba por qué se rechaza.")
    if incidencia["id_usuario_captura"] == id_usuario:
        raise ValueError("No puede revisar una incidencia que usted capturó.")
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.RECHAZAR_INCIDENCIA, {"id_incidencia": incidencia["id_incidencia"],
                                                    "id_usuario": id_usuario, "comentario": comentario.strip()})


def borrar(id_incidencia, id_usuario):
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.BORRAR_INCIDENCIA, {"id_incidencia": id_incidencia, "id_usuario": id_usuario})
        if cur.rowcount == 0:
            raise ValueError("Solo quien la capturó puede borrarla, y solo mientras nadie la haya revisado.")
