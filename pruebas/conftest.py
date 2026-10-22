"""
Preparación común de las pruebas: deja importar el paquete raya y arma los
parámetros legales de 2026 (los mismos de bd/04_parametros_2026.sql), para que
las pruebas del motor no necesiten base de datos.

    python -m pytest pruebas -q
"""
import sys
from decimal import Decimal as D
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

from raya.calculo import Parametros, RenglonTarifa, RangoCesantia, Politica  # noqa: E402

TARIFA_2026 = [
    (D("0.01"), D("844.59"), D("0.00"), D("1.92")),
    (D("844.60"), D("7168.51"), D("16.22"), D("6.40")),
    (D("7168.52"), D("12598.02"), D("420.95"), D("10.88")),
    (D("12598.03"), D("14644.64"), D("1011.68"), D("16.00")),
    (D("14644.65"), D("17533.64"), D("1339.14"), D("17.92")),
    (D("17533.65"), D("35362.83"), D("1856.84"), D("21.36")),
    (D("35362.84"), D("55736.68"), D("5665.16"), D("23.52")),
    (D("55736.69"), D("106410.50"), D("10457.09"), D("30.00")),
    (D("106410.51"), D("141880.66"), D("25659.23"), D("32.00")),
    (D("141880.67"), D("425641.99"), D("37009.69"), D("34.00")),
    (D("425642.00"), None, D("133488.54"), D("35.00")),
]


@pytest.fixture
def parametros_2026():
    return Parametros(
        uma_diaria=D("117.31"), uma_mensual=D("3566.22"), uma_anual=D("42794.64"),
        salario_minimo=D("315.04"),
        horas_extra_dobles_max=9, horas_extra_triples_max=4,
        subsidio_porcentaje_uma=D("15.02"), subsidio_tope_ingreso=D("11492.66"),
        tope_sbc_en_umas=25,
        tarifa_mensual=[RenglonTarifa(*r) for r in TARIFA_2026],
        cuotas_imss={
            "EYM_CUOTA_FIJA": ("UMA", D("20.40"), D("0")),
            "EYM_EXCEDENTE": ("EXCEDENTE_3UMA", D("1.10"), D("0.40")),
            "EYM_PRESTACIONES_DINERO": ("SBC", D("0.70"), D("0.25")),
            "EYM_GASTOS_MEDICOS_PENSIONADOS": ("SBC", D("1.05"), D("0.375")),
            "INVALIDEZ_Y_VIDA": ("SBC", D("1.75"), D("0.625")),
            "GUARDERIAS": ("SBC", D("1.00"), D("0")),
            "RETIRO": ("SBC", D("2.00"), D("0")),
            "CESANTIA_VEJEZ_OBRERO": ("SBC", D("0"), D("1.125")),
            "INFONAVIT": ("SBC", D("5.00"), D("0")),
        },
        cesantia=[
            RangoCesantia(D("1.00"), "SM", D("3.150")),
            RangoCesantia(D("1.50"), "UMA", D("3.676")),
            RangoCesantia(D("2.00"), "UMA", D("4.851")),
            RangoCesantia(D("2.50"), "UMA", D("5.556")),
            RangoCesantia(D("3.00"), "UMA", D("6.026")),
            RangoCesantia(D("3.50"), "UMA", D("6.361")),
            RangoCesantia(D("4.00"), "UMA", D("6.613")),
            RangoCesantia(None, "UMA", D("7.513")),
        ],
        prima_riesgo=D("2.59840"),      # clase II, prima media de arranque (art. 73 LSS)
        tasa_isn=D("3.00"),             # Puebla
    )


@pytest.fixture
def politica_teocintle():
    return Politica(dias_aguinaldo=D(20), prima_vacacional=D(30), prima_dominical=D(25),
                    vales_despensa_mensual=D(1200), fondo_ahorro=D(5),
                    premio_puntualidad=D(10), premio_asistencia=D(10))
