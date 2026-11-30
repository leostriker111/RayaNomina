"""
El cálculo de la nómina semanal.

Este archivo NO toca la base de datos ni la pantalla: recibe números y regresa números.
Por eso se puede probar con casos hechos a mano (pruebas/test_calculo.py) y por eso, si
la ley cambia, el cambio se hace aquí o en parametros_2026.py y en ningún otro lado.

El orden de un recibo (función calcular_recibo, al final del archivo):
    1. días pagados        (7 días menos ausencias)
    2. percepciones        (sueldo y horas extra, con su parte exenta)
    3. ISR                 (menos el subsidio para el empleo)
    4. IMSS del trabajador
    5. cuota sindical
    6. descuentos fijos    (INFONAVIT, FONACOT, préstamo), sin dejar el neto negativo

Cada renglón guarda en "detalle" la cuenta que se hizo, con los números, para que RH
pueda explicarle a cualquiera de dónde sale cada peso.
"""
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from raya import parametros_2026 as ley

CENTAVO = Decimal("0.01")
CIEN = Decimal("100")
SIETE = Decimal("7")


def redondear(cantidad):
    """A centavos, la mitad hacia arriba (2.345 -> 2.35), como lo hace el SAT."""
    return Decimal(cantidad).quantize(CENTAVO, rounding=ROUND_HALF_UP)


def por_ciento(cantidad, porcentaje):
    """por_ciento(1000, 10.88) -> 108.80. La ley escribe los porcentajes así."""
    return Decimal(cantidad) * Decimal(porcentaje) / CIEN


# =============================================================================
#  Lo que entra y lo que sale
# =============================================================================

@dataclass
class Trabajador:
    """Lo que el cálculo necesita saber de un empleado."""
    salario_diario: Decimal
    fecha_ingreso: date
    sindicalizado: bool = False


@dataclass
class Semana:
    """Las incidencias APROBADAS de la semana, ya sumadas."""
    fecha_inicio: date               # lunes de la semana
    faltas: Decimal = Decimal(0)     # días hábiles que no fue (0 a 6)
    incapacidad: Decimal = Decimal(0)  # días naturales de incapacidad del IMSS (0 a 7)
    horas_extra: Decimal = Decimal(0)
    dias_sin_contrato: Decimal = Decimal(0)   # días hábiles antes de su ingreso (si entró a media semana)


@dataclass
class Descuento:
    """Un descuento fijo activo. saldo = None si no tiene fin (INFONAVIT)."""
    id_descuento: int
    tipo: str                        # INFONAVIT, FONACOT o PRESTAMO
    monto_semanal: Decimal
    saldo: Decimal | None = None


@dataclass
class Renglon:
    """Un renglón del recibo (una fila de la tabla desglose)."""
    clave: str                       # clave del catálogo concepto
    tipo: str                        # PERCEPCION o DEDUCCION
    importe: Decimal
    exento: Decimal = Decimal(0)
    detalle: str = ""
    id_descuento: int | None = None


@dataclass
class Recibo:
    dias_pagados: Decimal
    salario_diario: Decimal
    sbc: Decimal
    renglones: list = field(default_factory=list)
    avisos: list = field(default_factory=list)

    def total(self, tipo):
        return sum((r.importe for r in self.renglones if r.tipo == tipo), Decimal(0))

    @property
    def percepciones(self):
        return self.total("PERCEPCION")

    @property
    def deducciones(self):
        return self.total("DEDUCCION")

    @property
    def neto(self):
        return self.percepciones - self.deducciones


# =============================================================================
#  1. Días pagados
# =============================================================================

def dias_pagados(semana):
    """
    Art. 69 y 72 LFT. Por 6 días de trabajo se pagan 7 (el séptimo es el descanso). Cada día
    que NO se trabajó se pierde junto con su parte proporcional del séptimo día: 7/6 de día
    (1.1667). Ejemplo: 1 falta -> 7 - 1.1667 = 5.8333 días.
    Lo mismo vale para la incapacidad (esos días los paga el IMSS, no el patrón) y para los días
    hábiles antes de que la persona ingresara. Una semana completa de incapacidad: 0 días.
    Nunca menos de 0.
    """
    no_trabajados = semana.faltas + semana.incapacidad + semana.dias_sin_contrato
    dias = SIETE - no_trabajados * SIETE / Decimal(6)
    if dias < 0:
        dias = Decimal(0)
    return dias.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


# =============================================================================
#  2. Percepciones
# =============================================================================

