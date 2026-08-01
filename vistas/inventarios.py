import tkinter as tk
from tkinter import ttk, messagebox

from controladores.inventario_controller import InventarioController
from modelos.movimiento_inventario import MovimientoInventario


class VistaInventario(tk.Frame):

    def __init__(self, parent):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = InventarioController()

        # Producto seleccionado
        self.id_producto = None

        # Variables de búsqueda
        self.texto_busqueda = tk.StringVar()
        self.incluir_inactivos = tk.BooleanVar(value=False)
        self.filtro_actual = tk.StringVar(value="Todos los productos")

        # Datos del producto seleccionado
        self.producto_seleccionado = tk.StringVar(
            value="Ningún producto seleccionado"
        )
        self.existencia_actual = tk.StringVar(value="0")
        self.existencia_minima = tk.StringVar(value="5")

        # Movimiento de inventario
        self.tipo_movimiento = tk.StringVar(value="Entrada")
        self.cantidad_movimiento = tk.StringVar()
        self.motivo_movimiento = tk.StringVar()

        # Filtros del historial
        self.filtro_tipo_movimiento = tk.StringVar(value="Todos")
        self.buscar_movimiento = tk.StringVar()
        self.solo_producto_seleccionado = tk.BooleanVar(value=False)

        # Crear la zona desplazable antes de la interfaz
        self.crear_area_scroll()
        self.crear_interfaz()

        # Cargar información
        self.cargar_inventario()
        self.cargar_movimientos()
        self.actualizar_resumen()

        # Activar rueda del mouse
        self.activar_scroll_rueda(
            self.contenido
        )

    # ==================================================
    # ÁREA CON SCROLL
    # ==================================================

    def crear_area_scroll(self):

        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            self,
            bg="#f9fafb",
            highlightthickness=0
        )

        self.canvas.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.scroll_pagina = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview
        )

        self.scroll_pagina.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.canvas.configure(
            yscrollcommand=self.scroll_pagina.set
        )

        self.contenido = tk.Frame(
            self.canvas,
            bg="#f9fafb"
        )

        self.ventana_canvas = self.canvas.create_window(
            (0, 0),
            window=self.contenido,
            anchor="nw"
        )

        self.contenido.bind(
            "<Configure>",
            self.actualizar_area_scroll
        )

        self.canvas.bind(
            "<Configure>",
            self.ajustar_ancho_contenido
        )

    def actualizar_area_scroll(self, event=None):

        region = self.canvas.bbox("all")

        if region is not None:

            self.canvas.configure(
                scrollregion=region
            )

    def ajustar_ancho_contenido(self, event):

        self.canvas.itemconfigure(
            self.ventana_canvas,
            width=event.width
        )

    def desplazar_con_rueda(self, event):

        delta = getattr(event, "delta", 0)
        numero = getattr(event, "num", None)

        if delta:

            self.canvas.yview_scroll(
                int(-1 * (delta / 120)),
                "units"
            )

        elif numero == 4:

            self.canvas.yview_scroll(
                -1,
                "units"
            )

        elif numero == 5:

            self.canvas.yview_scroll(
                1,
                "units"
            )

        return "break"

    def activar_scroll_rueda(self, widget):

        # La tabla conserva su propio desplazamiento
        if not isinstance(widget, ttk.Treeview):

            widget.bind(
                "<MouseWheel>",
                self.desplazar_con_rueda,
                add="+"
            )

            widget.bind(
                "<Button-4>",
                self.desplazar_con_rueda,
                add="+"
            )

            widget.bind(
                "<Button-5>",
                self.desplazar_con_rueda,
                add="+"
            )

        for hijo in widget.winfo_children():

            self.activar_scroll_rueda(
                hijo
            )

    # ==================================================
    # CREAR INTERFAZ
    # ==================================================

    def crear_interfaz(self):

        self.contenido.columnconfigure(
            0,
            weight=1
        )

        self.crear_titulo()
        self.crear_resumen()
        self.crear_busqueda()
        self.crear_tabla_inventario()
        self.crear_formulario_movimiento()
        self.crear_historial_movimientos()

    # ==================================================
    # TÍTULO
    # ==================================================

    def crear_titulo(self):

        frame_titulo = tk.Frame(
            self.contenido,
            bg="#f9fafb"
        )

        frame_titulo.grid(
            row=0,
            column=0,
            padx=25,
            pady=(20, 10),
            sticky="ew"
        )

        tk.Label(
            frame_titulo,
            text="Control de Inventario",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text=(
                "Consulte existencias, registre ajustes "
                "y revise el historial de movimientos."
            ),
            font=("Arial", 11),
            bg="#f9fafb",
            fg="#4b5563"
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

    # ==================================================
    # RESUMEN
    # ==================================================

    def crear_resumen(self):

        frame_resumen = tk.Frame(
            self.contenido,
            bg="#f9fafb"
        )

        frame_resumen.grid(
            row=1,
            column=0,
            padx=25,
            pady=10,
            sticky="ew"
        )

        for columna in range(4):

            frame_resumen.columnconfigure(
                columna,
                weight=1
            )

        self.lbl_total_productos = self.crear_tarjeta(
            frame_resumen,
            columna=0,
            titulo="Productos activos",
            valor="0"
        )

        self.lbl_agotados = self.crear_tarjeta(
            frame_resumen,
            columna=1,
            titulo="Productos agotados",
            valor="0"
        )

        self.lbl_existencia_minima = self.crear_tarjeta(
            frame_resumen,
            columna=2,
            titulo="Existencia mínima",
            valor="0"
        )

        self.lbl_unidades = self.crear_tarjeta(
            frame_resumen,
            columna=3,
            titulo="Unidades disponibles",
            valor="0"
        )

    def crear_tarjeta(
        self,
        parent,
        columna,
        titulo,
        valor
    ):

        tarjeta = ttk.LabelFrame(
            parent,
            text=titulo,
            padding=15
        )

        tarjeta.grid(
            row=0,
            column=columna,
            padx=5,
            sticky="nsew"
        )

        etiqueta = ttk.Label(
            tarjeta,
            text=valor,
            font=("Arial", 18, "bold")
        )

        etiqueta.pack()

        return etiqueta

    def actualizar_resumen(self):

        resumen = self.controller.obtener_resumen()

        self.lbl_total_productos.configure(
            text=str(
                resumen["total_productos"]
            )
        )

        self.lbl_agotados.configure(
            text=str(
                resumen["agotados"]
            )
        )

        self.lbl_existencia_minima.configure(
            text=str(
                resumen["existencia_minima"]
            )
        )

        self.lbl_unidades.configure(
            text=str(
                resumen["unidades_disponibles"]
            )
        )

    # ==================================================
    # BÚSQUEDA Y FILTROS
    # ==================================================

    def crear_busqueda(self):

        frame_busqueda = ttk.LabelFrame(
            self.contenido,
            text="Buscar y filtrar inventario",
            padding=12
        )

        frame_busqueda.grid(
            row=2,
            column=0,
            padx=25,
            pady=10,
            sticky="ew"
        )

        frame_busqueda.columnconfigure(
            0,
            weight=1
        )

        self.entry_busqueda = ttk.Entry(
            frame_busqueda,
            textvariable=self.texto_busqueda
        )

        self.entry_busqueda.grid(
            row=0,
            column=0,
            padx=(0, 5),
            sticky="ew"
        )

        ttk.Button(
            frame_busqueda,
            text="Buscar",
            command=self.buscar_inventario
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_busqueda,
            text="Mostrar todos",
            command=self.mostrar_todos
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        ttk.Button(
            frame_busqueda,
            text="Agotados",
            command=self.mostrar_agotados
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        ttk.Button(
            frame_busqueda,
            text="Existencia mínima",
            command=self.mostrar_existencia_minima
        ).grid(
            row=0,
            column=4,
            padx=5
        )

        ttk.Checkbutton(
            frame_busqueda,
            text="Incluir productos inactivos",
            variable=self.incluir_inactivos,
            command=self.aplicar_filtro_actual
        ).grid(
            row=1,
            column=0,
            columnspan=3,
            pady=(10, 0),
            sticky="w"
        )

        ttk.Label(
            frame_busqueda,
            textvariable=self.filtro_actual,
            font=("Arial", 10, "bold")
        ).grid(
            row=1,
            column=3,
            columnspan=2,
            pady=(10, 0),
            sticky="e"
        )

        self.entry_busqueda.bind(
            "<Return>",
            lambda event: self.buscar_inventario()
        )

    # ==================================================
    # TABLA DE INVENTARIO
    # ==================================================

    def crear_tabla_inventario(self):

        frame_tabla = ttk.LabelFrame(
            self.contenido,
            text="Existencias registradas",
            padding=10
        )

        frame_tabla.grid(
            row=3,
            column=0,
            padx=25,
            pady=10,
            sticky="ew"
        )

        frame_tabla.columnconfigure(
            0,
            weight=1
        )

        columnas = (
            "ID",
            "Código",
            "Producto",
            "Categoría",
            "Existencia",
            "Mínimo",
            "Inventario",
            "ProductoEstado"
        )

        self.tabla_inventario = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse",
            height=10
        )

        encabezados = {
            "ID": "ID",
            "Código": "Código",
            "Producto": "Producto",
            "Categoría": "Categoría",
            "Existencia": "Existencia",
            "Mínimo": "Mínimo",
            "Inventario": "Estado inventario",
            "ProductoEstado": "Estado producto"
        }

        for columna in columnas:

            self.tabla_inventario.heading(
                columna,
                text=encabezados[columna]
            )

        self.tabla_inventario.column(
            "ID",
            width=60,
            anchor="center",
            stretch=False
        )

        self.tabla_inventario.column(
            "Código",
            width=110,
            anchor="center"
        )

        self.tabla_inventario.column(
            "Producto",
            width=200,
            anchor="w"
        )

        self.tabla_inventario.column(
            "Categoría",
            width=160,
            anchor="w"
        )

        self.tabla_inventario.column(
            "Existencia",
            width=90,
            anchor="center"
        )

        self.tabla_inventario.column(
            "Mínimo",
            width=80,
            anchor="center"
        )

        self.tabla_inventario.column(
            "Inventario",
            width=130,
            anchor="center"
        )

        self.tabla_inventario.column(
            "ProductoEstado",
            width=110,
            anchor="center"
        )

        self.tabla_inventario.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll_vertical = ttk.Scrollbar(
            frame_tabla,
            orient="vertical",
            command=self.tabla_inventario.yview
        )

        scroll_vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scroll_horizontal = ttk.Scrollbar(
            frame_tabla,
            orient="horizontal",
            command=self.tabla_inventario.xview
        )

        scroll_horizontal.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        self.tabla_inventario.configure(
            yscrollcommand=scroll_vertical.set,
            xscrollcommand=scroll_horizontal.set
        )

        self.tabla_inventario.bind(
            "<<TreeviewSelect>>",
            self.seleccionar_producto
        )

        # Colores según existencia
        self.tabla_inventario.tag_configure(
            "agotado",
            background="#fee2e2"
        )

        self.tabla_inventario.tag_configure(
            "minimo",
            background="#fef3c7"
        )

        self.tabla_inventario.tag_configure(
            "disponible",
            background="#dcfce7"
        )

        self.tabla_inventario.tag_configure(
            "inactivo",
            background="#e5e7eb"
        )

    # ==================================================
    # FORMULARIO DE MOVIMIENTO
    # ==================================================

    def crear_formulario_movimiento(self):

        frame_movimiento = ttk.LabelFrame(
            self.contenido,
            text="Registrar movimiento manual",
            padding=15
        )

        frame_movimiento.grid(
            row=4,
            column=0,
            padx=25,
            pady=10,
            sticky="ew"
        )

        frame_movimiento.columnconfigure(
            1,
            weight=1
        )

        frame_movimiento.columnconfigure(
            3,
            weight=1
        )

        ttk.Label(
            frame_movimiento,
            text="Producto seleccionado:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        ttk.Label(
            frame_movimiento,
            textvariable=self.producto_seleccionado,
            font=("Arial", 10, "bold")
        ).grid(
            row=0,
            column=1,
            columnspan=3,
            pady=6,
            sticky="w"
        )

        ttk.Label(
            frame_movimiento,
            text="Existencia actual:"
        ).grid(
            row=1,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        ttk.Entry(
            frame_movimiento,
            textvariable=self.existencia_actual,
            state="readonly"
        ).grid(
            row=1,
            column=1,
            padx=(0, 20),
            pady=6,
            sticky="ew"
        )

        ttk.Label(
            frame_movimiento,
            text="Existencia mínima:"
        ).grid(
            row=1,
            column=2,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        frame_minimo = tk.Frame(
            frame_movimiento
        )

        frame_minimo.grid(
            row=1,
            column=3,
            pady=6,
            sticky="ew"
        )

        frame_minimo.columnconfigure(
            0,
            weight=1
        )

        ttk.Entry(
            frame_minimo,
            textvariable=self.existencia_minima
        ).grid(
            row=0,
            column=0,
            padx=(0, 5),
            sticky="ew"
        )

        ttk.Button(
            frame_minimo,
            text="Actualizar mínimo",
            command=self.actualizar_existencia_minima
        ).grid(
            row=0,
            column=1
        )

        ttk.Label(
            frame_movimiento,
            text="Tipo de movimiento:"
        ).grid(
            row=2,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.combo_tipo_movimiento = ttk.Combobox(
            frame_movimiento,
            textvariable=self.tipo_movimiento,
            values=(
                "Entrada",
                "Salida",
                "Ajuste"
            ),
            state="readonly"
        )

        self.combo_tipo_movimiento.grid(
            row=2,
            column=1,
            padx=(0, 20),
            pady=6,
            sticky="ew"
        )

        ttk.Label(
            frame_movimiento,
            text="Cantidad:"
        ).grid(
            row=2,
            column=2,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.entry_cantidad = ttk.Entry(
            frame_movimiento,
            textvariable=self.cantidad_movimiento
        )

        self.entry_cantidad.grid(
            row=2,
            column=3,
            pady=6,
            sticky="ew"
        )

        ttk.Label(
            frame_movimiento,
            text="Motivo:"
        ).grid(
            row=3,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        ttk.Entry(
            frame_movimiento,
            textvariable=self.motivo_movimiento
        ).grid(
            row=3,
            column=1,
            columnspan=3,
            pady=6,
            sticky="ew"
        )

        ttk.Label(
            frame_movimiento,
            text=(
                "Entrada suma unidades. Salida resta unidades. "
                "Ajuste establece la existencia exacta."
            ),
            foreground="#4b5563"
        ).grid(
            row=4,
            column=0,
            columnspan=4,
            pady=(5, 10),
            sticky="w"
        )

        frame_botones = tk.Frame(
            frame_movimiento
        )

        frame_botones.grid(
            row=5,
            column=0,
            columnspan=4,
            sticky="w"
        )

        ttk.Button(
            frame_botones,
            text="Registrar movimiento",
            command=self.registrar_movimiento
        ).grid(
            row=0,
            column=0,
            padx=(0, 5)
        )

        ttk.Button(
            frame_botones,
            text="Limpiar movimiento",
            command=self.limpiar_movimiento
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Quitar selección",
            command=self.limpiar_seleccion
        ).grid(
            row=0,
            column=2,
            padx=5
        )

    # ==================================================
    # HISTORIAL
    # ==================================================

    def crear_historial_movimientos(self):

        frame_historial = ttk.LabelFrame(
            self.contenido,
            text="Historial de movimientos",
            padding=10
        )

        frame_historial.grid(
            row=5,
            column=0,
            padx=25,
            pady=(10, 25),
            sticky="ew"
        )

        frame_historial.columnconfigure(
            0,
            weight=1
        )

        frame_filtros = tk.Frame(
            frame_historial
        )

        frame_filtros.grid(
            row=0,
            column=0,
            columnspan=2,
            pady=(0, 10),
            sticky="ew"
        )

        frame_filtros.columnconfigure(
            0,
            weight=1
        )

        ttk.Entry(
            frame_filtros,
            textvariable=self.buscar_movimiento
        ).grid(
            row=0,
            column=0,
            padx=(0, 5),
            sticky="ew"
        )

        ttk.Combobox(
            frame_filtros,
            textvariable=self.filtro_tipo_movimiento,
            values=(
                "Todos",
                "Entrada",
                "Salida",
                "Ajuste"
            ),
            state="readonly",
            width=15
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Checkbutton(
            frame_filtros,
            text="Solo producto seleccionado",
            variable=self.solo_producto_seleccionado,
            command=self.cargar_movimientos
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        ttk.Button(
            frame_filtros,
            text="Buscar",
            command=self.cargar_movimientos
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        ttk.Button(
            frame_filtros,
            text="Limpiar filtros",
            command=self.limpiar_filtros_movimientos
        ).grid(
            row=0,
            column=4,
            padx=(5, 0)
        )

        columnas = (
            "ID",
            "Código",
            "Producto",
            "Tipo",
            "Cantidad",
            "Fecha",
            "Motivo"
        )

        self.tabla_movimientos = ttk.Treeview(
            frame_historial,
            columns=columnas,
            show="headings",
            height=9
        )

        for columna in columnas:

            self.tabla_movimientos.heading(
                columna,
                text=columna
            )

        self.tabla_movimientos.column(
            "ID",
            width=60,
            anchor="center",
            stretch=False
        )

        self.tabla_movimientos.column(
            "Código",
            width=100,
            anchor="center"
        )

        self.tabla_movimientos.column(
            "Producto",
            width=180,
            anchor="w"
        )

        self.tabla_movimientos.column(
            "Tipo",
            width=90,
            anchor="center"
        )

        self.tabla_movimientos.column(
            "Cantidad",
            width=80,
            anchor="center"
        )

        self.tabla_movimientos.column(
            "Fecha",
            width=150,
            anchor="center"
        )

        self.tabla_movimientos.column(
            "Motivo",
            width=300,
            anchor="w"
        )

        self.tabla_movimientos.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        scroll_vertical = ttk.Scrollbar(
            frame_historial,
            orient="vertical",
            command=self.tabla_movimientos.yview
        )

        scroll_vertical.grid(
            row=1,
            column=1,
            sticky="ns"
        )

        scroll_horizontal = ttk.Scrollbar(
            frame_historial,
            orient="horizontal",
            command=self.tabla_movimientos.xview
        )

        scroll_horizontal.grid(
            row=2,
            column=0,
            sticky="ew"
        )

        self.tabla_movimientos.configure(
            yscrollcommand=scroll_vertical.set,
            xscrollcommand=scroll_horizontal.set
        )

    # ==================================================
    # CARGAR INVENTARIO
    # ==================================================

    def cargar_inventario(self, inventarios=None):

        self.limpiar_tabla_inventario()

        if inventarios is None:

            inventarios = self.controller.listar_inventario(
                incluir_inactivos=self.incluir_inactivos.get()
            )

        for inventario in inventarios:

            estado_inventario = (
                inventario.obtener_estado_inventario()
            )

            estado_producto = (
                "Activo"
                if inventario.estado_producto
                else "Inactivo"
            )

            if not inventario.estado_producto:

                etiqueta = "inactivo"

            elif inventario.esta_agotado():

                etiqueta = "agotado"

            elif inventario.tiene_existencia_minima():

                etiqueta = "minimo"

            else:

                etiqueta = "disponible"

            self.tabla_inventario.insert(
                "",
                "end",
                values=(
                    inventario.id_producto,
                    inventario.codigo_producto,
                    inventario.nombre_producto,
                    inventario.nombre_categoria,
                    inventario.existencia_actual,
                    inventario.existencia_minima,
                    estado_inventario,
                    estado_producto
                ),
                tags=(etiqueta,)
            )

    def limpiar_tabla_inventario(self):

        for fila in self.tabla_inventario.get_children():

            self.tabla_inventario.delete(
                fila
            )

    # ==================================================
    # FILTROS DE INVENTARIO
    # ==================================================

    def buscar_inventario(self):

        texto = self.texto_busqueda.get().strip()

        inventarios = self.controller.buscar_inventario(
            texto=texto,
            incluir_inactivos=self.incluir_inactivos.get()
        )

        self.filtro_actual.set(
            "Resultados de búsqueda"
        )

        self.cargar_inventario(
            inventarios
        )

    def mostrar_todos(self):

        self.texto_busqueda.set("")

        self.filtro_actual.set(
            "Todos los productos"
        )

        inventarios = self.controller.listar_inventario(
            incluir_inactivos=self.incluir_inactivos.get()
        )

        self.cargar_inventario(
            inventarios
        )

    def mostrar_agotados(self):

        self.texto_busqueda.set("")

        self.filtro_actual.set(
            "Productos agotados"
        )

        inventarios = self.controller.listar_agotados(
            incluir_inactivos=self.incluir_inactivos.get()
        )

        self.cargar_inventario(
            inventarios
        )

    def mostrar_existencia_minima(self):

        self.texto_busqueda.set("")

        self.filtro_actual.set(
            "Productos con existencia mínima"
        )

        inventarios = (
            self.controller.listar_existencia_minima(
                incluir_inactivos=self.incluir_inactivos.get()
            )
        )

        self.cargar_inventario(
            inventarios
        )

    def aplicar_filtro_actual(self):

        filtro = self.filtro_actual.get()

        if filtro == "Productos agotados":

            self.mostrar_agotados()

        elif filtro == "Productos con existencia mínima":

            self.mostrar_existencia_minima()

        elif filtro == "Resultados de búsqueda":

            self.buscar_inventario()

        else:

            self.mostrar_todos()

    # ==================================================
    # SELECCIONAR PRODUCTO
    # ==================================================

    def seleccionar_producto(self, event=None):

        seleccion = self.tabla_inventario.selection()

        if not seleccion:
            return

        item = self.tabla_inventario.item(
            seleccion[0]
        )

        valores = item.get(
            "values",
            []
        )

        if not valores:
            return

        self.id_producto = int(
            valores[0]
        )

        inventario = (
            self.controller.obtener_inventario_producto(
                self.id_producto
            )
        )

        if inventario is None:

            messagebox.showerror(
                "Error",
                "No fue posible obtener el inventario del producto."
            )

            return

        self.producto_seleccionado.set(
            f"{inventario.codigo_producto} - "
            f"{inventario.nombre_producto}"
        )

        self.existencia_actual.set(
            str(inventario.existencia_actual)
        )

        self.existencia_minima.set(
            str(inventario.existencia_minima)
        )

        self.solo_producto_seleccionado.set(
            True
        )

        self.cargar_movimientos()

    # ==================================================
    # REGISTRAR MOVIMIENTO
    # ==================================================

    def registrar_movimiento(self):

        if self.id_producto is None:

            messagebox.showwarning(
                "Producto no seleccionado",
                "Seleccione un producto de la tabla."
            )

            return

        tipo = self.tipo_movimiento.get()
        cantidad = self.cantidad_movimiento.get().strip()
        motivo = self.motivo_movimiento.get().strip()

        if tipo == "Ajuste":

            mensaje_confirmacion = (
                "El ajuste reemplazará la existencia actual "
                "por la cantidad ingresada.\n\n"
                "¿Desea continuar?"
            )

        else:

            mensaje_confirmacion = (
                f"¿Desea registrar una {tipo.lower()} "
                f"de {cantidad or '0'} unidades?"
            )

        respuesta = messagebox.askyesno(
            "Confirmar movimiento",
            mensaje_confirmacion
        )

        if not respuesta:
            return

        movimiento = MovimientoInventario(
            id_producto=self.id_producto,
            tipo_movimiento=tipo,
            cantidad=cantidad,
            motivo=motivo
        )

        exito, mensaje = (
            self.controller.registrar_movimiento(
                movimiento
            )
        )

        if exito:

            messagebox.showinfo(
                "Movimiento registrado",
                mensaje
            )

            self.limpiar_movimiento()
            self.refrescar_datos()

        else:

            messagebox.showwarning(
                "No fue posible registrar",
                mensaje
            )

    # ==================================================
    # ACTUALIZAR EXISTENCIA MÍNIMA
    # ==================================================

    def actualizar_existencia_minima(self):

        if self.id_producto is None:

            messagebox.showwarning(
                "Producto no seleccionado",
                "Seleccione un producto de la tabla."
            )

            return

        nueva_existencia = (
            self.existencia_minima.get().strip()
        )

        respuesta = messagebox.askyesno(
            "Actualizar existencia mínima",
            (
                "¿Desea actualizar la existencia mínima "
                "del producto seleccionado?"
            )
        )

        if not respuesta:
            return

        exito, mensaje = (
            self.controller.actualizar_existencia_minima(
                self.id_producto,
                nueva_existencia
            )
        )

        if exito:

            messagebox.showinfo(
                "Existencia mínima",
                mensaje
            )

            self.refrescar_datos()

        else:

            messagebox.showwarning(
                "No fue posible actualizar",
                mensaje
            )

    # ==================================================
    # HISTORIAL DE MOVIMIENTOS
    # ==================================================

    def cargar_movimientos(self):

        self.limpiar_tabla_movimientos()

        tipo = self.filtro_tipo_movimiento.get()

        if tipo == "Todos":
            tipo = None

        id_producto = None

        if (
            self.solo_producto_seleccionado.get()
            and self.id_producto is not None
        ):

            id_producto = self.id_producto

        movimientos = self.controller.listar_movimientos(
            id_producto=id_producto,
            tipo_movimiento=tipo,
            texto=self.buscar_movimiento.get().strip(),
            limite=300
        )

        for movimiento in movimientos:

            fecha = movimiento.fecha

            if hasattr(fecha, "strftime"):

                fecha_texto = fecha.strftime(
                    "%d/%m/%Y %H:%M"
                )

            else:

                fecha_texto = str(
                    fecha or ""
                )

            self.tabla_movimientos.insert(
                "",
                "end",
                values=(
                    movimiento.id_movimiento,
                    movimiento.codigo_producto,
                    movimiento.nombre_producto,
                    movimiento.tipo_movimiento,
                    movimiento.cantidad,
                    fecha_texto,
                    movimiento.motivo
                )
            )

    def limpiar_tabla_movimientos(self):

        for fila in self.tabla_movimientos.get_children():

            self.tabla_movimientos.delete(
                fila
            )

    def limpiar_filtros_movimientos(self):

        self.buscar_movimiento.set("")
        self.filtro_tipo_movimiento.set("Todos")
        self.solo_producto_seleccionado.set(False)

        self.cargar_movimientos()

    # ==================================================
    # ACTUALIZAR DATOS
    # ==================================================

    def refrescar_datos(self):

        self.aplicar_filtro_actual()
        self.actualizar_resumen()
        self.cargar_movimientos()
        self.actualizar_producto_seleccionado()

    def actualizar_producto_seleccionado(self):

        if self.id_producto is None:
            return

        inventario = (
            self.controller.obtener_inventario_producto(
                self.id_producto
            )
        )

        if inventario is None:
            return

        self.producto_seleccionado.set(
            f"{inventario.codigo_producto} - "
            f"{inventario.nombre_producto}"
        )

        self.existencia_actual.set(
            str(inventario.existencia_actual)
        )

        self.existencia_minima.set(
            str(inventario.existencia_minima)
        )

    # ==================================================
    # LIMPIAR
    # ==================================================

    def limpiar_movimiento(self):

        self.tipo_movimiento.set("Entrada")
        self.cantidad_movimiento.set("")
        self.motivo_movimiento.set("")

        self.entry_cantidad.focus_set()

    def limpiar_seleccion(self):

        self.id_producto = None

        self.producto_seleccionado.set(
            "Ningún producto seleccionado"
        )

        self.existencia_actual.set("0")
        self.existencia_minima.set("5")

        self.solo_producto_seleccionado.set(
            False
        )

        for item in self.tabla_inventario.selection():

            self.tabla_inventario.selection_remove(
                item
            )

        self.limpiar_movimiento()
        self.cargar_movimientos()