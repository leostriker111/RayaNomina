"""
Pruebas del motor de cálculo con casos hechos a mano.

Cada prueba trae en su comentario la cuenta, para que se pueda revisar con
calculadora sin leer el código del motor.
"""
from decimal import Decimal as D

from raya.calculo import (Credito, Incidencias, Politica, Trabajador, calcular_recibo, cuotas_imss,
                          dias_de_vacaciones, exencion_tiempo_extra, factor_de_integracion,
                          isr_segun_tarifa, porcentaje_cesantia_patron, redondear,
                          salario_base_de_cotizacion, separar_horas_extra, subsidio_para_el_empleo)


# --- Prestaciones de ley ----------------------------------------------------------

def test_vacaciones_segun_articulo_76():
    # 12 el primer año, +2 hasta 20 en el quinto; luego +2 cada 5 años
    esperado = {1: 12, 2: 14, 3: 16, 4: 18, 5: 20, 6: 22, 10: 22, 11: 24, 15: 24, 16: 26, 21: 28}
    for anios, dias in esperado.items():
        assert dias_de_vacaciones(anios) == dias, anios
    assert dias_de_vacaciones(0) == 0


def test_factor_de_integracion_minimo_de_ley():
    # 1 + (15 + 12 × 25 %) / 365 = 1 + 18 / 365 = 1.049315 -> 1.0493
    politica_de_ley = Politica()
    assert factor_de_integracion(politica_de_ley, 1) == D("1.0493")


def test_factor_de_integracion_teocintle(politica_teocintle):
    # 3 años: 16 días de vacaciones. 1 + (20 + 16 × 30 %) / 365 = 1 + 24.8 / 365 = 1.067945 -> 1.0679
    assert factor_de_integracion(politica_teocintle, 3) == D("1.0679")


def test_sbc_con_piso_y_tope(parametros_2026, politica_teocintle):
    # Piso: un salario menor al mínimo cotiza como mínimo (no debería pasar, pero la base se defiende)
    _, sbc = salario_base_de_cotizacion(D("200"), politica_teocintle, 3, parametros_2026)
    assert sbc == D("315.04")
    # Tope: 25 UMA = 2,932.75
    _, sbc = salario_base_de_cotizacion(D("5000"), politica_teocintle, 3, parametros_2026)
    assert sbc == D("2932.75")


# --- ISR y subsidio -----------------------------------------------------------------

def test_isr_mensual_10000(parametros_2026):
    # Renglón 3: 420.95 + (10,000 - 7,168.52) × 10.88 % = 420.95 + 308.065 = 729.015 -> 729.02
    assert isr_segun_tarifa(D("10000"), 30.4, parametros_2026.tarifa_mensual) == D("729.02")


def test_isr_mensual_primer_y_ultimo_renglon(parametros_2026):
    # 500 × 1.92 % = 9.60 (el límite inferior 0.01 resta un centavo: 499.99 × 1.92 % = 9.5998 -> 9.60)
    assert isr_segun_tarifa(D("500"), 30.4, parametros_2026.tarifa_mensual) == D("9.60")
    # 500,000: 133,488.54 + (500,000 - 425,642) × 35 % = 133,488.54 + 26,025.30 = 159,513.84
    assert isr_segun_tarifa(D("500000"), 30.4, parametros_2026.tarifa_mensual) == D("159513.84")


def test_isr_semanal_se_proporciona(parametros_2026):
    # Semana = 7 / 30.4 de la tarifa mensual.
    # Límite inferior renglón 3: 7,168.52 × 7 / 30.4 = 1,650.646 -> 1,650.65
    # Cuota fija renglón 3: 420.95 × 7 / 30.4 = 96.929 -> 96.93
    # ISR = 96.93 + (2,500 - 1,650.65) × 10.88 % = 96.93 + 92.4093 = 189.3393 -> 189.34
    assert isr_segun_tarifa(D("2500"), 7, parametros_2026.tarifa_mensual) == D("189.34")