def horas_extra(trabajador, semana, uma_diaria):
    """
    Art. 67 y 68 LFT: las primeras 9 horas extra de la semana se pagan al doble; las que
    pasen de 9 se pagan al triple (y TODAS se pagan, aunque pasen del límite legal).
    Art. 93-I LISR: de las dobles queda libre de impuesto (exento) la mitad, sin pasar de
    5 UMA por semana; a quien gana el salario mínimo se le exentan completas. Las triples
    pagan impuesto completo.
    Regresa (renglones, avisos).
    """
    renglones, avisos = [], []
    horas = semana.horas_extra
    if horas <= 0:
        return renglones, avisos
    salario_hora = trabajador.salario_diario / ley.HORAS_POR_JORNADA
    dobles = min(horas, ley.HORAS_EXTRA_DOBLES_POR_SEMANA)
    triples = horas - dobles

    importe_dobles = redondear(salario_hora * 2 * dobles)
    if trabajador.salario_diario <= ley.SALARIO_MINIMO:
        exento = importe_dobles
        regla = "gana el salario mínimo: exento completo"
    else:
        exento = min(redondear(importe_dobles / 2), redondear(uma_diaria * ley.TOPE_EXENTO_HORAS_EXTRA_EN_UMAS))
        regla = f"exento 50 % hasta 5 UMA ({redondear(uma_diaria * 5)})"
    renglones.append(Renglon("HORAS_EXTRA_DOBLES", "PERCEPCION", importe_dobles, exento,
                             f"{dobles} h × ({trabajador.salario_diario} / 8) × 2 = {importe_dobles}; {regla}"))
    if triples > 0:
        importe_triples = redondear(salario_hora * 3 * triples)
        renglones.append(Renglon("HORAS_EXTRA_TRIPLES", "PERCEPCION", importe_triples, Decimal(0),
                                 f"{triples} h × ({trabajador.salario_diario} / 8) × 3 = {importe_triples}; "
                                 "pasan de 9 a la semana: pagan impuesto completo"))
        avisos.append(f"Trabajó {horas} horas extra: pasan del límite legal de 9 a la semana (art. 66 LFT). "
                      "Se pagan todas, pero hay que revisarlo con RH.")
    return renglones, avisos


# =============================================================================
#  3. ISR y subsidio para el empleo
# =============================================================================

def isr_de_la_semana(base_gravable):
    """
    Art. 96 LISR. La tarifa es MENSUAL; para una semana se "encoge": cada límite y cada
    cuota fija se multiplica por 7 / 30.4.
        ISR = cuota fija + (base - límite inferior) × % del renglón
    """
    if base_gravable <= 0:
        return Decimal(0), "sin ingreso gravado"
    proporcion = SIETE / ley.DIAS_POR_MES
    for inferior, superior, cuota, tasa in ley.TARIFA_ISR_MENSUAL:
        lim_inf = redondear(inferior * proporcion)
        lim_sup = None if superior is None else redondear(superior * proporcion)
        if lim_sup is None or base_gravable <= lim_sup:
            cuota_semana = redondear(cuota * proporcion)
            isr = redondear(cuota_semana + por_ciento(base_gravable - lim_inf, tasa))
            return isr, f"{cuota_semana} + ({base_gravable} - {lim_inf}) × {tasa}% = {isr}"
    raise ValueError("La tarifa del ISR no tiene renglón final")


def subsidio_de_la_semana(base_gravable, uma_mensual):
    """
    Decreto del subsidio para el empleo (DOF 31-12-2025): 15.02 % de la UMA mensual, solo si
    el ingreso gravado llevado a un mes (base / 7 × 30.4) no pasa de 11,492.66. Para una
    semana se proporciona a 7 días.
    """
    ingreso_del_mes = base_gravable / SIETE * ley.DIAS_POR_MES
    if ingreso_del_mes > ley.SUBSIDIO_TOPE_INGRESO_MENSUAL:
        return Decimal(0)
    mensual = por_ciento(uma_mensual, ley.SUBSIDIO_PORCENTAJE_UMA)
    return redondear(mensual / ley.DIAS_POR_MES * SIETE)


def isr(trabajador, recibo, uma_mensual):
    """
    ISR a retener = ISR de la tarifa - subsidio (el subsidio nunca lo vuelve negativo).
    Art. 96 LISR, segundo párrafo: a quien solo gana el salario mínimo no se le retiene.
    """
    base = sum((r.importe - r.exento for r in recibo.renglones if r.tipo == "PERCEPCION"), Decimal(0))
    minimo_de_la_semana = redondear(ley.SALARIO_MINIMO * recibo.dias_pagados)
    if trabajador.salario_diario <= ley.SALARIO_MINIMO and base <= minimo_de_la_semana:
        return Renglon("ISR", "DEDUCCION", Decimal(0), detalle="gana el salario mínimo: no se le retiene ISR")
    impuesto, cuenta = isr_de_la_semana(base)
    subsidio = min(subsidio_de_la_semana(base, uma_mensual), impuesto)
    return Renglon("ISR", "DEDUCCION", impuesto - subsidio,
                   detalle=f"base gravada {base}; tarifa: {cuenta}; menos subsidio {subsidio}")


