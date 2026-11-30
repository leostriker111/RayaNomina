"""
Valores de ley que usa el cálculo de la nómina en 2026.

Por qué viven aquí y no en la base de datos
-------------------------------------------
Los publica el gobierno una vez al año (salario mínimo en diciembre, UMA en enero, tarifa
del ISR en el Anexo 8). Nadie los captura en una pantalla ni los cambia a media semana.
Guardarlos en tablas obligaba a 6 tablas más que solo se leían. Aquí están en un solo
lugar, cada uno con su fuente; cuando cambie el año se copia este archivo como
parametros_2027.py y se cambian los números.

Todo el dinero es Decimal (nunca float): con float, 0.1 + 0.2 da 0.30000000000000004.
"""
from datetime import date
from decimal import Decimal

ANIO = 2026

# Salario mínimo general (CONASAMI, DOF 09-12-2025). Zona general: Puebla no es frontera.
SALARIO_MINIMO = Decimal("315.04")

# Unidad de Medida y Actualización (INEGI). Cambia cada 1 de febrero: en enero de 2026
# todavía vale la de 2025.
UMA_2025 = {"diaria": Decimal("113.14"), "mensual": Decimal("3439.46")}      # DOF 10-01-2025
UMA_2026 = {"diaria": Decimal("117.31"), "mensual": Decimal("3566.22")}      # DOF 09-01-2026
CAMBIO_DE_UMA = date(2026, 2, 1)

# El SAT usa 30.4 días por mes para llevar la tarifa mensual a una semana (art. 96 LISR).
DIAS_POR_MES = Decimal("30.4")

# Tarifa MENSUAL del ISR, art. 96 LISR, Anexo 8 de la RMF 2026 (DOF 28-12-2025).
# (límite inferior, límite superior, cuota fija, % sobre el excedente del límite inferior)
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
    (Decimal("425642.00"), None,                 Decimal("133488.54"), Decimal("35.00")),   # None = "en adelante"
]

# Subsidio para el empleo (decreto DOF 31-12-2025): 15.02 % de la UMA mensual, solo si el
# ingreso del mes no pasa de 11,492.66. Desde mayo de 2024 solo REDUCE el ISR: si es mayor
# que el ISR, la diferencia ya no se le entrega al trabajador.
SUBSIDIO_PORCENTAJE_UMA = Decimal("15.02")
SUBSIDIO_TOPE_INGRESO_MENSUAL = Decimal("11492.66")

# Cuotas del IMSS que paga el TRABAJADOR (% del salario base de cotización, SBC).
IMSS_EXCEDENTE_3_UMA = Decimal("0.40")          # Enfermedad y maternidad, sobre lo que pase de 3 UMA (art. 106-II LSS)
IMSS_PRESTACIONES_DINERO = Decimal("0.25")      # Enfermedad y maternidad en dinero (art. 107 LSS)
IMSS_GASTOS_PENSIONADOS = Decimal("0.375")      # Gastos médicos de pensionados (art. 25 LSS)
IMSS_INVALIDEZ_VIDA = Decimal("0.625")          # Invalidez y vida (art. 147 LSS)
IMSS_CESANTIA_VEJEZ = Decimal("1.125")          # Cesantía en edad avanzada y vejez (art. 168-II LSS)
TOPE_SBC_EN_UMAS = 25                           # el SBC no puede pasar de 25 UMA (art. 28 LSS)

# Jornada y horas extra (LFT, reforma 2026)
HORAS_POR_JORNADA = Decimal("8")                # jornada diurna (art. 61 LFT)
HORAS_EXTRA_DOBLES_POR_SEMANA = Decimal("9")    # las primeras 9 a la semana se pagan dobles (art. 67)
                                                # las que pasen de 9 se pagan triples (art. 68)
TOPE_EXENTO_HORAS_EXTRA_EN_UMAS = 5             # exento: 50 % de las dobles, hasta 5 UMA por semana (art. 93-I LISR)

# Prestaciones de ley que se usan para integrar el salario (art. 27 LSS)
DIAS_DE_AGUINALDO = Decimal("15")               # art. 87 LFT
PRIMA_VACACIONAL = Decimal("25")                # % sobre los días de vacaciones (art. 80 LFT)

# Política de la empresa
CUOTA_SINDICAL = Decimal("1")                   # % del sueldo, solo a sindicalizados (art. 110-VI LFT)
TOPE_PRESTAMO = Decimal("30")                   # % del excedente del salario mínimo (art. 110-I LFT)
TOPE_FONACOT = Decimal("20")                    # % del salario (art. 110-VII LFT)


def uma(fecha):
    """La UMA que estaba vigente en esa fecha (la de 2025 hasta el 31 de enero de 2026)."""
    return UMA_2025 if fecha < CAMBIO_DE_UMA else UMA_2026


def dias_de_vacaciones(anios_cumplidos):
    """
    Art. 76 LFT (reforma "vacaciones dignas", 2023): 12 días al cumplir 1 año, 2 más por año
    hasta 20 días al 5.º año; desde el 6.º, 2 más por cada 5 años.
        1 -> 12, 2 -> 14, 3 -> 16, 4 -> 18, 5 -> 20, 6..10 -> 22, 11..15 -> 24, 16..20 -> 26
    Con menos de un año se usa la tabla del primer año (así lo pide el IMSS para el SBC).
    """
    anios = max(1, anios_cumplidos)
    if anios <= 5:
        return 12 + 2 * (anios - 1)
    return 20 + 2 * ((anios - 1) // 5)