def test_subsidio_semanal(parametros_2026):
    # 2,500 a la semana = 10,857.14 al mes <= 11,492.66: sí aplica.
    # 3,566.22 × 15.02 % = 535.646; / 30.4 × 7 = 123.341 -> 123.34
    assert subsidio_para_el_empleo(D("2500"), 7, parametros_2026) == D("123.34")
    # 3,000 a la semana = 13,028.57 al mes: ya no aplica
    assert subsidio_para_el_empleo(D("3000"), 7, parametros_2026) == D("0")


# --- Horas extra ---------------------------------------------------------------------

def test_horas_extra_2026(parametros_2026):
    # 2026: 9 dobles a la semana y hasta 4 triples (arts. 66 y 68 LFT, transitorio 4.º)
    assert separar_horas_extra(D(6), parametros_2026) == (D(6), D(0), D(0))
    assert separar_horas_extra(D(12), parametros_2026) == (D(9), D(3), D(0))
    assert separar_horas_extra(D(15), parametros_2026) == (D(9), D(4), D(2))


def test_exencion_horas_extra(parametros_2026):
    # Salario mínimo: todo exento
    assert exencion_tiempo_extra(D("500"), True, 1, parametros_2026) == (D("500"), D("0"))
    # Los demás: 50 % exento (250) porque no pasa de 5 UMA (586.55)
    assert exencion_tiempo_extra(D("500"), False, 1, parametros_2026) == (D("250.00"), D("250.00"))
    # 2,000: la mitad (1,000) pasa de 5 UMA, así que exento = 586.55
    assert exencion_tiempo_extra(D("2000"), False, 1, parametros_2026) == (D("586.55"), D("1413.45"))


# --- IMSS ----------------------------------------------------------------------------

def test_cesantia_por_rango(parametros_2026):
    assert porcentaje_cesantia_patron(D("315.04"), parametros_2026) == D("3.150")   # 1 SM
    assert porcentaje_cesantia_patron(D("170.00"), parametros_2026) == D("3.150")
    assert porcentaje_cesantia_patron(D("400.00"), parametros_2026) == D("6.361")   # 3.41 UMA
    assert porcentaje_cesantia_patron(D("1000.00"), parametros_2026) == D("7.513")  # 8.52 UMA


def test_imss_obrero_semana(parametros_2026):
    # SBC 500, 7 días. Excedente de 3 UMA: 500 - 351.93 = 148.07
    #   excedente   148.07 × 7 × 0.40 %  = 4.146   -> 4.15
    #   dinero      500 × 7 × 0.25 %     = 8.75
    #   pensionados 500 × 7 × 0.375 %    = 13.125  -> 13.13
    #   inv. y vida 500 × 7 × 0.625 %    = 21.875  -> 21.88
    #   cesantía    500 × 7 × 1.125 %    = 39.375  -> 39.38
    #   total obrero                       = 87.29
    obrero, patron, _ = cuotas_imss(D("500"), 7, False, parametros_2026)
    assert obrero == D("87.29")
    assert patron > obrero


def test_imss_salario_minimo_no_descuenta(parametros_2026):
    # Art. 36 LSS: al de salario mínimo el patrón le paga su parte
    obrero, _, _ = cuotas_imss(D("315.04"), 7, True, parametros_2026)
    assert obrero == D("0")


# --- Recibo completo -----------------------------------------------------------------

def _panadero(politica, creditos=None):
    return Trabajador(salario_diario=D("450.00"), horas_jornada=D(7), anios_servicio=3,
                      politica=politica, creditos=creditos or [])


