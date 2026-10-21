"""
Corre el ciclo COMPLETO de un periodo con los usuarios de prueba, cada paso con el
rol que le toca (separación de funciones):

    Nóminas calcula -> Nóminas envía -> Dirección autoriza -> Nóminas dispersa
    -> Nóminas timbra (PAC simulado, PDF y correo) -> Nóminas cierra

    python herramientas/demo_ciclo_completo.py 1      (periodo 1 = semana 42)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
from raya.acceso import Acceso       # noqa: E402
from raya.entrega import Entrega     # noqa: E402
from raya.nomina import Nomina       # noqa: E402

id_periodo = int(sys.argv[1])
acceso = Acceso()
sesion_nominas = acceso.entrar("nominas@teocintle.example", "Nominas2026raya")
sesion_direccion = acceso.entrar("direccion@teocintle.example", "Direccion2026")
nominas, direccion, entrega = Nomina(sesion_nominas), Nomina(sesion_direccion), Entrega(sesion_nominas)

estado = {p[0]: p[7] for p in nominas.periodos()}[id_periodo]
print("Estado inicial:", estado)
if estado in ("ABIERTO", "CALCULADO", "RECHAZADO"):
    avisos = nominas.calcular(id_periodo)
    print(f"1. Calculado ({len(nominas.recibos(id_periodo))} recibos, {len(avisos)} avisos)")
    nominas.enviar_a_autorizacion(id_periodo)
    print("2. Enviado a autorización")
    estado = "EN_AUTORIZACION"
if estado == "EN_AUTORIZACION":
    direccion.autorizar(id_periodo)
    print("3. Autorizado por Dirección")
    estado = "AUTORIZADO"
if estado == "AUTORIZADO":
    print("4. Dispersión:", entrega.dispersar(id_periodo))
    estado = "PAGADO"
if estado == "PAGADO":
    resumen = entrega.timbrar(id_periodo, "12345678a")
    print(f"5. Timbrado: {resumen['timbrados']} CFDI; rechazados: {resumen['rechazados'] or 'ninguno'}")
    if not resumen["rechazados"]:
        estado = "TIMBRADO"
if estado == "TIMBRADO":
    entrega.cerrar(id_periodo)
    print("6. Periodo cerrado")
