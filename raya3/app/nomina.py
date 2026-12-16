"""
El cálculo del pago semanal de UN empleado.

Este archivo no toca la base de datos ni la pantalla: recibe números y regresa números.
Por eso se puede probar con casos hechos a mano, y si la ley cambia, se cambia aquí.

El orden de un pago:
    1. días pagados     7 días menos las ausencias (cada una se lleva su parte del séptimo día)
    2. percepciones     sueldo, horas extra y las prestaciones que otorga su puesto
    3. ISR              con la tarifa del SAT, menos el subsidio para el empleo
    4. IMSS             la parte que le toca pagar al trabajador
    5. cuota sindical   solo a sindicalizados
    6. descuentos       INFONAVIT, FONACOT, préstamo; nunca dejan el neto en negativo

Cada renglón guarda su EXPLICACIÓN con los números de la cuenta, para que RH le pueda
decir a cualquiera de dónde sale cada peso.

Todo el dinero va en Decimal, nunca en float: con float, 0.1 + 0.2 da 0.30000000000000004.
"""
from decimal import Decimal, ROUND_HALF_UP

# -----------------------------------------------------------------------------
# Valores de ley de 2026. Cambian una vez al año; cuando cambien, se cambian aquí.
# -----------------------------------------------------------------------------
SALARIO_MINIMO = Decimal("315.04")        # CONASAMI, DOF 09-12-2025
UMA_DIARIA = Decimal("117.31")            # INEGI, DOF 09-01-2026
UMA_MENSUAL = Decimal("3566.22")
DIAS_POR_MES = Decimal("30.4")            # el SAT pasa la tarifa mensual a semanal con 7 / 30.4

# Tarifa MENSUAL del ISR, art. 96 LISR, Anexo 8 RMF 2026:
# (límite inferior, límite superior, cuota fija, % sobre lo que pase del límite inferior)
TARIFA_ISR_MENSUAL = [
    (Decimal("0.01"),      Decimal("844.59"),    Decimal("0.00"),      Decimal("1.92")),
    (Decimal("844.60"),    Decimal("7168.51"),   Decimal("16.22"),     Decimal("6.40")),
    (Decimal("7168.52"),   Decimal("12598.02"),  Decimal("420.95"),    Decimal("10.88")),
    (Decimal("12598.03"),  Decimal("14644.64"),  Decimal("1011.68"),   Decimal("16.00")),
    (Decimal("14644.65"),  Decimal("17533.64"),  Decimal("1339.14"),   Decimal("17.92")),
    (Decimal("17533.65"),  Decimal("35362.83"),  Decimal("1856.84"),   Decimal("21.36")),
    (Decimal("35362.84"),  Decimal("55736.68"),  Decimal("5665.16"),   Decimal("23.52")),
    (Decimal("55736.69"),  Decimal("106410.50"), Decimal("10457.09"),  Decimal("30.00")),
    (Decimal("106410.51"), Decimal("141880.66"), Decimal("25659.23"),  Decimal("32.00")),
    (Decimal("141880.67"), Decimal("425641.99"), Decimal("37009.69"),  Decimal("34.00")),
    (Decimal("425642.00"), None,                 Decimal("133488.54"), Decimal("35.00")),
]
SUBSIDIO_PORCENTAJE_UMA = Decimal("15.02")          # decreto DOF 31-12-2025
SUBSIDIO_TOPE_INGRESO_MENSUAL = Decimal("11492.66")

# Cuotas del IMSS que paga el TRABAJADOR, % del salario base de cotización (SBC)
IMSS_SOBRE_SBC = Decimal("2.375")       # 0.25 dinero + 0.375 pensionados + 0.625 invalidez + 1.125 cesantía
IMSS_EXCEDENTE_3_UMA = Decimal("0.40")  # enfermedad y maternidad, solo sobre lo que pase de 3 UMA
CUOTA_SINDICAL = Decimal("1")           # % del sueldo (art. 110-VI LFT)

CENTAVO = Decimal("0.01")
SIETE = Decimal("7")
SEIS = Decimal("6")


def redondear(cantidad):
    """A centavos, la mitad hacia arriba (2.345 -> 2.35), como lo hace el SAT."""
    return Decimal(cantidad).quantize(CENTAVO, rounding=ROUND_HALF_UP)


