import tkinter as tk
from tkinter import ttk, messagebox

from modelos.producto import Producto
from controladores.producto_controller import ProductoController


class VistaProductos(tk.Frame):

    def __init__(self, parent):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = ProductoController()

        self.id_producto = None
        self.categorias_por_nombre = {}

        self.codigo = tk.StringVar()
        self.nombre = tk.StringVar()
        self.categoria = tk.StringVar()
        self.precio_compra = tk.StringVar()
        self.precio_venta = tk.StringVar()
        self.existencia_actual = tk.StringVar(value="0")
        self.existencia_minima = tk.StringVar(value="5")
        self.estado_producto = tk.StringVar(value="Activo")
        self.texto_busqueda = tk.StringVar()

        self.crear_area_scroll()
        self.crear_interfaz()
        self.cargar_categorias()
        self.cargar_productos()

        self.activar_scroll_rueda(self.contenido)

    # ======================================
    # ÁREA CON SCROLL
    # ======================================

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

        if event.delta:

            self.canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

        elif event.num == 4:

            self.canvas.yview_scroll(
                -1,
                "units"
            )

        elif event.num == 5:

            self.canvas.yview_scroll(
                1,
                "units"
            )

        return "break"

    def activar_scroll_rueda(self, widget):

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

    # ======================================
    # CREAR INTERFAZ
    # ======================================

    def crear_interfaz(self):

        self.contenido.columnconfigure(
            0,
            weight=1
        )

        # Aquí continúa todo el código
        # de tu método crear_interfaz()

        # ======================================
        # TÍTULO
        # ======================================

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
            text="Gestión de Productos",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text=(
                "Registre, modifique, active o desactive "
                "los productos del sistema."
            ),
            font=("Arial", 11),
            bg="#f9fafb",
            fg="#4b5563"
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

        # ======================================
        # FORMULARIO
        # ======================================

        frame_formulario = ttk.LabelFrame(
            self.contenido,
            text="Información del producto",
            padding=15
)
        frame_formulario.grid(
            row=1,
            column=0,
            padx=25,
            pady=10,
            sticky="ew"
        )

        frame_formulario.columnconfigure(1, weight=1)
        frame_formulario.columnconfigure(3, weight=1)

        # --------------------------------------
        # Código
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Código:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.entry_codigo = ttk.Entry(
            frame_formulario,
            textvariable=self.codigo
        )

        self.entry_codigo.grid(
            row=0,
            column=1,
            padx=(0, 20),
            pady=6,
            sticky="ew"
        )

        # --------------------------------------
        # Nombre
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Nombre:"
        ).grid(
            row=0,
            column=2,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.entry_nombre = ttk.Entry(
            frame_formulario,
            textvariable=self.nombre
        )

        self.entry_nombre.grid(
            row=0,
            column=3,
            pady=6,
            sticky="ew"
        )

        # --------------------------------------
        # Categoría
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Categoría:"
        ).grid(
            row=1,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        frame_categoria = tk.Frame(
            frame_formulario
        )

        frame_categoria.grid(
            row=1,
            column=1,
            padx=(0, 20),
            pady=6,
            sticky="ew"
        )

        frame_categoria.columnconfigure(
            0,
            weight=1
        )

        self.combo_categoria = ttk.Combobox(
            frame_categoria,
            textvariable=self.categoria,
            state="readonly"
        )

        self.combo_categoria.grid(
            row=0,
            column=0,
            padx=(0, 5),
            sticky="ew"
        )

        ttk.Button(
            frame_categoria,
            text="Actualizar",
            command=self.actualizar_categorias
        ).grid(
            row=0,
            column=1
        )

        # --------------------------------------
        # Estado
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Estado:"
        ).grid(
            row=1,
            column=2,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.combo_estado = ttk.Combobox(
            frame_formulario,
            textvariable=self.estado_producto,
            values=(
                "Activo",
                "Inactivo"
            ),
            state="readonly"
        )

        self.combo_estado.grid(
            row=1,
            column=3,
            pady=6,
            sticky="ew"
        )

        # --------------------------------------
        # Precio de compra
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Precio de compra:"
        ).grid(
            row=2,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.entry_precio_compra = ttk.Entry(
            frame_formulario,
            textvariable=self.precio_compra
        )

        self.entry_precio_compra.grid(
            row=2,
            column=1,
            padx=(0, 20),
            pady=6,
            sticky="ew"
        )

        # --------------------------------------
        # Precio de venta
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Precio de venta:"
        ).grid(
            row=2,
            column=2,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.entry_precio_venta = ttk.Entry(
            frame_formulario,
            textvariable=self.precio_venta
        )

        self.entry_precio_venta.grid(
            row=2,
            column=3,
            pady=6,
            sticky="ew"
        )

        # --------------------------------------
        # Existencia mínima
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Existencia mínima:"
        ).grid(
            row=3,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.entry_existencia_minima = ttk.Entry(
            frame_formulario,
            textvariable=self.existencia_minima
        )

        self.entry_existencia_minima.grid(
            row=3,
            column=1,
            padx=(0, 20),
            pady=6,
            sticky="ew"
        )

        # --------------------------------------
        # Existencia actual
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Existencia actual:"
        ).grid(
            row=3,
            column=2,
            padx=(0, 10),
            pady=6,
            sticky="w"
        )

        self.entry_existencia_actual = ttk.Entry(
            frame_formulario,
            textvariable=self.existencia_actual,
            state="readonly"
        )

        self.entry_existencia_actual.grid(
            row=3,
            column=3,
            pady=6,
            sticky="ew"
        )

        # --------------------------------------
        # Descripción
        # --------------------------------------

        ttk.Label(
            frame_formulario,
            text="Descripción:"
        ).grid(
            row=4,
            column=0,
            padx=(0, 10),
            pady=6,
            sticky="nw"
        )

        self.text_descripcion = tk.Text(
            frame_formulario,
            height=3,
            font=("Arial", 10),
            wrap="word"
        )

        self.text_descripcion.grid(
            row=4,
            column=1,
            columnspan=3,
            pady=6,
            sticky="ew"
        )

        # ======================================
        # BOTONES DEL FORMULARIO
        # ======================================

        frame_botones = tk.Frame(
            frame_formulario
        )

        frame_botones.grid(
            row=5,
            column=0,
            columnspan=4,
            pady=(15, 0),
            sticky="w"
        )

        ttk.Button(
            frame_botones,
            text="Guardar",
            command=self.guardar_producto
        ).grid(
            row=0,
            column=0,
            padx=(0, 5)
        )

        ttk.Button(
            frame_botones,
            text="Modificar",
            command=self.modificar_producto
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Activar",
            command=self.activar_producto
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Desactivar",
            command=self.desactivar_producto
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Limpiar",
            command=self.limpiar_formulario
        ).grid(
            row=0,
            column=4,
            padx=5
        )

        # ======================================
        # BÚSQUEDA
        # ======================================

        frame_busqueda = ttk.LabelFrame(
            self.contenido,
            text="Buscar producto",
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
            command=self.buscar_productos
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
            padx=(5, 0)
        )

        self.entry_busqueda.bind(
            "<Return>",
            lambda event: self.buscar_productos()
        )

        # ======================================
        # TABLA DE PRODUCTOS
        # ======================================

        frame_tabla = ttk.LabelFrame(
            self.contenido,
            text="Productos registrados",
            padding=10
)

        frame_tabla.grid(
            row=3,
            column=0,
            padx=25,
            pady=(10, 25),
            sticky="nsew"
        )

        frame_tabla.rowconfigure(
            0,
            weight=1
        )

        frame_tabla.columnconfigure(
            0,
            weight=1
        )

        columnas = (
            "ID",
            "Código",
            "Nombre",
            "Categoría",
            "Compra",
            "Venta",
            "Existencia",
            "Mínimo",
            "Estado"
        )

        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse"
        )

        encabezados = {
            "ID": "ID",
            "Código": "Código",
            "Nombre": "Nombre",
            "Categoría": "Categoría",
            "Compra": "Precio compra",
            "Venta": "Precio venta",
            "Existencia": "Existencia",
            "Mínimo": "Mínimo",
            "Estado": "Estado"
        }

        for columna in columnas:

            self.tabla.heading(
                columna,
                text=encabezados[columna]
            )

        self.tabla.column(
            "ID",
            width=60,
            minwidth=50,
            anchor="center",
            stretch=False
        )

        self.tabla.column(
            "Código",
            width=110,
            minwidth=90,
            anchor="center"
        )

        self.tabla.column(
            "Nombre",
            width=180,
            minwidth=130,
            anchor="w"
        )

        self.tabla.column(
            "Categoría",
            width=150,
            minwidth=120,
            anchor="w"
        )

        self.tabla.column(
            "Compra",
            width=110,
            minwidth=90,
            anchor="e"
        )

        self.tabla.column(
            "Venta",
            width=110,
            minwidth=90,
            anchor="e"
        )

        self.tabla.column(
            "Existencia",
            width=90,
            minwidth=80,
            anchor="center"
        )

        self.tabla.column(
            "Mínimo",
            width=80,
            minwidth=70,
            anchor="center"
        )

        self.tabla.column(
            "Estado",
            width=90,
            minwidth=80,
            anchor="center"
        )

        self.tabla.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # Barra vertical
        scroll_vertical = ttk.Scrollbar(
            frame_tabla,
            orient="vertical",
            command=self.tabla.yview
        )

        scroll_vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        # Barra horizontal
        scroll_horizontal = ttk.Scrollbar(
            frame_tabla,
            orient="horizontal",
            command=self.tabla.xview
        )

        scroll_horizontal.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        self.tabla.configure(
            yscrollcommand=scroll_vertical.set,
            xscrollcommand=scroll_horizontal.set
        )

        self.tabla.bind(
            "<<TreeviewSelect>>",
            self.seleccionar_producto
        )

        self.entry_codigo.focus_set()

    # ======================================
    # CARGAR CATEGORÍAS
    # ======================================

    def cargar_categorias(self):

        categorias = (
            self.controller.listar_categorias_activas()
        )

        self.categorias_por_nombre = {
            categoria.nombre_categoria:
                categoria.id_categoria
            for categoria in categorias
        }

        nombres = list(
            self.categorias_por_nombre.keys()
        )

        self.combo_categoria.configure(
            values=nombres
        )

        return categorias

    # ======================================
    # ACTUALIZAR CATEGORÍAS
    # ======================================

    def actualizar_categorias(self):

        categoria_actual = self.categoria.get()

        categorias = self.cargar_categorias()

        if categoria_actual in self.categorias_por_nombre:

            self.categoria.set(
                categoria_actual
            )

        elif categorias:

            self.categoria.set("")

        messagebox.showinfo(
            "Categorías actualizadas",
            "La lista de categorías activas fue actualizada."
        )

    # ======================================
    # OBTENER ID DE CATEGORÍA
    # ======================================

    def obtener_id_categoria(self):

        nombre_categoria = self.categoria.get()

        return self.categorias_por_nombre.get(
            nombre_categoria
        )

    # ======================================
    # CREAR PRODUCTO DESDE EL FORMULARIO
    # ======================================

    def obtener_producto_formulario(self):

        id_categoria = self.obtener_id_categoria()

        descripcion = self.text_descripcion.get(
            "1.0",
            "end-1c"
        ).strip()

        return Producto(
            id_producto=self.id_producto,
            codigo=self.codigo.get().strip(),
            nombre=self.nombre.get().strip(),
            descripcion=descripcion,
            id_categoria=id_categoria,
            precio_compra=self.precio_compra.get().strip(),
            precio_venta=self.precio_venta.get().strip(),
            existencia_minima=self.existencia_minima.get().strip(),
            existencia_actual=self.existencia_actual.get(),
            estado=(
                self.estado_producto.get() == "Activo"
            )
        )

    # ======================================
    # CARGAR PRODUCTOS
    # ======================================

    def cargar_productos(self, productos=None):

        self.limpiar_tabla()

        if productos is None:

            productos = self.controller.listar_productos(
                incluir_inactivos=True
            )

        for producto in productos:

            estado_texto = (
                "Activo"
                if producto.estado
                else "Inactivo"
            )

            self.tabla.insert(
                "",
                "end",
                values=(
                    producto.id_producto,
                    producto.codigo,
                    producto.nombre,
                    producto.nombre_categoria,
                    self.formatear_precio(
                        producto.precio_compra
                    ),
                    self.formatear_precio(
                        producto.precio_venta
                    ),
                    producto.existencia_actual,
                    producto.existencia_minima,
                    estado_texto
                )
            )

    # ======================================
    # FORMATEAR PRECIOS
    # ======================================

    def formatear_precio(self, precio):

        try:
            return f"{precio:.2f}"
        except (ValueError, TypeError):
            return str(precio)

    # ======================================
    # LIMPIAR TABLA
    # ======================================

    def limpiar_tabla(self):

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

    # ======================================
    # GUARDAR PRODUCTO
    # ======================================

    def guardar_producto(self):

        producto = self.obtener_producto_formulario()

        exito, mensaje = (
            self.controller.guardar_producto(
                producto
            )
        )

        if exito:

            messagebox.showinfo(
                "Producto registrado",
                mensaje
            )

            self.cargar_productos()
            self.limpiar_formulario()

        else:

            messagebox.showwarning(
                "No fue posible guardar",
                mensaje
            )

    # ======================================
    # MODIFICAR PRODUCTO
    # ======================================

    def modificar_producto(self):

        if self.id_producto is None:

            messagebox.showwarning(
                "Producto no seleccionado",
                "Seleccione un producto de la tabla."
            )

            return

        producto = self.obtener_producto_formulario()

        respuesta = messagebox.askyesno(
            "Modificar producto",
            "¿Desea modificar el producto seleccionado?"
        )

        if not respuesta:
            return

        exito, mensaje = (
            self.controller.actualizar_producto(
                producto
            )
        )

        if exito:

            messagebox.showinfo(
                "Producto modificado",
                mensaje
            )

            self.cargar_productos()
            self.limpiar_formulario()

        else:

            messagebox.showwarning(
                "No fue posible modificar",
                mensaje
            )

    # ======================================
    # ACTIVAR PRODUCTO
    # ======================================

    def activar_producto(self):

        if self.id_producto is None:

            messagebox.showwarning(
                "Producto no seleccionado",
                "Seleccione el producto que desea activar."
            )

            return

        if self.estado_producto.get() == "Activo":

            messagebox.showinfo(
                "Producto activo",
                "El producto seleccionado ya está activo."
            )

            return

        respuesta = messagebox.askyesno(
            "Activar producto",
            "¿Desea activar el producto seleccionado?"
        )

        if not respuesta:
            return

        exito, mensaje = (
            self.controller.activar_producto(
                self.id_producto
            )
        )

        if exito:

            messagebox.showinfo(
                "Producto activado",
                mensaje
            )

            self.cargar_productos()
            self.limpiar_formulario()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    # ======================================
    # DESACTIVAR PRODUCTO
    # ======================================

    def desactivar_producto(self):

        if self.id_producto is None:

            messagebox.showwarning(
                "Producto no seleccionado",
                (
                    "Seleccione el producto que "
                    "desea desactivar."
                )
            )

            return

        if self.estado_producto.get() == "Inactivo":

            messagebox.showinfo(
                "Producto inactivo",
                (
                    "El producto seleccionado "
                    "ya está inactivo."
                )
            )

            return

        respuesta = messagebox.askyesno(
            "Desactivar producto",
            (
                "¿Desea desactivar el producto seleccionado?\n\n"
                "El producto no será eliminado de la base de datos."
            )
        )

        if not respuesta:
            return

        exito, mensaje = (
            self.controller.desactivar_producto(
                self.id_producto
            )
        )

        if exito:

            messagebox.showinfo(
                "Producto desactivado",
                mensaje
            )

            self.cargar_productos()
            self.limpiar_formulario()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    # ======================================
    # BUSCAR PRODUCTOS
    # ======================================

    def buscar_productos(self):

        texto = self.texto_busqueda.get().strip()

        if not texto:

            self.cargar_productos()
            return

        productos = (
            self.controller.buscar_productos(
                texto
            )
        )

        self.cargar_productos(
            productos=productos
        )

        if not productos:

            messagebox.showinfo(
                "Sin resultados",
                (
                    "No se encontraron productos con "
                    "el código, nombre o categoría indicada."
                )
            )

    # ======================================
    # MOSTRAR TODOS
    # ======================================

    def mostrar_todos(self):

        self.texto_busqueda.set("")
        self.cargar_productos()

    # ======================================
    # SELECCIONAR PRODUCTO
    # ======================================

    def seleccionar_producto(self, event=None):

        seleccion = self.tabla.selection()

        if not seleccion:
            return

        item = self.tabla.item(
            seleccion[0]
        )

        valores = item.get(
            "values",
            []
        )

        if not valores:
            return

        id_producto = int(
            valores[0]
        )

        producto = self.controller.obtener_producto(
            id_producto
        )

        if producto is None:

            messagebox.showerror(
                "Error",
                "No fue posible cargar el producto seleccionado."
            )

            return

        self.id_producto = producto.id_producto

        self.codigo.set(
            producto.codigo
        )

        self.nombre.set(
            producto.nombre
        )

        self.precio_compra.set(
            self.formatear_precio(
                producto.precio_compra
            )
        )

        self.precio_venta.set(
            self.formatear_precio(
                producto.precio_venta
            )
        )

        self.existencia_actual.set(
            str(producto.existencia_actual)
        )

        self.existencia_minima.set(
            str(producto.existencia_minima)
        )

        self.estado_producto.set(
            "Activo"
            if producto.estado
            else "Inactivo"
        )

        # Si la categoría continúa activa,
        # ya estará disponible en el diccionario.
        if producto.nombre_categoria:

            if (
                producto.nombre_categoria
                not in self.categorias_por_nombre
            ):

                # Permite mostrar una categoría que
                # haya sido desactivada después de
                # registrar el producto.
                self.categorias_por_nombre[
                    producto.nombre_categoria
                ] = producto.id_categoria

                valores_combo = list(
                    self.combo_categoria["values"]
                )

                valores_combo.append(
                    producto.nombre_categoria
                )

                self.combo_categoria.configure(
                    values=valores_combo
                )

            self.categoria.set(
                producto.nombre_categoria
            )

        self.text_descripcion.delete(
            "1.0",
            tk.END
        )

        self.text_descripcion.insert(
            "1.0",
            producto.descripcion or ""
        )

    # ======================================
    # LIMPIAR FORMULARIO
    # ======================================

    def limpiar_formulario(self):

        self.id_producto = None

        self.codigo.set("")
        self.nombre.set("")
        self.categoria.set("")
        self.precio_compra.set("")
        self.precio_venta.set("")
        self.existencia_actual.set("0")
        self.existencia_minima.set("5")
        self.estado_producto.set("Activo")

        self.text_descripcion.delete(
            "1.0",
            tk.END
        )

        for item in self.tabla.selection():

            self.tabla.selection_remove(
                item
            )

        self.entry_codigo.focus_set()