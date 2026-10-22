"""
Motor de cálculo de la nómina.

Este archivo NO toca la base de datos ni la pantalla: recibe datos, regresa
números. Así se puede probar con casos hechos a mano (pruebas/test_calculo.py)
y, si la ley cambia, el cambio se hace aquí o en la tabla de parámetros, nunca
en la pantalla.

Todo el dinero es Decimal y se redondea a centavos "mitad hacia arriba". Con
float, 0.1 + 0.2 da 0.30000000000000004: en un recibo eso es un centavo que no
cuadra con el SAT.

Cada función dice al principio QUÉ regla de negocio del SRS implementa (RN-xx)
y el artículo de ley de donde sale.
"""
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP

# Sube cada vez que cambia una regla del cálculo; se guarda en cada periodo calculado (RNF-11)
VERSION_DEL_MOTOR = "1.1.0"

CENTAVO = Decimal("0.01")
CIEN = Decimal("100")
DIAS_MES = Decimal("30.4")      # el SAT usa 30.4 días por mes para proporcionar tarifas


def redondear(cantidad):
    """A centavos, mitad hacia arriba (2.345 -> 2.35), como lo hace el SAT."""
    return Decimal(cantidad).quantize(CENTAVO, rounding=ROUND_HALF_UP)


def porcentaje(cantidad, tanto_por_ciento):
    """porcentaje(1000, 10.88) -> 108.80. La ley escribe los porcentajes así."""
    return Decimal(cantidad) * Decimal(tanto_por_ciento) / CIEN


# =============================================================================
#  Datos de entrada
# =============================================================================

@dataclass
class RenglonTarifa:
    limite_inferior: Decimal
    limite_superior: Decimal | None
    cuota_fija: Decimal
    porcentaje_excedente: Decimal


@dataclass
class RangoCesantia:
    hasta_veces: Decimal | None     # None = "en adelante"
    unidad: str                     # 'SM' o 'UMA'
    porcentaje_patron: Decimal


@dataclass
class Parametros:
    """Los valores del año (tablas parametro_anual, valor_uma, tarifa_isr, cuota_imss, cuota_cesantia)."""
    uma_diaria: Decimal
    uma_mensual: Decimal
    uma_anual: Decimal
    salario_minimo: Decimal                       # el de la zona de la empresa
    horas_extra_dobles_max: int
    horas_extra_triples_max: int
    subsidio_porcentaje_uma: Decimal
    subsidio_tope_ingreso: Decimal
    tope_sbc_en_umas: int
    tarifa_mensual: list                          # de RenglonTarifa
    cuotas_imss: dict                             # ramo -> (base, % patrón, % obrero)
    cesantia: list                                # de RangoCesantia
    prima_riesgo: Decimal                         # de la empresa
    tasa_isn: Decimal                             # de la empresa


@dataclass
class Politica:
    """Prestaciones que aplican a este trabajador (ya resuelto: empresa < puesto < empleado)."""
    dias_aguinaldo: Decimal = Decimal(15)
    prima_vacacional: Decimal = Decimal(25)       # %
    prima_dominical: Decimal = Decimal(25)        # %
    vales_despensa_mensual: Decimal = Decimal(0)
    fondo_ahorro: Decimal = Decimal(0)            # % que pone la empresa (y el mismo el trabajador)
    premio_puntualidad: Decimal = Decimal(0)      # %
    premio_asistencia: Decimal = Decimal(0)       # %
    comision: Decimal = Decimal(0)                # % sobre ventas
    cuota_sindical: Decimal = Decimal(0)          # % del sueldo, solo a sindicalizados


@dataclass
class Credito:
    tipo: str                 # INFONAVIT, FONACOT, PRESTAMO_EMPRESA, PENSION_ALIMENTICIA, DANO
    forma_descuento: str      # PORCENTAJE, CUOTA_FIJA, VECES_UMA
    valor: Decimal            # % o pesos por mes o veces UMA
    saldo: Decimal | None = None


@dataclass
class Incidencias:
    """Totales del periodo ya APROBADOS por RH."""
    faltas: Decimal = Decimal(0)
    incapacidad: Decimal = Decimal(0)
    permiso_sin_goce: Decimal = Decimal(0)
    retardos: int = 0
    horas_extra: Decimal = Decimal(0)        # horas en la semana (o promedio semanal en quincena)
    vacaciones: Decimal = Decimal(0)         # días
    domingos_trabajados: int = 0
    festivos_trabajados: int = 0
    ventas: Decimal = Decimal(0)             # pesos vendidos (para comisión)


@dataclass
class Trabajador:
    salario_diario: Decimal
    horas_jornada: Decimal                   # horas diarias del turno (8, 7 o 7.5)
    anios_servicio: int
    politica: Politica
    creditos: list = field(default_factory=list)
    acumulado_prima_vacacional_exenta: Decimal = Decimal(0)   # lo exento ya usado en el año
    sindicalizado: bool = False                               # contrato.sindicalizado


@dataclass
class Concepto:
    clave: str
    tipo: str                 # PERCEPCION, DEDUCCION, OTRO_PAGO, PATRONAL
    gravado: Decimal = Decimal(0)
    exento: Decimal = Decimal(0)
    cantidad: Decimal | None = None
    detalle: str = ""

    @property
    def importe(self):
        return self.gravado + self.exento


@dataclass
class Recibo:
    dias_pagados: Decimal
    salario_diario: Decimal
    sdi: Decimal
    sbc: Decimal
    conceptos: list = field(default_factory=list)
    avisos: list = field(default_factory=list)

    def total(self, tipo):
        return sum((c.importe for c in self.conceptos if c.tipo == tipo), Decimal(0))

    @property
    def neto(self):
        return self.total("PERCEPCION") + self.total("OTRO_PAGO") - self.total("DEDUCCION")


# =============================================================================
#  Prestaciones de ley
# =============================================================================

def dias_de_vacaciones(anios_cumplidos):
    """
    RN-06 · Art. 76 LFT (reforma 2022): 12 días al cumplir 1 año, +2 por año hasta 20
    (5.º año); desde el 6.º, +2 por cada 5 años.  1->12, 2->14, 5->20, 6..10->22, 11..15->24.
    Con menos de un año no hay vacaciones todavía (pero sí cuentan para el factor de
    integración del primer año, por eso quien llama usa max(1, años)).
    """
    if anios_cumplidos < 1:
        return 0
    if anios_cumplidos <= 5:
        return 12 + 2 * (anios_cumplidos - 1)
    bloques_de_cinco = (anios_cumplidos - 1) // 5
    return 20 + 2 * bloques_de_cinco


def factor_de_integracion(politica, anios_servicio):
    """
    RN-30 · Art. 27 LSS. El salario "integrado" reparte en cada día del año lo que el
    trabajador recibe aparte: aguinaldo y prima vacacional.
        factor = 1 + (días de aguinaldo + días de vacaciones × % prima) / 365
    Ejemplo de ley (15 días, 12 de vacaciones, 25 %): 1 + (15 + 3) / 365 = 1.0493
    """
    vacaciones = Decimal(dias_de_vacaciones(max(1, anios_servicio)))
    prima = vacaciones * politica.prima_vacacional / CIEN
    factor = 1 + (politica.dias_aguinaldo + prima) / Decimal(365)
    return factor.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def salario_base_de_cotizacion(salario_diario, politica, anios_servicio, parametros):
    """
    RN-30 · Arts. 27-28 LSS. SDI = salario diario × factor. El SBC es el SDI con piso
    de un salario mínimo y tope de 25 UMA. (Las percepciones variables del bimestre
    anterior se integran aparte; esta versión no las suma: ver supuestos del SRS.)
    Regresa (sdi, sbc).
    """
    sdi = redondear(salario_diario * factor_de_integracion(politica, anios_servicio))
    tope = parametros.uma_diaria * parametros.tope_sbc_en_umas
    sbc = sdi
    if sbc < parametros.salario_minimo:
        sbc = parametros.salario_minimo
    if sbc > tope:
        sbc = tope
    return sdi, redondear(sbc)


# =============================================================================
#  ISR y subsidio
# =============================================================================

def isr_segun_tarifa(base_gravable, dias, tarifa_mensual):
    """
    RN-10 · Art. 96 LISR. La tarifa del Anexo 8 es mensual; para una semana o una
    quincena se "encoge" en proporción: cada límite y cada cuota fija × días / 30.4.
        ISR = cuota fija + (base - límite inferior) × % del renglón
    """
    if base_gravable <= 0:
        return Decimal(0)
    proporcion = Decimal(dias) / DIAS_MES
    for renglon in tarifa_mensual:
        limite_inferior = redondear(renglon.limite_inferior * proporcion)
        limite_superior = None
        if renglon.limite_superior is not None:
            limite_superior = redondear(renglon.limite_superior * proporcion)
        if limite_superior is None or base_gravable <= limite_superior:
            cuota_fija = redondear(renglon.cuota_fija * proporcion)
            excedente = base_gravable - limite_inferior
            return redondear(cuota_fija + porcentaje(excedente, renglon.porcentaje_excedente))
    raise ValueError("La tarifa no tiene renglón final (límite superior vacío)")


def subsidio_para_el_empleo(base_gravable, dias, parametros):
    """
    RN-11 · Decreto DOF 31-12-2025. Subsidio mensual = 15.02 % de la UMA mensual
    (535.65), solo si el ingreso gravado, llevado a un mes, no pasa de 11,492.66.
    Se proporciona a los días del periodo. Desde mayo de 2024 el subsidio solo
    reduce el ISR: si es mayor, la diferencia NO se entrega al trabajador.
    """
    ingreso_mensual = base_gravable / Decimal(dias) * DIAS_MES
    if ingreso_mensual > parametros.subsidio_tope_ingreso:
        return Decimal(0)
    subsidio_mensual = porcentaje(parametros.uma_mensual, parametros.subsidio_porcentaje_uma)
    return redondear(subsidio_mensual / DIAS_MES * Decimal(dias))


# =============================================================================
#  Horas extra y exenciones
# =============================================================================

def separar_horas_extra(horas_en_la_semana, parametros):
    """
    RN-14 · Arts. 66 y 68 LFT (reforma 2026). Las primeras N horas de la semana se
    pagan dobles (9 en 2026); las que pasan de ahí, hasta 4 más, triples.
    Regresa (horas_dobles, horas_triples, horas_rechazadas).
    """
    limite_dobles = Decimal(parametros.horas_extra_dobles_max)
    limite_triples = Decimal(parametros.horas_extra_triples_max)
    dobles = min(horas_en_la_semana, limite_dobles)
    triples = min(horas_en_la_semana - dobles, limite_triples)
    rechazadas = horas_en_la_semana - dobles - triples
    return dobles, triples, rechazadas


def exencion_tiempo_extra(importe, gana_el_minimo, semanas, parametros):
    """
    RN-20 · Art. 93-I LISR. Quien gana el salario mínimo: todo exento. Los demás:
    50 % exento, sin pasar de 5 UMA por semana. Regresa (exento, gravado).
    """
    if gana_el_minimo:
        return importe, Decimal(0)
    tope = parametros.uma_diaria * 5 * Decimal(semanas)
    exento = min(redondear(importe / 2), redondear(tope))
    return exento, importe - exento


def exencion_con_tope(importe, tope):
    """Para conceptos exentos "hasta X": regresa (exento, gravado)."""
    exento = min(importe, redondear(tope))
    return exento, importe - exento


# =============================================================================
#  IMSS
# =============================================================================

def porcentaje_cesantia_patron(sbc, parametros):
    """
    RN-31 · Art. 168-II LSS y tabla del 2.º transitorio (DOF 16-12-2020). El patrón
    paga más cesantía y vejez mientras más alto es el salario. Primer renglón: hasta
    1 salario mínimo; los demás, en veces la UMA (1.50, 2.00 ... 4.01 en adelante).
    """
    veces_uma = (sbc / parametros.uma_diaria).quantize(CENTAVO, rounding=ROUND_HALF_UP)
    for rango in parametros.cesantia:
        if rango.unidad == "SM":
            if sbc <= parametros.salario_minimo:
                return rango.porcentaje_patron
            continue
        if rango.hasta_veces is None or veces_uma <= rango.hasta_veces:
            return rango.porcentaje_patron
    raise ValueError("La tabla de cesantía no tiene renglón final")


def cuotas_imss(sbc, dias, gana_el_minimo, parametros):
    """
    RN-31 · LSS. Regresa (obrero, patron, detalle). Cada ramo se calcula sobre su base:
      - cuota fija de enfermedad y maternidad: sobre la UMA (no sobre el salario);
      - excedente: solo sobre lo que el SBC pase de 3 UMA;
      - los demás ramos: sobre el SBC.
    Art. 36 LSS: a quien gana el salario mínimo no se le descuenta nada; su parte
    la paga el patrón.
    """
    dias = Decimal(dias)
    excedente_3uma = max(sbc - 3 * parametros.uma_diaria, Decimal(0))
    obrero, patron, detalle = Decimal(0), Decimal(0), []
    for ramo, (base, pct_patron, pct_obrero) in parametros.cuotas_imss.items():
        if ramo == "INFONAVIT":
            continue                        # no es IMSS: se calcula aparte
        if base == "UMA":
            base_diaria = parametros.uma_diaria
        elif base == "EXCEDENTE_3UMA":
            base_diaria = excedente_3uma
        else:
            base_diaria = sbc
        parte_patron = redondear(porcentaje(base_diaria * dias, pct_patron))
        parte_obrero = redondear(porcentaje(base_diaria * dias, pct_obrero))
        if gana_el_minimo:
            parte_patron += parte_obrero
            parte_obrero = Decimal(0)
        patron += parte_patron
        obrero += parte_obrero
        detalle.append(f"{ramo}: patrón {parte_patron} / obrero {parte_obrero}")
    riesgo = redondear(porcentaje(sbc * dias, parametros.prima_riesgo))
    pct_cesantia = porcentaje_cesantia_patron(sbc, parametros)
    cesantia = redondear(porcentaje(sbc * dias, pct_cesantia))
    patron += riesgo + cesantia
    detalle.append(f"RIESGO_TRABAJO {parametros.prima_riesgo}%: {riesgo}")
    detalle.append(f"CESANTIA_VEJEZ_PATRON {pct_cesantia}%: {cesantia}")
    return obrero, patron, detalle