def test_recibo_semanal_panadero_cuadra(parametros_2026, politica_teocintle):
    incidencias = Incidencias(horas_extra=D(4), domingos_trabajados=1)
    recibo = calcular_recibo(_panadero(politica_teocintle), 7, incidencias, parametros_2026)
    claves = {c.clave for c in recibo.conceptos}
    assert {"SUELDO", "HORAS_EXTRA_DOBLES", "PRIMA_DOMINICAL", "PREMIO_PUNTUALIDAD",
            "PREMIO_ASISTENCIA", "VALES_DESPENSA", "FONDO_AHORRO_EMPRESA", "ISR", "IMSS",
            "IMSS_PATRONAL", "INFONAVIT_PATRONAL", "ISN"} <= claves
    sueldo = next(c for c in recibo.conceptos if c.clave == "SUELDO")
    assert sueldo.importe == D("3150.00")                     # 450 × 7
    horas = next(c for c in recibo.conceptos if c.clave == "HORAS_EXTRA_DOBLES")
    assert horas.importe == D("514.29")                       # 4 h × (450 / 7) × 2 = 514.2857
    dominical = next(c for c in recibo.conceptos if c.clave == "PRIMA_DOMINICAL")
    assert dominical.importe == D("112.50") and dominical.exento == D("112.50")   # 25 % de 450, < 1 UMA
    assert recibo.neto == recibo.total("PERCEPCION") + recibo.total("OTRO_PAGO") - recibo.total("DEDUCCION")
    assert recibo.neto > 0
    assert recibo.avisos == []


def test_falta_quita_dia_y_premio(parametros_2026, politica_teocintle):
    recibo = calcular_recibo(_panadero(politica_teocintle), 7, Incidencias(faltas=D(1)), parametros_2026)
    assert recibo.dias_pagados == D(6)
    assert "PREMIO_ASISTENCIA" not in {c.clave for c in recibo.conceptos}


def test_horas_de_mas_se_avisan(parametros_2026, politica_teocintle):
    recibo = calcular_recibo(_panadero(politica_teocintle), 7, Incidencias(horas_extra=D(16)), parametros_2026)
    triples = next(c for c in recibo.conceptos if c.clave == "HORAS_EXTRA_TRIPLES")
    assert triples.cantidad == D(4) and triples.exento == D(0)
    assert any("exceden el máximo legal" in aviso for aviso in recibo.avisos)


def test_salario_minimo_sin_isr(parametros_2026):
    ayudante = Trabajador(salario_diario=D("315.04"), horas_jornada=D(8), anios_servicio=1, politica=Politica())
    recibo = calcular_recibo(ayudante, 7, Incidencias(), parametros_2026)
    isr = next(c for c in recibo.conceptos if c.clave == "ISR")
    assert isr.importe == D("0")
    imss = next(c for c in recibo.conceptos if c.clave == "IMSS")
    assert imss.importe == D("0")


def test_neto_nunca_negativo_y_se_difiere(parametros_2026, politica_teocintle):
    creditos = [
        Credito("PENSION_ALIMENTICIA", "PORCENTAJE", D("40")),
        Credito("FONACOT", "CUOTA_FIJA", D("3000")),
        Credito("PRESTAMO_EMPRESA", "CUOTA_FIJA", D("20000"), saldo=D("20000")),
    ]
    recibo = calcular_recibo(_panadero(politica_teocintle, creditos), 7, Incidencias(faltas=D(3)), parametros_2026)
    assert recibo.neto >= 0
    claves = [c.clave for c in recibo.conceptos if c.tipo == "DEDUCCION"]
    assert "PENSION_ALIMENTICIA" in claves                       # nunca se difiere
    prestamo = [c for c in recibo.conceptos if c.clave == "PRESTAMO_EMPRESA"]
    # art. 110-I: máximo 30 % del excedente del mínimo = (450 - 315.04) × 4 días × 30 % = 161.95
    assert not prestamo or prestamo[0].importe <= D("161.95")


def test_infonavit_en_veces_uma(parametros_2026, politica_teocintle):
    # Factor 18.5 × UMA diaria 117.31 = 2,170.235 al mes; a la semana: / 30.4 × 7 = 499.7255 -> 499.73
    creditos = [Credito("INFONAVIT", "VECES_UMA", D("18.5"))]
    recibo = calcular_recibo(_panadero(politica_teocintle, creditos), 7, Incidencias(), parametros_2026)
    infonavit = next(c for c in recibo.conceptos if c.clave == "INFONAVIT")
    assert infonavit.importe == D("499.73")