def calcular_pago(empleado, faltas, incapacidades, horas_extra, prestaciones, descuentos, antiguedad_anios):
    """
    Calcula el pago de una semana. Regresa un diccionario:
        {"dias_pagados", "salario_diario", "sbc", "renglones": [...]}
    y cada renglón es {"clave", "tipo", "importe", "exento", "explicacion"}.

    Parámetros (todos ya leídos de la base por datos.py):
      empleado          diccionario con salario_diario y sindicalizado
      faltas            días que faltó en la semana (cuántas incidencias FALTA)
      incapacidades     días de incapacidad del IMSS (esos los paga el IMSS, no la empresa)
      horas_extra       suma de las horas extra de la semana
      prestaciones      lista de las prestaciones que otorga su puesto
                        (nombre, forma_calculo, valor, requiere_asistencia, clave_concepto)
      descuentos        lista de descuentos vigentes (tipo, monto_semanal)
      antiguedad_anios  años cumplidos en la empresa (para el SBC)

    Si este cálculo no existiera aparte, habría que repetir estas cuentas en la pantalla
    y en las pruebas, y tarde o temprano dirían cosas distintas.
    """
    salario = Decimal(empleado["salario_diario"])
    renglones = []

    # 1. Días pagados (art. 69 y 72 LFT): por 6 días de trabajo se pagan 7. Cada día no
    #    trabajado se lleva su parte del séptimo: 7/6 = 1.1667 días. 1 falta -> 5.8333.
    ausencias = Decimal(faltas) + Decimal(incapacidades)
    dias = max(Decimal(0), SIETE - ausencias * SIETE / SEIS)
    dias = dias.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

    # 2a. Sueldo
    sueldo = redondear(salario * dias)
    renglones.append(_renglon("SUELDO", "PERCEPCION", sueldo, Decimal(0),
                              f"{salario} diarios × {dias} días = {sueldo}"
                              + (f" ({faltas} faltas y {incapacidades} días de incapacidad)" if ausencias else "")))

    # 2b. Horas extra (art. 67 y 68 LFT): las primeras 9 de la semana al doble, las demás al triple.
    #     Exento de ISR (art. 93-I LISR): la mitad de las dobles, hasta 5 UMA; si gana el
    #     salario mínimo, todas las dobles.
    horas = Decimal(horas_extra)
    if horas > 0:
        por_hora = salario / Decimal(8)
        dobles = min(horas, Decimal(9))
        triples = horas - dobles
        importe = redondear(por_hora * 2 * dobles)
        if salario <= SALARIO_MINIMO:
            exento = importe
        else:
            exento = min(redondear(importe / 2), redondear(UMA_DIARIA * 5))
        renglones.append(_renglon("HORAS_EXTRA_DOBLES", "PERCEPCION", importe, exento,
                                  f"{dobles} h × ({salario} / 8) × 2 = {importe}; exento {exento}"))
        if triples > 0:
            importe = redondear(por_hora * 3 * triples)
            renglones.append(_renglon("HORAS_EXTRA_TRIPLES", "PERCEPCION", importe, Decimal(0),
                                      f"{triples} h × ({salario} / 8) × 3 = {importe}; pasan de 9: gravadas"))

    # 2c. Prestaciones que otorga su puesto. Las que piden asistencia se pierden con una falta.
    for p in prestaciones:
        if p["requiere_asistencia"] and faltas > 0:
            continue
        if p["forma_calculo"] == "MONTO_FIJO":
            importe = redondear(p["valor"])
            cuenta = f"monto fijo de {importe} a la semana"
        else:
            importe = redondear(sueldo * Decimal(p["valor"]) / 100)
            cuenta = f"{p['valor']} % del sueldo ({sueldo}) = {importe}"
        renglones.append(_renglon(p["clave_concepto"], "PERCEPCION", importe, Decimal(0),
                                  f"{p['nombre']}: {cuenta}"))

    # 3. ISR (art. 96 LISR). La tarifa es mensual: cada límite y cuota se multiplica por 7/30.4.
    gravado = sum((r["importe"] - r["exento"] for r in renglones), Decimal(0))
    isr, cuenta_isr = _isr_semanal(gravado)
    subsidio = _subsidio_semanal(gravado)
    isr_final = max(Decimal(0), isr - subsidio)        # desde 2024 el subsidio solo reduce el ISR
    if isr_final > 0:
        renglones.append(_renglon("ISR", "DEDUCCION", isr_final, Decimal(0),
                                  f"gravado {gravado}: {cuenta_isr}; menos subsidio {subsidio} = {isr_final}"))

    # 4. IMSS del trabajador. SBC = salario diario × factor de integración (aguinaldo de 15 días
    #    y prima vacacional del 25 % sobre los días de vacaciones de su antigüedad), tope 25 UMA.
    vacaciones = _dias_de_vacaciones(antiguedad_anios)
    factor = 1 + (Decimal(15) + Decimal(vacaciones) * Decimal("0.25")) / Decimal(365)
    sbc = min(redondear(salario * factor), redondear(UMA_DIARIA * 25))
    excedente = max(Decimal(0), sbc - UMA_DIARIA * 3)
    imss = redondear((sbc * IMSS_SOBRE_SBC + excedente * IMSS_EXCEDENTE_3_UMA) / 100 * dias)
    if imss > 0:
        renglones.append(_renglon("IMSS", "DEDUCCION", imss, Decimal(0),
                                  f"SBC {sbc} × {IMSS_SOBRE_SBC} %"
                                  + (f" + excedente {redondear(excedente)} × {IMSS_EXCEDENTE_3_UMA} %" if excedente else "")
                                  + f" × {dias} días = {imss}"))

    # 5. Cuota sindical
    if empleado["sindicalizado"]:
        cuota = redondear(sueldo * CUOTA_SINDICAL / 100)
        renglones.append(_renglon("CUOTA_SINDICAL", "DEDUCCION", cuota, Decimal(0),
                                  f"{CUOTA_SINDICAL} % del sueldo {sueldo} = {cuota}"))

    # 6. Descuentos fijos: se cobran mientras alcance; el neto nunca queda negativo.
    for d in descuentos:
        disponible = _neto(renglones)
        importe = min(redondear(d["monto_semanal"]), max(Decimal(0), disponible))
        if importe <= 0:
            continue
        nota = "" if importe == d["monto_semanal"] else f" (solo alcanzó {importe} de {d['monto_semanal']})"
        renglones.append(_renglon(d["tipo"], "DEDUCCION", importe, Decimal(0),
                                  f"descuento fijo de {d['monto_semanal']} a la semana{nota}"))

    return {"dias_pagados": dias, "salario_diario": salario, "sbc": sbc, "renglones": renglones}