# =============================================================================
#  El recibo completo
# =============================================================================

def calcular_recibo(trabajador, dias_periodo, incidencias, parametros):
    """
    Arma el recibo de un trabajador para un periodo ordinario. Orden:
      1. días pagados   2. percepciones con su parte exenta y gravada
      3. ISR y subsidio  4. IMSS  5. deducciones por prelación (sin neto negativo)
      6. costo patronal
    Cada concepto guarda en 'detalle' la cuenta hecha, para que RH pueda explicarla.
    """
    sd = trabajador.salario_diario
    dias_periodo = Decimal(dias_periodo)
    semanas = dias_periodo / 7
    gana_el_minimo = sd <= parametros.salario_minimo
    ausencias = incidencias.faltas + incidencias.incapacidad + incidencias.permiso_sin_goce
    dias_pagados = max(dias_periodo - ausencias, Decimal(0))
    sdi, sbc = salario_base_de_cotizacion(sd, trabajador.politica, trabajador.anios_servicio, parametros)
    recibo = Recibo(dias_pagados=dias_pagados, salario_diario=sd, sdi=sdi, sbc=sbc)

    _percepciones(recibo, trabajador, dias_periodo, incidencias, semanas, gana_el_minimo, parametros)
    _isr_y_subsidio(recibo, dias_periodo, gana_el_minimo, parametros)
    obrero, patron, detalle_imss = cuotas_imss(sbc, dias_pagados, gana_el_minimo, parametros)
    ramos_del_trabajador = [linea for linea in detalle_imss if "obrero 0.00" not in linea and "obrero" in linea]
    recibo.conceptos.append(Concepto("IMSS", "DEDUCCION", gravado=obrero,
                                     detalle=f"SBC {sbc} × {dias_pagados} días; " + "; ".join(ramos_del_trabajador)))
    _deducciones_por_prelacion(recibo, trabajador, dias_periodo, parametros)
    _costo_patronal(recibo, sbc, dias_pagados, patron, parametros)
    return recibo


def _percepciones(recibo, trabajador, dias_periodo, inc, semanas, gana_el_minimo, parametros):
    sd = trabajador.salario_diario
    politica = trabajador.politica
    agregar = recibo.conceptos.append

    dias_sueldo = recibo.dias_pagados - inc.vacaciones
    sueldo = redondear(sd * dias_sueldo)
    agregar(Concepto("SUELDO", "PERCEPCION", gravado=sueldo, cantidad=dias_sueldo,
                     detalle=f"{sd} × {dias_sueldo} días"))

    if inc.vacaciones > 0:
        vacaciones = redondear(sd * inc.vacaciones)
        agregar(Concepto("VACACIONES", "PERCEPCION", gravado=vacaciones, cantidad=inc.vacaciones,
                         detalle=f"{sd} × {inc.vacaciones} días de vacaciones"))
        prima = redondear(porcentaje(sd * inc.vacaciones, politica.prima_vacacional))
        tope_anual = parametros.uma_diaria * 15 - trabajador.acumulado_prima_vacacional_exenta
        exento, gravado = exencion_con_tope(prima, max(tope_anual, Decimal(0)))
        agregar(Concepto("PRIMA_VACACIONAL", "PERCEPCION", gravado=gravado, exento=exento,
                         detalle=f"{sd} × {inc.vacaciones} × {politica.prima_vacacional}%; exento hasta 15 UMA al año"))

    if inc.horas_extra > 0:
        _horas_extra(recibo, trabajador, inc, semanas, gana_el_minimo, parametros)

    if inc.domingos_trabajados > 0:
        prima = redondear(porcentaje(sd * inc.domingos_trabajados, politica.prima_dominical))
        exento, gravado = exencion_con_tope(prima, parametros.uma_diaria * inc.domingos_trabajados)
        agregar(Concepto("PRIMA_DOMINICAL", "PERCEPCION", gravado=gravado, exento=exento,
                         cantidad=Decimal(inc.domingos_trabajados),
                         detalle=f"{sd} × {inc.domingos_trabajados} × {politica.prima_dominical}%; exento 1 UMA por domingo"))

    if inc.festivos_trabajados > 0:
        doble = redondear(sd * 2 * inc.festivos_trabajados)
        exento, gravado = exencion_tiempo_extra(doble, gana_el_minimo, semanas, parametros)
        agregar(Concepto("FESTIVO_TRABAJADO", "PERCEPCION", gravado=gravado, exento=exento,
                         cantidad=Decimal(inc.festivos_trabajados),
                         detalle=f"{sd} × 2 × {inc.festivos_trabajados} (art. 75 LFT)"))

    if politica.premio_puntualidad > 0 and inc.retardos == 0:
        agregar(Concepto("PREMIO_PUNTUALIDAD", "PERCEPCION", gravado=redondear(porcentaje(sueldo, politica.premio_puntualidad)),
                         detalle=f"{politica.premio_puntualidad}% de {sueldo}: sin retardos"))
    if politica.premio_asistencia > 0 and inc.faltas == 0:
        agregar(Concepto("PREMIO_ASISTENCIA", "PERCEPCION", gravado=redondear(porcentaje(sueldo, politica.premio_asistencia)),
                         detalle=f"{politica.premio_asistencia}% de {sueldo}: sin faltas"))

    if politica.vales_despensa_mensual > 0:
        vales = redondear(politica.vales_despensa_mensual / DIAS_MES * dias_periodo)
        _prevision_social(recibo, "VALES_DESPENSA", vales, sd, politica, parametros,
                          f"{politica.vales_despensa_mensual} mensuales / 30.4 × {dias_periodo}")
    if politica.fondo_ahorro > 0:
        aportacion = redondear(porcentaje(sueldo, politica.fondo_ahorro))
        _prevision_social(recibo, "FONDO_AHORRO_EMPRESA", aportacion, sd, politica, parametros,
                          f"{politica.fondo_ahorro}% de {sueldo}")
    if politica.comision > 0 and inc.ventas > 0:
        agregar(Concepto("COMISIONES", "PERCEPCION", gravado=redondear(porcentaje(inc.ventas, politica.comision)),
                         detalle=f"{politica.comision}% de ventas por {inc.ventas}"))


def _horas_extra(recibo, trabajador, inc, semanas, gana_el_minimo, parametros):
    """RN-14 y RN-20: dobles y triples, y su exención combinada."""
    sd = trabajador.salario_diario
    salario_hora = sd / trabajador.horas_jornada
    horas_semana = inc.horas_extra / semanas
    dobles, triples, rechazadas = separar_horas_extra(horas_semana, parametros)
    dobles, triples = dobles * semanas, triples * semanas
    if rechazadas > 0:
        recibo.avisos.append(f"{rechazadas * semanas} horas extra exceden el máximo legal y no se pagaron: revisar con RH")
    importe_dobles = redondear(salario_hora * 2 * dobles)
    importe_triples = redondear(salario_hora * 3 * triples)
    # La exención del art. 93-I es solo para las horas DENTRO del límite legal (las dobles)
    exento, gravado = exencion_tiempo_extra(importe_dobles, gana_el_minimo, semanas, parametros)
    recibo.conceptos.append(Concepto("HORAS_EXTRA_DOBLES", "PERCEPCION", gravado=gravado, exento=exento,
                                     cantidad=dobles,
                                     detalle=f"{dobles} h × ({sd} / {trabajador.horas_jornada} h) × 2"))
    if triples > 0:
        recibo.conceptos.append(Concepto("HORAS_EXTRA_TRIPLES", "PERCEPCION", gravado=importe_triples,
                                         cantidad=triples,
                                         detalle=f"{triples} h × ({sd} / {trabajador.horas_jornada} h) × 3; gravadas al 100 %"))


def _prevision_social(recibo, clave, importe, sd, politica, parametros, detalle):
    """
    RN-24 · Art. 93 penúltimo párrafo LISR. La previsión social es exenta, salvo que
    sueldo + previsión social del año pasen de 7 UMA anuales: entonces lo exento se
    limita a 1 UMA anual (aquí, proporcionado al periodo).
    """
    sueldo_anual = sd * 365
    vales_anuales = politica.vales_despensa_mensual * 12
    fondo_anual = porcentaje(sueldo_anual, politica.fondo_ahorro)
    prevision_anual = vales_anuales + fondo_anual

    if sueldo_anual + prevision_anual <= parametros.uma_anual * 7:
        exento, gravado = importe, Decimal(0)
    else:
        # El tope de 1 UMA anual es para TODA la previsión social junta: a cada
        # concepto le toca la parte proporcional a lo que pesa dentro del total.
        if clave == "VALES_DESPENSA":
            peso_del_concepto = vales_anuales / prevision_anual
        else:
            peso_del_concepto = fondo_anual / prevision_anual
        tope_del_periodo = parametros.uma_anual / 365 * recibo.dias_pagados * peso_del_concepto
        exento, gravado = exencion_con_tope(importe, tope_del_periodo)
        detalle += "; previsión social limitada a 1 UMA anual (sueldo + PS > 7 UMA anuales)"
    recibo.conceptos.append(Concepto(clave, "PERCEPCION", gravado=gravado, exento=exento, detalle=detalle))


