import tkinter as tk
from tkinter import ttk, messagebox

from modelos.caja import MovimientoCaja
from controladores.caja_controller import CajaController


class VistaCaja(tk.Frame):

    def __init__(self, parent, usuario=None):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = CajaController()

        self.usuario = usuario

        self.caja_abierta = None

        self.monto_inicial = tk.StringVar()
        self.tipo_movimiento = tk.StringVar(value="Ingreso")
        self.monto_movimiento = tk.StringVar()
        self.concepto = tk.StringVar()
        self.monto_contado = tk.StringVar()

        self.crear_interfaz()
        self.actualizar_todo()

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
            text="Control de Caja",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text=(
                "Apertura de caja, ingresos, egresos "
                "y cierre con arqueo de efectivo."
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

        self.pestana_caja = tk.Frame(
            self.pestanas,
            bg="#f9fafb"
        )

        self.pestana_historial = tk.Frame(
            self.pestanas,
            bg="#f9fafb"
        )

        self.pestanas.add(
            self.pestana_caja,
            text="Caja del día"
        )

        self.pestanas.add(
            self.pestana_historial,
            text="Historial de cajas"
        )

        self.crear_pestana_caja()
        self.crear_pestana_historial()

    # ==================================================
    # PESTAÑA: CAJA DEL DÍA
    # ==================================================

    def crear_pestana_caja(self):

        self.pestana_caja.columnconfigure(0, weight=1)
        self.pestana_caja.columnconfigure(1, weight=1)
        self.pestana_caja.rowconfigure(2, weight=1)

        # ======================================
        # ESTADO DE LA CAJA
        # ======================================

        frame_estado = ttk.LabelFrame(
            self.pestana_caja,
            text="Estado de la caja",
            padding=12
        )

        frame_estado.grid(
            row=0,
            column=0,
            columnspan=2,
            padx=10,
            pady=10,
            sticky="ew"
        )

        frame_estado.columnconfigure(4, weight=1)

        self.lbl_estado = tk.Label(
            frame_estado,
            text="Caja cerrada",
            font=("Arial", 14, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        )

        self.lbl_estado.grid(
            row=0,
            column=0,
            columnspan=5,
            pady=(0, 10),
            sticky="w"
        )

        self.lbl_inicial = self._crear_dato(
            frame_estado,
            "Monto inicial",
            0
        )

        self.lbl_ingresos = self._crear_dato(
            frame_estado,
            "Ingresos",
            1
        )

        self.lbl_egresos = self._crear_dato(
            frame_estado,
            "Egresos",
            2
        )

        self.lbl_esperado = self._crear_dato(
            frame_estado,
            "Efectivo esperado",
            3
        )

        # ======================================
        # APERTURA Y CIERRE
        # ======================================

        frame_apertura = ttk.LabelFrame(
            self.pestana_caja,
            text="Apertura de caja",
            padding=12
        )

        frame_apertura.grid(
            row=1,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        frame_apertura.columnconfigure(1, weight=1)

        ttk.Label(
            frame_apertura,
            text="Monto inicial:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_apertura,
            textvariable=self.monto_inicial
        ).grid(
            row=0,
            column=1,
            padx=5,
            pady=8,
            sticky="ew"
        )

        self.boton_abrir = ttk.Button(
            frame_apertura,
            text="Aperturar caja",
            command=self.abrir_caja
        )

        self.boton_abrir.grid(
            row=1,
            column=0,
            columnspan=2,
            pady=(10, 0),
            sticky="w"
        )

        frame_cierre = ttk.LabelFrame(
            self.pestana_caja,
            text="Cierre de caja",
            padding=12
        )

        frame_cierre.grid(
            row=1,
            column=1,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        frame_cierre.columnconfigure(1, weight=1)

        ttk.Label(
            frame_cierre,
            text="Efectivo contado:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_cierre,
            textvariable=self.monto_contado
        ).grid(
            row=0,
            column=1,
            padx=5,
            pady=8,
            sticky="ew"
        )

        self.boton_cerrar = ttk.Button(
            frame_cierre,
            text="Cerrar caja",
            command=self.cerrar_caja
        )

        self.boton_cerrar.grid(
            row=1,
            column=0,
            columnspan=2,
            pady=(10, 0),
            sticky="w"
        )

        # ======================================
        # MOVIMIENTOS
        # ======================================

        frame_movimiento = ttk.LabelFrame(
            self.pestana_caja,
            text="Registrar ingreso o egreso",
            padding=12
        )

        frame_movimiento.grid(
            row=2,
            column=0,
            columnspan=2,
            padx=10,
            pady=10,
            sticky="ew"
        )

        frame_movimiento.columnconfigure(5, weight=1)

        ttk.Label(
            frame_movimiento,
            text="Tipo:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        ttk.Combobox(
            frame_movimiento,
            textvariable=self.tipo_movimiento,
            values=(
                "Ingreso",
                "Egreso"
            ),
            state="readonly",
            width=12
        ).grid(
            row=0,
            column=1,
            padx=5,
            pady=8
        )

        ttk.Label(
            frame_movimiento,
            text="Monto:"
        ).grid(
            row=0,
            column=2,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_movimiento,
            textvariable=self.monto_movimiento,
            width=14
        ).grid(
            row=0,
            column=3,
            padx=5,
            pady=8
        )

        ttk.Label(
            frame_movimiento,
            text="Concepto:"
        ).grid(
            row=0,
            column=4,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_movimiento,
            textvariable=self.concepto
        ).grid(
            row=0,
            column=5,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ttk.Button(
            frame_movimiento,
            text="Registrar",
            command=self.registrar_movimiento
        ).grid(
            row=0,
            column=6,
            padx=(15, 0),
            pady=8
        )

        # ======================================
        # TABLA DE MOVIMIENTOS
        # ======================================

        frame_tabla = ttk.LabelFrame(
            self.pestana_caja,
            text="Movimientos de la caja",
            padding=10
        )

        frame_tabla.grid(
            row=3,
            column=0,
            columnspan=2,
            padx=10,
            pady=(0, 10),
            sticky="nsew"
        )

        self.pestana_caja.rowconfigure(3, weight=2)

        frame_tabla.rowconfigure(0, weight=1)
        frame_tabla.columnconfigure(0, weight=1)

        columnas = (
            "No.",
            "Tipo",
            "Monto",
            "Concepto",
            "Fecha"
        )

        self.tabla_movimientos = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse",
            height=6
        )

        anchos = {
            "No.": 60,
            "Tipo": 100,
            "Monto": 120,
            "Concepto": 380,
            "Fecha": 170
        }

        for columna in columnas:

            self.tabla_movimientos.heading(
                columna,
                text=columna
            )

            self.tabla_movimientos.column(
                columna,
                width=anchos[columna],
                minwidth=60,
                anchor=(
                    "w"
                    if columna == "Concepto"
                    else "center"
                )
            )

        self.tabla_movimientos.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll = ttk.Scrollbar(
            frame_tabla,
            orient="vertical",
            command=self.tabla_movimientos.yview
        )

        scroll.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.tabla_movimientos.configure(
            yscrollcommand=scroll.set
        )

    # ======================================
    # DATOS DEL ENCABEZADO
    # ======================================

    def _crear_dato(self, padre, titulo, columna):

        marco = tk.Frame(
            padre,
            bg="#e5e7eb",
            padx=15,
            pady=10
        )

        marco.grid(
            row=1,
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
            text="L. 0.00",
            font=("Arial", 13, "bold"),
            bg="#e5e7eb",
            fg="#1f2937"
        )

        etiqueta.pack(anchor="w")

        return etiqueta

    # ==================================================
    # PESTAÑA: HISTORIAL
    # ==================================================

    def crear_pestana_historial(self):

        self.pestana_historial.columnconfigure(0, weight=1)
        self.pestana_historial.rowconfigure(0, weight=1)

        frame_tabla = ttk.LabelFrame(
            self.pestana_historial,
            text="Cajas registradas",
            padding=10
        )

        frame_tabla.grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="nsew"
        )

        frame_tabla.rowconfigure(0, weight=1)
        frame_tabla.columnconfigure(0, weight=1)

        columnas = (
            "No.",
            "Apertura",
            "Cierre",
            "Inicial",
            "Esperado",
            "Contado",
            "Diferencia",
            "Estado"
        )

        self.tabla_cajas = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse"
        )

        for columna in columnas:

            self.tabla_cajas.heading(
                columna,
                text=columna
            )

            self.tabla_cajas.column(
                columna,
                width=140,
                minwidth=70,
                anchor="center"
            )

        self.tabla_cajas.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scroll = ttk.Scrollbar(
            frame_tabla,
            orient="vertical",
            command=self.tabla_cajas.yview
        )

        scroll.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.tabla_cajas.configure(
            yscrollcommand=scroll.set
        )

        ttk.Button(
            self.pestana_historial,
            text="Actualizar",
            command=self.actualizar_todo
        ).grid(
            row=1,
            column=0,
            padx=10,
            pady=(0, 10),
            sticky="w"
        )

    # ==================================================
    # ACTUALIZAR LA PANTALLA
    # ==================================================

    def actualizar_todo(self):

        self.caja_abierta = self.controller.obtener_caja_abierta()

        self.actualizar_estado()
        self.cargar_movimientos()
        self.cargar_cajas()

    def actualizar_estado(self):

        if self.caja_abierta is None:

            self.lbl_estado.configure(
                text="No hay ninguna caja abierta",
                fg="#b91c1c"
            )

            self.lbl_inicial.configure(text="L. 0.00")
            self.lbl_ingresos.configure(text="L. 0.00")
            self.lbl_egresos.configure(text="L. 0.00")
            self.lbl_esperado.configure(text="L. 0.00")

            self.boton_abrir.configure(state="normal")
            self.boton_cerrar.configure(state="disabled")

            return

        resumen = self.controller.obtener_resumen(
            self.caja_abierta.id_caja
        )

        apertura = self.caja_abierta.fecha_apertura.strftime(
            "%d/%m/%Y %I:%M %p"
        )

        self.lbl_estado.configure(
            text=(
                f"Caja No. {self.caja_abierta.id_caja} abierta "
                f"desde el {apertura}"
            ),
            fg="#166534"
        )

        self.lbl_inicial.configure(
            text=f"L. {resumen['monto_inicial']:,.2f}"
        )

        self.lbl_ingresos.configure(
            text=f"L. {resumen['ingresos']:,.2f}"
        )

        self.lbl_egresos.configure(
            text=f"L. {resumen['egresos']:,.2f}"
        )

        self.lbl_esperado.configure(
            text=f"L. {resumen['esperado']:,.2f}"
        )

        self.boton_abrir.configure(state="disabled")
        self.boton_cerrar.configure(state="normal")

    def cargar_movimientos(self):

        for fila in self.tabla_movimientos.get_children():
            self.tabla_movimientos.delete(fila)

        if self.caja_abierta is None:
            return

        movimientos = self.controller.listar_movimientos(
            self.caja_abierta.id_caja
        )

        for movimiento in movimientos:

            self.tabla_movimientos.insert(
                "",
                "end",
                values=(
                    movimiento.id_movimiento_caja,
                    movimiento.tipo_movimiento,
                    f"{movimiento.monto:,.2f}",
                    movimiento.concepto,
                    movimiento.fecha.strftime("%d/%m/%Y %I:%M %p")
                )
            )

    def cargar_cajas(self):

        for fila in self.tabla_cajas.get_children():
            self.tabla_cajas.delete(fila)

        for caja in self.controller.listar_cajas():

            if caja.fecha_cierre is None:
                cierre = "Sin cerrar"
            else:
                cierre = caja.fecha_cierre.strftime(
                    "%d/%m/%Y %I:%M %p"
                )

            self.tabla_cajas.insert(
                "",
                "end",
                values=(
                    caja.id_caja,
                    caja.fecha_apertura.strftime(
                        "%d/%m/%Y %I:%M %p"
                    ),
                    cierre,
                    f"{caja.monto_inicial:,.2f}",
                    (
                        f"{caja.monto_esperado:,.2f}"
                        if caja.monto_esperado is not None
                        else "-"
                    ),
                    (
                        f"{caja.monto_final:,.2f}"
                        if caja.monto_final is not None
                        else "-"
                    ),
                    (
                        f"{caja.diferencia:,.2f}"
                        if caja.diferencia is not None
                        else "-"
                    ),
                    caja.estado
                )
            )

    # ==================================================
    # ACCIONES
    # ==================================================

    def abrir_caja(self):

        respuesta = messagebox.askyesno(
            "Aperturar caja",
            (
                "¿Desea aperturar la caja con L. "
                f"{self.monto_inicial.get()}?"
            )
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.abrir_caja(
            self.monto_inicial.get()
        )

        if exito:

            messagebox.showinfo(
                "Caja aperturada",
                mensaje
            )

            self.monto_inicial.set("")
            self.actualizar_todo()

        else:

            messagebox.showwarning(
                "No fue posible aperturar",
                mensaje
            )

    def registrar_movimiento(self):

        if self.caja_abierta is None:

            messagebox.showwarning(
                "Caja cerrada",
                (
                    "No hay ninguna caja abierta.\n"
                    "Debe aperturar la caja primero."
                )
            )

            return

        valido, monto, mensaje = self.controller.convertir_monto(
            self.monto_movimiento.get()
        )

        if not valido:

            messagebox.showwarning(
                "Dato incorrecto",
                mensaje
            )

            return

        movimiento = MovimientoCaja(
            id_caja=self.caja_abierta.id_caja,
            tipo_movimiento=self.tipo_movimiento.get(),
            monto=monto,
            concepto=self.concepto.get()
        )

        exito, mensaje = self.controller.registrar_movimiento(
            movimiento
        )

        if exito:

            messagebox.showinfo(
                "Movimiento registrado",
                mensaje
            )

            self.monto_movimiento.set("")
            self.concepto.set("")

            self.actualizar_todo()

        else:

            messagebox.showwarning(
                "No fue posible registrar",
                mensaje
            )

    def cerrar_caja(self):

        if self.caja_abierta is None:

            messagebox.showwarning(
                "Caja cerrada",
                "No hay ninguna caja abierta."
            )

            return

        esperado = self.controller.calcular_monto_esperado(
            self.caja_abierta.id_caja
        )

        respuesta = messagebox.askyesno(
            "Cerrar caja",
            (
                "¿Desea cerrar la caja?\n\n"
                f"Efectivo esperado: L. {esperado:,.2f}\n"
                f"Efectivo contado: L. {self.monto_contado.get()}"
            )
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.cerrar_caja(
            self.caja_abierta.id_caja,
            self.monto_contado.get()
        )

        if exito:

            messagebox.showinfo(
                "Caja cerrada",
                mensaje
            )

            self.monto_contado.set("")
            self.actualizar_todo()

        else:

            messagebox.showwarning(
                "No fue posible cerrar",
                mensaje
            )