def test_cuota_sindical_solo_a_sindicalizados(parametros_2026, politica_teocintle):
    # 1 % del sueldo semanal: 450 × 7 = 3,150 -> 31.50 (art. 110-VI LFT)
    politica_teocintle.cuota_sindical = D(1)
    sindicalizado = Trabajador(salario_diario=D("450.00"), horas_jornada=D(7), anios_servicio=3,
                               politica=politica_teocintle, sindicalizado=True)
    recibo = calcular_recibo(sindicalizado, 7, Incidencias(), parametros_2026)
    cuota = next(c for c in recibo.conceptos if c.clave == "CUOTA_SINDICAL")
    assert cuota.importe == D("31.50")
    # El de confianza (no sindicalizado) no la paga aunque la política la tenga
    recibo = calcular_recibo(_panadero(politica_teocintle), 7, Incidencias(), parametros_2026)
    assert "CUOTA_SINDICAL" not in {c.clave for c in recibo.conceptos}


def test_aguinaldo_del_panadero(parametros_2026, politica_teocintle):
    # 450 × 20 días × 365/365 = 9,000. Exento 30 UMA = 30 × 117.31 = 3,519.30; gravado 5,480.70.
    # ISR por diferencia (art. 96): sueldo mensual 450 × 30.4 = 13,680.
    #   sin aguinaldo: 1,011.68 + (13,680 − 12,598.03) × 16 %    = 1,184.80
    #   con aguinaldo: 1,856.84 + (19,160.70 − 17,533.65) × 21.36 % = 2,204.38
    #   ISR del aguinaldo = 2,204.38 − 1,184.80 = 1,019.58
    from raya.calculo import calcular_aguinaldo
    recibo = calcular_aguinaldo(_panadero(politica_teocintle), 365, parametros_2026)
    aguinaldo = next(c for c in recibo.conceptos if c.clave == "AGUINALDO")
    assert aguinaldo.importe == D("9000.00")
    assert aguinaldo.exento == D("3519.30") and aguinaldo.gravado == D("5480.70")
    assert next(c for c in recibo.conceptos if c.clave == "ISR").importe == D("1019.58")
    assert recibo.neto == D("9000.00") - D("1019.58")


def test_aguinaldo_proporcional(parametros_2026, politica_teocintle):
    # Entró a mitad de año: 450 × 20 × 182/365 = 4,487.67; exento 3,519.30 (30 UMA), gravado 968.37
    from raya.calculo import calcular_aguinaldo
    recibo = calcular_aguinaldo(_panadero(politica_teocintle), 182, parametros_2026)
    aguinaldo = next(c for c in recibo.conceptos if c.clave == "AGUINALDO")
    assert aguinaldo.importe == D("4487.67")
    assert aguinaldo.exento == D("3519.30") and aguinaldo.gravado == D("968.37")


def test_reparto_de_ptu_mitad_dias_mitad_salarios():
    # 30,000 a repartir: 15,000 por días (total 830) y 15,000 por salarios (total 322,000)
    #   A: 15,000 × 365/830 + 15,000 × 182,500/322,000 = 6,596.39 + 8,501.55 = 15,097.94
    #   B: 6,596.39 + 15,000 × 109,500/322,000         = 6,596.39 + 5,100.93 = 11,697.32
    #   C: 15,000 × 100/830 + 15,000 × 30,000/322,000   = 1,807.23 + 1,397.52 = 3,204.74
    from raya.calculo import repartir_ptu
    reparto = repartir_ptu(D(30000), {"A": (365, D(500)), "B": (365, D(300)), "C": (100, D(300))})
    assert reparto["A"][0] == D("15097.94")
    assert reparto["B"][0] == D("11697.32")
    assert reparto["C"][0] == D("3204.74")


def test_ptu_topada_a_tres_meses():
    # Con 100,000 a A le tocarían 50,326.46, pero su tope es 500 × 30.4 × 3 = 45,600 (art. 127-VIII)
    from raya.calculo import repartir_ptu
    reparto = repartir_ptu(D(100000), {"A": (365, D(500)), "B": (365, D(300)), "C": (100, D(300))})
    assert reparto["A"][0] == D("45600.00") and "topado" in reparto["A"][1]


def test_redondeo_mitad_hacia_arriba():
    assert redondear(D("2.345")) == D("2.35")
    assert redondear(D("2.344")) == D("2.34")