def _isr_y_subsidio(recibo, dias_periodo, gana_el_minimo, parametros):
    base = sum((c.gravado for c in recibo.conceptos if c.tipo == "PERCEPCION"), Decimal(0))
    if gana_el_minimo and base <= redondear(parametros.salario_minimo * dias_periodo):
        recibo.conceptos.append(Concepto("ISR", "DEDUCCION", detalle="Solo percibe el salario mínimo: no se retiene (art. 96 LISR)"))
        return
    isr = isr_segun_tarifa(base, dias_periodo, parametros.tarifa_mensual)
    subsidio = subsidio_para_el_empleo(base, dias_periodo, parametros)
    subsidio_aplicado = min(subsidio, isr)
    recibo.conceptos.append(Concepto("ISR", "DEDUCCION", gravado=isr - subsidio_aplicado,
                                     detalle=f"Tarifa art. 96 sobre base gravada {base} ({dias_periodo} días): {isr}; menos subsidio {subsidio_aplicado}"))
    if subsidio_aplicado > 0:
        # El subsidio se reporta como "otro pago" informativo; su importe en efectivo es 0
        recibo.conceptos.append(Concepto("SUBSIDIO_EMPLEO", "OTRO_PAGO", cantidad=subsidio_aplicado,
                                         detalle=f"Subsidio causado {subsidio}; aplicado contra ISR {subsidio_aplicado}"))


def _monto_credito(credito, recibo, dias_periodo, parametros):
    """Cuánto toca descontar este periodo según la forma de descuento del crédito."""
    if credito.forma_descuento == "PORCENTAJE":
        if credito.tipo == "INFONAVIT":
            base = recibo.sbc * recibo.dias_pagados            # INFONAVIT descuenta % del SBC
        else:
            base = recibo.total("PERCEPCION") - _ya_descontado(recibo, "ISR", "IMSS")
        return redondear(porcentaje(base, credito.valor))
    if credito.forma_descuento == "VECES_UMA":
        # Créditos INFONAVIT "en veces salario": factor × valor DIARIO = descuento del MES.
        # (INFONAVIT usa su propia Unidad Mixta, UMI; aquí se aproxima con la UMA.)
        descuento_mensual = credito.valor * parametros.uma_diaria
        return redondear(descuento_mensual / DIAS_MES * Decimal(dias_periodo))
    return redondear(credito.valor / DIAS_MES * Decimal(dias_periodo))     # cuota fija mensual


def _ya_descontado(recibo, *claves):
    return sum((c.importe for c in recibo.conceptos if c.clave in claves), Decimal(0))


def _deducciones_por_prelacion(recibo, trabajador, dias_periodo, parametros):
    """
    RN-15 y RN-16. Se cobra en orden; si ya no alcanza, el descuento se DIFIERE (se
    avisa) en vez de dejar el neto negativo. La pensión alimenticia nunca se difiere:
    va antes que todos los créditos.
    """
    orden = ["PENSION_ALIMENTICIA", "INFONAVIT", "FONACOT", "CUOTA_SINDICAL", "PRESTAMO_EMPRESA", "DANO"]
    excedente_minimo = max(recibo.salario_diario - parametros.salario_minimo, Decimal(0)) * recibo.dias_pagados
    tope_art_110 = redondear(porcentaje(excedente_minimo, 30))                      # fr. I: préstamos y daños
    usado_art_110 = Decimal(0)
    for tipo in orden:
        if tipo == "CUOTA_SINDICAL":
            _cuota_sindical(recibo, trabajador)
            continue
        for credito in [c for c in trabajador.creditos if c.tipo == tipo]:
            monto = _monto_credito(credito, recibo, dias_periodo, parametros)
            if credito.saldo is not None:
                monto = min(monto, credito.saldo)
            if tipo == "FONACOT":
                monto = min(monto, redondear(porcentaje(recibo.salario_diario * recibo.dias_pagados, 20)))
            if tipo in ("PRESTAMO_EMPRESA", "DANO"):
                monto = min(monto, tope_art_110 - usado_art_110)
                usado_art_110 += monto
            if monto > recibo.neto and tipo != "PENSION_ALIMENTICIA":
                recibo.avisos.append(f"{tipo}: no alcanza el neto ({recibo.neto}); se difiere {monto}")
                continue
            if monto > 0:
                recibo.conceptos.append(Concepto(tipo, "DEDUCCION", gravado=monto,
                                                 detalle=f"{credito.forma_descuento} {credito.valor}"))
    politica = trabajador.politica
    if politica.fondo_ahorro > 0:
        sueldo = _ya_descontado(recibo, "SUELDO")
        fondo = redondear(porcentaje(sueldo, politica.fondo_ahorro * 2))
        if fondo <= recibo.neto:
            recibo.conceptos.append(Concepto("FONDO_AHORRO", "DEDUCCION", gravado=fondo,
                                             detalle=f"{politica.fondo_ahorro}% trabajador + {politica.fondo_ahorro}% empresa sobre {sueldo}"))


