import tkinter as tk
from tkinter import ttk, messagebox

from modelos.compra import Compra, DetalleCompra
from controladores.compra_controller import CompraController
from controladores.proveedor_controller import ProveedorController
from controladores.producto_controller import ProductoController
from controladores.usuario_controller import UsuarioController


class VistaCompras(tk.Frame):

    def __init__(self, parent, usuario=None):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = CompraController()
        self.proveedor_controller = ProveedorController()
        self.producto_controller = ProductoController()

        self.usuario = usuario

        self.proveedores = []
        self.productos = []

        self.compra = Compra(
            id_proveedor=None,
            id_usuario=self._obtener_id_usuario()
        )

        self.proveedor_seleccionado = tk.StringVar()
        self.producto_seleccionado = tk.StringVar()
        self.cantidad = tk.StringVar(value="1")
        self.precio_compra = tk.StringVar()
        self.texto_busqueda = tk.StringVar()

        self.crear_interfaz()
        self.cargar_proveedores()
        self.cargar_productos()
        self.cargar_compras()

    # ======================================
    # USUARIO QUE REGISTRA LA COMPRA
    # ======================================

    def _obtener_id_usuario(self):

        if self.usuario is not None:

            if isinstance(self.usuario, dict):

                return self.usuario.get("id_usuario")

            return getattr(
                self.usuario,
                "id_usuario",
                None
            )

        usuarios = UsuarioController().listar_usuarios(
            incluir_inactivos=False
        )

        if usuarios:
            return usuarios[0].id_usuario

        return None

    # ======================================
    # CREAR INTERFAZ
    # ======================================

    def crear_interfaz(self):

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        frame_titulo = tk.Frame(
            self,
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
            text="Registro de Compras",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text=(
                "Registre las compras a proveedores. "
                "Cada compra aumenta el inventario."
            ),
            font=("Arial", 11),
            bg="#f9fafb",
            fg="#4b5563"
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

        self.pestanas = ttk.Notebook(self)

        self.pestanas.grid(
            row=1,
            column=0,
            padx=25,
            pady=(10, 25),
            sticky="nsew"
        )

        self.pestana_nueva = tk.Frame(
            self.pestanas,
            bg="#f9fafb"
        )

        self.pestana_historial = tk.Frame(
            self.pestanas,
            bg="#f9fafb"
        )

        self.pestanas.add(
            self.pestana_nueva,
            text="Nueva compra"
        )

        self.pestanas.add(
            self.pestana_historial,
            text="Historial de compras"
        )

        self.crear_pestana_nueva()
        self.crear_pestana_historial()

    # ==================================================
    # PESTAÑA: NUEVA COMPRA
    # ==================================================

    def crear_pestana_nueva(self):

        self.pestana_nueva.columnconfigure(0, weight=1)
        self.pestana_nueva.rowconfigure(2, weight=1)

        # ======================================
        # PROVEEDOR
        # ======================================

        frame_proveedor = ttk.LabelFrame(
            self.pestana_nueva,
            text="Datos de la compra",
            padding=12
        )

        frame_proveedor.grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="ew"
        )

        frame_proveedor.columnconfigure(1, weight=1)

        ttk.Label(
            frame_proveedor,
            text="Proveedor:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        self.combo_proveedor = ttk.Combobox(
            frame_proveedor,
            textvariable=self.proveedor_seleccionado,
            state="readonly"
        )

        self.combo_proveedor.grid(
            row=0,
            column=1,
            padx=5,
            pady=8,
            sticky="ew"
        )

        # ======================================
        # AGREGAR PRODUCTOS
        # ======================================

        frame_producto = ttk.LabelFrame(
            self.pestana_nueva,
            text="Agregar producto",
            padding=12
        )

        frame_producto.grid(
            row=1,
            column=0,
            padx=10,
            pady=10,
            sticky="ew"
        )

        frame_producto.columnconfigure(1, weight=1)

        ttk.Label(
            frame_producto,
            text="Producto:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        self.combo_producto = ttk.Combobox(
            frame_producto,
            textvariable=self.producto_seleccionado,
            state="readonly"
        )

        self.combo_producto.grid(
            row=0,
            column=1,
            padx=5,
            pady=8,
            sticky="ew"
        )

        self.combo_producto.bind(
            "<<ComboboxSelected>>",
            self.mostrar_precio_producto
        )

        ttk.Label(
            frame_producto,
            text="Cantidad:"
        ).grid(
            row=0,
            column=2,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_producto,
            textvariable=self.cantidad,
            width=10
        ).grid(
            row=0,
            column=3,
            padx=5,
            pady=8
        )

        ttk.Label(
            frame_producto,
            text="Precio compra:"
        ).grid(
            row=0,
            column=4,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_producto,
            textvariable=self.precio_compra,
            width=12
        ).grid(
            row=0,
            column=5,
            padx=5,
            pady=8
        )

        ttk.Button(
            frame_producto,
            text="Agregar",
            command=self.agregar_producto
        ).grid(
            row=0,
            column=6,
            padx=(15, 0),
            pady=8
        )

        # ======================================
        # DETALLE DE LA COMPRA
        # ======================================

        frame_detalle = ttk.LabelFrame(
            self.pestana_nueva,
            text="Productos de la compra",
            padding=10
        )

        frame_detalle.grid(
            row=2,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        frame_detalle.rowconfigure(0, weight=1)
        frame_detalle.columnconfigure(0, weight=1)

        columnas = (
            "Código",
            "Producto",
            "Cantidad",
            "Precio",
            "Subtotal"
        )

        self.tabla_detalle = ttk.Treeview(
            frame_detalle,
            columns=columnas,
            show="headings",
            selectmode="browse",
            height=6
        )

        anchos = {
            "Código": 90,
            "Producto": 300,
            "Cantidad": 90,
            "Precio": 110,
            "Subtotal": 120
        }

        for columna in columnas:

            self.tabla_detalle.heading(
                columna,
                text=columna
            )

            self.tabla_detalle.column(
                columna,
                width=anchos[columna],
                minwidth=70,
                anchor=(
                    "w"
                    if columna == "Producto"
                    else "center"
                )
            )

        self.tabla_detalle.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll_detalle = ttk.Scrollbar(
            frame_detalle,
            orient="vertical",
            command=self.tabla_detalle.yview
        )

        scroll_detalle.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.tabla_detalle.configure(
            yscrollcommand=scroll_detalle.set
        )

        # ======================================
        # TOTALES Y BOTONES
        # ======================================

        frame_pie = tk.Frame(
            self.pestana_nueva,
            bg="#f9fafb"
        )

        frame_pie.grid(
            row=3,
            column=0,
            padx=10,
            pady=(0, 10),
            sticky="ew"
        )

        frame_pie.columnconfigure(0, weight=1)

        frame_botones = tk.Frame(
            frame_pie,
            bg="#f9fafb"
        )

        frame_botones.grid(
            row=0,
            column=0,
            sticky="w"
        )

        ttk.Button(
            frame_botones,
            text="Quitar producto",
            command=self.quitar_producto
        ).grid(
            row=0,
            column=0,
            padx=(0, 5)
        )

        ttk.Button(
            frame_botones,
            text="Registrar compra",
            command=self.registrar_compra
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Cancelar compra",
            command=self.cancelar_compra
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        frame_totales = tk.Frame(
            frame_pie,
            bg="#f9fafb"
        )

        frame_totales.grid(
            row=0,
            column=1,
            sticky="e"
        )

        self.lbl_subtotal = tk.Label(
            frame_totales,
            text="Subtotal: L. 0.00",
            font=("Arial", 11),
            bg="#f9fafb",
            fg="#4b5563"
        )

        self.lbl_subtotal.grid(
            row=0,
            column=0,
            sticky="e"
        )

        self.lbl_impuesto = tk.Label(
            frame_totales,
            text="ISV 15%: L. 0.00",
            font=("Arial", 11),
            bg="#f9fafb",
            fg="#4b5563"
        )

        self.lbl_impuesto.grid(
            row=1,
            column=0,
            sticky="e"
        )

        self.lbl_total = tk.Label(
            frame_totales,
            text="TOTAL: L. 0.00",
            font=("Arial", 14, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        )

        self.lbl_total.grid(
            row=2,
            column=0,
            sticky="e"
        )

    # ==================================================
    # PESTAÑA: HISTORIAL
    # ==================================================

    def crear_pestana_historial(self):

        self.pestana_historial.columnconfigure(0, weight=1)
        self.pestana_historial.rowconfigure(1, weight=1)
        self.pestana_historial.rowconfigure(2, weight=1)

        frame_busqueda = ttk.LabelFrame(
            self.pestana_historial,
            text="Buscar por proveedor",
            padding=12
        )

        frame_busqueda.grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="ew"
        )

        frame_busqueda.columnconfigure(0, weight=1)

        entry_busqueda = ttk.Entry(
            frame_busqueda,
            textvariable=self.texto_busqueda
        )

        entry_busqueda.grid(
            row=0,
            column=0,
            padx=(0, 5),
            sticky="ew"
        )

        ttk.Button(
            frame_busqueda,
            text="Buscar",
            command=self.buscar_compras
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_busqueda,
            text="Mostrar todas",
            command=self.mostrar_todas
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        ttk.Button(
            frame_busqueda,
            text="Anular compra",
            command=self.anular_compra
        ).grid(
            row=0,
            column=3,
            padx=(5, 0)
        )

        entry_busqueda.bind(
            "<Return>",
            lambda event: self.buscar_compras()
        )

        # ======================================
        # TABLA DE COMPRAS
        # ======================================

        frame_compras = ttk.LabelFrame(
            self.pestana_historial,
            text="Compras registradas",
            padding=10
        )

        frame_compras.grid(
            row=1,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        frame_compras.rowconfigure(0, weight=1)
        frame_compras.columnconfigure(0, weight=1)

        columnas = (
            "No.",
            "Fecha",
            "Proveedor",
            "Subtotal",
            "ISV",
            "Total",
            "Estado"
        )

        self.tabla_compras = ttk.Treeview(
            frame_compras,
            columns=columnas,
            show="headings",
            selectmode="browse"
        )

        anchos = {
            "No.": 60,
            "Fecha": 160,
            "Proveedor": 250,
            "Subtotal": 110,
            "ISV": 100,
            "Total": 120,
            "Estado": 100
        }

        for columna in columnas:

            self.tabla_compras.heading(
                columna,
                text=columna
            )

            self.tabla_compras.column(
                columna,
                width=anchos[columna],
                minwidth=60,
                anchor=(
                    "w"
                    if columna == "Proveedor"
                    else "center"
                )
            )

        self.tabla_compras.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll_compras = ttk.Scrollbar(
            frame_compras,
            orient="vertical",
            command=self.tabla_compras.yview
        )

        scroll_compras.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.tabla_compras.configure(
            yscrollcommand=scroll_compras.set
        )

        self.tabla_compras.bind(
            "<<TreeviewSelect>>",
            self.mostrar_detalle_compra
        )

        # ======================================
        # DETALLE DE LA COMPRA SELECCIONADA
        # ======================================

        frame_detalle = ttk.LabelFrame(
            self.pestana_historial,
            text="Detalle de la compra seleccionada",
            padding=10
        )

        frame_detalle.grid(
            row=2,
            column=0,
            padx=10,
            pady=(0, 10),
            sticky="nsew"
        )

        frame_detalle.rowconfigure(0, weight=1)
        frame_detalle.columnconfigure(0, weight=1)

        columnas_detalle = (
            "Código",
            "Producto",
            "Cantidad",
            "Precio",
            "Subtotal"
        )

        self.tabla_detalle_compra = ttk.Treeview(
            frame_detalle,
            columns=columnas_detalle,
            show="headings",
            selectmode="browse",
            height=5
        )

        for columna in columnas_detalle:

            self.tabla_detalle_compra.heading(
                columna,
                text=columna
            )

            self.tabla_detalle_compra.column(
                columna,
                width=140,
                minwidth=70,
                anchor=(
                    "w"
                    if columna == "Producto"
                    else "center"
                )
            )

        self.tabla_detalle_compra.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # CARGAR DATOS
    # ==================================================

    def cargar_proveedores(self):

        self.proveedores = (
            self.proveedor_controller.listar_proveedores(
                incluir_inactivos=False
            )
        )

        lista = []

        for proveedor in self.proveedores:

            lista.append(
                f"{proveedor.id_proveedor} - {proveedor.nombre}"
            )

        self.combo_proveedor["values"] = lista

        if not lista:

            messagebox.showwarning(
                "Sin proveedores",
                (
                    "No hay proveedores activos registrados.\n"
                    "Registre un proveedor antes de comprar."
                )
            )

    def cargar_productos(self):

        self.productos = (
            self.producto_controller.listar_productos(
                incluir_inactivos=False
            )
        )

        lista = []

        for producto in self.productos:

            lista.append(
                f"{producto.codigo} - {producto.nombre}"
            )

        self.combo_producto["values"] = lista

    def cargar_compras(self, compras=None):

        for fila in self.tabla_compras.get_children():
            self.tabla_compras.delete(fila)

        if compras is None:
            compras = self.controller.listar_compras()

        for compra in compras:

            self.tabla_compras.insert(
                "",
                "end",
                values=(
                    compra.id_compra,
                    compra.fecha.strftime("%d/%m/%Y %I:%M %p"),
                    compra.nombre_proveedor,
                    f"{compra.subtotal:,.2f}",
                    f"{compra.impuesto:,.2f}",
                    f"{compra.total:,.2f}",
                    compra.estado
                )
            )

    # ==================================================
    # ARMAR LA COMPRA
    # ==================================================

    def mostrar_precio_producto(self, event=None):

        producto = self._obtener_producto_seleccionado()

        if producto is None:
            return

        self.precio_compra.set(
            f"{float(producto.precio_compra):.2f}"
        )

    def _obtener_producto_seleccionado(self):

        posicion = self.combo_producto.current()

        if posicion < 0:
            return None

        return self.productos[posicion]

    def _obtener_proveedor_seleccionado(self):

        posicion = self.combo_proveedor.current()

        if posicion < 0:
            return None

        return self.proveedores[posicion]

    def agregar_producto(self):

        producto = self._obtener_producto_seleccionado()

        if producto is None:

            messagebox.showwarning(
                "Producto no seleccionado",
                "Seleccione un producto de la lista."
            )

            return

        valido, mensaje, cantidad, precio = (
            self.controller.validar_detalle(
                producto.id_producto,
                self.cantidad.get(),
                self.precio_compra.get()
            )
        )

        if not valido:

            messagebox.showwarning(
                "Dato incorrecto",
                mensaje
            )

            return

        self.compra.agregar_detalle(
            DetalleCompra(
                id_producto=producto.id_producto,
                codigo_producto=producto.codigo,
                nombre_producto=producto.nombre,
                cantidad=cantidad,
                precio_unitario=precio
            )
        )

        self.actualizar_detalle()

        self.cantidad.set("1")
        self.precio_compra.set("")
        self.producto_seleccionado.set("")

    def quitar_producto(self):

        seleccion = self.tabla_detalle.selection()

        if not seleccion:

            messagebox.showwarning(
                "Producto no seleccionado",
                "Seleccione el producto que desea quitar."
            )

            return

        posicion = self.tabla_detalle.index(
            seleccion[0]
        )

        self.compra.quitar_detalle(posicion)

        self.actualizar_detalle()

    def actualizar_detalle(self):

        for fila in self.tabla_detalle.get_children():
            self.tabla_detalle.delete(fila)

        for detalle in self.compra.detalles:

            self.tabla_detalle.insert(
                "",
                "end",
                values=(
                    detalle.codigo_producto,
                    detalle.nombre_producto,
                    detalle.cantidad,
                    f"{detalle.precio_unitario:,.2f}",
                    f"{detalle.calcular_subtotal():,.2f}"
                )
            )

        self.lbl_subtotal.configure(
            text=(
                "Subtotal: L. "
                f"{self.compra.calcular_subtotal():,.2f}"
            )
        )

        self.lbl_impuesto.configure(
            text=(
                "ISV 15%: L. "
                f"{self.compra.calcular_impuesto():,.2f}"
            )
        )

        self.lbl_total.configure(
            text=(
                "TOTAL: L. "
                f"{self.compra.calcular_total():,.2f}"
            )
        )

    # ==================================================
    # REGISTRAR Y CANCELAR
    # ==================================================

    def registrar_compra(self):

        proveedor = self._obtener_proveedor_seleccionado()

        if proveedor is None:

            messagebox.showwarning(
                "Proveedor no seleccionado",
                "Seleccione el proveedor de la compra."
            )

            return

        self.compra.id_proveedor = proveedor.id_proveedor
        self.compra.id_usuario = self._obtener_id_usuario()

        valido, mensaje = self.controller.validar_compra(
            self.compra
        )

        if not valido:

            messagebox.showwarning(
                "No fue posible registrar",
                mensaje
            )

            return

        respuesta = messagebox.askyesno(
            "Registrar compra",
            (
                "¿Desea registrar la compra por "
                f"L. {self.compra.calcular_total():,.2f}?\n\n"
                "El inventario se actualizará automáticamente."
            )
        )

        if not respuesta:
            return

        exito, mensaje, id_compra = (
            self.controller.registrar_compra(self.compra)
        )

        if exito:

            messagebox.showinfo(
                "Compra registrada",
                mensaje
            )

            self.cancelar_compra(confirmar=False)
            self.cargar_compras()
            self.cargar_productos()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    def cancelar_compra(self, confirmar=True):

        if confirmar:

            if len(self.compra.detalles) > 0:

                respuesta = messagebox.askyesno(
                    "Cancelar compra",
                    "¿Desea cancelar la compra que está armando?"
                )

                if not respuesta:
                    return

        self.compra = Compra(
            id_proveedor=None,
            id_usuario=self._obtener_id_usuario()
        )

        self.proveedor_seleccionado.set("")
        self.producto_seleccionado.set("")
        self.cantidad.set("1")
        self.precio_compra.set("")

        self.actualizar_detalle()

    # ==================================================
    # HISTORIAL
    # ==================================================

    def buscar_compras(self):

        texto = self.texto_busqueda.get().strip()

        resultados = self.controller.buscar_compras(
            texto=texto
        )

        self.cargar_compras(
            compras=resultados
        )

        if not resultados:

            messagebox.showinfo(
                "Sin resultados",
                "No se encontraron compras con ese proveedor."
            )

    def mostrar_todas(self):

        self.texto_busqueda.set("")
        self.cargar_compras()

    def mostrar_detalle_compra(self, event=None):

        for fila in self.tabla_detalle_compra.get_children():
            self.tabla_detalle_compra.delete(fila)

        id_compra = self._obtener_compra_seleccionada()

        if id_compra is None:
            return

        for detalle in self.controller.obtener_detalle(id_compra):

            self.tabla_detalle_compra.insert(
                "",
                "end",
                values=(
                    detalle.codigo_producto,
                    detalle.nombre_producto,
                    detalle.cantidad,
                    f"{detalle.precio_unitario:,.2f}",
                    f"{detalle.calcular_subtotal():,.2f}"
                )
            )

    def _obtener_compra_seleccionada(self):

        seleccion = self.tabla_compras.selection()

        if not seleccion:
            return None

        valores = self.tabla_compras.item(
            seleccion[0]
        ).get("values", [])

        if not valores:
            return None

        return int(valores[0])

    def anular_compra(self):

        id_compra = self._obtener_compra_seleccionada()

        if id_compra is None:

            messagebox.showwarning(
                "Compra no seleccionada",
                "Seleccione la compra que desea anular."
            )

            return

        respuesta = messagebox.askyesno(
            "Anular compra",
            (
                "¿Desea anular la compra No. "
                f"{id_compra}?\n\n"
                "Los productos se descontarán del inventario."
            )
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.anular_compra(
            id_compra
        )

        if exito:

            messagebox.showinfo(
                "Compra anulada",
                mensaje
            )

            self.cargar_compras()
            self.cargar_productos()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )
