"""
Raya 3.0

Pantallas de Raya 3.0: empleados, puestos y nómina

UI source file: raya.ui
"""
import tkinter as tk
import tkinter.ttk as ttk


def safe_i18n_translator(value):
    """i18n - Setup translator in derived class file"""
    return value


def safe_fo_callback(widget):
    """on first objec callback - Setup callback in derived class file."""
    pass


def safe_image_loader(master, image_name: str):
    """Image loader - Setup image_loader in derived class file."""
    img = None
    try:
        img = tk.PhotoImage(file=image_name, master=master)
    except tk.TclError:
        pass
    return img


class RayaUI:
    def __init__(
        self,
        master=None,
        *,
        translator=None,
        on_first_object_cb=None,
        data_pool=None,
        image_loader=None
    ):
        if translator is None:
            translator = safe_i18n_translator
        _ = translator  # i18n string marker.
        if image_loader is None:
            image_loader = safe_image_loader
        if on_first_object_cb is None:
            on_first_object_cb = safe_fo_callback
        # build ui
        self.ventana = tk.Tk(master)
        self.ventana.title("Raya 3.0 · Nómina de Teocintle Panadería")
        self.ventana.geometry("1250x780")
        mw_ = self.ventana.winfo_pixels(1000)
        mh_ = self.ventana.winfo_pixels(640)
        self.ventana.minsize(mw_, mh_)
        # First object created
        on_first_object_cb(self.ventana)

        self.pestanas = ttk.Notebook(self.ventana, name="pestanas")
        frm_empleados = ttk.Frame(self.pestanas)
        frm_empleados.configure(padding=10)
        frm_filtros_emp = ttk.Labelframe(frm_empleados)
        frm_filtros_emp.configure(padding=6, text='Filtros')
        lbl_buscar_emp = ttk.Label(frm_filtros_emp)
        lbl_buscar_emp.configure(text='Nombre o número')
        lbl_buscar_emp.grid(column=0, padx=4, pady=2, row=0, sticky="w")
        self.ent_buscar_emp = ttk.Entry(frm_filtros_emp, name="ent_buscar_emp")
        self.ent_buscar_emp.configure(width=30)
        self.ent_buscar_emp.grid(column=1, padx=4, pady=2, row=0, sticky="ew")
        lbl_area_emp = ttk.Label(frm_filtros_emp)
        lbl_area_emp.configure(text='Área')
        lbl_area_emp.grid(column=2, padx=4, pady=2, row=0, sticky="w")
        self.cmb_area_emp = ttk.Combobox(frm_filtros_emp, name="cmb_area_emp")
        self.cmb_area_emp.configure(state="readonly", width=20)
        self.cmb_area_emp.grid(column=3, padx=4, pady=2, row=0, sticky="ew")
        lbl_puesto_emp = ttk.Label(frm_filtros_emp)
        lbl_puesto_emp.configure(text='Puesto')
        lbl_puesto_emp.grid(column=4, padx=4, pady=2, row=0, sticky="w")
        self.cmb_puesto_emp = ttk.Combobox(
            frm_filtros_emp, name="cmb_puesto_emp")
        self.cmb_puesto_emp.configure(state="readonly", width=24)
        self.cmb_puesto_emp.grid(column=5, padx=4, pady=2, row=0, sticky="ew")
        lbl_estatus_emp = ttk.Label(frm_filtros_emp)
        lbl_estatus_emp.configure(text='Estatus')
        lbl_estatus_emp.grid(column=6, padx=4, pady=2, row=0, sticky="w")
        self.cmb_estatus_emp = ttk.Combobox(
            frm_filtros_emp, name="cmb_estatus_emp")
        self.cmb_estatus_emp.configure(
            state="readonly", values='TODOS ACTIVO BAJA', width=10)
        self.cmb_estatus_emp.grid(column=7, padx=4, pady=2, row=0, sticky="ew")
        frm_btn_filtros_emp = ttk.Frame(frm_filtros_emp)
        btn_filtrar_emp = ttk.Button(frm_btn_filtros_emp)
        btn_filtrar_emp.configure(text='Filtrar')
        btn_filtrar_emp.grid(column=0, padx=4, pady=2, row=0)
        btn_filtrar_emp.configure(command=self.on_filtrar_empleados)
        btn_limpiar_emp = ttk.Button(frm_btn_filtros_emp)
        btn_limpiar_emp.configure(text='Quitar filtros')
        btn_limpiar_emp.grid(column=1, padx=4, pady=2, row=0)
        btn_limpiar_emp.configure(command=self.on_quitar_filtros_empleados)
        frm_btn_filtros_emp.grid(column=8, row=0)
        frm_filtros_emp.grid(column=0, row=0, sticky="ew")
        frm_filtros_emp.columnconfigure(1, weight=1)
        frm_tree_empleados = ttk.Frame(frm_empleados)
        self.tree_empleados = ttk.Treeview(
            frm_tree_empleados, name="tree_empleados")
        self.tree_empleados.configure(
            height=10, selectmode="browse", show="headings")
        self.tree_empleados_cols = [
            'numero',
            'nombre',
            'area',
            'puesto',
            'salario',
            'estatus']
        self.tree_empleados_dcols = [
            'numero',
            'nombre',
            'area',
            'puesto',
            'salario',
            'estatus']
        self.tree_empleados.configure(
            columns=self.tree_empleados_cols,
            displaycolumns=self.tree_empleados_dcols)
        self.tree_empleados.column(
            "numero",
            anchor="w",
            stretch=False,
            width=70,
            minwidth=40)
        self.tree_empleados.column(
            "nombre",
            anchor="w",
            stretch=True,
            width=300,
            minwidth=40)
        self.tree_empleados.column(
            "area",
            anchor="w",
            stretch=False,
            width=130,
            minwidth=40)
        self.tree_empleados.column(
            "puesto",
            anchor="w",
            stretch=False,
            width=180,
            minwidth=40)
        self.tree_empleados.column(
            "salario",
            anchor="e",
            stretch=False,
            width=110,
            minwidth=40)
        self.tree_empleados.column(
            "estatus",
            anchor="w",
            stretch=False,
            width=80,
            minwidth=40)
        self.tree_empleados.heading("numero", anchor="w", text='Número')
        self.tree_empleados.heading("nombre", anchor="w", text='Nombre')
        self.tree_empleados.heading("area", anchor="w", text='Área')
        self.tree_empleados.heading("puesto", anchor="w", text='Puesto')
        self.tree_empleados.heading(
            "salario", anchor="e", text='Salario diario')
        self.tree_empleados.heading("estatus", anchor="w", text='Estatus')
        self.tree_empleados.grid(column=0, row=0, sticky="nsew")
        self.tree_empleados.bind(
            "<<TreeviewSelect>>",
            self.on_elegir_empleado,
            add="")
        self.tree_empleados_barra = ttk.Scrollbar(
            frm_tree_empleados, name="tree_empleados_barra")
        self.tree_empleados_barra.configure(orient="vertical")
        self.tree_empleados_barra.grid(column=1, row=0, sticky="ns")
        frm_tree_empleados.grid(column=0, pady=6, row=1, sticky="nsew")
        frm_tree_empleados.rowconfigure(0, weight=1)
        frm_tree_empleados.columnconfigure(0, weight=1)
        frm_datos_emp = ttk.Labelframe(frm_empleados)
        frm_datos_emp.configure(padding=8, text='Datos del empleado')
        lbl_frm_datos_emp_0 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_0.configure(text='Número')
        lbl_frm_datos_emp_0.grid(column=0, padx=4, pady=2, row=0, sticky="w")
        self.ent_numero_empleado = ttk.Entry(
            frm_datos_emp, name="ent_numero_empleado")
        self.ent_numero_empleado.configure(width=10)
        self.ent_numero_empleado.grid(
            column=1, padx=4, pady=2, row=0, sticky="ew")
        lbl_frm_datos_emp_1 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_1.configure(text='Nombres')
        lbl_frm_datos_emp_1.grid(column=2, padx=4, pady=2, row=0, sticky="w")
        self.ent_nombres = ttk.Entry(frm_datos_emp, name="ent_nombres")
        self.ent_nombres.configure(width=22)
        self.ent_nombres.grid(column=3, padx=4, pady=2, row=0, sticky="ew")
        lbl_frm_datos_emp_2 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_2.configure(text='Primer apellido')
        lbl_frm_datos_emp_2.grid(column=4, padx=4, pady=2, row=0, sticky="w")
        self.ent_primer_apellido = ttk.Entry(
            frm_datos_emp, name="ent_primer_apellido")
        self.ent_primer_apellido.configure(width=22)
        self.ent_primer_apellido.grid(
            column=5, padx=4, pady=2, row=0, sticky="ew")
        lbl_frm_datos_emp_3 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_3.configure(text='Segundo apellido')
        lbl_frm_datos_emp_3.grid(column=6, padx=4, pady=2, row=0, sticky="w")
        self.ent_segundo_apellido = ttk.Entry(
            frm_datos_emp, name="ent_segundo_apellido")
        self.ent_segundo_apellido.configure(width=22)
        self.ent_segundo_apellido.grid(
            column=7, padx=4, pady=2, row=0, sticky="ew")
        lbl_frm_datos_emp_4 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_4.configure(text='Nacimiento (AAAA-MM-DD)')
        lbl_frm_datos_emp_4.grid(column=0, padx=4, pady=2, row=1, sticky="w")
        self.ent_fecha_nacimiento = ttk.Entry(
            frm_datos_emp, name="ent_fecha_nacimiento")
        self.ent_fecha_nacimiento.configure(width=12)
        self.ent_fecha_nacimiento.grid(
            column=1, padx=4, pady=2, row=1, sticky="ew")
        lbl_frm_datos_emp_5 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_5.configure(text='RFC')
        lbl_frm_datos_emp_5.grid(column=2, padx=4, pady=2, row=1, sticky="w")
        self.ent_rfc = ttk.Entry(frm_datos_emp, name="ent_rfc")
        self.ent_rfc.configure(width=15)
        self.ent_rfc.grid(column=3, padx=4, pady=2, row=1, sticky="ew")
        lbl_frm_datos_emp_6 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_6.configure(text='CURP')
        lbl_frm_datos_emp_6.grid(column=4, padx=4, pady=2, row=1, sticky="w")
        self.ent_curp = ttk.Entry(frm_datos_emp, name="ent_curp")
        self.ent_curp.configure(width=20)
        self.ent_curp.grid(column=5, padx=4, pady=2, row=1, sticky="ew")
        lbl_frm_datos_emp_7 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_7.configure(text='NSS')
        lbl_frm_datos_emp_7.grid(column=6, padx=4, pady=2, row=1, sticky="w")
        self.ent_nss = ttk.Entry(frm_datos_emp, name="ent_nss")
        self.ent_nss.configure(width=13)
        self.ent_nss.grid(column=7, padx=4, pady=2, row=1, sticky="ew")
        lbl_frm_datos_emp_8 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_8.configure(text='Correo')
        lbl_frm_datos_emp_8.grid(column=0, padx=4, pady=2, row=2, sticky="w")
        self.ent_correo = ttk.Entry(frm_datos_emp, name="ent_correo")
        self.ent_correo.configure(width=28)
        self.ent_correo.grid(column=1, padx=4, pady=2, row=2, sticky="ew")
        lbl_frm_datos_emp_9 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_9.configure(text='Calle')
        lbl_frm_datos_emp_9.grid(column=2, padx=4, pady=2, row=2, sticky="w")
        self.ent_calle = ttk.Entry(frm_datos_emp, name="ent_calle")
        self.ent_calle.configure(width=22)
        self.ent_calle.grid(column=3, padx=4, pady=2, row=2, sticky="ew")
        lbl_frm_datos_emp_10 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_10.configure(text='Número exterior')
        lbl_frm_datos_emp_10.grid(column=4, padx=4, pady=2, row=2, sticky="w")
        self.ent_numero_exterior = ttk.Entry(
            frm_datos_emp, name="ent_numero_exterior")
        self.ent_numero_exterior.configure(width=8)
        self.ent_numero_exterior.grid(
            column=5, padx=4, pady=2, row=2, sticky="ew")
        lbl_frm_datos_emp_11 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_11.configure(text='Número interior')
        lbl_frm_datos_emp_11.grid(column=6, padx=4, pady=2, row=2, sticky="w")
        self.ent_numero_interior = ttk.Entry(
            frm_datos_emp, name="ent_numero_interior")
        self.ent_numero_interior.configure(width=8)
        self.ent_numero_interior.grid(
            column=7, padx=4, pady=2, row=2, sticky="ew")
        lbl_frm_datos_emp_12 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_12.configure(text='Colonia')
        lbl_frm_datos_emp_12.grid(column=0, padx=4, pady=2, row=3, sticky="w")
        self.ent_colonia = ttk.Entry(frm_datos_emp, name="ent_colonia")
        self.ent_colonia.configure(width=22)
        self.ent_colonia.grid(column=1, padx=4, pady=2, row=3, sticky="ew")
        lbl_frm_datos_emp_13 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_13.configure(text='Código postal')
        lbl_frm_datos_emp_13.grid(column=2, padx=4, pady=2, row=3, sticky="w")
        self.ent_codigo_postal = ttk.Entry(
            frm_datos_emp, name="ent_codigo_postal")
        self.ent_codigo_postal.configure(width=7)
        self.ent_codigo_postal.grid(
            column=3, padx=4, pady=2, row=3, sticky="ew")
        lbl_frm_datos_emp_14 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_14.configure(text='Municipio')
        lbl_frm_datos_emp_14.grid(column=4, padx=4, pady=2, row=3, sticky="w")
        self.ent_municipio = ttk.Entry(frm_datos_emp, name="ent_municipio")
        self.ent_municipio.configure(width=22)
        self.ent_municipio.grid(column=5, padx=4, pady=2, row=3, sticky="ew")
        lbl_frm_datos_emp_15 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_15.configure(text='Entidad')
        lbl_frm_datos_emp_15.grid(column=6, padx=4, pady=2, row=3, sticky="w")
        self.ent_entidad = ttk.Entry(frm_datos_emp, name="ent_entidad")
        self.ent_entidad.configure(width=22)
        self.ent_entidad.grid(column=7, padx=4, pady=2, row=3, sticky="ew")
        lbl_frm_datos_emp_16 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_16.configure(text='Ingreso (AAAA-MM-DD)')
        lbl_frm_datos_emp_16.grid(column=0, padx=4, pady=2, row=4, sticky="w")
        self.ent_fecha_ingreso = ttk.Entry(
            frm_datos_emp, name="ent_fecha_ingreso")
        self.ent_fecha_ingreso.configure(width=12)
        self.ent_fecha_ingreso.grid(
            column=1, padx=4, pady=2, row=4, sticky="ew")
        lbl_frm_datos_emp_17 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_17.configure(text='Salario diario')
        lbl_frm_datos_emp_17.grid(column=2, padx=4, pady=2, row=4, sticky="w")
        self.ent_salario_diario = ttk.Entry(
            frm_datos_emp, name="ent_salario_diario")
        self.ent_salario_diario.configure(width=10)
        self.ent_salario_diario.grid(
            column=3, padx=4, pady=2, row=4, sticky="ew")
        lbl_frm_datos_emp_18 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_18.configure(text='Puesto')
        lbl_frm_datos_emp_18.grid(column=4, padx=4, pady=2, row=4, sticky="w")
        self.cmb_puesto = ttk.Combobox(frm_datos_emp, name="cmb_puesto")
        self.cmb_puesto.configure(state="readonly", width=24)
        self.cmb_puesto.grid(column=5, padx=4, pady=2, row=4, sticky="ew")
        lbl_frm_datos_emp_19 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_19.configure(text='Forma de pago')
        lbl_frm_datos_emp_19.grid(column=6, padx=4, pady=2, row=4, sticky="w")
        self.cmb_forma_pago = ttk.Combobox(
            frm_datos_emp, name="cmb_forma_pago")
        self.cmb_forma_pago.configure(
            state="readonly",
            values='TRANSFERENCIA EFECTIVO',
            width=14)
        self.cmb_forma_pago.grid(column=7, padx=4, pady=2, row=4, sticky="ew")
        lbl_frm_datos_emp_20 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_20.configure(text='CLABE')
        lbl_frm_datos_emp_20.grid(column=0, padx=4, pady=2, row=5, sticky="w")
        self.ent_clabe = ttk.Entry(frm_datos_emp, name="ent_clabe")
        self.ent_clabe.configure(width=20)
        self.ent_clabe.grid(column=1, padx=4, pady=2, row=5, sticky="ew")
        lbl_frm_datos_emp_21 = ttk.Label(frm_datos_emp)
        lbl_frm_datos_emp_21.configure(text='Sindicalizado')
        lbl_frm_datos_emp_21.grid(column=2, padx=4, pady=2, row=5, sticky="w")
        self.chk_sindicalizado = ttk.Checkbutton(
            frm_datos_emp, name="chk_sindicalizado")
        self.sindicalizado = tk.BooleanVar()
        self.chk_sindicalizado.configure(
            text='Sí', variable=self.sindicalizado)
        self.chk_sindicalizado.grid(column=3, padx=4, row=5, sticky="w")
        frm_datos_emp.grid(column=0, row=2, sticky="ew")
        frm_datos_emp.columnconfigure(1, weight=1)
        frm_datos_emp.columnconfigure(3, weight=1)
        frm_datos_emp.columnconfigure(5, weight=1)
        frm_datos_emp.columnconfigure(7, weight=1)
        frm_botones_emp = ttk.Frame(frm_empleados)
        btn_nuevo_emp = ttk.Button(frm_botones_emp)
        btn_nuevo_emp.configure(text='Nuevo')
        btn_nuevo_emp.grid(column=0, padx=4, pady=2, row=0)
        btn_nuevo_emp.configure(command=self.on_nuevo_empleado)
        btn_guardar_emp = ttk.Button(frm_botones_emp)
        btn_guardar_emp.configure(text='Guardar')
        btn_guardar_emp.grid(column=1, padx=4, pady=2, row=0)
        btn_guardar_emp.configure(command=self.on_guardar_empleado)
        btn_baja_emp = ttk.Button(frm_botones_emp)
        btn_baja_emp.configure(text='Dar de baja')
        btn_baja_emp.grid(column=2, padx=4, pady=2, row=0)
        btn_baja_emp.configure(command=self.on_baja_empleado)
        self.lbl_mensaje_emp = ttk.Label(
            frm_botones_emp, name="lbl_mensaje_emp")
        self.lbl_mensaje_emp.configure(text=None)
        self.lbl_mensaje_emp.grid(column=3, padx=10, row=0, sticky="w")
        frm_botones_emp.grid(column=0, pady=6, row=3, sticky="ew")
        frm_botones_emp.columnconfigure(3, weight=1)
        frm_empleados.rowconfigure(1, weight=1)
        frm_empleados.columnconfigure(0, weight=1)
        self.pestanas.add(frm_empleados, text='Empleados')
        frm_puestos = ttk.Frame(self.pestanas)
        frm_puestos.configure(padding=10)
        frm_filtros_pue = ttk.Labelframe(frm_puestos)
        frm_filtros_pue.configure(padding=6, text='Filtros')
        lbl_buscar_pue = ttk.Label(frm_filtros_pue)
        lbl_buscar_pue.configure(text='Puesto')
        lbl_buscar_pue.grid(column=0, padx=4, pady=2, row=0, sticky="w")
        self.ent_buscar_pue = ttk.Entry(frm_filtros_pue, name="ent_buscar_pue")
        self.ent_buscar_pue.configure(width=30)
        self.ent_buscar_pue.grid(column=1, padx=4, pady=2, row=0, sticky="ew")
        lbl_area_pue = ttk.Label(frm_filtros_pue)
        lbl_area_pue.configure(text='Área')
        lbl_area_pue.grid(column=2, padx=4, pady=2, row=0, sticky="w")
        self.cmb_area_pue = ttk.Combobox(frm_filtros_pue, name="cmb_area_pue")
        self.cmb_area_pue.configure(state="readonly", width=20)
        self.cmb_area_pue.grid(column=3, padx=4, pady=2, row=0, sticky="ew")
        frm_btn_filtros_pue = ttk.Frame(frm_filtros_pue)
        btn_filtrar_pue = ttk.Button(frm_btn_filtros_pue)
        btn_filtrar_pue.configure(text='Filtrar')
        btn_filtrar_pue.grid(column=0, padx=4, pady=2, row=0)
        btn_filtrar_pue.configure(command=self.on_filtrar_puestos)
        btn_limpiar_pue = ttk.Button(frm_btn_filtros_pue)
        btn_limpiar_pue.configure(text='Quitar filtros')
        btn_limpiar_pue.grid(column=1, padx=4, pady=2, row=0)
        btn_limpiar_pue.configure(command=self.on_quitar_filtros_puestos)
        frm_btn_filtros_pue.grid(column=4, row=0)
        frm_filtros_pue.grid(column=0, row=0, sticky="ew")
        frm_filtros_pue.columnconfigure(1, weight=1)
        frm_tree_puestos = ttk.Frame(frm_puestos)
        self.tree_puestos = ttk.Treeview(frm_tree_puestos, name="tree_puestos")
        self.tree_puestos.configure(
            height=14, selectmode="browse", show="headings")
        self.tree_puestos_cols = [
            'p_nombre',
            'p_area',
            'p_minimo',
            'p_maximo',
            'p_empleados',
            'p_prestaciones']
        self.tree_puestos_dcols = [
            'p_nombre',
            'p_area',
            'p_minimo',
            'p_maximo',
            'p_empleados',
            'p_prestaciones']
        self.tree_puestos.configure(
            columns=self.tree_puestos_cols,
            displaycolumns=self.tree_puestos_dcols)
        self.tree_puestos.column(
            "p_nombre",
            anchor="w",
            stretch=False,
            width=200,
            minwidth=40)
        self.tree_puestos.column(
            "p_area",
            anchor="w",
            stretch=False,
            width=140,
            minwidth=40)
        self.tree_puestos.column(
            "p_minimo",
            anchor="e",
            stretch=False,
            width=110,
            minwidth=40)
        self.tree_puestos.column(
            "p_maximo",
            anchor="e",
            stretch=False,
            width=110,
            minwidth=40)
        self.tree_puestos.column(
            "p_empleados",
            anchor="e",
            stretch=False,
            width=90,
            minwidth=40)
        self.tree_puestos.column(
            "p_prestaciones",
            anchor="w",
            stretch=True,
            width=320,
            minwidth=40)
        self.tree_puestos.heading("p_nombre", anchor="w", text='Puesto')
        self.tree_puestos.heading("p_area", anchor="w", text='Área')
        self.tree_puestos.heading(
            "p_minimo", anchor="e", text='Salario mínimo')
        self.tree_puestos.heading(
            "p_maximo", anchor="e", text='Salario máximo')
        self.tree_puestos.heading("p_empleados", anchor="e", text='Empleados')
        self.tree_puestos.heading(
            "p_prestaciones",
            anchor="w",
            text='Prestaciones')
        self.tree_puestos.grid(column=0, row=0, sticky="nsew")
        self.tree_puestos.bind(
            "<<TreeviewSelect>>",
            self.on_elegir_puesto,
            add="")
        self.tree_puestos_barra = ttk.Scrollbar(
            frm_tree_puestos, name="tree_puestos_barra")
        self.tree_puestos_barra.configure(orient="vertical")
        self.tree_puestos_barra.grid(column=1, row=0, sticky="ns")
        frm_tree_puestos.grid(column=0, pady=6, row=1, sticky="nsew")
        frm_tree_puestos.rowconfigure(0, weight=1)
        frm_tree_puestos.columnconfigure(0, weight=1)
        frm_datos_pue = ttk.Labelframe(frm_puestos)
        frm_datos_pue.configure(padding=8, text='Datos del puesto')
        lbl_frm_datos_pue_0 = ttk.Label(frm_datos_pue)
        lbl_frm_datos_pue_0.configure(text='Nombre')
        lbl_frm_datos_pue_0.grid(column=0, padx=4, pady=2, row=0, sticky="w")
        self.ent_puesto_nombre = ttk.Entry(
            frm_datos_pue, name="ent_puesto_nombre")
        self.ent_puesto_nombre.configure(width=26)
        self.ent_puesto_nombre.grid(
            column=1, padx=4, pady=2, row=0, sticky="ew")
        lbl_frm_datos_pue_1 = ttk.Label(frm_datos_pue)
        lbl_frm_datos_pue_1.configure(text='Área')
        lbl_frm_datos_pue_1.grid(column=2, padx=4, pady=2, row=0, sticky="w")
        self.cmb_puesto_area = ttk.Combobox(
            frm_datos_pue, name="cmb_puesto_area")
        self.cmb_puesto_area.configure(state="readonly", width=20)
        self.cmb_puesto_area.grid(column=3, padx=4, pady=2, row=0, sticky="ew")
        lbl_frm_datos_pue_2 = ttk.Label(frm_datos_pue)
        lbl_frm_datos_pue_2.configure(text='Salario mínimo')
        lbl_frm_datos_pue_2.grid(column=4, padx=4, pady=2, row=0, sticky="w")
        self.ent_salario_minimo = ttk.Entry(
            frm_datos_pue, name="ent_salario_minimo")
        self.ent_salario_minimo.configure(width=10)
        self.ent_salario_minimo.grid(
            column=5, padx=4, pady=2, row=0, sticky="ew")
        lbl_frm_datos_pue_3 = ttk.Label(frm_datos_pue)
        lbl_frm_datos_pue_3.configure(text='Salario máximo')
        lbl_frm_datos_pue_3.grid(column=6, padx=4, pady=2, row=0, sticky="w")
        self.ent_salario_maximo = ttk.Entry(
            frm_datos_pue, name="ent_salario_maximo")
        self.ent_salario_maximo.configure(width=10)
        self.ent_salario_maximo.grid(
            column=7, padx=4, pady=2, row=0, sticky="ew")
        lbl_frm_datos_pue_4 = ttk.Label(frm_datos_pue)
        lbl_frm_datos_pue_4.configure(text='Prestaciones que otorga')
        lbl_frm_datos_pue_4.grid(column=0, padx=4, pady=2, row=1, sticky="w")
        self.lst_prestaciones = tk.Listbox(
            frm_datos_pue, name="lst_prestaciones")
        self.lst_prestaciones.configure(
            exportselection=False,
            height=4,
            selectmode="multiple",
            width=30)
        self.lst_prestaciones.grid(
            column=1, padx=4, pady=2, row=1, sticky="ew")
        frm_datos_pue.grid(column=0, row=2, sticky="ew")
        frm_datos_pue.columnconfigure(1, weight=1)
        frm_datos_pue.columnconfigure(3, weight=1)
        frm_datos_pue.columnconfigure(5, weight=1)
        frm_datos_pue.columnconfigure(7, weight=1)
        frm_botones_pue = ttk.Frame(frm_puestos)
        btn_nuevo_pue = ttk.Button(frm_botones_pue)
        btn_nuevo_pue.configure(text='Nuevo')
        btn_nuevo_pue.grid(column=0, padx=4, pady=2, row=0)
        btn_nuevo_pue.configure(command=self.on_nuevo_puesto)
        btn_guardar_pue = ttk.Button(frm_botones_pue)
        btn_guardar_pue.configure(text='Guardar')
        btn_guardar_pue.grid(column=1, padx=4, pady=2, row=0)
        btn_guardar_pue.configure(command=self.on_guardar_puesto)
        self.lbl_mensaje_pue = ttk.Label(
            frm_botones_pue, name="lbl_mensaje_pue")
        self.lbl_mensaje_pue.configure(text=None)
        self.lbl_mensaje_pue.grid(column=2, padx=10, row=0, sticky="w")
        frm_botones_pue.grid(column=0, pady=6, row=3, sticky="ew")
        frm_botones_pue.columnconfigure(2, weight=1)
        frm_puestos.rowconfigure(1, weight=1)
        frm_puestos.columnconfigure(0, weight=1)
        self.pestanas.add(frm_puestos, text='Puestos')
        frm_nomina = ttk.Frame(self.pestanas)
        frm_nomina.configure(padding=10)
        frm_semana = ttk.Labelframe(frm_nomina)
        frm_semana.configure(padding=6, text='Semana')
        self.cmb_semana = ttk.Combobox(frm_semana, name="cmb_semana")
        self.cmb_semana.configure(state="readonly", width=42)
        self.cmb_semana.grid(column=0, padx=4, pady=2, row=0, sticky="ew")
        btn_ver_semana = ttk.Button(frm_semana)
        btn_ver_semana.configure(text='Ver')
        btn_ver_semana.grid(column=1, padx=4, pady=2, row=0)
        btn_ver_semana.configure(command=self.on_ver_semana)
        self.btn_generar = ttk.Button(frm_semana, name="btn_generar")
        self.btn_generar.configure(text='Generar nómina')
        self.btn_generar.grid(column=2, padx=4, pady=2, row=0)
        self.btn_generar.configure(command=self.on_generar_nomina)
        self.btn_pagar = ttk.Button(frm_semana, name="btn_pagar")
        self.btn_pagar.configure(text='Marcar como pagada')
        self.btn_pagar.grid(column=3, padx=4, pady=2, row=0)
        self.btn_pagar.configure(command=self.on_marcar_pagada)
        btn_recibo = ttk.Button(frm_semana)
        btn_recibo.configure(text='Recibo PDF')
        btn_recibo.grid(column=4, padx=4, pady=2, row=0)
        btn_recibo.configure(command=self.on_recibo_pdf)
        btn_recibos_semana = ttk.Button(frm_semana)
        btn_recibos_semana.configure(text='Recibos de la semana')
        btn_recibos_semana.grid(column=5, padx=4, pady=2, row=0)
        btn_recibos_semana.configure(command=self.on_recibos_semana_pdf)
        btn_respaldo = ttk.Button(frm_semana)
        btn_respaldo.configure(text='Respaldo .sql')
        btn_respaldo.grid(column=6, padx=4, pady=2, row=0)
        btn_respaldo.configure(command=self.on_respaldo)
        self.lbl_estado_semana = ttk.Label(
            frm_semana, name="lbl_estado_semana")
        self.lbl_estado_semana.configure(text=None)
        self.lbl_estado_semana.grid(column=7, padx=10, row=0, sticky="w")
        frm_semana.grid(column=0, row=0, sticky="ew")
        frm_semana.columnconfigure(7, weight=1)
        frm_tree_pagos = ttk.Frame(frm_nomina)
        self.tree_pagos = ttk.Treeview(frm_tree_pagos, name="tree_pagos")
        self.tree_pagos.configure(
            height=12,
            selectmode="browse",
            show="headings")
        self.tree_pagos_cols = [
            'g_numero',
            'g_nombre',
            'g_puesto',
            'g_dias',
            'g_percepciones',
            'g_deducciones',
            'g_neto']
        self.tree_pagos_dcols = [
            'g_numero',
            'g_nombre',
            'g_puesto',
            'g_dias',
            'g_percepciones',
            'g_deducciones',
            'g_neto']
        self.tree_pagos.configure(
            columns=self.tree_pagos_cols,
            displaycolumns=self.tree_pagos_dcols)
        self.tree_pagos.column(
            "g_numero",
            anchor="w",
            stretch=False,
            width=70,
            minwidth=40)
        self.tree_pagos.column(
            "g_nombre",
            anchor="w",
            stretch=True,
            width=260,
            minwidth=40)
        self.tree_pagos.column(
            "g_puesto",
            anchor="w",
            stretch=False,
            width=170,
            minwidth=40)
        self.tree_pagos.column(
            "g_dias",
            anchor="e",
            stretch=False,
            width=70,
            minwidth=40)
        self.tree_pagos.column(
            "g_percepciones",
            anchor="e",
            stretch=False,
            width=110,
            minwidth=40)
        self.tree_pagos.column(
            "g_deducciones",
            anchor="e",
            stretch=False,
            width=110,
            minwidth=40)
        self.tree_pagos.column(
            "g_neto",
            anchor="e",
            stretch=False,
            width=110,
            minwidth=40)
        self.tree_pagos.heading("g_numero", anchor="w", text='Número')
        self.tree_pagos.heading("g_nombre", anchor="w", text='Empleado')
        self.tree_pagos.heading("g_puesto", anchor="w", text='Puesto')
        self.tree_pagos.heading("g_dias", anchor="e", text='Días')
        self.tree_pagos.heading(
            "g_percepciones",
            anchor="e",
            text='Percepciones')
        self.tree_pagos.heading(
            "g_deducciones",
            anchor="e",
            text='Deducciones')
        self.tree_pagos.heading("g_neto", anchor="e", text='Neto')
        self.tree_pagos.grid(column=0, row=0, sticky="nsew")
        self.tree_pagos.bind("<<TreeviewSelect>>", self.on_elegir_pago, add="")
        self.tree_pagos_barra = ttk.Scrollbar(
            frm_tree_pagos, name="tree_pagos_barra")
        self.tree_pagos_barra.configure(orient="vertical")
        self.tree_pagos_barra.grid(column=1, row=0, sticky="ns")
        frm_tree_pagos.grid(column=0, pady=6, row=1, sticky="nsew")
        frm_tree_pagos.rowconfigure(0, weight=1)
        frm_tree_pagos.columnconfigure(0, weight=1)
        frm_detalle = ttk.Labelframe(frm_nomina)
        frm_detalle.configure(padding=6, text='Detalle del pago')
        self.txt_detalle = tk.Text(frm_detalle, name="txt_detalle")
        self.txt_detalle.configure(
            font="{Consolas} 10", height=11, wrap="word")
        self.txt_detalle.grid(column=0, row=0, sticky="nsew")
        frm_detalle.grid(column=0, row=2, sticky="nsew")
        frm_detalle.rowconfigure(0, weight=1)
        frm_detalle.columnconfigure(0, weight=1)
        self.lbl_totales = ttk.Label(frm_nomina, name="lbl_totales")
        self.lbl_totales.configure(text=None)
        self.lbl_totales.grid(column=0, pady=6, row=3, sticky="w")
        frm_nomina.rowconfigure(1, weight=1)
        frm_nomina.rowconfigure(2, weight=1)
        frm_nomina.columnconfigure(0, weight=1)
        self.pestanas.add(frm_nomina, text='Nómina')
        self.pestanas.pack(expand=True, fill="both", padx=6, pady=6)

        # Main widget
        self.mainwindow = self.ventana

    def run(self):
        self.mainwindow.mainloop()

    def on_filtrar_empleados(self):
        pass

    def on_quitar_filtros_empleados(self):
        pass

    def on_elegir_empleado(self, event=None):
        pass

    def on_nuevo_empleado(self):
        pass

    def on_guardar_empleado(self):
        pass

    def on_baja_empleado(self):
        pass

    def on_filtrar_puestos(self):
        pass

    def on_quitar_filtros_puestos(self):
        pass

    def on_elegir_puesto(self, event=None):
        pass

    def on_nuevo_puesto(self):
        pass

    def on_guardar_puesto(self):
        pass

    def on_ver_semana(self):
        pass

    def on_generar_nomina(self):
        pass

    def on_marcar_pagada(self):
        pass

    def on_recibo_pdf(self):
        pass

    def on_recibos_semana_pdf(self):
        pass

    def on_respaldo(self):
        pass

    def on_elegir_pago(self, event=None):
        pass


if __name__ == "__main__":
    app = RayaUI()
    app.run()
