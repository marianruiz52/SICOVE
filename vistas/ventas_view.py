import tkinter as tk
from tkinter import ttk, messagebox

from modelos.venta import Venta, DetalleVenta
from controladores.venta_controller import VentaController
from controladores.caja_controller import CajaController
from controladores.cliente_controller import ClienteController
from controladores.producto_controller import ProductoController
from controladores.usuario_controller import UsuarioController
from vistas.vista_facturacion import VistaFacturacion


class VistaVentas(tk.Frame):

    def __init__(self, parent, usuario=None):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = VentaController()
        self.caja_controller = CajaController()
        self.cliente_controller = ClienteController()
        self.producto_controller = ProductoController()

        self.usuario = usuario

        self.clientes = []
        self.productos = []
        self.metodos_pago = []

        self.caja_abierta = None

        self.venta = self._crear_venta_vacia()

        self.cliente_seleccionado = tk.StringVar()
        self.producto_seleccionado = tk.StringVar()
        self.metodo_seleccionado = tk.StringVar()
        self.cantidad = tk.StringVar(value="1")
        self.descuento = tk.StringVar(value="0.00")
        self.texto_busqueda = tk.StringVar()

        self.crear_interfaz()

        self.cargar_clientes()
        self.cargar_productos()
        self.cargar_metodos_pago()
        self.actualizar_caja()
        self.cargar_ventas()

    # ======================================
    # VENTA VACÍA
    # ======================================

    def _crear_venta_vacia(self):

        return Venta(
            id_cliente=None,
            id_usuario=self._obtener_id_usuario(),
            id_caja=None,
            id_metodo_pago=None
        )

    # ======================================
    # USUARIO QUE REGISTRA LA VENTA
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
            text="Ventas y Facturación",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text=(
                "Registre las ventas, valide las existencias "
                "y genere la factura del cliente."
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

        self.pestana_registradas = tk.Frame(
            self.pestanas,
            bg="#f9fafb"
        )

        self.pestanas.add(
            self.pestana_nueva,
            text="Nueva venta"
        )

        self.pestanas.add(
            self.pestana_registradas,
            text="Ventas registradas"
        )

        self.crear_pestana_nueva()
        self.crear_pestana_registradas()

        self.vista_facturacion = VistaFacturacion(
            self.pestanas,
            usuario=self.usuario
        )

        self.pestanas.add(
            self.vista_facturacion,
            text="Facturación"
        )

    # ==================================================
    # PESTAÑA: NUEVA VENTA
    # ==================================================

    def crear_pestana_nueva(self):

        self.pestana_nueva.columnconfigure(0, weight=1)
        self.pestana_nueva.rowconfigure(3, weight=1)

        # ======================================
        # ESTADO DE LA CAJA
        # ======================================

        self.lbl_caja = tk.Label(
            self.pestana_nueva,
            text="",
            font=("Arial", 11, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        )

        self.lbl_caja.grid(
            row=0,
            column=0,
            padx=10,
            pady=(10, 0),
            sticky="w"
        )

        # ======================================
        # DATOS DE LA VENTA
        # ======================================

        frame_datos = ttk.LabelFrame(
            self.pestana_nueva,
            text="Datos de la venta",
            padding=12
        )

        frame_datos.grid(
            row=1,
            column=0,
            padx=10,
            pady=10,
            sticky="ew"
        )

        frame_datos.columnconfigure(1, weight=1)
        frame_datos.columnconfigure(3, weight=1)

        ttk.Label(
            frame_datos,
            text="Cliente:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        self.combo_cliente = ttk.Combobox(
            frame_datos,
            textvariable=self.cliente_seleccionado,
            state="readonly"
        )

        self.combo_cliente.grid(
            row=0,
            column=1,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ttk.Label(
            frame_datos,
            text="Método de pago:"
        ).grid(
            row=0,
            column=2,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        self.combo_metodo = ttk.Combobox(
            frame_datos,
            textvariable=self.metodo_seleccionado,
            state="readonly"
        )

        self.combo_metodo.grid(
            row=0,
            column=3,
            padx=5,
            pady=8,
            sticky="ew"
        )

        # ======================================
        # AGREGAR PRODUCTOS AL CARRITO
        # ======================================

        frame_producto = ttk.LabelFrame(
            self.pestana_nueva,
            text="Agregar producto al carrito",
            padding=12
        )

        frame_producto.grid(
            row=2,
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
            self.mostrar_datos_producto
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

        ttk.Button(
            frame_producto,
            text="Agregar al carrito",
            command=self.agregar_producto
        ).grid(
            row=0,
            column=4,
            padx=(15, 0),
            pady=8
        )

        self.lbl_producto = tk.Label(
            frame_producto,
            text="",
            font=("Arial", 10),
            bg="#f9fafb",
            fg="#4b5563"
        )

        self.lbl_producto.grid(
            row=1,
            column=0,
            columnspan=5,
            pady=(5, 0),
            sticky="w"
        )

        # ======================================
        # CARRITO
        # ======================================

        frame_carrito = ttk.LabelFrame(
            self.pestana_nueva,
            text="Carrito de venta",
            padding=10
        )

        frame_carrito.grid(
            row=3,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        frame_carrito.rowconfigure(0, weight=1)
        frame_carrito.columnconfigure(0, weight=1)

        columnas = (
            "Código",
            "Producto",
            "Cantidad",
            "Precio",
            "Subtotal"
        )

        self.tabla_carrito = ttk.Treeview(
            frame_carrito,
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

            self.tabla_carrito.heading(
                columna,
                text=columna
            )

            self.tabla_carrito.column(
                columna,
                width=anchos[columna],
                minwidth=70,
                anchor=(
                    "w"
                    if columna == "Producto"
                    else "center"
                )
            )

        self.tabla_carrito.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll_carrito = ttk.Scrollbar(
            frame_carrito,
            orient="vertical",
            command=self.tabla_carrito.yview
        )

        scroll_carrito.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.tabla_carrito.configure(
            yscrollcommand=scroll_carrito.set
        )

        # ======================================
        # TOTALES Y BOTONES
        # ======================================

        frame_pie = tk.Frame(
            self.pestana_nueva,
            bg="#f9fafb"
        )

        frame_pie.grid(
            row=4,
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
            text="Guardar venta",
            command=self.registrar_venta
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Cancelar venta",
            command=self.cancelar_venta
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        ttk.Label(
            frame_botones,
            text="Descuento:"
        ).grid(
            row=0,
            column=3,
            padx=(20, 5)
        )

        entry_descuento = ttk.Entry(
            frame_botones,
            textvariable=self.descuento,
            width=12
        )

        entry_descuento.grid(
            row=0,
            column=4
        )

        entry_descuento.bind(
            "<KeyRelease>",
            lambda event: self.actualizar_carrito()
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
    # PESTAÑA: VENTAS REGISTRADAS
    # ==================================================

    def crear_pestana_registradas(self):

        self.pestana_registradas.columnconfigure(0, weight=1)
        self.pestana_registradas.rowconfigure(1, weight=1)
        self.pestana_registradas.rowconfigure(2, weight=1)

        frame_busqueda = ttk.LabelFrame(
            self.pestana_registradas,
            text="Buscar por cliente",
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
            command=self.buscar_ventas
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
            text="Anular venta",
            command=self.anular_venta
        ).grid(
            row=0,
            column=3,
            padx=(5, 0)
        )

        entry_busqueda.bind(
            "<Return>",
            lambda event: self.buscar_ventas()
        )

        frame_ventas = ttk.LabelFrame(
            self.pestana_registradas,
            text="Ventas registradas",
            padding=10
        )

        frame_ventas.grid(
            row=1,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        frame_ventas.rowconfigure(0, weight=1)
        frame_ventas.columnconfigure(0, weight=1)

        columnas = (
            "No.",
            "Fecha",
            "Cliente",
            "Pago",
            "Subtotal",
            "Descuento",
            "ISV",
            "Total",
            "Estado"
        )

        self.tabla_ventas = ttk.Treeview(
            frame_ventas,
            columns=columnas,
            show="headings",
            selectmode="browse"
        )

        for columna in columnas:

            self.tabla_ventas.heading(
                columna,
                text=columna
            )

            self.tabla_ventas.column(
                columna,
                width=120,
                minwidth=60,
                anchor=(
                    "w"
                    if columna == "Cliente"
                    else "center"
                )
            )

        self.tabla_ventas.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll_ventas = ttk.Scrollbar(
            frame_ventas,
            orient="vertical",
            command=self.tabla_ventas.yview
        )

        scroll_ventas.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.tabla_ventas.configure(
            yscrollcommand=scroll_ventas.set
        )

        self.tabla_ventas.bind(
            "<<TreeviewSelect>>",
            self.mostrar_detalle_venta
        )

        frame_detalle = ttk.LabelFrame(
            self.pestana_registradas,
            text="Detalle de la venta seleccionada",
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

        self.tabla_detalle = ttk.Treeview(
            frame_detalle,
            columns=columnas_detalle,
            show="headings",
            selectmode="browse",
            height=5
        )

        for columna in columnas_detalle:

            self.tabla_detalle.heading(
                columna,
                text=columna
            )

            self.tabla_detalle.column(
                columna,
                width=140,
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

    # ==================================================
    # CARGAR DATOS
    # ==================================================

    def cargar_clientes(self):

        self.clientes = self.cliente_controller.listar_clientes()

        lista = []

        for fila in self.clientes:

            lista.append(
                f"{fila[0]} - {fila[3]}"
            )

        self.combo_cliente["values"] = lista

        if lista:

            self.combo_cliente.current(0)

    def cargar_productos(self):

        self.productos = (
            self.producto_controller.listar_productos(
                incluir_inactivos=False
            )
        )

        lista = []

        for producto in self.productos:

            lista.append(
                f"{producto.codigo} - {producto.nombre} "
                f"(Exist: {producto.existencia_actual})"
            )

        self.combo_producto["values"] = lista

    def cargar_metodos_pago(self):

        self.metodos_pago = self.controller.listar_metodos_pago()

        lista = []

        for metodo in self.metodos_pago:

            lista.append(metodo[1])

        self.combo_metodo["values"] = lista

        if lista:

            self.combo_metodo.current(0)

    def actualizar_caja(self):

        self.caja_abierta = (
            self.caja_controller.obtener_caja_abierta()
        )

        if self.caja_abierta is None:

            self.lbl_caja.configure(
                text=(
                    "No hay caja abierta. Debe aperturar la caja "
                    "en el módulo de Caja antes de vender."
                ),
                fg="#b91c1c"
            )

        else:

            self.lbl_caja.configure(
                text=(
                    f"Caja No. {self.caja_abierta.id_caja} abierta"
                ),
                fg="#166534"
            )

    def cargar_ventas(self, ventas=None):

        for fila in self.tabla_ventas.get_children():
            self.tabla_ventas.delete(fila)

        if ventas is None:
            ventas = self.controller.listar_ventas()

        for venta in ventas:

            self.tabla_ventas.insert(
                "",
                "end",
                values=(
                    venta.id_venta,
                    venta.fecha.strftime("%d/%m/%Y %I:%M %p"),
                    venta.nombre_cliente,
                    venta.nombre_metodo_pago,
                    f"{venta.subtotal:,.2f}",
                    f"{venta.descuento:,.2f}",
                    f"{venta.impuesto:,.2f}",
                    f"{venta.total:,.2f}",
                    venta.estado
                )
            )

    # ==================================================
    # ARMAR EL CARRITO
    # ==================================================

    def _obtener_producto_seleccionado(self):

        posicion = self.combo_producto.current()

        if posicion < 0:
            return None

        return self.productos[posicion]

    def _obtener_cliente_seleccionado(self):

        posicion = self.combo_cliente.current()

        if posicion < 0:
            return None

        return self.clientes[posicion]

    def _obtener_metodo_seleccionado(self):

        posicion = self.combo_metodo.current()

        if posicion < 0:
            return None

        return self.metodos_pago[posicion]

    def mostrar_datos_producto(self, event=None):

        producto = self._obtener_producto_seleccionado()

        if producto is None:
            return

        self.lbl_producto.configure(
            text=(
                "Precio de venta: L. "
                f"{float(producto.precio_venta):,.2f}   |   "
                f"Existencia: {producto.existencia_actual}"
            )
        )

    def _cantidad_en_carrito(self, id_producto):

        cantidad = 0

        for detalle in self.venta.detalles:

            if detalle.id_producto == id_producto:

                cantidad += detalle.cantidad

        return cantidad

    def agregar_producto(self):

        producto = self._obtener_producto_seleccionado()

        if producto is None:

            messagebox.showwarning(
                "Producto no seleccionado",
                "Seleccione un producto de la lista."
            )

            return

        valido, mensaje, cantidad = self.controller.validar_detalle(
            producto.id_producto,
            self.cantidad.get(),
            self._cantidad_en_carrito(producto.id_producto)
        )

        if not valido:

            messagebox.showwarning(
                "No fue posible agregar",
                mensaje
            )

            return

        self.venta.agregar_detalle(
            DetalleVenta(
                id_producto=producto.id_producto,
                codigo_producto=producto.codigo,
                nombre_producto=producto.nombre,
                cantidad=cantidad,
                precio_unitario=float(producto.precio_venta)
            )
        )

        self.actualizar_carrito()

        self.cantidad.set("1")

    def quitar_producto(self):

        seleccion = self.tabla_carrito.selection()

        if not seleccion:

            messagebox.showwarning(
                "Producto no seleccionado",
                "Seleccione el producto que desea quitar."
            )

            return

        posicion = self.tabla_carrito.index(
            seleccion[0]
        )

        self.venta.quitar_detalle(posicion)

        self.actualizar_carrito()

    def _leer_descuento(self):

        texto = self.descuento.get().strip()

        if not texto:
            return 0

        try:

            valor = float(texto)

        except ValueError:

            return 0

        if valor < 0:
            return 0

        return round(valor, 2)

    def actualizar_carrito(self):

        for fila in self.tabla_carrito.get_children():
            self.tabla_carrito.delete(fila)

        for detalle in self.venta.detalles:

            self.tabla_carrito.insert(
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

        self.venta.descuento = self._leer_descuento()

        self.lbl_subtotal.configure(
            text=(
                "Subtotal: L. "
                f"{self.venta.calcular_subtotal():,.2f}"
            )
        )

        self.lbl_impuesto.configure(
            text=(
                "ISV 15%: L. "
                f"{self.venta.calcular_impuesto():,.2f}"
            )
        )

        self.lbl_total.configure(
            text=(
                "TOTAL: L. "
                f"{self.venta.calcular_total():,.2f}"
            )
        )

    # ==================================================
    # GUARDAR Y CANCELAR
    # ==================================================

    def registrar_venta(self):

        self.actualizar_caja()

        if self.caja_abierta is None:

            messagebox.showwarning(
                "Caja cerrada",
                (
                    "No hay ninguna caja abierta.\n"
                    "Vaya al módulo de Caja y apertúrela."
                )
            )

            return

        cliente = self._obtener_cliente_seleccionado()

        if cliente is None:

            messagebox.showwarning(
                "Cliente no seleccionado",
                "Seleccione el cliente de la venta."
            )

            return

        metodo = self._obtener_metodo_seleccionado()

        if metodo is None:

            messagebox.showwarning(
                "Método de pago",
                "Seleccione el método de pago."
            )

            return

        self.venta.id_cliente = cliente[0]
        self.venta.id_metodo_pago = metodo[0]
        self.venta.id_caja = self.caja_abierta.id_caja
        self.venta.id_usuario = self._obtener_id_usuario()
        self.venta.descuento = self._leer_descuento()

        valido, mensaje = self.controller.validar_venta(
            self.venta
        )

        if not valido:

            messagebox.showwarning(
                "No fue posible guardar",
                mensaje
            )

            return

        respuesta = messagebox.askyesno(
            "Guardar venta",
            (
                "¿Desea guardar la venta por L. "
                f"{self.venta.calcular_total():,.2f}?\n\n"
                "El inventario se actualizará automáticamente."
            )
        )

        if not respuesta:
            return

        exito, mensaje, id_venta = self.controller.registrar_venta(
            self.venta
        )

        if not exito:

            messagebox.showerror(
                "Error",
                mensaje
            )

            return

        messagebox.showinfo(
            "Venta registrada",
            mensaje
        )

        facturar = messagebox.askyesno(
            "Generar factura",
            (
                "¿Desea generar la factura de la venta No. "
                f"{id_venta}?"
            )
        )

        if facturar:

            exito_factura, mensaje_factura, id_factura = (
                self.controller.generar_factura(id_venta)
            )

            if exito_factura:

                messagebox.showinfo(
                    "Factura generada",
                    mensaje_factura
                )

            else:

                messagebox.showwarning(
                    "No fue posible facturar",
                    mensaje_factura
                )

        self.cancelar_venta(confirmar=False)

        self.cargar_ventas()
        self.cargar_productos()

        self.vista_facturacion.actualizar_todo()

    def cancelar_venta(self, confirmar=True):

        if confirmar:

            if len(self.venta.detalles) > 0:

                respuesta = messagebox.askyesno(
                    "Cancelar venta",
                    "¿Desea cancelar la venta que está armando?"
                )

                if not respuesta:
                    return

        self.venta = self._crear_venta_vacia()

        self.producto_seleccionado.set("")
        self.cantidad.set("1")
        self.descuento.set("0.00")
        self.lbl_producto.configure(text="")

        self.actualizar_carrito()

    # ==================================================
    # VENTAS REGISTRADAS
    # ==================================================

    def buscar_ventas(self):

        texto = self.texto_busqueda.get().strip()

        resultados = self.controller.buscar_ventas(
            texto=texto
        )

        self.cargar_ventas(
            ventas=resultados
        )

        if not resultados:

            messagebox.showinfo(
                "Sin resultados",
                "No se encontraron ventas con ese cliente."
            )

    def mostrar_todas(self):

        self.texto_busqueda.set("")
        self.cargar_ventas()

    def _obtener_venta_seleccionada(self):

        seleccion = self.tabla_ventas.selection()

        if not seleccion:
            return None

        valores = self.tabla_ventas.item(
            seleccion[0]
        ).get("values", [])

        if not valores:
            return None

        return int(valores[0])

    def mostrar_detalle_venta(self, event=None):

        for fila in self.tabla_detalle.get_children():
            self.tabla_detalle.delete(fila)

        id_venta = self._obtener_venta_seleccionada()

        if id_venta is None:
            return

        for detalle in self.controller.obtener_detalle(id_venta):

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

    def anular_venta(self):

        id_venta = self._obtener_venta_seleccionada()

        if id_venta is None:

            messagebox.showwarning(
                "Venta no seleccionada",
                "Seleccione la venta que desea anular."
            )

            return

        respuesta = messagebox.askyesno(
            "Anular venta",
            (
                f"¿Desea anular la venta No. {id_venta}?\n\n"
                "Los productos regresarán al inventario y la "
                "factura también quedará anulada."
            )
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.anular_venta(
            id_venta
        )

        if exito:

            messagebox.showinfo(
                "Venta anulada",
                mensaje
            )

            self.cargar_ventas()
            self.cargar_productos()

            self.vista_facturacion.actualizar_todo()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )
