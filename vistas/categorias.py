import tkinter as tk
from tkinter import ttk, messagebox

from modelos.categoria import Categoria
from controladores.categoria_controller import CategoriaController


class VistaCategorias(tk.Frame):

    def __init__(self, parent):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = CategoriaController()

        # ID de la categoría seleccionada
        self.id_categoria = None

        # Variables del formulario
        self.nombre_categoria = tk.StringVar()
        self.estado_categoria = tk.StringVar(value="Activa")
        self.texto_busqueda = tk.StringVar()

        self.crear_interfaz()
        self.cargar_categorias()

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
            text="Gestión de Categorías",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(anchor="w")

        tk.Label(
            frame_titulo,
            text=(
                "Registre, modifique, active o desactive "
                "las categorías de productos."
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
            text="Información de la categoría",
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
            textvariable=self.nombre_categoria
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
            text="Estado:"
        ).grid(
            row=1,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        self.combo_estado = ttk.Combobox(
            frame_formulario,
            textvariable=self.estado_categoria,
            values=(
                "Activa",
                "Inactiva"
            ),
            state="readonly",
            width=20
        )

        self.combo_estado.grid(
            row=1,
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
            row=2,
            column=0,
            columnspan=2,
            pady=(15, 5),
            sticky="w"
        )

        ttk.Button(
            frame_botones,
            text="Guardar",
            command=self.guardar_categoria
        ).grid(
            row=0,
            column=0,
            padx=(0, 5)
        )

        ttk.Button(
            frame_botones,
            text="Modificar",
            command=self.modificar_categoria
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Activar",
            command=self.activar_categoria
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Desactivar",
            command=self.desactivar_categoria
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
            text="Buscar categoría",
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
            command=self.buscar_categorias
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
            padx=(5, 0)
        )

        self.entry_busqueda.bind(
            "<Return>",
            lambda event: self.buscar_categorias()
        )

        # ======================================
        # TABLA DE CATEGORÍAS
        # ======================================

        frame_tabla = ttk.LabelFrame(
            self,
            text="Categorías registradas",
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
            "Estado"
        )

        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse"
        )

        self.tabla.heading(
            "ID",
            text="ID"
        )

        self.tabla.heading(
            "Nombre",
            text="Nombre de la categoría"
        )

        self.tabla.heading(
            "Estado",
            text="Estado"
        )

        self.tabla.column(
            "ID",
            width=80,
            minwidth=60,
            anchor="center",
            stretch=False
        )

        self.tabla.column(
            "Nombre",
            width=450,
            minwidth=200,
            anchor="w"
        )

        self.tabla.column(
            "Estado",
            width=120,
            minwidth=100,
            anchor="center",
            stretch=False
        )

        self.tabla.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # Barra vertical de la tabla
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

        # Barra horizontal de la tabla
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
            self.seleccionar_categoria
        )

        self.entry_nombre.focus_set()

    # ======================================
    # CARGAR CATEGORÍAS
    # ======================================

    def cargar_categorias(self, categorias=None):

        self.limpiar_tabla()

        if categorias is None:
            categorias = self.controller.listar_categorias(
                incluir_inactivas=True
            )

        for categoria in categorias:

            estado_texto = (
                "Activa"
                if categoria.estado
                else "Inactiva"
            )

            self.tabla.insert(
                "",
                "end",
                values=(
                    categoria.id_categoria,
                    categoria.nombre_categoria,
                    estado_texto
                )
            )

    # ======================================
    # LIMPIAR TABLA
    # ======================================

    def limpiar_tabla(self):

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

    # ======================================
    # GUARDAR
    # ======================================

    def guardar_categoria(self):

        nombre = self.nombre_categoria.get().strip()

        estado = (
            self.estado_categoria.get() == "Activa"
        )

        categoria = Categoria(
            nombre_categoria=nombre,
            estado=estado
        )

        exito, mensaje = self.controller.guardar_categoria(
            categoria
        )

        if exito:

            messagebox.showinfo(
                "Categoría registrada",
                mensaje
            )

            self.cargar_categorias()
            self.limpiar_formulario()

        else:

            messagebox.showwarning(
                "No fue posible guardar",
                mensaje
            )

    # ======================================
    # MODIFICAR
    # ======================================

    def modificar_categoria(self):

        if self.id_categoria is None:

            messagebox.showwarning(
                "Categoría no seleccionada",
                "Seleccione una categoría de la tabla."
            )

            return

        nombre = self.nombre_categoria.get().strip()

        estado = (
            self.estado_categoria.get() == "Activa"
        )

        categoria = Categoria(
            id_categoria=self.id_categoria,
            nombre_categoria=nombre,
            estado=estado
        )

        respuesta = messagebox.askyesno(
            "Modificar categoría",
            "¿Desea modificar la categoría seleccionada?"
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.actualizar_categoria(
            categoria
        )

        if exito:

            messagebox.showinfo(
                "Categoría modificada",
                mensaje
            )

            self.cargar_categorias()
            self.limpiar_formulario()

        else:

            messagebox.showwarning(
                "No fue posible modificar",
                mensaje
            )

    # ======================================
    # ACTIVAR
    # ======================================

    def activar_categoria(self):

        if self.id_categoria is None:

            messagebox.showwarning(
                "Categoría no seleccionada",
                "Seleccione la categoría que desea activar."
            )

            return

        if self.estado_categoria.get() == "Activa":

            messagebox.showinfo(
                "Categoría activa",
                "La categoría seleccionada ya se encuentra activa."
            )

            return

        respuesta = messagebox.askyesno(
            "Activar categoría",
            "¿Desea activar la categoría seleccionada?"
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.activar_categoria(
            self.id_categoria
        )

        if exito:

            messagebox.showinfo(
                "Categoría activada",
                mensaje
            )

            self.cargar_categorias()
            self.limpiar_formulario()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    # ======================================
    # DESACTIVAR
    # ======================================

    def desactivar_categoria(self):

        if self.id_categoria is None:

            messagebox.showwarning(
                "Categoría no seleccionada",
                "Seleccione la categoría que desea desactivar."
            )

            return

        if self.estado_categoria.get() == "Inactiva":

            messagebox.showinfo(
                "Categoría inactiva",
                "La categoría seleccionada ya se encuentra inactiva."
            )

            return

        respuesta = messagebox.askyesno(
            "Desactivar categoría",
            (
                "¿Desea desactivar la categoría seleccionada?\n\n"
                "La categoría no será eliminada de la base de datos."
            )
        )

        if not respuesta:
            return

        exito, mensaje = self.controller.desactivar_categoria(
            self.id_categoria
        )

        if exito:

            messagebox.showinfo(
                "Categoría desactivada",
                mensaje
            )

            self.cargar_categorias()
            self.limpiar_formulario()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    # ======================================
    # BUSCAR
    # ======================================

    def buscar_categorias(self):

        texto = self.texto_busqueda.get().strip()

        if not texto:

            self.cargar_categorias()
            return

        resultados = self.controller.buscar_categorias(
            texto
        )

        self.cargar_categorias(
            categorias=resultados
        )

        if not resultados:

            messagebox.showinfo(
                "Sin resultados",
                "No se encontraron categorías con ese nombre."
            )

    # ======================================
    # MOSTRAR TODAS
    # ======================================

    def mostrar_todas(self):

        self.texto_busqueda.set("")
        self.cargar_categorias()

    # ======================================
    # SELECCIONAR CATEGORÍA
    # ======================================

    def seleccionar_categoria(self, event=None):

        seleccion = self.tabla.selection()

        if not seleccion:
            return

        item = self.tabla.item(
            seleccion[0]
        )

        valores = item.get("values", [])

        if not valores:
            return

        self.id_categoria = int(valores[0])

        self.nombre_categoria.set(
            valores[1]
        )

        self.estado_categoria.set(
            valores[2]
        )

    # ======================================
    # LIMPIAR FORMULARIO
    # ======================================

    def limpiar_formulario(self):

        self.id_categoria = None

        self.nombre_categoria.set("")
        self.estado_categoria.set("Activa")

        for item in self.tabla.selection():
            self.tabla.selection_remove(item)

        self.entry_nombre.focus_set()