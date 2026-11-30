"""
Llena la base `raya` con la empresa de demostración USANDO LA PROPIA APLICACIÓN: las semanas
se capturan, se revisan, se calculan, se autorizan y se pagan con las mismas funciones que
usan las pantallas. Así la demostración también prueba la lógica.

    python herramientas/datos_demo.py          (la base debe estar recién creada)

Los datos son siempre los mismos (no hay azar): RFC, CURP, NSS y CLABE se arman con reglas
fijas y llevan dígitos verificadores válidos. Son ficticios.

Resultado: 4 áreas, 8 puestos, 40 empleados, 7 usuarios, 3 descuentos,
2 semanas pagadas y 1 semana abierta con incidencias por revisar.
"""
import sys
from datetime import date
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from raya import bd, empleados, incidencias, nomina, seguridad  # noqa: E402

AREAS = ["Producción", "Mostrador", "Reparto", "Administración"]
PUESTOS = [  # nombre, área, mínimo, máximo
    ("Maestro panadero", "Producción", "520", "700"), ("Panadero", "Producción", "380", "520"),
    ("Ayudante de horno", "Producción", "315.04", "400"), ("Vendedor de mostrador", "Mostrador", "315.04", "420"),
    ("Cajero", "Mostrador", "340", "450"), ("Repartidor", "Reparto", "350", "460"),
    ("Auxiliar administrativo", "Administración", "420", "600"), ("Gerente", "Administración", "900", "1400")]

NOMBRES = ["María", "José", "Guadalupe", "Juan", "Rosa", "Luis", "Ana", "Miguel", "Carmen", "Jorge",
           "Laura", "Pedro", "Patricia", "Francisco", "Leticia", "Ricardo", "Verónica", "Alejandro",
           "Silvia", "Fernando"]
APELLIDOS = ["Hernández", "García", "Martínez", "López", "González", "Pérez", "Rodríguez", "Sánchez",
             "Ramírez", "Cruz", "Flores", "Gómez", "Morales", "Vázquez", "Reyes", "Jiménez", "Torres",
             "Díaz", "Gutiérrez", "Ruiz"]

# Plantilla: (puesto, salario, sindicalizado, área); 40 personas
PLANTILLA = ([("Gerente", "1200", False)] + [("Auxiliar administrativo", "480", False)] * 2
             + [("Maestro panadero", "620", True)] * 3 + [("Panadero", "450", True)] * 10
             + [("Ayudante de horno", "315.04", True)] * 6 + [("Vendedor de mostrador", "360", False)] * 8
             + [("Cajero", "390", False)] * 4 + [("Repartidor", "400", True)] * 6)
BANCOS = ["012", "072", "014", "002", "127"]


def sin_acentos(texto):
    return texto.translate(str.maketrans("ÁÉÍÓÚÑáéíóúñ", "AEIOUXaeiouX")).upper()


def nss(n):
    base = f"{3 + n % 6}{n:03d}{8800 + n:04d}{n % 10:02d}"[:10]
    suma = 0
    for i, d in enumerate(base):
        x = int(d) * (2 if i % 2 else 1)
        suma += x - 9 if x > 9 else x
    return base + str((10 - suma % 10) % 10)


def clabe(n):
    base = f"{BANCOS[n % 5]}650{n:011d}"
    suma = sum((int(d) * p) % 10 for d, p in zip(base, [3, 7, 1] * 6))
    return base + str((10 - suma % 10) % 10)


def persona(n):
    nombre, paterno, materno = NOMBRES[n % 20], APELLIDOS[(n * 7) % 20], APELLIDOS[(n * 3 + 5) % 20]
    nacio = date(1975 + n % 25, 1 + n % 12, 1 + (n * 3) % 27)
    p, m, nm = sin_acentos(paterno), sin_acentos(materno), sin_acentos(nombre)
    vocal = next(c for c in p[1:] if c in "AEIOU")
    raiz = f"{p[0]}{vocal}{m[0]}{nm[0]}{nacio:%y%m%d}"
    sexo = "M" if n % 2 == 0 else "H"
    return {
        "nombre": nombre, "apellidos": f"{paterno} {materno}",
        "rfc": raiz + f"{chr(65 + n % 26)}{n % 10}{chr(66 + n % 24)}",
        "curp": raiz + f"{sexo}PL{p[2] if p[2] not in 'AEIOU' else 'X'}{m[1] if m[1] not in 'AEIOU' else 'X'}{nm[1] if nm[1] not in 'AEIOU' else 'X'}0{n % 10}",
        "nss": nss(n), "correo": f"{sin_acentos(nombre).lower()}.{p.lower()}{n}@teocintle.example",
        "fecha_ingreso": date(2018 + n % 8, 1 + (n * 5) % 12, 1 + n % 28),
    }


