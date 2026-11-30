"""
Incidencias de la semana abierta: el supervisor captura, RH aprueba o rechaza.
"""
import customtkinter as ctk

from pantallas import estilo
from raya import bd, consultas, incidencias

COLUMNAS = [("numero_empleado", "Número", 80, "izq"), ("empleado", "Empleado", 220, "izq"),
            ("tipo", "Tipo", 110, "izq"), ("cantidad", "Cantidad", 80, "der"), ("estado", "Estado", 100, "izq"),
            ("capturo", "Capturó", 150, "izq"), ("reviso", "Revisó", 150, "izq"), ("comentario", "Comentario", 200, "izq")]
NOMBRE_TIPO = {"FALTA": "Falta (días)", "INCAPACIDAD": "Incapacidad (días)", "HORAS_EXTRA": "Horas extra (horas)"}


class PantallaIncidencias(ctk.CTkFrame):
    def __init__(self, padre, sesion, app):
        super().__init__(padre, fg_color="transparent")
        self.sesion = sesion
        self.semana = bd.consultar_uno(consultas.SEMANA_ABIERTA)
        if self.semana is None:
            estilo.titulo(self, "Incidencias", "No hay una semana abierta. Nóminas abre la siguiente desde «Nómina semanal».").pack(anchor="w")
            return
        s = self.semana
        estilo.titulo(self, f"Incidencias · semana {s['numero']}",
                      f"Del {s['fecha_inicio']:%d/%m} al {s['fecha_fin']:%d/%m/%Y}. Una por tipo y empleado; "
                      "si se vuelve a capturar, se corrige y queda por revisar.").pack(anchor="w")

        if sesion.puede("capturar_incidencias"):
            self.empleados = bd.consultar(consultas.LISTAR_EMPLEADOS, {"texto": "", "solo_activos": True})
            captura = ctk.CTkFrame(self, fg_color=estilo.HOJA, border_color=estilo.COSTURA, border_width=1, corner_radius=8)
            captura.pack(fill="x", pady=(18, 12))
            ctk.CTkLabel(captura, text="Capturar", font=estilo.letra(14, "bold"), text_color=estilo.TINTA).pack(side="left", padx=(20, 14), pady=16)
            self.quien = ctk.CTkOptionMenu(captura, width=300, values=[f"{e['numero_empleado']} · {e['nombre_completo']}" for e in self.empleados],
                                           fg_color="#FFFFFF", button_color=estilo.COSTURA, text_color=estilo.TINTA, font=estilo.letra(13))
            self.quien.pack(side="left")
            self.tipo = ctk.CTkOptionMenu(captura, width=190, values=list(NOMBRE_TIPO.values()), fg_color="#FFFFFF",
                                          button_color=estilo.COSTURA, text_color=estilo.TINTA, font=estilo.letra(13))
            self.tipo.pack(side="left", padx=8)
            self.cantidad = ctk.CTkEntry(captura, width=90, placeholder_text="Cantidad", border_color=estilo.COSTURA,
                                         fg_color="#FFFFFF", font=estilo.letra(13))
            self.cantidad.pack(side="left")
            estilo.boton_principal(captura, "Capturar", self.capturar, width=110).pack(side="right", padx=20)

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.pack(fill="x", pady=(0, 8))
        if sesion.puede("revisar_incidencias"):
            estilo.boton_secundario(barra, "Aprobar", self.aprobar).pack(side="left")
            estilo.boton_secundario(barra, "Rechazar", self.rechazar).pack(side="left", padx=8)
        estilo.boton_secundario(barra, "Borrar (solo por revisar)", self.borrar).pack(side="left")
        marco, self.arbol = estilo.tabla(self, COLUMNAS, alto=14)
        marco.pack(fill="both", expand=True)
        self.cargar()

    def cargar(self):
        self.filas = bd.consultar(consultas.INCIDENCIAS_DE_LA_SEMANA, {"id_periodo": self.semana["id_periodo"]})
        for f in self.filas:
            f["tipo"] = NOMBRE_TIPO[f["tipo"]].split(" (")[0]
        estilo.llenar(self.arbol, self.filas, COLUMNAS, estado_de="estado")

    def capturar(self):
        numero = self.quien.get().split(" · ")[0]
        empleado = next(e for e in self.empleados if e["numero_empleado"] == numero)
        tipo = next(k for k, v in NOMBRE_TIPO.items() if v == self.tipo.get())
        try:
            incidencias.capturar(self.semana["id_periodo"], empleado["id_empleado"], tipo,
                                 self.cantidad.get().strip() or "0", self.sesion.id_usuario)
        except Exception as e:
            estilo.error(str(e) if isinstance(e, ValueError) else bd.mensaje_de_error(e))
            return
        self.cantidad.delete(0, "end")
        self.cargar()

    def elegida(self):
        fila = estilo.seleccionado(self.arbol, self.filas)
        if fila is None:
            estilo.avisar("Elija una incidencia", "Primero seleccione un renglón de la tabla.")
        return fila

    def aprobar(self):
        fila = self.elegida()
        if fila:
            self.ejecutar(lambda: incidencias.aprobar(fila, self.sesion.id_usuario))

    def rechazar(self):
        fila = self.elegida()
        if fila:
            motivo = estilo.pedir_texto("Rechazar", "¿Por qué se rechaza? (lo verá quien la capturó)")
            if motivo:
                self.ejecutar(lambda: incidencias.rechazar(fila, motivo, self.sesion.id_usuario))

    def borrar(self):
        fila = self.elegida()
        if fila and estilo.confirmar("¿Borrar esta incidencia? Solo se puede si nadie la ha revisado."):
            self.ejecutar(lambda: incidencias.borrar(fila["id_incidencia"], self.sesion.id_usuario))

    def ejecutar(self, accion):
        try:
            accion()
        except Exception as e:
            estilo.error(str(e) if isinstance(e, ValueError) else bd.mensaje_de_error(e))
        self.cargar()
