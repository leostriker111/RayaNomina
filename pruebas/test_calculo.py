"""
Pruebas del cálculo con casos hechos A MANO. Cada número esperado trae la cuenta en el
comentario: si una prueba falla, se puede revisar con calculadora cuál de los dos está mal.

    python -m pytest pruebas/test_calculo.py -v
"""
from datetime import date
from decimal import Decimal as D

from raya import calculo, parametros_2026 as ley
from raya.calculo import Descuento, Semana, Trabajador, calcular_recibo

MARZO = date(2026, 3, 2)          # lunes; ya rige la UMA 2026 (117.31)


def renglon(recibo, clave):
    return next((r for r in recibo.renglones if r.clave == clave), None)


def test_semana_completa_sin_incidencias():
    # SD 500, un año de antigüedad -> 12 días de vacaciones -> factor 1 + (15 + 3)/365 = 1.0493
    r = calcular_recibo(Trabajador(D("500"), date(2025, 1, 6)), Semana(MARZO))
    assert r.dias_pagados == D("7")
    assert renglon(r, "SUELDO").importe == D("3500.00")            # 500 × 7
    assert r.sbc == D("524.65")                                    # 500 × 1.0493
    # ISR: 3500 cae en el renglón 5 de la tarifa semanal (3372.13 a 4037.35):
    #   cuota 1339.14 × 7/30.4 = 308.35; (3500 - 3372.12) × 17.92 % = 22.92 -> 331.27
    #   subsidio: 3500/7 × 30.4 = 15,200 al mes > 11,492.66 -> no hay
    assert renglon(r, "ISR").importe == D("331.27")
    # IMSS: excedente (524.65 - 3×117.31 = 172.72) × 7 × 0.40 % = 4.84
    #       524.65 × 7 = 3672.55 × (0.25 % = 9.18, 0.375 % = 13.77, 0.625 % = 22.95, 1.125 % = 41.32)
    assert renglon(r, "IMSS").importe == D("92.06")                # 4.84 + 9.18 + 13.77 + 22.95 + 41.32
    assert r.neto == D("3076.67")                                  # 3500 - 331.27 - 92.06


def test_salario_minimo_no_paga_isr_ni_imss():
    r = calcular_recibo(Trabajador(ley.SALARIO_MINIMO, date(2024, 3, 4)), Semana(MARZO))
    assert renglon(r, "ISR") is None                               # art. 96 LISR
    assert renglon(r, "IMSS") is None                              # art. 36 LSS: lo paga el patrón
    assert r.neto == D("2205.28")                                  # 315.04 × 7


def test_una_falta_quita_el_dia_y_su_parte_del_septimo():
    r = calcular_recibo(Trabajador(D("400"), date(2026, 1, 5)), Semana(MARZO, faltas=D("1")))
    assert r.dias_pagados == D("5.8333")                           # 7 - 7/6
    assert renglon(r, "SUELDO").importe == D("2333.32")            # 400 × 5.8333
    # ISR renglón 3: cuota 420.95 × 7/30.4 = 96.93; (2333.32 - 1650.65) × 10.88 % = 74.27 -> 171.20
    # subsidio: 2333.32/7 × 30.4 = 10,133.25 <= 11,492.66 -> 15.02 % × 3566.22 / 30.4 × 7 = 123.34
    assert renglon(r, "ISR").importe == D("47.86")                 # 171.20 - 123.34
    # IMSS por días enteros: 7 asegurados (la falta sigue cotizando enfermedad y maternidad) y 6 trabajados
    #   SBC 400 × 1.0493 = 419.72; excedente 67.79 × 7 × 0.40 % = 1.90
    #   419.72 × 7 = 2938.04 × (0.25 % = 7.35, 0.375 % = 11.02);  419.72 × 6 = 2518.32 × (0.625 % = 15.74, 1.125 % = 28.33)
    assert renglon(r, "IMSS").importe == D("64.34")
    assert r.neto == D("2221.12")                                  # 2333.32 - 47.86 - 64.34


def test_horas_extra_dobles_y_triples():
    # SD 480 -> salario por hora 60. 12 horas: 9 dobles y 3 triples
    r = calcular_recibo(Trabajador(D("480"), date(2025, 1, 6)), Semana(MARZO, horas_extra=D("12")))
    dobles, triples = renglon(r, "HORAS_EXTRA_DOBLES"), renglon(r, "HORAS_EXTRA_TRIPLES")
    assert dobles.importe == D("1080.00")                          # 9 × 60 × 2
    assert dobles.exento == D("540.00")                            # la mitad; el tope es 5 UMA = 586.55
    assert triples.importe == D("540.00") and triples.exento == 0  # 3 × 60 × 3, todo gravado
    assert any("límite legal" in a for a in r.avisos)              # se pagan, pero se avisa
    # base gravada 3360 + 540 + 540 = 4440 -> renglón 6: 427.56 + (4440 - 4037.35) × 21.36 % = 513.57
    assert renglon(r, "ISR").importe == D("513.57")


def test_horas_extra_de_quien_gana_el_minimo_estan_exentas():
    r = calcular_recibo(Trabajador(ley.SALARIO_MINIMO, date(2025, 1, 6)), Semana(MARZO, horas_extra=D("4")))
    dobles = renglon(r, "HORAS_EXTRA_DOBLES")
    assert dobles.exento == dobles.importe == D("315.04")          # 4 × 39.38 × 2 = 315.04, exento completo
    assert renglon(r, "ISR") is None                               # base gravada = sueldo mínimo


