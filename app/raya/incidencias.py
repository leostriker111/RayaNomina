"""
Incidencias (RF-INC-03/04): el supervisor captura, Recursos Humanos aprueba.

Por qué dos personas distintas: si quien captura una hora extra también la
aprueba, nadie revisa que de verdad se trabajó. La base lo impide además con un
CHECK (revisada_por <> capturada_por).

Por qué el supervisor solo ve SU área: un supervisor de planta no sabe si alguien
de la sucursal faltó; si pudiera capturarle una falta, podría castigar a quien no
le corresponde. Las áreas de cada supervisor están en la tabla area_supervisor.
"""
from decimal import Decimal, InvalidOperation

import psycopg

from raya import ajustes
from raya.nomina import ErrorDeNomina


class Incidencias:
    def __init__(self, sesion):
        self.sesion = sesion

    def _conectar(self):
        conexion = psycopg.connect(**ajustes.BASE_NOMINA)
        conexion.execute("SELECT set_config('raya.id_usuario', %s, false)", (str(self.sesion.id_usuario),))
        return conexion

    def tipos(self):
        with self._conectar() as conexion:
            return conexion.execute("SELECT clave, nombre, unidad, requiere_folio FROM tipo_incidencia "
                                    "ORDER BY nombre").fetchall()

    def empleados_que_puedo_reportar(self):
        """Supervisor: solo los de sus áreas. RH: todos."""
        with self._conectar() as conexion:
            if self.sesion.puede("INCIDENCIAS_APROBAR"):
                return conexion.execute(
                    "SELECT id_empleado, numero_empleado || ' · ' || nombre || ' ' || primer_apellido FROM empleado "
                    "WHERE id_empresa = %s AND estatus = 'ACTIVO' ORDER BY numero_empleado",
                    (self.sesion.id_empresa,)).fetchall()
            return conexion.execute(
                "SELECT e.id_empleado, e.numero_empleado || ' · ' || e.nombre || ' ' || e.primer_apellido "
                "FROM empleado e JOIN area_supervisor s ON s.id_area = e.id_area "
                "WHERE s.id_usuario = %s AND e.estatus = 'ACTIVO' ORDER BY e.numero_empleado",
                (self.sesion.id_usuario,)).fetchall()

    def listar(self, solo_pendientes=False):
        """Las de mis áreas (supervisor) o todas (RH), las más nuevas primero."""
        with self._conectar() as conexion:
            filtro_area = ""
            parametros = [self.sesion.id_empresa]
            if not self.sesion.puede("INCIDENCIAS_APROBAR"):
                filtro_area = "AND e.id_area IN (SELECT id_area FROM area_supervisor WHERE id_usuario = %s) "
                parametros.append(self.sesion.id_usuario)
            if solo_pendientes:
                filtro_area += "AND i.estado = 'CAPTURADA' "
            return conexion.execute(
                "SELECT i.id_incidencia, i.fecha, e.numero_empleado, e.nombre || ' ' || e.primer_apellido, "
                "       t.nombre, i.cantidad, t.unidad, i.monto, i.estado, i.descripcion "
                "FROM incidencia i JOIN empleado e USING (id_empleado) JOIN tipo_incidencia t ON t.clave = i.clave_tipo "
                "WHERE e.id_empresa = %s " + filtro_area + "ORDER BY i.fecha DESC, i.id_incidencia DESC",
                parametros).fetchall()

    def capturar(self, id_empleado, clave_tipo, fecha, cantidad, monto=None, folio=None, tipo_incapacidad=None,
                 descripcion=""):
        """RF-INC-03. Revisa permiso, que el empleado sea de sus áreas y que la cantidad tenga sentido."""
        if not self.sesion.puede("INCIDENCIAS_CAPTURAR") and not self.sesion.puede("INCIDENCIAS_APROBAR"):
            raise ErrorDeNomina("Tu rol no captura incidencias.")
        permitidos = {id_ for id_, _ in self.empleados_que_puedo_reportar()}
        if id_empleado not in permitidos:
            raise ErrorDeNomina("Ese empleado no es de tus áreas.")
        try:
            cantidad = Decimal(str(cantidad))
            monto = Decimal(str(monto)) if monto not in (None, "") else None
        except InvalidOperation:
            raise ErrorDeNomina("Cantidad y monto deben ser números.")
        if cantidad <= 0:
            raise ErrorDeNomina("La cantidad debe ser mayor que cero.")
        if clave_tipo == "INCAPACIDAD" and not folio:
            raise ErrorDeNomina("Una incapacidad necesita el folio del IMSS.")
        with self._conectar() as conexion:
            (id_incidencia,) = conexion.execute(
                "INSERT INTO incidencia (id_empleado, clave_tipo, fecha, cantidad, monto, folio_imss, tipo_incapacidad, "
                "    descripcion, capturada_por) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id_incidencia",
                (id_empleado, clave_tipo, fecha, cantidad, monto, folio or None, tipo_incapacidad or None,
                 descripcion.strip() or None, self.sesion.id_usuario)).fetchone()
        return id_incidencia

    def revisar(self, id_incidencia, aprobar, comentario=""):
        """RF-INC-04. Solo RH, solo las CAPTURADAS, y no las que capturó él mismo."""
        if not self.sesion.puede("INCIDENCIAS_APROBAR"):
            raise ErrorDeNomina("Solo Recursos Humanos aprueba o rechaza incidencias.")
        if not aprobar and not comentario.strip():
            raise ErrorDeNomina("Para rechazar hay que escribir el motivo.")
        try:
            with self._conectar() as conexion:
                fila = conexion.execute(
                    "UPDATE incidencia SET estado = %s, revisada_por = %s, comentario = %s "
                    "WHERE id_incidencia = %s AND estado = 'CAPTURADA' RETURNING id_incidencia",
                    ("APROBADA" if aprobar else "RECHAZADA", self.sesion.id_usuario, comentario.strip() or None,
                     id_incidencia)).fetchone()
        except psycopg.errors.CheckViolation:
            raise ErrorDeNomina("No puedes aprobar una incidencia que tú mismo capturaste.")
        if fila is None:
            raise ErrorDeNomina("Esa incidencia ya fue revisada.")
