"""
Reportes para Finanzas y Dirección (RF-REP-01..04).
"""
from pathlib import Path

import psycopg
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from raya import ajustes
from raya.nomina import ErrorDeNomina


class Reportes:
    def __init__(self, sesion):
        self.sesion = sesion

    def _conectar(self):
        return psycopg.connect(**ajustes.BASE_NOMINA)

    def _exigir(self):
        if not (self.sesion.puede("REPORTES_VER") or self.sesion.puede("NOMINA_AUTORIZAR")):
            raise ErrorDeNomina("Tu rol no tiene acceso a reportes.")

    def costo_por_area(self, id_periodo):
        """RF-REP-01: lo que de verdad le cuesta la nómina a la empresa, por centro de costo."""
        self._exigir()
        with self._conectar() as conexion:
            return conexion.execute(
                "SELECT nombre_area, empleados, percepciones, deducciones, neto, costo_patronal, costo_total "
                "FROM v_costo_periodo WHERE id_periodo = %s ORDER BY costo_total DESC", (id_periodo,)).fetchall()

    def indicadores(self):
        """
        Los números de las tarjetas de la pantalla de inicio. El costo de la nómina solo
        sale para quien puede ver reportes: la pantalla lo esconde, pero aquí también se
        filtra, por si una pantalla futura olvida esconderlo.
        """
        if self.sesion.puede("RECIBOS_PROPIOS") and not self.sesion.puede("REPORTES_VER"):
            raise ErrorDeNomina("El empleado no ve indicadores de la empresa.")
        with self._conectar() as conexion:
            activos = conexion.execute("SELECT count(*) FROM empleado WHERE id_empresa = %s AND estatus = 'ACTIVO'",
                                       (self.sesion.id_empresa,)).fetchone()[0]
            ultimo = conexion.execute(
                "SELECT p.id_periodo, p.numero, p.periodicidad_pago, sum(v.costo_total) FROM periodo p "
                "JOIN v_costo_periodo v ON v.id_periodo = p.id_periodo WHERE p.id_empresa = %s "
                "GROUP BY p.id_periodo ORDER BY p.fecha_fin DESC LIMIT 1", (self.sesion.id_empresa,)).fetchone()
            pendientes = conexion.execute(
                "SELECT count(*) FROM incidencia i JOIN empleado e USING (id_empleado) "
                "WHERE e.id_empresa = %s AND i.estado = 'CAPTURADA'", (self.sesion.id_empresa,)).fetchone()[0]
            por_vencer = conexion.execute("SELECT count(*) FROM v_contratos_por_vencer").fetchone()[0]
            abiertos = conexion.execute(
                "SELECT count(*) FROM periodo WHERE id_empresa = %s AND estado NOT IN ('CERRADO')",
                (self.sesion.id_empresa,)).fetchone()[0]
        if not (self.sesion.puede("REPORTES_VER") or self.sesion.puede("NOMINA_AUTORIZAR")):
            ultimo = None
        return {"activos": activos, "ultimo": ultimo, "pendientes": pendientes, "por_vencer": por_vencer,
                "abiertos": abiertos}

    def exportar_costo(self, id_periodo, destino):
        """RF-REP-04: el mismo reporte en Excel, para que Finanzas lo cruce con lo suyo."""
        filas = self.costo_por_area(id_periodo)
        libro = Workbook()
        hoja = libro.active
        hoja.title = f"Costo periodo {id_periodo}"
        encabezados = ["Área", "Empleados", "Percepciones", "Deducciones", "Neto", "Costo patronal", "Costo total"]
        hoja.append(encabezados)
        for celda in hoja[1]:
            celda.font = Font(bold=True, color="FFFFFF")
            celda.fill = PatternFill("solid", fgColor="1E3A5F")
        for fila in filas:
            hoja.append([fila[0], fila[1]] + [float(x) for x in fila[2:]])
        hoja.append(["TOTAL", sum(f[1] for f in filas)] + [float(sum(f[i] for f in filas)) for i in range(2, 7)])
        for columna in "CDEFG":
            for celda in hoja[columna][1:]:
                celda.number_format = "#,##0.00"
        hoja.column_dimensions["A"].width = 28
        for columna in "BCDEFG":
            hoja.column_dimensions[columna].width = 16
        libro.save(destino)
        return Path(destino)