def totales(pago):
    """(percepciones, deducciones, neto) de un pago ya calculado."""
    percepciones = sum((r["importe"] for r in pago["renglones"] if r["tipo"] == "PERCEPCION"), Decimal(0))
    deducciones = sum((r["importe"] for r in pago["renglones"] if r["tipo"] == "DEDUCCION"), Decimal(0))
    return percepciones, deducciones, percepciones - deducciones


# -----------------------------------------------------------------------------
# Piezas chicas del cálculo
# -----------------------------------------------------------------------------

def _renglon(clave, tipo, importe, exento, explicacion):
    return {"clave": clave, "tipo": tipo, "importe": redondear(importe), "exento": redondear(exento),
            "explicacion": explicacion}


def _neto(renglones):
    return sum((r["importe"] if r["tipo"] == "PERCEPCION" else -r["importe"] for r in renglones), Decimal(0))


def _isr_semanal(gravado):
    """ISR = cuota fija + (gravado - límite inferior) × % del renglón, con la tarifa llevada a 7 días."""
    if gravado <= 0:
        return Decimal(0), "sin ingreso gravado"
    proporcion = SIETE / DIAS_POR_MES
    for inferior, superior, cuota, tasa in TARIFA_ISR_MENSUAL:
        limite_inferior = redondear(inferior * proporcion)
        if superior is None or gravado <= redondear(superior * proporcion):
            cuota_semana = redondear(cuota * proporcion)
            isr = redondear(cuota_semana + (gravado - limite_inferior) * tasa / 100)
            return isr, f"{cuota_semana} + ({gravado} - {limite_inferior}) × {tasa} % = {isr}"
    raise ValueError("La tarifa del ISR no tiene renglón final")


def _subsidio_semanal(gravado):
    """15.02 % de la UMA mensual, llevado a 7 días, solo si el ingreso del mes no pasa del tope."""
    if gravado / SIETE * DIAS_POR_MES > SUBSIDIO_TOPE_INGRESO_MENSUAL:
        return Decimal(0)
    return redondear(UMA_MENSUAL * SUBSIDIO_PORCENTAJE_UMA / 100 / DIAS_POR_MES * SIETE)


def _dias_de_vacaciones(anios):
    """Art. 76 LFT: 12 días el 1.er año, +2 por año hasta 20 al 5.º; después +2 cada 5 años."""
    anios = max(1, anios)
    if anios <= 5:
        return 12 + 2 * (anios - 1)
    return 20 + 2 * ((anios - 1) // 5)
