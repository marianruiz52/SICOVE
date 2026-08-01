import tkinter as tk
from tkinter import ttk, messagebox

from modelos.usuario import Usuario
from controladores.usuario_controller import UsuarioController


class VistaUsuarios(tk.Frame):

    def __init__(self, parent):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = UsuarioController()

        # Usuario seleccionado en la tabla
        self.id_usuario = None

        # Relaciona el nombre del rol con su ID
        self.roles_por_nombre = {}

        # Variables del formulario
        self.nombre_usuario = tk.StringVar()
        self.rol_usuario = tk.StringVar()
        self.estado_usuario = tk.StringVar(value="Activo")

        self.clave = tk.StringVar()
        self.confirmar_clave = tk.StringVar()
        self.mostrar_clave = tk.BooleanVar(value=False)

        # Variable de búsqueda
        self.texto_busqueda = tk.StringVar()

        self.crear_area_scroll()
        self.crear_interfaz()

        self.cargar_roles()
        self.cargar_usuarios()

        self.activar_scroll_rueda(
            self.contenido
        )

    # ==================================================
    # ÁREA CON SCROLL
    # ==================================================

    def crear_area_scroll(self):

        self.rowconfigure(
            0,
            weight=1
        )

        self.columnconfigure(
            0,
            weight=1
        )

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

        self.ventana_canvas = (
            self.canvas.create_window(
                (0, 0),
                window=self.contenido,
                anchor="nw"
            )
        )

        self.contenido.bind(
            "<Configure>",
            self.actualizar_area_scroll
        )

        self.canvas.bind(
            "<Configure>",
            self.ajustar_ancho_contenido
        )

    def actualizar_area_scroll(
        self,
        event=None
    ):

        region = self.canvas.bbox("all")

        if region is not None:

            self.canvas.configure(
                scrollregion=region
            )

    def ajustar_ancho_contenido(
        self,
        event
    ):

        self.canvas.itemconfigure(
            self.ventana_canvas,
            width=event.width
        )

    def desplazar_con_rueda(
        self,
        event
    ):

        delta = getattr(
            event,
            "delta",
            0
        )

        numero = getattr(
            event,
            "num",
            None
        )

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

    def activar_scroll_rueda(
        self,
        widget
    ):

        # Las tablas conservan su propio desplazamiento
        if not isinstance(
            widget,
            ttk.Treeview
        ):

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
        self.crear_formulario()
        self.crear_busqueda()
        self.crear_tabla()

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
            text="Seguridad y Usuarios",
            font=("Arial", 20, "bold"),
            bg="#f9fafb",
            fg="#1f2937"
        ).pack(
            anchor="w"
        )

        tk.Label(
            frame_titulo,
            text=(
                "Registre usuarios, asigne roles, cambie "
                "contraseñas y controle su estado."
            ),
            font=("Arial", 11),
            bg="#f9fafb",
            fg="#4b5563"
        ).pack(
            anchor="w",
            pady=(4, 0)
        )

    # ==================================================
    # FORMULARIO
    # ==================================================

    def crear_formulario(self):

        frame_formulario = ttk.LabelFrame(
            self.contenido,
            text="Información del usuario",
            padding=15
        )

        frame_formulario.grid(
            row=1,
            column=0,
            padx=25,
            pady=10,
            sticky="ew"
        )

        frame_formulario.columnconfigure(
            1,
            weight=1
        )

        frame_formulario.columnconfigure(
            3,
            weight=1
        )

        # ------------------------------------------
        # Nombre de usuario
        # ------------------------------------------

        ttk.Label(
            frame_formulario,
            text="Nombre de usuario:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=7,
            sticky="w"
        )

        self.entry_nombre_usuario = ttk.Entry(
            frame_formulario,
            textvariable=self.nombre_usuario
        )

        self.entry_nombre_usuario.grid(
            row=0,
            column=1,
            padx=(0, 20),
            pady=7,
            sticky="ew"
        )

        # ------------------------------------------
        # Rol
        # ------------------------------------------

        ttk.Label(
            frame_formulario,
            text="Rol:"
        ).grid(
            row=0,
            column=2,
            padx=(0, 10),
            pady=7,
            sticky="w"
        )

        frame_rol = tk.Frame(
            frame_formulario
        )

        frame_rol.grid(
            row=0,
            column=3,
            pady=7,
            sticky="ew"
        )

        frame_rol.columnconfigure(
            0,
            weight=1
        )

        self.combo_rol = ttk.Combobox(
            frame_rol,
            textvariable=self.rol_usuario,
            state="readonly"
        )

        self.combo_rol.grid(
            row=0,
            column=0,
            padx=(0, 5),
            sticky="ew"
        )

        ttk.Button(
            frame_rol,
            text="Actualizar",
            command=self.actualizar_roles
        ).grid(
            row=0,
            column=1
        )

        # ------------------------------------------
        # Contraseña
        # ------------------------------------------

        ttk.Label(
            frame_formulario,
            text="Contraseña:"
        ).grid(
            row=1,
            column=0,
            padx=(0, 10),
            pady=7,
            sticky="w"
        )

        self.entry_clave = ttk.Entry(
            frame_formulario,
            textvariable=self.clave,
            show="*"
        )

        self.entry_clave.grid(
            row=1,
            column=1,
            padx=(0, 20),
            pady=7,
            sticky="ew"
        )

        # ------------------------------------------
        # Confirmar contraseña
        # ------------------------------------------

        ttk.Label(
            frame_formulario,
            text="Confirmar contraseña:"
        ).grid(
            row=1,
            column=2,
            padx=(0, 10),
            pady=7,
            sticky="w"
        )

        self.entry_confirmar_clave = ttk.Entry(
            frame_formulario,
            textvariable=self.confirmar_clave,
            show="*"
        )

        self.entry_confirmar_clave.grid(
            row=1,
            column=3,
            pady=7,
            sticky="ew"
        )

        # ------------------------------------------
        # Estado
        # ------------------------------------------

        ttk.Label(
            frame_formulario,
            text="Estado:"
        ).grid(
            row=2,
            column=0,
            padx=(0, 10),
            pady=7,
            sticky="w"
        )

        self.combo_estado = ttk.Combobox(
            frame_formulario,
            textvariable=self.estado_usuario,
            values=(
                "Activo",
                "Inactivo"
            ),
            state="readonly"
        )

        self.combo_estado.grid(
            row=2,
            column=1,
            padx=(0, 20),
            pady=7,
            sticky="ew"
        )

        ttk.Checkbutton(
            frame_formulario,
            text="Mostrar contraseña",
            variable=self.mostrar_clave,
            command=self.cambiar_visibilidad_clave
        ).grid(
            row=2,
            column=2,
            columnspan=2,
            pady=7,
            sticky="w"
        )

        ttk.Label(
            frame_formulario,
            text=(
                "La contraseña del formulario solo se utiliza "
                "al registrar un usuario nuevo."
            ),
            foreground="#4b5563"
        ).grid(
            row=3,
            column=0,
            columnspan=4,
            pady=(5, 10),
            sticky="w"
        )

        # ------------------------------------------
        # Botones
        # ------------------------------------------

        frame_botones = tk.Frame(
            frame_formulario
        )

        frame_botones.grid(
            row=4,
            column=0,
            columnspan=4,
            sticky="w"
        )

        ttk.Button(
            frame_botones,
            text="Guardar",
            command=self.guardar_usuario
        ).grid(
            row=0,
            column=0,
            padx=(0, 5)
        )

        ttk.Button(
            frame_botones,
            text="Modificar",
            command=self.modificar_usuario
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Cambiar contraseña",
            command=self.abrir_cambio_clave
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Activar",
            command=self.activar_usuario
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Desactivar",
            command=self.desactivar_usuario
        ).grid(
            row=0,
            column=4,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Limpiar",
            command=self.limpiar_formulario
        ).grid(
            row=0,
            column=5,
            padx=5
        )

    # ==================================================
    # BÚSQUEDA
    # ==================================================

    def crear_busqueda(self):

        frame_busqueda = ttk.LabelFrame(
            self.contenido,
            text="Buscar usuario",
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
            command=self.buscar_usuarios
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
            lambda event: self.buscar_usuarios()
        )

    # ==================================================
    # TABLA
    # ==================================================

    def crear_tabla(self):

        frame_tabla = ttk.LabelFrame(
            self.contenido,
            text="Usuarios registrados",
            padding=10
        )

        frame_tabla.grid(
            row=3,
            column=0,
            padx=25,
            pady=(10, 25),
            sticky="ew"
        )

        frame_tabla.columnconfigure(
            0,
            weight=1
        )

        columnas = (
            "ID",
            "Usuario",
            "Rol",
            "Estado"
        )

        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings",
            selectmode="browse",
            height=14
        )

        self.tabla.heading(
            "ID",
            text="ID"
        )

        self.tabla.heading(
            "Usuario",
            text="Nombre de usuario"
        )

        self.tabla.heading(
            "Rol",
            text="Rol"
        )

        self.tabla.heading(
            "Estado",
            text="Estado"
        )

        self.tabla.column(
            "ID",
            width=70,
            minwidth=60,
            anchor="center",
            stretch=False
        )

        self.tabla.column(
            "Usuario",
            width=300,
            minwidth=180,
            anchor="w"
        )

        self.tabla.column(
            "Rol",
            width=250,
            minwidth=150,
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
            self.seleccionar_usuario
        )

        self.tabla.tag_configure(
            "activo",
            background="#dcfce7"
        )

        self.tabla.tag_configure(
            "inactivo",
            background="#e5e7eb"
        )

        self.entry_nombre_usuario.focus_set()

    # ==================================================
    # CARGAR ROLES
    # ==================================================

    def cargar_roles(self):

        roles = self.controller.listar_roles()

        self.roles_por_nombre = {
            rol.nombre_rol: rol.id_rol
            for rol in roles
        }

        nombres_roles = list(
            self.roles_por_nombre.keys()
        )

        self.combo_rol.configure(
            values=nombres_roles
        )

        return roles

    def actualizar_roles(self):

        rol_actual = self.rol_usuario.get()

        self.cargar_roles()

        if rol_actual in self.roles_por_nombre:

            self.rol_usuario.set(
                rol_actual
            )

        else:

            self.rol_usuario.set("")

        messagebox.showinfo(
            "Roles actualizados",
            "La lista de roles fue actualizada."
        )

    def obtener_id_rol(self):

        nombre_rol = self.rol_usuario.get()

        return self.roles_por_nombre.get(
            nombre_rol
        )

    # ==================================================
    # MOSTRAR CONTRASEÑA
    # ==================================================

    def cambiar_visibilidad_clave(self):

        caracter = (
            ""
            if self.mostrar_clave.get()
            else "*"
        )

        self.entry_clave.configure(
            show=caracter
        )

        self.entry_confirmar_clave.configure(
            show=caracter
        )

    # ==================================================
    # CARGAR USUARIOS
    # ==================================================

    def cargar_usuarios(
        self,
        usuarios=None
    ):

        self.limpiar_tabla()

        if usuarios is None:

            usuarios = self.controller.listar_usuarios(
                incluir_inactivos=True
            )

        for usuario in usuarios:

            estado_texto = (
                "Activo"
                if usuario.estado
                else "Inactivo"
            )

            etiqueta = (
                "activo"
                if usuario.estado
                else "inactivo"
            )

            self.tabla.insert(
                "",
                "end",
                values=(
                    usuario.id_usuario,
                    usuario.nombre_usuario,
                    usuario.nombre_rol,
                    estado_texto
                ),
                tags=(etiqueta,)
            )

    def limpiar_tabla(self):

        for fila in self.tabla.get_children():

            self.tabla.delete(
                fila
            )

    # ==================================================
    # GUARDAR USUARIO
    # ==================================================

    def guardar_usuario(self):

        id_rol = self.obtener_id_rol()

        usuario = Usuario(
            nombre_usuario=(
                self.nombre_usuario.get().strip()
            ),
            clave=self.clave.get(),
            id_rol=id_rol,
            nombre_rol=self.rol_usuario.get(),
            estado=(
                self.estado_usuario.get()
                == "Activo"
            )
        )

        exito, mensaje = (
            self.controller.guardar_usuario(
                usuario,
                self.confirmar_clave.get()
            )
        )

        if exito:

            messagebox.showinfo(
                "Usuario registrado",
                mensaje
            )

            self.cargar_usuarios()
            self.limpiar_formulario()

        else:

            messagebox.showwarning(
                "No fue posible guardar",
                mensaje
            )

    # ==================================================
    # MODIFICAR USUARIO
    # ==================================================

    def modificar_usuario(self):

        if self.id_usuario is None:

            messagebox.showwarning(
                "Usuario no seleccionado",
                "Seleccione un usuario de la tabla."
            )

            return

        id_rol = self.obtener_id_rol()

        usuario_actual = (
            self.controller.obtener_usuario(
                self.id_usuario
            )
        )

        if usuario_actual is None:

            messagebox.showerror(
                "Error",
                "No fue posible obtener el usuario seleccionado."
            )

            return

        nuevo_estado = (
            self.estado_usuario.get()
            == "Activo"
        )

        usuario = Usuario(
            id_usuario=self.id_usuario,
            nombre_usuario=(
                self.nombre_usuario.get().strip()
            ),
            id_rol=id_rol,
            nombre_rol=self.rol_usuario.get(),

            # Se conserva temporalmente el estado anterior.
            # El cambio de estado se realiza después mediante
            # activar_usuario o desactivar_usuario.
            estado=usuario_actual.estado
        )

        respuesta = messagebox.askyesno(
            "Modificar usuario",
            "¿Desea modificar el usuario seleccionado?"
        )

        if not respuesta:
            return

        exito, mensaje = (
            self.controller.actualizar_usuario(
                usuario
            )
        )

        if not exito:

            messagebox.showwarning(
                "No fue posible modificar",
                mensaje
            )

            return

        mensaje_estado = ""

        if nuevo_estado != usuario_actual.estado:

            if nuevo_estado:

                exito_estado, mensaje_estado = (
                    self.controller.activar_usuario(
                        self.id_usuario
                    )
                )

            else:

                exito_estado, mensaje_estado = (
                    self.controller.desactivar_usuario(
                        self.id_usuario
                    )
                )

            if not exito_estado:

                messagebox.showwarning(
                    "Usuario modificado parcialmente",
                    (
                        f"{mensaje}\n\n"
                        "Sin embargo, no se pudo cambiar "
                        f"el estado:\n{mensaje_estado}"
                    )
                )

                self.cargar_usuarios()
                self.limpiar_formulario()
                return

        messagebox.showinfo(
            "Usuario modificado",
            mensaje
        )

        self.cargar_usuarios()
        self.limpiar_formulario()

    # ==================================================
    # ACTIVAR USUARIO
    # ==================================================

    def activar_usuario(self):

        if self.id_usuario is None:

            messagebox.showwarning(
                "Usuario no seleccionado",
                "Seleccione el usuario que desea activar."
            )

            return

        if self.estado_usuario.get() == "Activo":

            messagebox.showinfo(
                "Usuario activo",
                "El usuario seleccionado ya se encuentra activo."
            )

            return

        respuesta = messagebox.askyesno(
            "Activar usuario",
            "¿Desea activar el usuario seleccionado?"
        )

        if not respuesta:
            return

        exito, mensaje = (
            self.controller.activar_usuario(
                self.id_usuario
            )
        )

        if exito:

            messagebox.showinfo(
                "Usuario activado",
                mensaje
            )

            self.cargar_usuarios()
            self.limpiar_formulario()

        else:

            messagebox.showerror(
                "Error",
                mensaje
            )

    # ==================================================
    # DESACTIVAR USUARIO
    # ==================================================

    def desactivar_usuario(self):

        if self.id_usuario is None:

            messagebox.showwarning(
                "Usuario no seleccionado",
                "Seleccione el usuario que desea desactivar."
            )

            return

        if self.estado_usuario.get() == "Inactivo":

            messagebox.showinfo(
                "Usuario inactivo",
                "El usuario seleccionado ya se encuentra inactivo."
            )

            return

        respuesta = messagebox.askyesno(
            "Desactivar usuario",
            (
                "¿Desea desactivar el usuario seleccionado?\n\n"
                "El usuario no podrá iniciar sesión."
            )
        )

        if not respuesta:
            return

        exito, mensaje = (
            self.controller.desactivar_usuario(
                self.id_usuario
            )
        )

        if exito:

            messagebox.showinfo(
                "Usuario desactivado",
                mensaje
            )

            self.cargar_usuarios()
            self.limpiar_formulario()

        else:

            messagebox.showwarning(
                "No fue posible desactivar",
                mensaje
            )

    # ==================================================
    # CAMBIAR CONTRASEÑA
    # ==================================================

    def abrir_cambio_clave(self):

        if self.id_usuario is None:

            messagebox.showwarning(
                "Usuario no seleccionado",
                (
                    "Seleccione el usuario al que desea "
                    "cambiarle la contraseña."
                )
            )

            return

        nombre = self.nombre_usuario.get().strip()

        ventana_clave = tk.Toplevel(
            self
        )

        ventana_clave.title(
            "Cambiar contraseña"
        )

        ventana_clave.geometry(
            "450x300"
        )

        ventana_clave.resizable(
            False,
            False
        )

        ventana_clave.transient(
            self.winfo_toplevel()
        )

        ventana_clave.grab_set()

        nueva_clave = tk.StringVar()
        confirmar_clave = tk.StringVar()
        mostrar = tk.BooleanVar(value=False)

        frame = ttk.LabelFrame(
            ventana_clave,
            text="Nueva contraseña",
            padding=20
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        frame.columnconfigure(
            1,
            weight=1
        )

        ttk.Label(
            frame,
            text="Usuario:"
        ).grid(
            row=0,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        ttk.Label(
            frame,
            text=nombre,
            font=("Arial", 10, "bold")
        ).grid(
            row=0,
            column=1,
            pady=8,
            sticky="w"
        )

        ttk.Label(
            frame,
            text="Nueva contraseña:"
        ).grid(
            row=1,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        entry_nueva = ttk.Entry(
            frame,
            textvariable=nueva_clave,
            show="*"
        )

        entry_nueva.grid(
            row=1,
            column=1,
            pady=8,
            sticky="ew"
        )

        ttk.Label(
            frame,
            text="Confirmar contraseña:"
        ).grid(
            row=2,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        entry_confirmar = ttk.Entry(
            frame,
            textvariable=confirmar_clave,
            show="*"
        )

        entry_confirmar.grid(
            row=2,
            column=1,
            pady=8,
            sticky="ew"
        )

        def cambiar_visibilidad():

            caracter = (
                ""
                if mostrar.get()
                else "*"
            )

            entry_nueva.configure(
                show=caracter
            )

            entry_confirmar.configure(
                show=caracter
            )

        ttk.Checkbutton(
            frame,
            text="Mostrar contraseña",
            variable=mostrar,
            command=cambiar_visibilidad
        ).grid(
            row=3,
            column=0,
            columnspan=2,
            pady=8,
            sticky="w"
        )

        def guardar_nueva_clave():

            exito, mensaje = (
                self.controller.cambiar_clave(
                    self.id_usuario,
                    nueva_clave.get(),
                    confirmar_clave.get()
                )
            )

            if exito:

                messagebox.showinfo(
                    "Contraseña actualizada",
                    mensaje,
                    parent=ventana_clave
                )

                ventana_clave.destroy()

            else:

                messagebox.showwarning(
                    "No fue posible cambiar",
                    mensaje,
                    parent=ventana_clave
                )

        frame_botones = tk.Frame(
            frame
        )

        frame_botones.grid(
            row=4,
            column=0,
            columnspan=2,
            pady=(15, 0)
        )

        ttk.Button(
            frame_botones,
            text="Guardar contraseña",
            command=guardar_nueva_clave
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Cancelar",
            command=ventana_clave.destroy
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        entry_nueva.focus_set()

    # ==================================================
    # BUSCAR USUARIOS
    # ==================================================

    def buscar_usuarios(self):

        texto = self.texto_busqueda.get().strip()

        if not texto:

            self.cargar_usuarios()
            return

        usuarios = (
            self.controller.buscar_usuarios(
                texto
            )
        )

        self.cargar_usuarios(
            usuarios
        )

        if not usuarios:

            messagebox.showinfo(
                "Sin resultados",
                (
                    "No se encontraron usuarios con "
                    "el nombre o rol indicado."
                )
            )

    def mostrar_todos(self):

        self.texto_busqueda.set("")
        self.cargar_usuarios()

    # ==================================================
    # SELECCIONAR USUARIO
    # ==================================================

    def seleccionar_usuario(
        self,
        event=None
    ):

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

        id_usuario = int(
            valores[0]
        )

        usuario = self.controller.obtener_usuario(
            id_usuario
        )

        if usuario is None:

            messagebox.showerror(
                "Error",
                "No fue posible cargar el usuario seleccionado."
            )

            return

        self.id_usuario = usuario.id_usuario

        self.nombre_usuario.set(
            usuario.nombre_usuario
        )

        self.rol_usuario.set(
            usuario.nombre_rol
        )

        self.estado_usuario.set(
            "Activo"
            if usuario.estado
            else "Inactivo"
        )

        # Las contraseñas nunca se cargan desde la base de datos
        self.clave.set("")
        self.confirmar_clave.set("")

    # ==================================================
    # LIMPIAR FORMULARIO
    # ==================================================

    def limpiar_formulario(self):

        self.id_usuario = None

        self.nombre_usuario.set("")
        self.rol_usuario.set("")
        self.estado_usuario.set("Activo")

        self.clave.set("")
        self.confirmar_clave.set("")

        self.mostrar_clave.set(False)

        self.entry_clave.configure(
            show="*"
        )

        self.entry_confirmar_clave.configure(
            show="*"
        )

        for item in self.tabla.selection():

            self.tabla.selection_remove(
                item
            )

        self.entry_nombre_usuario.focus_set()