def test_tope_de_exencion_de_horas_extra_en_enero_usa_la_uma_2025():
    # SD 1000 -> hora 125; 9 dobles = 2250; la mitad (1125) pasa del tope de 5 UMA de 2025 (5 × 113.14)
    r = calcular_recibo(Trabajador(D("1000"), date(2020, 1, 6)), Semana(date(2026, 1, 5), horas_extra=D("9")))
    assert renglon(r, "HORAS_EXTRA_DOBLES").exento == D("565.70")


def test_incapacidad_tambien_pierde_su_parte_del_septimo():
    # 3 días de incapacidad: trabajó 3 de 6 -> 3 días + 3/6 del domingo = 3.5 (el IMSS paga los otros)
    r = calcular_recibo(Trabajador(D("400"), date(2025, 1, 6)), Semana(MARZO, incapacidad=D("3")))
    assert r.dias_pagados == D("3.5000")


def test_incapacidad_de_toda_la_semana_no_paga_nada():
    r = calcular_recibo(Trabajador(D("400"), date(2025, 1, 6)), Semana(MARZO, incapacidad=D("7")))
    assert r.dias_pagados == 0 and r.neto == 0
    assert renglon(r, "IMSS") is None                              # no hubo salario del cual retener


def test_ingreso_a_media_semana():
    # Entró el miércoles: no se pagan lunes y martes ni su parte del séptimo -> 7 - 2 × 7/6
    r = calcular_recibo(Trabajador(D("400"), date(2026, 3, 4)), Semana(MARZO, dias_sin_contrato=D("2")))
    assert r.dias_pagados == D("4.6667")


def test_al_salario_minimo_no_se_le_cobra_cuota_sindical():
    r = calcular_recibo(Trabajador(ley.SALARIO_MINIMO, date(2025, 1, 6), sindicalizado=True), Semana(MARZO))
    assert renglon(r, "CUOTA_SINDICAL") is None                     # art. 97 LFT


def test_cuota_sindical_solo_a_sindicalizados():
    sin = calcular_recibo(Trabajador(D("500"), date(2025, 1, 6), sindicalizado=False), Semana(MARZO))
    con = calcular_recibo(Trabajador(D("500"), date(2025, 1, 6), sindicalizado=True), Semana(MARZO))
    assert renglon(sin, "CUOTA_SINDICAL") is None
    assert renglon(con, "CUOTA_SINDICAL").importe == D("35.00")    # 1 % de 3500


def test_prestamo_con_tope_legal_e_infonavit():
    descuentos = [Descuento(1, "PRESTAMO", D("500"), saldo=D("3000")), Descuento(2, "INFONAVIT", D("150"))]
    r = calcular_recibo(Trabajador(D("400"), date(2025, 1, 6)), Semana(MARZO), descuentos)
    # tope del préstamo: 30 % × (400 - 315.04) × 7 = 30 % × 594.72 = 178.42 (art. 110-I LFT)
    assert renglon(r, "PRESTAMO").importe == D("178.42")
    assert renglon(r, "PRESTAMO").id_descuento == 1
    assert renglon(r, "INFONAVIT").importe == D("150")


def test_prestamo_no_cobra_mas_que_su_saldo():
    r = calcular_recibo(Trabajador(D("900"), date(2025, 1, 6)), Semana(MARZO), [Descuento(1, "PRESTAMO", D("500"), saldo=D("80"))])
    assert renglon(r, "PRESTAMO").importe == D("80")


def test_descuento_que_no_cabe_no_deja_neto_negativo():
    r = calcular_recibo(Trabajador(D("400"), date(2025, 1, 6)), Semana(MARZO), [Descuento(1, "INFONAVIT", D("5000"))])
    assert renglon(r, "INFONAVIT") is None
    assert r.neto > 0
    assert any("no alcanza el neto" in a for a in r.avisos)


def test_fonacot_no_pasa_del_20_por_ciento_del_sueldo():
    r = calcular_recibo(Trabajador(D("400"), date(2025, 1, 6)), Semana(MARZO), [Descuento(1, "FONACOT", D("5000"))])
    assert renglon(r, "FONACOT").importe == D("560.00")             # 20 % de 2800 (art. 110-VII LFT)


def test_sbc_con_tope_de_25_uma_y_antiguedad():
    r = calcular_recibo(Trabajador(D("5000"), date(2010, 1, 4)), Semana(MARZO))
    assert r.sbc == D("2932.75")                                    # 25 × 117.31
    # 16 años -> 26 días de vacaciones -> factor 1 + (15 + 6.5)/365 = 1.0589
    sbc, _ = calculo.salario_base_de_cotizacion(Trabajador(D("400"), date(2010, 1, 4)), MARZO, D("117.31"))
    assert sbc == D("423.56")                                        # 400 × 1.0589


def test_dias_de_vacaciones_por_antiguedad():
    assert [ley.dias_de_vacaciones(a) for a in (0, 1, 2, 5, 6, 10, 11, 16)] == [12, 12, 14, 20, 22, 22, 24, 26]


def test_el_recibo_cuadra():
    descuentos = [Descuento(1, "INFONAVIT", D("200"))]
    r = calcular_recibo(Trabajador(D("650"), date(2023, 5, 1), True), Semana(MARZO, faltas=D("2"), horas_extra=D("5")), descuentos)
    assert r.neto == r.percepciones - r.deducciones
    assert all(x.exento <= x.importe for x in r.renglones)
