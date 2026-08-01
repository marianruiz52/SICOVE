import tkinter as tk
from tkinter import ttk, messagebox

from datetime import datetime, date

from controladores.reporte_controller import ReporteController
from reportes.ventas_reporte import ReporteVentas


class VistaReportes(tk.Frame):

    REPORTES = (
        "Ventas por fecha",
        "Compras por proveedor",
        "Productos más vendidos",
        "Productos con pocas existencias",
        "Utilidad estimada",
        "Ventas por vendedor",
        "Cierre diario de caja"
    )

    def __init__(self, parent, usuario=None):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = ReporteController()
        self.exportador = ReporteVentas()

        self.usuario = usuario

        self.resultado = None

        hoy = date.today()

        self.reporte_seleccionado = tk.StringVar(
            value=self.REPORTES[0]
        )

        self.fecha_inicio = tk.StringVar(
            value=hoy.replace(day=1).strftime("%d/%m/%Y")
        )

        self.fecha_fin = tk.StringVar(
            value=hoy.strftime("%d/%m/%Y")
        )

        self.crear_interfaz()
        self.generar_reporte()

    # ======================================
    # CREAR INTERFAZ
    # ======================================

    def crear_interfaz(self):

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=2)
        self.rowconfigure(4, weight=1)

        # ======================================
        # TÍTULO
        # ======================================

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
            text="Reportes y Estadísticas",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text=(
                "Genere los reportes del sistema, "
                "revise las estadísticas y expórtelos."
            ),
            font=("Arial", 11),
            bg="#f9fafb",
            fg="#4b5563"
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

        # ======================================
        # FILTROS
        # ======================================

        frame_filtros = ttk.LabelFrame(
            self,
            text="Opciones del reporte",
            padding=12
        )

        frame_filtros.grid(
            row=1,
            column=0,
            padx=25,
            pady=10,
            sticky="ew"
        )

        frame_filtros.columnconfigure(1, weight=1)

        ttk.Label(
            frame_filtros,
            text="Reporte:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        self.combo_reporte = ttk.Combobox(
            frame_filtros,
            textvariable=self.reporte_seleccionado,
            values=self.REPORTES,
            state="readonly"
        )

        self.combo_reporte.grid(
            row=0,
            column=1,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ttk.Label(
            frame_filtros,
            text="Desde:"
        ).grid(
            row=0,
            column=2,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_filtros,
            textvariable=self.fecha_inicio,
            width=14
        ).grid(
            row=0,
            column=3,
            padx=5,
            pady=8
        )

        ttk.Label(
            frame_filtros,
            text="Hasta:"
        ).grid(
            row=0,
            column=4,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_filtros,
            textvariable=self.fecha_fin,
            width=14
        ).grid(
            row=0,
            column=5,
            padx=5,
            pady=8
        )

        frame_botones = tk.Frame(
            frame_filtros
        )

        frame_botones.grid(
            row=1,
            column=0,
            columnspan=6,
            pady=(10, 0),
            sticky="w"
        )

        ttk.Button(
            frame_botones,
            text="Generar reporte",
            command=self.generar_reporte
        ).grid(
            row=0,
            column=0,
            padx=(0, 5)
        )

        ttk.Button(
            frame_botones,
            text="Exportar a Excel (CSV)",
            command=self.exportar_csv
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Exportar a PDF",
            command=self.exportar_pdf
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        tk.Label(
            frame_filtros,
            text="Las fechas se escriben así: dd/mm/aaaa",
            font=("Arial", 9),
            fg="#4b5563"
        ).grid(
            row=2,
            column=0,
            columnspan=6,
            pady=(8, 0),
            sticky="w"
        )

        # ======================================
        # ESTADÍSTICAS
        # ======================================

        frame_estadisticas = tk.Frame(
            self,
            bg="#f9fafb"
        )

        frame_estadisticas.grid(
            row=2,
            column=0,
            padx=25,
            pady=(0, 5),
            sticky="ew"
        )

        for columna in range(4):

            frame_estadisticas.columnconfigure(
                columna,
                weight=1
            )

        self.lbl_ventas = self._crear_tarjeta(
            frame_estadisticas,
            "Ventas del período",
            0
        )

        self.lbl_compras = self._crear_tarjeta(
            frame_estadisticas,
            "Compras del período",
            1
        )

        self.lbl_ticket = self._crear_tarjeta(
            frame_estadisticas,
            "Venta promedio",
            2
        )

        self.lbl_alerta = self._crear_tarjeta(
            frame_estadisticas,
            "Productos en alerta",
            3
        )

        # ======================================
        # TABLA DEL REPORTE
        # ======================================

        self.frame_tabla = ttk.LabelFrame(
            self,
            text="Resultado del reporte",
            padding=10
        )

        self.frame_tabla.grid(
            row=3,
            column=0,
            padx=25,
            pady=10,
            sticky="nsew"
        )

        self.frame_tabla.rowconfigure(0, weight=1)
        self.frame_tabla.columnconfigure(0, weight=1)

        self.tabla = ttk.Treeview(
            self.frame_tabla,
            show="headings",
            selectmode="browse"
        )

        self.tabla.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll_vertical = ttk.Scrollbar(
            self.frame_tabla,
            orient="vertical",
            command=self.tabla.yview
        )

        scroll_vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scroll_horizontal = ttk.Scrollbar(
            self.frame_tabla,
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

        self.lbl_totales = tk.Label(
            self.frame_tabla,
            text="",
            font=("Arial", 11, "bold"),
            fg="#1f2937"
        )

        self.lbl_totales.grid(
            row=2,
            column=0,
            columnspan=2,
            pady=(8, 0),
            sticky="w"
        )

        # ======================================
        # GRÁFICA
        # ======================================

        frame_grafica = ttk.LabelFrame(
            self,
            text="Gráfica de ventas por día",
            padding=10
        )

        frame_grafica.grid(
            row=4,
            column=0,
            padx=25,
            pady=(0, 25),
            sticky="nsew"
        )

        frame_grafica.rowconfigure(0, weight=1)
        frame_grafica.columnconfigure(0, weight=1)

        self.lienzo = tk.Canvas(
            frame_grafica,
            bg="white",
            height=200,
            highlightthickness=0
        )

        self.lienzo.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.lienzo.bind(
            "<Configure>",
            lambda event: self.dibujar_grafica()
        )

    # ======================================
    # TARJETAS DE ESTADÍSTICAS
    # ======================================

    def _crear_tarjeta(self, padre, titulo, columna):

        marco = tk.Frame(
            padre,
            bg="#e5e7eb",
            padx=15,
            pady=10
        )

        marco.grid(
            row=0,
            column=columna,
            padx=5,
            sticky="ew"
        )

        tk.Label(
            marco,
            text=titulo,
            font=("Arial", 10),
            bg="#e5e7eb",
            fg="#4b5563"
        ).pack(anchor="w")

        etiqueta = tk.Label(
            marco,
            text="-",
            font=("Arial", 13, "bold"),
            bg="#e5e7eb",
            fg="#1f2937"
        )

        etiqueta.pack(anchor="w")

        return etiqueta

    # ======================================
    # VALIDAR LAS FECHAS
    # ======================================

    def _leer_fechas(self):

        try:

            inicio = datetime.strptime(
                self.fecha_inicio.get().strip(),
                "%d/%m/%Y"
            ).date()

        except ValueError:

            return None, None, (
                "La fecha inicial no es válida.\n"
                "Debe escribirse así: dd/mm/aaaa"
            )

        try:

            fin = datetime.strptime(
                self.fecha_fin.get().strip(),
                "%d/%m/%Y"
            ).date()

        except ValueError:

            return None, None, (
                "La fecha final no es válida.\n"
                "Debe escribirse así: dd/mm/aaaa"
            )

        if inicio > fin:

            return None, None, (
                "La fecha inicial no puede ser mayor "
                "que la fecha final."
            )

        return inicio, fin, ""

    # ======================================
    # GENERAR EL REPORTE
    # ======================================

    def generar_reporte(self):

        inicio, fin, mensaje = self._leer_fechas()

        if mensaje:

            messagebox.showwarning(
                "Fecha incorrecta",
                mensaje
            )

            return

        nombre = self.reporte_seleccionado.get()

        if nombre == "Ventas por fecha":

            self.resultado = self.controller.ventas_por_fecha(
                inicio,
                fin
            )

        elif nombre == "Compras por proveedor":

            self.resultado = self.controller.compras_por_proveedor(
                inicio,
                fin
            )

        elif nombre == "Productos más vendidos":

            self.resultado = self.controller.productos_mas_vendidos(
                inicio,
                fin
            )

        elif nombre == "Productos con pocas existencias":

            self.resultado = (
                self.controller.productos_pocas_existencias()
            )

        elif nombre == "Utilidad estimada":

            self.resultado = self.controller.utilidad_estimada(
                inicio,
                fin
            )

        elif nombre == "Ventas por vendedor":

            self.resultado = self.controller.ventas_por_vendedor(
                inicio,
                fin
            )

        else:

            self.resultado = self.controller.cierre_diario_caja(
                inicio,
                fin
            )

        self.mostrar_resultado()
        self.mostrar_estadisticas(inicio, fin)
        self.dibujar_grafica(inicio, fin)

        if not self.resultado["filas"]:

            messagebox.showinfo(
                "Sin datos",
                (
                    "El reporte no tiene datos en el rango "
                    "de fechas seleccionado."
                )
            )

    # ======================================
    # MOSTRAR EL RESULTADO EN LA TABLA
    # ======================================

    def mostrar_resultado(self):

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        columnas = self.resultado["columnas"]

        self.tabla["columns"] = columnas

        for columna in columnas:

            self.tabla.heading(
                columna,
                text=columna
            )

            self.tabla.column(
                columna,
                width=150,
                minwidth=80,
                anchor="center"
            )

        for fila in self.resultado["filas"]:

            self.tabla.insert(
                "",
                "end",
                values=fila
            )

        textos = []

        for nombre, valor in self.resultado["totales"].items():

            textos.append(f"{nombre}: {valor}")

        self.lbl_totales.configure(
            text="     |     ".join(textos)
        )

    # ======================================
    # ESTADÍSTICAS GENERALES
    # ======================================

    def mostrar_estadisticas(self, inicio, fin):

        estadisticas = self.controller.obtener_estadisticas(
            inicio,
            fin
        )

        self.lbl_ventas.configure(
            text=(
                f"L. {estadisticas['total_vendido']:,.2f}  "
                f"({estadisticas['ventas']})"
            )
        )

        self.lbl_compras.configure(
            text=(
                f"L. {estadisticas['total_comprado']:,.2f}  "
                f"({estadisticas['compras']})"
            )
        )

        self.lbl_ticket.configure(
            text=f"L. {estadisticas['ticket_promedio']:,.2f}"
        )

        self.lbl_alerta.configure(
            text=str(estadisticas["productos_alerta"])
        )

    # ======================================
    # DIBUJAR LA GRÁFICA DE BARRAS
    # ======================================

    def dibujar_grafica(self, inicio=None, fin=None):

        if inicio is None or fin is None:

            inicio, fin, mensaje = self._leer_fechas()

            if mensaje:
                return

        datos = self.controller.ventas_por_dia(
            inicio,
            fin
        )

        self.lienzo.delete("all")

        ancho = self.lienzo.winfo_width()
        alto = self.lienzo.winfo_height()

        if ancho < 50 or alto < 50:
            return

        if not datos:

            self.lienzo.create_text(
                ancho / 2,
                alto / 2,
                text="No hay ventas en este rango de fechas",
                font=("Arial", 11),
                fill="#4b5563"
            )

            return

        datos = datos[-15:]

        margen_izquierdo = 10
        margen_inferior = 25
        margen_superior = 20

        mayor = 0

        for etiqueta, total in datos:

            if total > mayor:
                mayor = total

        if mayor <= 0:
            return

        espacio = (ancho - margen_izquierdo * 2) / len(datos)

        ancho_barra = espacio * 0.6

        posicion = margen_izquierdo

        for etiqueta, total in datos:

            altura = (
                (total / mayor)
                * (alto - margen_inferior - margen_superior)
            )

            x1 = posicion + (espacio - ancho_barra) / 2
            x2 = x1 + ancho_barra

            y1 = alto - margen_inferior
            y2 = y1 - altura

            self.lienzo.create_rectangle(
                x1,
                y2,
                x2,
                y1,
                fill="#1f2937",
                outline=""
            )

            self.lienzo.create_text(
                (x1 + x2) / 2,
                y2 - 8,
                text=f"{total:,.0f}",
                font=("Arial", 8),
                fill="#1f2937"
            )

            self.lienzo.create_text(
                (x1 + x2) / 2,
                alto - 12,
                text=etiqueta,
                font=("Arial", 8),
                fill="#4b5563"
            )

            posicion += espacio

        self.lienzo.create_line(
            margen_izquierdo,
            alto - margen_inferior,
            ancho - margen_izquierdo,
            alto - margen_inferior,
            fill="#9ca3af"
        )

    # ======================================
    # EXPORTAR
    # ======================================

    def exportar_csv(self):

        if self.resultado is None:

            messagebox.showwarning(
                "Sin reporte",
                "Primero debe generar un reporte."
            )

            return

        exito, mensaje, ruta = self.exportador.exportar_csv(
            self.reporte_seleccionado.get(),
            self.resultado
        )

        if exito:

            messagebox.showinfo(
                "Reporte exportado",
                mensaje + "\n\n" + ruta
            )

        else:

            messagebox.showwarning(
                "No fue posible exportar",
                mensaje
            )

    def exportar_pdf(self):

        if self.resultado is None:

            messagebox.showwarning(
                "Sin reporte",
                "Primero debe generar un reporte."
            )

            return

        exito, mensaje, ruta = self.exportador.exportar_pdf(
            self.reporte_seleccionado.get(),
            self.resultado
        )

        if exito:

            messagebox.showinfo(
                "Reporte exportado",
                mensaje + "\n\n" + ruta
            )

        else:

            messagebox.showwarning(
                "No fue posible exportar",
                mensaje
            )
