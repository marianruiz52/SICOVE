import tkinter as tk
from tkinter import ttk, messagebox

from modelos.proveedor import Proveedor
from controladores.proveedor_controller import ProveedorController


class VistaProveedores(tk.Frame):

    def __init__(self, parent, usuario=None):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = ProveedorController()

        self.usuario = usuario

        self.id_proveedor = None

        self.nombre = tk.StringVar()
        self.rtn = tk.StringVar()
        self.direccion = tk.StringVar()
        self.telefono = tk.StringVar()
        self.correo = tk.StringVar()
        self.estado_proveedor = tk.StringVar(value="Activo")
        self.texto_busqueda = tk.StringVar()

        self.crear_interfaz()
        self.cargar_proveedores()

    # ======================================
    # CREAR INTERFAZ
    # ======================================

    def crear_interfaz(self):

        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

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
            text="Gestión de Proveedores",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text=(
                "Registre, modifique, active o desactive "
                "los proveedores de la empresa."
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
            self,
            text="Información del proveedor",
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

        ttk.Label(
            frame_formulario,
            text="Nombre:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        self.entry_nombre = ttk.Entry(
            frame_formulario,
            textvariable=self.nombre
        )

        self.entry_nombre.grid(
            row=0,
            column=1,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ttk.Label(
            frame_formulario,
            text="RTN:"
        ).grid(
            row=0,
            column=2,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_formulario,
            textvariable=self.rtn
        ).grid(
            row=0,
            column=3,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ttk.Label(
            frame_formulario,
            text="Teléfono:"
        ).grid(
            row=1,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_formulario,
            textvariable=self.telefono
        ).grid(
            row=1,
            column=1,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ttk.Label(
            frame_formulario,
            text="Correo:"
        ).grid(
            row=1,
            column=2,
            padx=(15, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_formulario,
            textvariable=self.correo
        ).grid(
            row=1,
            column=3,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ttk.Label(
            frame_formulario,
            text="Dirección:"
        ).grid(
            row=2,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        ttk.Entry(
            frame_formulario,
            textvariable=self.direccion
        ).grid(
            row=2,
            column=1,
            columnspan=3,
            padx=5,
            pady=8,
            sticky="ew"
        )

        ttk.Label(
            frame_formulario,
            text="Estado:"
        ).grid(
            row=3,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        self.combo_estado = ttk.Combobox(
            frame_formulario,
            textvariable=self.estado_proveedor,
            values=(
                "Activo",
                "Inactivo"
            ),
            state="readonly",
            width=20
        )

        self.combo_estado.grid(
            row=3,
            column=1,
            padx=5,
            pady=8,
            sticky="w"
        )

        # ======================================
        # BOTONES DEL FORMULARIO
        # ======================================

        frame_botones = tk.Frame(
            frame_formulario
        )

        frame_botones.grid(
            row=4,
            column=0,
            columnspan=4,
            pady=(15, 5),
            sticky="w"
        )

        ttk.Button(
            frame_botones,
            text="Guardar",
            command=self.guardar_proveedor
        ).grid(
            row=0,
            column=0,
            padx=(0, 5)
        )

        ttk.Button(
            frame_botones,
            text="Modificar",
            command=self.modificar_proveedor
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Activar",
            command=self.activar_proveedor
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Desactivar",
            command=self.desactivar_proveedor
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
            self,
            text="Buscar proveedor",
            padding=12
        )

        frame_busqueda.grid(
            row=2,
            column=0,
            padx=25,
            pady=10,
            sticky="ew"
        )

        frame_busqueda.columnconfigure(0, weight=1)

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
            command=self.buscar_proveedores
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
            lambda event: self.buscar_proveedores()
        )

        # ======================================
        # TABLA DE PROVEEDORES
        # ======================================

        frame_tabla = ttk.LabelFrame(
            self,
            text="Proveedores registrados",
            padding=10
        )

        frame_tabla.grid(
            row=3,
            column=0,
            padx=25,
            pady=(10, 25),
            sticky="nsew"
        )

        frame_tabla.rowconfigure(0, weight=1)
        frame_tabla.columnconfigure(0, weight=1)

        columnas = (
            "ID",
            "Nombre",
            "RTN",
            "Teléfono",
            "Correo",
            "Dirección",
            "Estado"
        )

        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse"
        )

        anchos = {
            "ID": 60,
            "Nombre": 220,
            "RTN": 140,
            "Teléfono": 110,
            "Correo": 180,
            "Dirección": 220,
            "Estado": 90
        }

        for columna in columnas:

            self.tabla.heading(
                columna,
                text=columna
            )

            self.tabla.column(
                columna,
                width=anchos[columna],
                minwidth=60,
                anchor=(
                    "center"
                    if columna in ("ID", "Estado")
                    else "w"
                )
            )

        self.tabla.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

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
            self.seleccionar_proveedor
        )

        self.entry_nombre.focus_set()

    # ======================================
    # CARGAR PROVEEDORES
    # ======================================

    def cargar_proveedores(self, proveedores=None):

        self.limpiar_tabla()

        if proveedores is None:

            proveedores = self.controller.listar_proveedores(
                incluir_inactivos=True
            )

        for proveedor in proveedores:

            self.tabla.insert(
                "",
                "end",
                values=(
                    proveedor.id_proveedor,
                    proveedor.nombre,
                    proveedor.rtn,
                    proveedor.telefono,
                    proveedor.correo,
                    proveedor.direccion,
                    proveedor.obtener_estado_texto()
                )
            )

    # ======================================
    # LIMPIAR TABLA
    # ======================================

    def limpiar_tabla(self):

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

    # ======================================
    # ARMAR EL PROVEEDOR DEL FORMULARIO
    # ======================================

    def _armar_proveedor(self):

        return Proveedor(
            id_proveedor=self.id_proveedor,
            nombre=self.nombre.get().strip(),
            rtn=self.rtn.get().strip(),
            direccion=self.direccion.get().strip(),
            telefono=self.telefono.get().strip(),
            correo=self.correo.get().strip(),
            estado=(
                self.estado_proveedor.get() == "Activo"
            )
        )

    # ======================================
    # GUARDAR
    # ======================================

    def guardar_proveedor(self):

        proveedor = self._armar_proveedor()
        proveedor.id_proveedor = None

        exito, mensaje = self.controller.guardar_proveedor(
            proveedor
        )

        if exito:

            messagebox.showinfo(
                "Proveedor registrado",
                mensaje
            )

            self.cargar_proveedores()
            self.limpiar_formulario()

        else:

            messagebox.showwarning(
                "No fue posible guardar",
                mensaje
            )

    # ======================================
    # MODIFICAR
    # ======================================

    def modificar_proveedor(self):

        if self.id_proveedor is None:

            messagebox.showwarning(
                "Proveedor no seleccionado",
                "Seleccione un proveedor de la tabla."
            )

            return

        respuesta = messagebox.askyesno(
            "Modificar proveedor",
            "¿Desea modificar el proveedor seleccionado?"
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.actualizar_proveedor(
            self._armar_proveedor()
        )

        if exito:

            messagebox.showinfo(
                "Proveedor modificado",
                mensaje
            )

            self.cargar_proveedores()
            self.limpiar_formulario()

        else:

            messagebox.showwarning(
                "No fue posible modificar",
                mensaje
            )

    # ======================================
    # ACTIVAR
    # ======================================

    def activar_proveedor(self):

        if self.id_proveedor is None:

            messagebox.showwarning(
                "Proveedor no seleccionado",
                "Seleccione el proveedor que desea activar."
            )

            return

        if self.estado_proveedor.get() == "Activo":

            messagebox.showinfo(
                "Proveedor activo",
                "El proveedor seleccionado ya se encuentra activo."
            )

            return

        respuesta = messagebox.askyesno(
            "Activar proveedor",
            "¿Desea activar el proveedor seleccionado?"
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.activar_proveedor(
            self.id_proveedor
        )

        if exito:

            messagebox.showinfo(
                "Proveedor activado",
                mensaje
            )

            self.cargar_proveedores()
            self.limpiar_formulario()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    # ======================================
    # DESACTIVAR
    # ======================================

    def desactivar_proveedor(self):

        if self.id_proveedor is None:

            messagebox.showwarning(
                "Proveedor no seleccionado",
                "Seleccione el proveedor que desea desactivar."
            )

            return

        if self.estado_proveedor.get() == "Inactivo":

            messagebox.showinfo(
                "Proveedor inactivo",
                "El proveedor seleccionado ya se encuentra inactivo."
            )

            return

        respuesta = messagebox.askyesno(
            "Desactivar proveedor",
            (
                "¿Desea desactivar el proveedor seleccionado?\n\n"
                "El proveedor no será eliminado de la base de datos."
            )
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.desactivar_proveedor(
            self.id_proveedor
        )

        if exito:

            messagebox.showinfo(
                "Proveedor desactivado",
                mensaje
            )

            self.cargar_proveedores()
            self.limpiar_formulario()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    # ======================================
    # BUSCAR
    # ======================================

    def buscar_proveedores(self):

        texto = self.texto_busqueda.get().strip()

        if not texto:

            self.cargar_proveedores()
            return

        resultados = self.controller.buscar_proveedores(
            texto
        )

        self.cargar_proveedores(
            proveedores=resultados
        )

        if not resultados:

            messagebox.showinfo(
                "Sin resultados",
                "No se encontraron proveedores con ese dato."
            )

    # ======================================
    # MOSTRAR TODOS
    # ======================================

    def mostrar_todos(self):

        self.texto_busqueda.set("")
        self.cargar_proveedores()

    # ======================================
    # SELECCIONAR PROVEEDOR
    # ======================================

    def seleccionar_proveedor(self, event=None):

        seleccion = self.tabla.selection()

        if not seleccion:
            return

        item = self.tabla.item(
            seleccion[0]
        )

        valores = item.get("values", [])

        if not valores:
            return

        self.id_proveedor = int(valores[0])

        self.nombre.set(valores[1])
        self.rtn.set(valores[2])
        self.telefono.set(valores[3])
        self.correo.set(valores[4])
        self.direccion.set(valores[5])
        self.estado_proveedor.set(valores[6])

    # ======================================
    # LIMPIAR FORMULARIO
    # ======================================

    def limpiar_formulario(self):

        self.id_proveedor = None

        self.nombre.set("")
        self.rtn.set("")
        self.direccion.set("")
        self.telefono.set("")
        self.correo.set("")
        self.estado_proveedor.set("Activo")

        for item in self.tabla.selection():
            self.tabla.selection_remove(item)

        self.entry_nombre.focus_set()