def main():
    print("Áreas y puestos...")
    with bd.transaccion() as cur:
        for a in AREAS:
            cur.execute("INSERT INTO area (nombre) VALUES (%s)", (a,))
        for nombre, _, minimo, maximo in PUESTOS:
            cur.execute("INSERT INTO puesto (nombre, salario_minimo, salario_maximo) VALUES (%s, %s, %s)", (nombre, minimo, maximo))
    areas = {f["nombre"]: f["id_area"] for f in bd.consultar("SELECT * FROM area")}
    puestos = {f["nombre"]: f["id_puesto"] for f in bd.consultar("SELECT * FROM puesto")}
    area_de_puesto = {p[0]: p[1] for p in PUESTOS}

    print("Empleados...")
    ids, jefe_de_area = [], {}
    for n, (puesto, salario, sindicalizado) in enumerate(PLANTILLA, start=1):
        datos = persona(n)
        datos.update({"salario_diario": D(salario), "sindicalizado": sindicalizado,
                      "forma_pago": "EFECTIVO" if n % 7 == 0 else "TRANSFERENCIA",
                      "clabe": None if n % 7 == 0 else clabe(n),
                      "id_area": areas[area_de_puesto[puesto]], "id_puesto": puestos[puesto],
                      "id_jefe": ids[0] if ids and puesto in ("Auxiliar administrativo", "Maestro panadero") else
                      jefe_de_area.get(area_de_puesto[puesto], ids[0] if ids else None)})
        if n == 1:
            datos["fecha_ingreso"] = date(2015, 3, 2)
        problemas, _ = empleados.revisar(datos)
        assert not problemas, (n, problemas)
        id_empleado = empleados.guardar(datos, None)
        ids.append(id_empleado)
        if puesto in ("Maestro panadero", "Cajero", "Repartidor", "Auxiliar administrativo") and area_de_puesto[puesto] not in jefe_de_area:
            jefe_de_area[area_de_puesto[puesto]] = id_empleado

    print("Usuarios...")
    usuarios = [("direccion@teocintle.example", "Elena Ruiz Gómez", "Direccion2026", "DIRECCION", ids[0]),
                ("rh@teocintle.example", "Gabriel Ortiz Luna", "RecursosH2026", "RH", ids[1]),
                ("nominas@teocintle.example", "Sofía Medina Paz", "Nominas2026x", "NOMINAS", ids[2]),
                ("supervisor@teocintle.example", "Tomás Bravo Rey", "Supervisor2026", "SUPERVISOR", ids[3])]
    for i in (4, 9, 17):
        e = bd.consultar_uno("SELECT * FROM empleado WHERE id_empleado = %(i)s", {"i": ids[i]})
        usuarios.append((e["correo"], f"{e['nombre']} {e['apellidos']}", "Empleado2026", "EMPLEADO", e["id_empleado"]))
    for correo, nombre, clave, rol, id_empleado in usuarios:
        with bd.transaccion() as cur:
            cur.execute("INSERT INTO usuario (correo, nombre, hash_contrasena, rol, id_empleado) VALUES (%s, %s, %s, %s, %s)",
                        (correo, nombre, seguridad.hash_de(clave), rol, id_empleado))
    uid = {f["rol"]: f["id_usuario"] for f in bd.consultar("SELECT id_usuario, rol FROM usuario WHERE rol <> 'EMPLEADO'")}

    print("Descuentos...")
    empleados.agregar_descuento(ids[5], "INFONAVIT", D("185.40"), None, uid["RH"])
    empleados.agregar_descuento(ids[12], "FONACOT", D("120.00"), D("1440.00"), uid["RH"])
    empleados.agregar_descuento(ids[10], "PRESTAMO", D("150.00"), D("600.00"), uid["RH"])

    print("Semanas...")
    hoy = date(2026, 11, 16)
    for numero in range(3):
        id_periodo = nomina.abrir_siguiente_semana(uid["NOMINAS"], hoy=hoy)
        incidencias.capturar(id_periodo, ids[7], "FALTA", 1, uid["SUPERVISOR"])
        incidencias.capturar(id_periodo, ids[8], "HORAS_EXTRA", 6 + numero * 4, uid["SUPERVISOR"])
        incidencias.capturar(id_periodo, ids[15], "HORAS_EXTRA", 3, uid["SUPERVISOR"])
        incidencias.capturar(id_periodo, ids[22], "INCAPACIDAD", 3, uid["SUPERVISOR"])
        if numero == 2:
            break                                    # la tercera semana se queda abierta, por revisar
        for fila in bd.consultar("SELECT id_incidencia, id_usuario_captura FROM incidencia WHERE id_periodo = %(p)s",
                                 {"p": id_periodo}):
            incidencias.aprobar(fila, uid["RH"])
        avisos = nomina.calcular(id_periodo, uid["NOMINAS"])
        nomina.autorizar(id_periodo, uid["DIRECCION"])
        nomina.pagar(id_periodo, uid["NOMINAS"])
        print(f"  semana pagada ({len(avisos)} aviso(s))")
    print("Listo.")


if __name__ == "__main__":
    main()
