"""
Calcula un periodo desde la terminal, entrando como el usuario de Nóminas de prueba.

    python herramientas/calcular_periodo.py 1
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
from raya.acceso import Acceso    # noqa: E402
from raya.nomina import Nomina    # noqa: E402

id_periodo = int(sys.argv[1])
nomina = Nomina(Acceso().entrar("nominas@teocintle.example", "Nominas2026raya"))
for aviso in nomina.calcular(id_periodo):
    print("AVISO:", aviso)
empleados, percepciones, deducciones, neto, costo = nomina.resumen(id_periodo)
print(f"Periodo {id_periodo}: {empleados} recibos · percepciones {percepciones:,.2f} · "
      f"deducciones {deducciones:,.2f} · neto {neto:,.2f} · costo patronal {costo:,.2f}")