def _cuota_sindical(recibo, trabajador):
    """
    Art. 110 fr. VI LFT: la cuota sindical ordinaria se descuenta solo al trabajador
    SINDICALIZADO (lo dice su contrato) y solo si el sindicato la fijó en sus estatutos;
    aquí es un % del sueldo del periodo. Como cualquier descuento que no es pensión,
    si no alcanza el neto se difiere y se avisa.
    """
    porcentaje_cuota = trabajador.politica.cuota_sindical
    if not trabajador.sindicalizado or porcentaje_cuota <= 0:
        return
    sueldo = _ya_descontado(recibo, "SUELDO")
    cuota = redondear(porcentaje(sueldo, porcentaje_cuota))
    if cuota > recibo.neto:
        recibo.avisos.append(f"CUOTA_SINDICAL: no alcanza el neto ({recibo.neto}); se difiere {cuota}")
        return
    if cuota > 0:
        recibo.conceptos.append(Concepto("CUOTA_SINDICAL", "DEDUCCION", gravado=cuota,
                                         detalle=f"{porcentaje_cuota}% de sueldo {sueldo} (art. 110-VI LFT)"))


def _costo_patronal(recibo, sbc, dias_pagados, imss_patron, parametros):
    """RN-31 y RN-32: lo que la empresa paga además del recibo (no se le descuenta al trabajador)."""
    infonavit = redondear(porcentaje(sbc * dias_pagados, parametros.cuotas_imss["INFONAVIT"][1]))
    isn = redondear(porcentaje(recibo.total("PERCEPCION"), parametros.tasa_isn))
    recibo.conceptos.append(Concepto("IMSS_PATRONAL", "PATRONAL", gravado=imss_patron,
                                     detalle="Todos los ramos IMSS + riesgo de trabajo + cesantía y vejez patronal"))
    recibo.conceptos.append(Concepto("INFONAVIT_PATRONAL", "PATRONAL", gravado=infonavit,
                                     detalle=f"5% de SBC {sbc} × {dias_pagados}"))
    recibo.conceptos.append(Concepto("ISN", "PATRONAL", gravado=isn,
                                     detalle=f"{parametros.tasa_isn}% de percepciones {recibo.total('PERCEPCION')}"))


# =============================================================================
#  Nóminas extraordinarias: aguinaldo y participación de utilidades (RF-CAL-02, RF-CAL-12)
# =============================================================================

DIAS_DEL_ANIO = Decimal(365)
MESES_TOPE_PTU = 3                      # art. 127-VIII LFT: máximo 3 meses de salario


def isr_de_un_pago_extraordinario(gravado, salario_diario, parametros):
    """
    RN-10 aplicado a un pago que no es del periodo (aguinaldo, PTU). Procedimiento general
    del art. 96 LISR: se calcula el ISR del mes con el sueldo ordinario SIN el pago y CON el
    pago; la diferencia es lo que le toca al pago. (El art. 174 del Reglamento permite otro
    procedimiento opcional; se usa el general porque es el que cualquier contador reproduce.)
    """
    if gravado <= 0:
        return Decimal(0), "Todo exento: no hay ISR"
    mensual = redondear(salario_diario * DIAS_MES)
    sin_el_pago = isr_segun_tarifa(mensual, DIAS_MES, parametros.tarifa_mensual)
    con_el_pago = isr_segun_tarifa(mensual + gravado, DIAS_MES, parametros.tarifa_mensual)
    isr = max(con_el_pago - sin_el_pago, Decimal(0))
    return isr, (f"ISR del mes con el pago ({mensual} + {gravado}) = {con_el_pago} menos ISR del mes sin él "
                 f"({mensual}) = {sin_el_pago}; art. 96 LISR")


def _recibo_extraordinario(trabajador, dias, clave, importe, tope_exento, detalle, parametros, causa_isn=True):
    """Arma el recibo de un pago extraordinario: percepción, ISR, pensión alimenticia e ISN."""
    sd = trabajador.salario_diario
    sdi, sbc = salario_base_de_cotizacion(sd, trabajador.politica, trabajador.anios_servicio, parametros)
    recibo = Recibo(dias_pagados=dias, salario_diario=sd, sdi=sdi, sbc=sbc)
    exento, gravado = exencion_con_tope(importe, tope_exento)
    recibo.conceptos.append(Concepto(clave, "PERCEPCION", gravado=gravado, exento=exento, cantidad=dias,
                                     detalle=detalle))
    isr, detalle_isr = isr_de_un_pago_extraordinario(gravado, sd, parametros)
    recibo.conceptos.append(Concepto("ISR", "DEDUCCION", gravado=isr, detalle=detalle_isr))
    # La pensión alimenticia ordenada por un juez como porcentaje alcanza también a estos pagos
    for credito in trabajador.creditos:
        if credito.tipo == "PENSION_ALIMENTICIA" and credito.forma_descuento == "PORCENTAJE":
            base = importe - isr
            recibo.conceptos.append(Concepto("PENSION_ALIMENTICIA", "DEDUCCION",
                                             gravado=redondear(porcentaje(base, credito.valor)),
                                             detalle=f"{credito.valor}% de {base} (neto del pago)"))
    if causa_isn:
        recibo.conceptos.append(Concepto("ISN", "PATRONAL", gravado=redondear(porcentaje(importe, parametros.tasa_isn)),
                                         detalle=f"{parametros.tasa_isn}% de {importe}"))
    return recibo


def calcular_aguinaldo(trabajador, dias_trabajados_en_el_anio, parametros):
    """
    RN-05 y RN-21. Aguinaldo = salario diario × días de aguinaldo de su política × la parte
    del año que trabajó (art. 87 LFT: proporcional si no completó el año). Exento hasta
    30 UMA (art. 93-XIV LISR). No genera cuotas IMSS: ya está dentro del SDI de todo el año.
    """
    dias = Decimal(min(dias_trabajados_en_el_anio, 365))
    dias_aguinaldo = trabajador.politica.dias_aguinaldo
    importe = redondear(trabajador.salario_diario * dias_aguinaldo * dias / DIAS_DEL_ANIO)
    detalle = (f"{trabajador.salario_diario} × {dias_aguinaldo} días × {dias}/365 días trabajados (art. 87 LFT); "
               "exento hasta 30 UMA")
    return _recibo_extraordinario(trabajador, dias, "AGUINALDO", importe, parametros.uma_diaria * 30, detalle,
                                  parametros)


def repartir_ptu(monto_total, participantes):
    """
    RN-26 · art. 123 LFT. El monto a repartir se divide en DOS mitades iguales:
      * una se reparte en proporción a los DÍAS trabajados en el año;
      * la otra en proporción a los SALARIOS devengados en el año.
    Tope (art. 127-VIII): tres meses de salario del trabajador. Lo que excede el tope no se
    reparte a los demás.
    participantes: {clave: (dias_trabajados, salario_diario)}  ->  {clave: (importe, detalle)}
    """
    mitad = Decimal(monto_total) / 2
    total_dias = sum((Decimal(dias) for dias, _ in participantes.values()), Decimal(0))
    total_salarios = sum((Decimal(dias) * sd for dias, sd in participantes.values()), Decimal(0))
    resultado = {}
    for clave, (dias, sd) in participantes.items():
        por_dias = mitad * Decimal(dias) / total_dias
        por_salario = mitad * Decimal(dias) * sd / total_salarios
        importe = redondear(por_dias + por_salario)
        tope = redondear(sd * DIAS_MES * MESES_TOPE_PTU)
        detalle = f"por días {redondear(por_dias)} + por salario {redondear(por_salario)}"
        if importe > tope:
            detalle += f"; topado a 3 meses de salario ({tope}, art. 127-VIII LFT)"
            importe = tope
        resultado[clave] = (importe, detalle)
    return resultado


def calcular_ptu(trabajador, importe, dias_trabajados, detalle, parametros):
    """
    RN-22. PTU exenta hasta 15 UMA (art. 93-XIV LISR). No integra salario para el IMSS
    (art. 27-IV LSS) ni causa el impuesto sobre nómina en Puebla (la Ley de Hacienda del
    Estado la excluye de la base, como la mayoría de los estados).
    """
    return _recibo_extraordinario(trabajador, Decimal(dias_trabajados), "PTU", importe, parametros.uma_diaria * 15,
                                  detalle + "; exenta hasta 15 UMA", parametros, causa_isn=False)