# =============================================================================
#  4. IMSS del trabajador
# =============================================================================

def anios_cumplidos(fecha_ingreso, al_dia):
    anios = al_dia.year - fecha_ingreso.year
    if (al_dia.month, al_dia.day) < (fecha_ingreso.month, fecha_ingreso.day):
        anios -= 1
    return max(anios, 0)


def salario_base_de_cotizacion(trabajador, al_dia, uma_diaria):
    """
    Art. 27 y 28 LSS. El salario "integrado" reparte en cada día lo que el trabajador
    recibe aparte durante el año (aguinaldo y prima vacacional):
        factor = 1 + (15 días de aguinaldo + días de vacaciones × 25 %) / 365
        SBC = salario diario × factor, nunca menos del salario mínimo ni más de 25 UMA.
    Ejemplo, primer año: 1 + (15 + 12 × 0.25) / 365 = 1.0493
    Regresa (sbc, explicación).
    """
    vacaciones = ley.dias_de_vacaciones(anios_cumplidos(trabajador.fecha_ingreso, al_dia))
    prima = Decimal(vacaciones) * ley.PRIMA_VACACIONAL / CIEN
    factor = (1 + (ley.DIAS_DE_AGUINALDO + prima) / Decimal(365)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    sbc = redondear(trabajador.salario_diario * factor)
    explicacion = f"SBC = {trabajador.salario_diario} × {factor} = {sbc}"
    if sbc < ley.SALARIO_MINIMO:
        sbc = ley.SALARIO_MINIMO
        explicacion += f"; sube al salario mínimo {sbc}"
    tope = redondear(uma_diaria * ley.TOPE_SBC_EN_UMAS)
    if sbc > tope:
        sbc = tope
        explicacion += f"; baja al tope de 25 UMA {sbc}"
    return sbc, explicacion


def imss(trabajador, recibo, semana, uma_diaria, explicacion_sbc):
    """
    Cuotas del trabajador sobre el SBC, por días ENTEROS de cotización (como el SUA del IMSS):
      * enfermedad y maternidad (0.40 % de lo que el SBC pase de 3 UMA, 0.25 % y 0.375 %):
        todos los días asegurados; las faltas de menos de 8 días siguen cotizando (art. 31-I LSS);
      * invalidez y vida (0.625 %) y cesantía y vejez (1.125 %): solo los días trabajados.
    Los días de incapacidad no cotizan (art. 31-II LSS) ni los anteriores al ingreso.
    Art. 36 LSS: a quien gana el salario mínimo no se le descuenta; su parte la paga el patrón.
    """
    if trabajador.salario_diario <= ley.SALARIO_MINIMO:
        return Renglon("IMSS", "DEDUCCION", Decimal(0), detalle="gana el salario mínimo: su cuota la paga el patrón (art. 36 LSS)")
    dias_asegurado = max(SIETE - semana.incapacidad - semana.dias_sin_contrato, Decimal(0))
    dias_trabajados = max(dias_asegurado - semana.faltas, Decimal(0))
    sbc = recibo.sbc
    excedente = max(sbc - 3 * uma_diaria, Decimal(0))
    partes = [
        redondear(por_ciento(excedente * dias_asegurado, ley.IMSS_EXCEDENTE_3_UMA)),
        redondear(por_ciento(sbc * dias_asegurado, ley.IMSS_PRESTACIONES_DINERO)),
        redondear(por_ciento(sbc * dias_asegurado, ley.IMSS_GASTOS_PENSIONADOS)),
        redondear(por_ciento(sbc * dias_trabajados, ley.IMSS_INVALIDEZ_VIDA)),
        redondear(por_ciento(sbc * dias_trabajados, ley.IMSS_CESANTIA_VEJEZ)),
    ]
    total = sum(partes, Decimal(0))
    return Renglon("IMSS", "DEDUCCION", total,
                   detalle=f"{explicacion_sbc}; {dias_asegurado} días asegurados, {dias_trabajados} trabajados; "
                           f"excedente 3 UMA {partes[0]} + dinero {partes[1]} + pensionados {partes[2]} "
                           f"+ invalidez {partes[3]} + cesantía {partes[4]} = {total}")


# =============================================================================
#  5 y 6. Cuota sindical y descuentos fijos
# =============================================================================

def cuota_sindical(trabajador, recibo):
    """
    Art. 110-VI LFT: 1 % del sueldo, solo a quien es sindicalizado. Al salario mínimo no se le
    puede descontar (art. 97 LFT: la cuota sindical no está entre sus excepciones).
    """
    if not trabajador.sindicalizado or trabajador.salario_diario <= ley.SALARIO_MINIMO:
        return None
    sueldo = sum((r.importe for r in recibo.renglones if r.clave == "SUELDO"), Decimal(0))
    cuota = redondear(por_ciento(sueldo, ley.CUOTA_SINDICAL))
    if cuota <= 0:
        return None
    return Renglon("CUOTA_SINDICAL", "DEDUCCION", cuota, detalle=f"{ley.CUOTA_SINDICAL}% de sueldo {sueldo}")


def descuentos_fijos(trabajador, recibo, descuentos):
    """
    Se cobran en este orden: INFONAVIT, FONACOT, PRÉSTAMO. Cada uno:
      * no cobra más que su saldo (si tiene);
      * el préstamo no puede pasar del 30 % de lo que el salario excede al mínimo (art. 110-I LFT);
      * si ya no cabe en el neto, esa semana NO se cobra y se avisa (nunca neto negativo).
    Regresa (renglones, avisos).
    """
    renglones, avisos = [], []
    neto = recibo.neto
    orden = {"INFONAVIT": 1, "FONACOT": 2, "PRESTAMO": 3}
    for d in sorted(descuentos, key=lambda x: orden[x.tipo]):
        monto = d.monto_semanal
        nota = f"{d.monto_semanal} por semana"
        if d.saldo is not None:
            if d.saldo <= 0:
                continue
            if d.saldo < monto:
                monto = d.saldo
                nota += f"; solo falta {d.saldo}"
        if d.tipo == "FONACOT":
            sueldo = sum((r.importe for r in recibo.renglones if r.clave == "SUELDO"), Decimal(0))
            tope = redondear(por_ciento(sueldo, ley.TOPE_FONACOT))
            if monto > tope:
                monto = tope
                nota += f"; tope 20 % del sueldo = {tope}"
        if d.tipo == "PRESTAMO":
            excedente = max(trabajador.salario_diario - ley.SALARIO_MINIMO, Decimal(0)) * recibo.dias_pagados
            tope = redondear(por_ciento(excedente, ley.TOPE_PRESTAMO))
            if monto > tope:
                monto = tope
                nota += f"; tope 30 % del excedente del mínimo = {tope}"
            if monto <= 0:
                avisos.append("PRÉSTAMO: gana el salario mínimo, la ley no permite descontarle (art. 110-I LFT).")
                continue
        if monto > neto:
            avisos.append(f"{d.tipo}: no alcanza el neto ({neto}); esta semana no se cobra {monto}.")
            continue
        renglones.append(Renglon(d.tipo, "DEDUCCION", monto, detalle=nota, id_descuento=d.id_descuento))
        neto -= monto
    return renglones, avisos


# =============================================================================
#  El recibo completo
# =============================================================================

def calcular_recibo(trabajador, semana, descuentos=()):
    """Arma el recibo de una semana. Ver el orden al principio del archivo."""
    uma = ley.uma(semana.fecha_inicio)
    dias = dias_pagados(semana)
    sbc, explicacion_sbc = salario_base_de_cotizacion(trabajador, semana.fecha_inicio, uma["diaria"])
    recibo = Recibo(dias_pagados=dias, salario_diario=trabajador.salario_diario, sbc=sbc)

    # 2. Percepciones
    sueldo = redondear(trabajador.salario_diario * dias)
    cuenta = f"{trabajador.salario_diario} × {dias} días = {sueldo}"
    if semana.faltas or semana.incapacidad:
        cuenta += f" (7 - ({semana.faltas} falta(s) + {semana.incapacidad} de incapacidad) × 7/6)"
    if semana.dias_sin_contrato:
        cuenta += f" (ingresó a media semana: {semana.dias_sin_contrato} día(s) hábil(es) antes de su ingreso × 7/6)"
    recibo.renglones.append(Renglon("SUELDO", "PERCEPCION", sueldo, detalle=cuenta))
    extra, avisos = horas_extra(trabajador, semana, uma["diaria"])
    recibo.renglones.extend(extra)
    recibo.avisos.extend(avisos)

    # 3 y 4. ISR e IMSS (renglones en 0 no se guardan: el recibo no muestra ceros)
    for renglon in (isr(trabajador, recibo, uma["mensual"]), imss(trabajador, recibo, semana, uma["diaria"], explicacion_sbc)):
        if renglon.importe > 0:
            recibo.renglones.append(renglon)
        else:
            recibo.avisos.append(f"{renglon.clave}: {renglon.detalle}")

    # 5 y 6. Cuota sindical y descuentos
    cuota = cuota_sindical(trabajador, recibo)
    if cuota:
        recibo.renglones.append(cuota)
    fijos, avisos = descuentos_fijos(trabajador, recibo, descuentos)
    recibo.renglones.extend(fijos)
    recibo.avisos.extend(avisos)
    return recibo
