import tkinter as tk
from tkinter import ttk, messagebox

from controladores.venta_controller import VentaController
from reportes.reporte_factura import ReporteFactura


class VistaFacturacion(tk.Frame):

    def __init__(self, parent, usuario=None):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = VentaController()
        self.reporte = ReporteFactura()

        self.usuario = usuario

        self.id_factura = None

        self.texto_busqueda = tk.StringVar()

        self.crear_interfaz()
        self.actualizar_todo()

    # ======================================
    # CREAR INTERFAZ
    # ======================================

    def crear_interfaz(self):

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(3, weight=2)

        # ======================================
        # VENTAS SIN FACTURA
        # ======================================

        frame_ventas = ttk.LabelFrame(
            self,
            text="Ventas sin factura",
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

        columnas_ventas = (
            "No. Venta",
            "Fecha",
            "Cliente",
            "Total"
        )

        self.tabla_ventas = ttk.Treeview(
            frame_ventas,
            columns=columnas_ventas,
            show="headings",
            selectmode="browse",
            height=7
        )

        anchos_ventas = {
            "No. Venta": 80,
            "Fecha": 150,
            "Cliente": 200,
            "Total": 110
        }

        for columna in columnas_ventas:

            self.tabla_ventas.heading(
                columna,
                text=columna
            )

            self.tabla_ventas.column(
                columna,
                width=anchos_ventas[columna],
                minwidth=70,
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

        ttk.Button(
            frame_ventas,
            text="Generar factura",
            command=self.generar_factura
        ).grid(
            row=1,
            column=0,
            pady=(10, 0),
            sticky="w"
        )

        # ======================================
        # FACTURAS GENERADAS
        # ======================================

        frame_facturas = ttk.LabelFrame(
            self,
            text="Facturas generadas",
            padding=10
        )

        frame_facturas.grid(
            row=1,
            column=1,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        frame_facturas.rowconfigure(1, weight=1)
        frame_facturas.columnconfigure(0, weight=1)

        frame_busqueda = tk.Frame(
            frame_facturas
        )

        frame_busqueda.grid(
            row=0,
            column=0,
            columnspan=2,
            pady=(0, 8),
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
            command=self.buscar_facturas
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
            column=2
        )

        entry_busqueda.bind(
            "<Return>",
            lambda event: self.buscar_facturas()
        )

        columnas_facturas = (
            "Id",
            "Número",
            "Fecha",
            "Cliente",
            "Total",
            "Estado"
        )

        self.tabla_facturas = ttk.Treeview(
            frame_facturas,
            columns=columnas_facturas,
            show="headings",
            selectmode="browse",
            height=7
        )

        anchos_facturas = {
            "Id": 45,
            "Número": 110,
            "Fecha": 150,
            "Cliente": 180,
            "Total": 110,
            "Estado": 90
        }

        for columna in columnas_facturas:

            self.tabla_facturas.heading(
                columna,
                text=columna
            )

            self.tabla_facturas.column(
                columna,
                width=anchos_facturas[columna],
                minwidth=45,
                anchor=(
                    "w"
                    if columna == "Cliente"
                    else "center"
                )
            )

        self.tabla_facturas.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        scroll_facturas = ttk.Scrollbar(
            frame_facturas,
            orient="vertical",
            command=self.tabla_facturas.yview
        )

        scroll_facturas.grid(
            row=1,
            column=1,
            sticky="ns"
        )

        self.tabla_facturas.configure(
            yscrollcommand=scroll_facturas.set
        )

        self.tabla_facturas.bind(
            "<<TreeviewSelect>>",
            self.mostrar_factura
        )

        # ======================================
        # BOTONES
        # ======================================

        frame_botones = tk.Frame(
            self,
            bg="#f9fafb"
        )

        frame_botones.grid(
            row=2,
            column=0,
            columnspan=2,
            padx=10,
            pady=(0, 5),
            sticky="w"
        )

        ttk.Button(
            frame_botones,
            text="Imprimir / Exportar",
            command=self.exportar_factura
        ).grid(
            row=0,
            column=0,
            padx=(0, 5)
        )

        ttk.Button(
            frame_botones,
            text="Anular factura",
            command=self.anular_factura
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Actualizar",
            command=self.actualizar_todo
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        # ======================================
        # DETALLE DE LA FACTURA
        # ======================================

        frame_detalle = ttk.LabelFrame(
            self,
            text="Detalle de la factura",
            padding=10
        )

        frame_detalle.grid(
            row=3,
            column=0,
            columnspan=2,
            padx=10,
            pady=(5, 10),
            sticky="nsew"
        )

        frame_detalle.rowconfigure(0, weight=1)
        frame_detalle.columnconfigure(0, weight=1)

        self.caja_texto = tk.Text(
            frame_detalle,
            font=("Consolas", 10),
            bg="white",
            fg="#1f2937",
            state="disabled"
        )

        self.caja_texto.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll_texto = ttk.Scrollbar(
            frame_detalle,
            orient="vertical",
            command=self.caja_texto.yview
        )

        scroll_texto.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.caja_texto.configure(
            yscrollcommand=scroll_texto.set
        )

    # ==================================================
    # CARGAR DATOS
    # ==================================================

    def actualizar_todo(self):

        self.cargar_ventas_sin_factura()
        self.cargar_facturas()

        self.id_factura = None
        self.escribir_detalle("")

    def cargar_ventas_sin_factura(self):

        for fila in self.tabla_ventas.get_children():
            self.tabla_ventas.delete(fila)

        ventas = self.controller.listar_ventas_sin_factura()

        for venta in ventas:

            self.tabla_ventas.insert(
                "",
                "end",
                values=(
                    venta.id_venta,
                    venta.fecha.strftime("%d/%m/%Y %I:%M %p"),
                    venta.nombre_cliente,
                    f"{venta.total:,.2f}"
                )
            )

    def cargar_facturas(self, texto=""):

        for fila in self.tabla_facturas.get_children():
            self.tabla_facturas.delete(fila)

        facturas = self.controller.listar_facturas(texto)

        for factura in facturas:

            self.tabla_facturas.insert(
                "",
                "end",
                values=(
                    factura.id_factura,
                    factura.numero_factura,
                    factura.obtener_fecha_texto(),
                    factura.nombre_cliente,
                    f"{factura.total:,.2f}",
                    factura.estado
                )
            )

    def buscar_facturas(self):

        self.cargar_facturas(
            self.texto_busqueda.get().strip()
        )

    def mostrar_todas(self):

        self.texto_busqueda.set("")
        self.cargar_facturas()

    # ==================================================
    # DETALLE DE LA FACTURA
    # ==================================================

    def escribir_detalle(self, texto):

        self.caja_texto.configure(state="normal")

        self.caja_texto.delete("1.0", "end")
        self.caja_texto.insert("1.0", texto)

        self.caja_texto.configure(state="disabled")

    def mostrar_factura(self, event=None):

        seleccion = self.tabla_facturas.selection()

        if not seleccion:
            return

        valores = self.tabla_facturas.item(
            seleccion[0]
        ).get("values", [])

        if not valores:
            return

        self.id_factura = int(valores[0])

        factura = self.controller.obtener_factura(
            self.id_factura
        )

        self.escribir_detalle(
            self.reporte.armar_texto(factura)
        )

    # ==================================================
    # ACCIONES
    # ==================================================

    def generar_factura(self):

        seleccion = self.tabla_ventas.selection()

        if not seleccion:

            messagebox.showwarning(
                "Venta no seleccionada",
                "Seleccione una venta de la lista."
            )

            return

        valores = self.tabla_ventas.item(
            seleccion[0]
        ).get("values", [])

        id_venta = int(valores[0])

        respuesta = messagebox.askyesno(
            "Generar factura",
            (
                "¿Desea generar la factura de la venta No. "
                f"{id_venta}?"
            )
        )

        if not respuesta:
            return

        exito, mensaje, id_factura = (
            self.controller.generar_factura(id_venta)
        )

        if exito:

            messagebox.showinfo(
                "Factura generada",
                mensaje
            )

            self.actualizar_todo()

            self.seleccionar_factura(id_factura)

        else:

            messagebox.showwarning(
                "No fue posible facturar",
                mensaje
            )

    def seleccionar_factura(self, id_factura):

        if id_factura is None:
            return

        for fila in self.tabla_facturas.get_children():

            valores = self.tabla_facturas.item(
                fila
            ).get("values", [])

            if valores and int(valores[0]) == id_factura:

                self.tabla_facturas.selection_set(fila)
                self.tabla_facturas.see(fila)

                return

    def exportar_factura(self):

        if self.id_factura is None:

            messagebox.showwarning(
                "Factura no seleccionada",
                "Seleccione una factura de la lista."
            )

            return

        factura = self.controller.obtener_factura(
            self.id_factura
        )

        exito, mensaje, ruta = self.reporte.exportar_factura(
            factura
        )

        if exito:

            messagebox.showinfo(
                "Factura exportada",
                mensaje + "\n\n" + ruta
            )

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    def anular_factura(self):

        if self.id_factura is None:

            messagebox.showwarning(
                "Factura no seleccionada",
                "Seleccione la factura que desea anular."
            )

            return

        factura = self.controller.obtener_factura(
            self.id_factura
        )

        if factura is None:
            return

        if not factura.esta_activa():

            messagebox.showinfo(
                "Factura anulada",
                "La factura seleccionada ya está anulada."
            )

            return

        respuesta = messagebox.askyesno(
            "Anular factura",
            (
                "¿Desea anular la factura "
                f"{factura.numero_factura}?\n\n"
                "La venta también quedará anulada y los "
                "productos regresarán al inventario."
            )
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.anular_venta(
            factura.id_venta
        )

        if exito:

            messagebox.showinfo(
                "Factura anulada",
                mensaje
            )

            self.actualizar_todo()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )
