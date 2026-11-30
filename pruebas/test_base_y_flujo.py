"""
Pruebas contra la base (raya_pruebas): las reglas que viven en PostgreSQL y una semana completa
de punta a punta con las mismas funciones que usan las pantallas.

    python -m pytest pruebas/test_base_y_flujo.py -v      (PostgreSQL debe estar encendido)
"""
from datetime import date
from decimal import Decimal as D

import psycopg
import pytest

from raya import bd, empleados, incidencias, nomina, seguridad


def preparar_empresa():
    """Un área, un puesto, dos empleados y los usuarios de cada rol."""
    with bd.transaccion() as cur:
        cur.execute("INSERT INTO area (nombre) VALUES ('Producción') RETURNING id_area")
        area = cur.fetchone()["id_area"]
        cur.execute("INSERT INTO puesto (nombre, salario_minimo, salario_maximo) VALUES ('Panadero', 315.04, 700) RETURNING id_puesto")
        puesto = cur.fetchone()["id_puesto"]
    ids = []
    for n, (nombre, rfc, curp, nss, salario) in enumerate([
            ("Ana", "LOGA900101AB1", "LOGA900101MPLPRN01", "12345678903", "500"),
            ("Luis", "PEHL850505CD2", "PEHL850505HPLRRS02", "98765432103", "315.04")]):
        datos = {"nombre": nombre, "apellidos": "Prueba", "rfc": rfc, "curp": curp, "nss": nss,
                 "correo": f"{nombre.lower()}@prueba.example", "fecha_ingreso": date(2024, 1, 8),
                 "salario_diario": D(salario), "sindicalizado": n == 0, "forma_pago": "EFECTIVO", "clabe": None,
                 "id_area": area, "id_puesto": puesto, "id_jefe": None}
        assert empleados.revisar(datos)[0] == []
        ids.append(empleados.guardar(datos, None))
    usuarios = {}
    for rol in ("DIRECCION", "RH", "NOMINAS", "SUPERVISOR"):
        with bd.transaccion() as cur:
            cur.execute("INSERT INTO usuario (correo, nombre, hash_contrasena, rol) VALUES (%s, %s, %s, %s) RETURNING id_usuario",
                        (f"{rol.lower()}@prueba.example", rol, seguridad.hash_de("Clave12345"), rol))
            usuarios[rol] = cur.fetchone()["id_usuario"]
    return ids, usuarios


def test_semana_completa_de_punta_a_punta(base_limpia):
    ids, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    incidencias.capturar(semana, ids[0], "HORAS_EXTRA", 4, u["SUPERVISOR"])
    with pytest.raises(nomina.ErrorDeNomina):            # hay una incidencia sin revisar
        nomina.calcular(semana, u["NOMINAS"])
    fila = bd.consultar_uno("SELECT id_incidencia, id_usuario_captura FROM incidencia")
    incidencias.aprobar(fila, u["RH"])
    nomina.calcular(semana, u["NOMINAS"])
    nomina.autorizar(semana, u["DIRECCION"])
    nomina.pagar(semana, u["NOMINAS"])
    recibos = bd.consultar("SELECT * FROM recibo ORDER BY id_empleado")
    assert len(recibos) == 2 and all(r["uuid_timbre"] for r in recibos)
    assert recibos[1]["neto"] == D("2205.28")             # el del salario mínimo cobra íntegro
    assert bd.consultar_uno("SELECT estado FROM periodo")["estado"] == "PAGADO"


def test_el_estado_no_se_salta_pasos(base_limpia):
    _, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    with pytest.raises(psycopg.errors.CheckViolation):
        with bd.transaccion() as cur:
            cur.execute("UPDATE periodo SET estado = 'PAGADO' WHERE id_periodo = %s", (semana,))


def test_semana_autorizada_ya_no_se_toca(base_limpia):
    ids, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    nomina.calcular(semana, u["NOMINAS"])
    nomina.autorizar(semana, u["DIRECCION"])
    with pytest.raises(psycopg.errors.CheckViolation):
        with bd.transaccion() as cur:
            cur.execute("UPDATE recibo SET neto = neto + 1, total_percepciones = total_percepciones + 1")
    with pytest.raises(psycopg.errors.CheckViolation):
        with bd.transaccion() as cur:
            cur.execute("DELETE FROM desglose")


def test_quien_captura_no_aprueba(base_limpia):
    ids, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    incidencias.capturar(semana, ids[0], "FALTA", 1, u["RH"])
    fila = bd.consultar_uno("SELECT id_incidencia, id_usuario_captura FROM incidencia")
    with pytest.raises(ValueError):                       # lo detiene la aplicación...
        incidencias.aprobar(fila, u["RH"])
    with pytest.raises(psycopg.errors.CheckViolation):    # ...y si alguien se la salta, la base
        with bd.transaccion() as cur:
            cur.execute("UPDATE incidencia SET estado = 'APROBADA', id_usuario_revisa = id_usuario_captura")


def test_no_mas_de_7_dias_de_ausencia(base_limpia):
    ids, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    incidencias.capturar(semana, ids[0], "FALTA", 5, u["SUPERVISOR"])
    with pytest.raises(psycopg.errors.CheckViolation):
        incidencias.capturar(semana, ids[0], "INCAPACIDAD", 3, u["SUPERVISOR"])


def test_incidencias_congeladas_fuera_de_semana_abierta(base_limpia):
    ids, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    nomina.calcular(semana, u["NOMINAS"])
    with pytest.raises(psycopg.errors.CheckViolation):
        incidencias.capturar(semana, ids[0], "FALTA", 1, u["SUPERVISOR"])


def test_bitacora_guarda_cambios_sin_contrasenas_y_la_app_no_la_puede_tocar(base_limpia):
    ids, u = preparar_empresa()
    with bd.transaccion(u["RH"]) as cur:
        cur.execute("UPDATE empleado SET salario_diario = 550 WHERE id_empleado = %s", (ids[0],))
    cambio = bd.consultar_uno("SELECT * FROM bitacora WHERE tabla = 'empleado' AND accion = 'CAMBIO'")
    assert cambio["antes"]["salario_diario"] == 500 and cambio["despues"]["salario_diario"] == 550
    assert cambio["id_usuario_app"] == u["RH"]
    alta_usuario = bd.consultar_uno("SELECT despues FROM bitacora WHERE tabla = 'usuario' LIMIT 1")
    assert "hash_contrasena" not in alta_usuario["despues"]
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with bd.transaccion() as cur:
            cur.execute("DELETE FROM bitacora")


def test_bloqueo_tras_5_intentos(base_limpia):
    preparar_empresa()
    for _ in range(5):
        with pytest.raises(seguridad.ErrorDeAcceso):
            seguridad.entrar("rh@prueba.example", "equivocada")
    with pytest.raises(seguridad.ErrorDeAcceso, match="bloqueada"):
        seguridad.entrar("rh@prueba.example", "Clave12345")       # ya ni la correcta entra


def test_saldo_del_prestamo_se_calcula_con_lo_cobrado(base_limpia):
    ids, u = preparar_empresa()
    empleados.agregar_descuento(ids[0], "PRESTAMO", D("100"), D("150"), u["RH"])
    for dia in (date(2026, 3, 4), None):
        semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=dia)
        nomina.calcular(semana, u["NOMINAS"])
        nomina.autorizar(semana, u["DIRECCION"])
        nomina.pagar(semana, u["NOMINAS"])
    saldo = bd.consultar_uno("SELECT cobrado, saldo, activo FROM v_saldo_descuento")
    assert saldo["cobrado"] == D("150") and saldo["saldo"] == 0   # 100 + 50 (no cobra más que el saldo)
    assert saldo["activo"] is False                               # se apagó solo al llegar a cero


def test_recapturar_corrige_sin_sumar_la_cantidad_vieja(base_limpia):
    # Antes el tope de 7 días sumaba la cantidad vieja + la nueva al recapturar (5 + 6 = 11)
    ids, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    incidencias.capturar(semana, ids[0], "FALTA", 5, u["SUPERVISOR"])
    incidencias.capturar(semana, ids[0], "FALTA", 6, u["SUPERVISOR"])
    assert bd.consultar_uno("SELECT cantidad FROM incidencia")["cantidad"] == 6


def test_una_incidencia_aprobada_no_se_recaptura(base_limpia):
    ids, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    incidencias.capturar(semana, ids[0], "HORAS_EXTRA", 3, u["SUPERVISOR"])
    incidencias.aprobar(bd.consultar_uno("SELECT id_incidencia, id_usuario_captura FROM incidencia"), u["RH"])
    with pytest.raises(ValueError, match="ya fue aprobada"):
        incidencias.capturar(semana, ids[0], "HORAS_EXTRA", 9, u["SUPERVISOR"])
    assert bd.consultar_uno("SELECT cantidad, estado FROM incidencia")["cantidad"] == 3


def test_solo_quien_captura_borra(base_limpia):
    ids, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    incidencias.capturar(semana, ids[0], "FALTA", 1, u["SUPERVISOR"])
    with pytest.raises(ValueError):
        incidencias.borrar(bd.consultar_uno("SELECT id_incidencia FROM incidencia")["id_incidencia"], u["RH"])


def test_la_baja_cancela_sus_descuentos(base_limpia):
    ids, u = preparar_empresa()
    empleados.agregar_descuento(ids[0], "INFONAVIT", D("100"), None, u["RH"])
    empleados.dar_de_baja(ids[0], date(2026, 3, 6), u["RH"])
    assert bd.consultar_uno("SELECT activo FROM descuento")["activo"] is False


def test_pasos_fuera_de_orden_dan_mensaje_claro(base_limpia):
    _, u = preparar_empresa()
    semana = nomina.abrir_siguiente_semana(u["NOMINAS"], hoy=date(2026, 3, 4))
    with pytest.raises(nomina.ErrorDeNomina, match="autorizar"):
        nomina.autorizar(semana, u["DIRECCION"])
    with pytest.raises(nomina.ErrorDeNomina, match="pagar"):
        nomina.pagar(semana, u["NOMINAS"])
