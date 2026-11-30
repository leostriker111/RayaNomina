"""
Alta, cambios y baja de empleados, y sus descuentos fijos.

La base ya rechaza datos mal formados (CHECK de RFC, CURP, NSS...). Aquí se revisa ANTES
para dar un mensaje claro en español, y se revisa lo que la base no puede saber sola:
el dígito verificador de la CLABE y del NSS, y si el salario cae en el tabulador.
"""
import re
from datetime import date
from decimal import Decimal, InvalidOperation

from raya import bd, consultas, parametros_2026 as ley

# Los 3 primeros dígitos de la CLABE dicen el banco (catálogo c_Banco del SAT, los más comunes).
# No hace falta una tabla: solo se usa para mostrar el nombre.
BANCOS = {"002": "Banamex", "012": "BBVA", "014": "Santander", "021": "HSBC", "030": "Bajío",
          "036": "Inbursa", "044": "Scotiabank", "058": "Banregio", "072": "Banorte", "127": "Azteca",
          "137": "BanCoppel", "638": "Nu México", "646": "STP"}


def banco_de(clabe):
    if not clabe:
        return "Efectivo"
    return BANCOS.get(clabe[:3], f"Banco {clabe[:3]}")


def clabe_valida(clabe):
    """
    La CLABE trae un dígito de control (el 18.º). Se multiplica cada uno de los primeros 17
    dígitos por 3, 7, 1, 3, 7, 1..., se suma el último dígito de cada producto, y el control
    es lo que le falta a esa suma para llegar a la siguiente decena.
    """
    if not re.fullmatch(r"[0-9]{18}", clabe or ""):
        return False
    pesos = [3, 7, 1] * 6
    suma = sum((int(d) * p) % 10 for d, p in zip(clabe[:17], pesos))
    return (10 - suma % 10) % 10 == int(clabe[17])


def nss_valido(nss):
    """El NSS trae un dígito verificador al final (algoritmo de Luhn sobre los 10 primeros)."""
    if not re.fullmatch(r"[0-9]{11}", nss or ""):
        return False
    suma = 0
    for i, d in enumerate(nss[:10]):
        n = int(d) * (2 if i % 2 else 1)
        suma += n - 9 if n > 9 else n
    return (10 - suma % 10) % 10 == int(nss[10])


def revisar(datos):
    """
    Revisa un formulario de empleado. Regresa (problemas, avisos): los problemas impiden
    guardar; los avisos solo se muestran (ej. salario fuera del tabulador).
    """
    problemas, avisos = [], []
    for campo, nombre in (("nombre", "Nombre"), ("apellidos", "Apellidos"), ("correo", "Correo")):
        if not datos.get(campo, "").strip():
            problemas.append(f"{nombre} es obligatorio.")
    if not re.fullmatch(r"[A-ZÑ&]{4}[0-9]{6}[A-Z0-9]{3}", datos.get("rfc", "")):
        problemas.append("El RFC debe tener 13 caracteres: 4 letras, 6 números (fecha) y 3 de homoclave.")
    if not re.fullmatch(r"[A-Z]{4}[0-9]{6}[HMX][A-Z]{5}[A-Z0-9][0-9]", datos.get("curp", "")):
        problemas.append("La CURP debe tener 18 caracteres con el formato oficial.")
    if not nss_valido(datos.get("nss", "")):
        problemas.append("El NSS debe tener 11 números y un dígito verificador correcto.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}", datos.get("correo", "")):
        problemas.append("El correo no tiene un formato válido.")
    try:
        salario = Decimal(str(datos.get("salario_diario", "")))
        if salario < ley.SALARIO_MINIMO:
            problemas.append(f"El salario diario no puede ser menor al mínimo ({ley.SALARIO_MINIMO}).")
    except InvalidOperation:
        problemas.append("El salario diario debe ser un número (ej. 450.00).")
        salario = None
    if not isinstance(datos.get("fecha_ingreso"), date):
        problemas.append("La fecha de ingreso debe escribirse como AAAA-MM-DD.")
    if datos.get("forma_pago") == "TRANSFERENCIA" and not clabe_valida(datos.get("clabe") or ""):
        problemas.append("Para pagar por transferencia se necesita una CLABE de 18 dígitos válida.")
    if salario is not None and datos.get("id_puesto"):
        puesto = bd.consultar_uno(consultas.PUESTO_POR_ID, {"id_puesto": datos["id_puesto"]})
        if puesto and not (puesto["salario_minimo"] <= salario <= puesto["salario_maximo"]):
            avisos.append(f"El salario está fuera del tabulador de {puesto['nombre']} "
                          f"({puesto['salario_minimo']} a {puesto['salario_maximo']}).")
    return problemas, avisos


def guardar(datos, id_usuario):
    """Da de alta (si no trae id_empleado) o actualiza. Regresa el id_empleado."""
    if datos.get("forma_pago") == "EFECTIVO":
        datos["clabe"] = None
    with bd.transaccion(id_usuario) as cur:
        if datos.get("id_empleado"):
            cur.execute(consultas.ACTUALIZAR_EMPLEADO, datos)
            return datos["id_empleado"]
        cur.execute(consultas.SIGUIENTE_NUMERO_DE_EMPLEADO)
        datos["numero_empleado"] = cur.fetchone()["numero"]
        cur.execute(consultas.INSERTAR_EMPLEADO, datos)
        return cur.fetchone()["id_empleado"]


def dar_de_baja(id_empleado, fecha_baja, id_usuario):
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.DAR_DE_BAJA, {"id_empleado": id_empleado, "fecha_baja": fecha_baja})
        cur.execute(consultas.CANCELAR_DESCUENTOS_DE_EMPLEADO, {"id_empleado": id_empleado})


def agregar_descuento(id_empleado, tipo, monto_semanal, monto_total, id_usuario):
    """monto_total vacío = sin fin (normal en INFONAVIT). Un préstamo siempre lo necesita."""
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.INSERTAR_DESCUENTO, {"id_empleado": id_empleado, "tipo": tipo,
                                                   "monto_semanal": monto_semanal, "monto_total": monto_total})


def cancelar_descuento(id_descuento, id_usuario):
    with bd.transaccion(id_usuario) as cur:
        cur.execute(consultas.CANCELAR_DESCUENTO, {"id_descuento": id_descuento})
