import tkinter as tk
from tkinter import ttk, messagebox

from controladores.usuario_controller import UsuarioController


class VistaLogin(tk.Frame):

    def __init__(self, parent, al_iniciar_sesion):

        super().__init__(
            parent,
            bg="#e5e7eb"
        )

        self.parent = parent
        self.al_iniciar_sesion = al_iniciar_sesion

        self.controller = UsuarioController()

        self.nombre_usuario = tk.StringVar()
        self.clave = tk.StringVar()
        self.mostrar_clave = tk.BooleanVar(value=False)

        self.crear_interfaz()
        self.verificar_administrador_inicial()

    # ======================================
    # CREAR INTERFAZ
    # ======================================

    def crear_interfaz(self):

        self.pack(
            fill="both",
            expand=True
        )

        self.columnconfigure(
            0,
            weight=1
        )

        self.rowconfigure(
            0,
            weight=1
        )

        # Contenedor central
        contenedor = tk.Frame(
            self,
            bg="white",
            padx=40,
            pady=35
        )

        contenedor.grid(
            row=0,
            column=0
        )

        contenedor.columnconfigure(
            0,
            weight=1
        )

        # ======================================
        # TÍTULO
        # ======================================

        tk.Label(
            contenedor,
            text="SICOVE",
            font=("Arial", 28, "bold"),
            bg="white",
            fg="#1f2937"
        ).grid(
            row=0,
            column=0,
            sticky="ew"
        )

        tk.Label(
            contenedor,
            text=(
                "Sistema de Control de Inventario,\n"
                "Compras y Ventas"
            ),
            font=("Arial", 11),
            bg="white",
            fg="#4b5563",
            justify="center"
        ).grid(
            row=1,
            column=0,
            pady=(5, 25),
            sticky="ew"
        )

        # ======================================
        # USUARIO
        # ======================================

        ttk.Label(
            contenedor,
            text="Nombre de usuario:"
        ).grid(
            row=2,
            column=0,
            pady=(0, 5),
            sticky="w"
        )

        self.entry_usuario = ttk.Entry(
            contenedor,
            textvariable=self.nombre_usuario,
            width=35
        )

        self.entry_usuario.grid(
            row=3,
            column=0,
            ipady=5,
            sticky="ew"
        )

        # ======================================
        # CONTRASEÑA
        # ======================================

        ttk.Label(
            contenedor,
            text="Contraseña:"
        ).grid(
            row=4,
            column=0,
            pady=(15, 5),
            sticky="w"
        )

        self.entry_clave = ttk.Entry(
            contenedor,
            textvariable=self.clave,
            show="*",
            width=35
        )

        self.entry_clave.grid(
            row=5,
            column=0,
            ipady=5,
            sticky="ew"
        )

        ttk.Checkbutton(
            contenedor,
            text="Mostrar contraseña",
            variable=self.mostrar_clave,
            command=self.cambiar_visibilidad_clave
        ).grid(
            row=6,
            column=0,
            pady=(8, 15),
            sticky="w"
        )

        # ======================================
        # BOTÓN INICIAR SESIÓN
        # ======================================

        self.boton_ingresar = ttk.Button(
            contenedor,
            text="Iniciar sesión",
            command=self.iniciar_sesion
        )

        self.boton_ingresar.grid(
            row=7,
            column=0,
            ipady=5,
            sticky="ew"
        )

        # ======================================
        # ADMINISTRADOR INICIAL
        # ======================================

        self.frame_administrador = tk.Frame(
            contenedor,
            bg="white"
        )

        self.frame_administrador.grid(
            row=8,
            column=0,
            pady=(20, 0),
            sticky="ew"
        )

        self.lbl_sin_usuarios = tk.Label(
            self.frame_administrador,
            text=(
                "No existen usuarios registrados.\n"
                "Debe crear el administrador inicial."
            ),
            font=("Arial", 9),
            bg="white",
            fg="#b45309",
            justify="center"
        )

        self.lbl_sin_usuarios.pack(
            pady=(0, 8)
        )

        self.btn_crear_administrador = ttk.Button(
            self.frame_administrador,
            text="Crear administrador inicial",
            command=self.abrir_administrador_inicial
        )

        self.btn_crear_administrador.pack(
            fill="x"
        )

        # Ocultarlo inicialmente
        self.frame_administrador.grid_remove()

        # ======================================
        # EVENTOS
        # ======================================

        self.entry_usuario.bind(
            "<Return>",
            lambda event: self.entry_clave.focus_set()
        )

        self.entry_clave.bind(
            "<Return>",
            lambda event: self.iniciar_sesion()
        )

        self.entry_usuario.focus_set()

    # ======================================
    # MOSTRAR CONTRASEÑA
    # ======================================

    def cambiar_visibilidad_clave(self):

        caracter = (
            ""
            if self.mostrar_clave.get()
            else "*"
        )

        self.entry_clave.configure(
            show=caracter
        )

    # ======================================
    # VERIFICAR SI EXISTEN USUARIOS
    # ======================================

    def verificar_administrador_inicial(self):

        cantidad_usuarios = (
            self.controller.contar_usuarios()
        )

        if cantidad_usuarios == 0:

            self.frame_administrador.grid()

            self.entry_usuario.configure(
                state="disabled"
            )

            self.entry_clave.configure(
                state="disabled"
            )

            self.boton_ingresar.configure(
                state="disabled"
            )

        else:

            self.frame_administrador.grid_remove()

            self.entry_usuario.configure(
                state="normal"
            )

            self.entry_clave.configure(
                state="normal"
            )

            self.boton_ingresar.configure(
                state="normal"
            )

            self.entry_usuario.focus_set()

    # ======================================
    # INICIAR SESIÓN
    # ======================================

    def iniciar_sesion(self):

        nombre_usuario = (
            self.nombre_usuario.get().strip()
        )

        clave = self.clave.get()

        exito, mensaje, usuario = (
            self.controller.autenticar(
                nombre_usuario,
                clave
            )
        )

        if not exito:

            messagebox.showwarning(
                "Inicio de sesión",
                mensaje,
                parent=self.parent
            )

            self.clave.set("")
            self.entry_clave.focus_set()

            return

        # Entregar el usuario autenticado a main.py
        self.al_iniciar_sesion(
            usuario
        )

    # ======================================
    # CREAR ADMINISTRADOR INICIAL
    # ======================================

    def abrir_administrador_inicial(self):

        ventana = tk.Toplevel(
            self.parent
        )

        ventana.title(
            "Crear administrador inicial"
        )

        ventana.geometry(
            "480x360"
        )

        ventana.resizable(
            False,
            False
        )

        ventana.transient(
            self.parent
        )

        ventana.grab_set()

        nombre = tk.StringVar()
        clave = tk.StringVar()
        confirmar_clave = tk.StringVar()
        mostrar = tk.BooleanVar(value=False)

        frame = ttk.LabelFrame(
            ventana,
            text="Administrador del sistema",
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

        # Usuario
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

        entry_nombre = ttk.Entry(
            frame,
            textvariable=nombre
        )

        entry_nombre.grid(
            row=0,
            column=1,
            pady=8,
            sticky="ew"
        )

        # Contraseña
        ttk.Label(
            frame,
            text="Contraseña:"
        ).grid(
            row=1,
            column=0,
            padx=(0, 10),
            pady=8,
            sticky="w"
        )

        entry_clave = ttk.Entry(
            frame,
            textvariable=clave,
            show="*"
        )

        entry_clave.grid(
            row=1,
            column=1,
            pady=8,
            sticky="ew"
        )

        # Confirmar contraseña
        ttk.Label(
            frame,
            text="Confirmar:"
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

        # Mostrar contraseña
        def cambiar_visibilidad():

            caracter = (
                ""
                if mostrar.get()
                else "*"
            )

            entry_clave.configure(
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

        ttk.Label(
            frame,
            text=(
                "La contraseña debe tener al menos 8 caracteres, "
                "una letra y un número."
            ),
            foreground="#4b5563",
            wraplength=390
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            pady=(5, 15),
            sticky="w"
        )

        # Guardar administrador
        def guardar_administrador():

            exito, mensaje = (
                self.controller.crear_administrador_inicial(
                    nombre.get().strip(),
                    clave.get(),
                    confirmar_clave.get()
                )
            )

            if exito:

                messagebox.showinfo(
                    "Administrador creado",
                    mensaje,
                    parent=ventana
                )

                usuario_creado = nombre.get().strip()

                ventana.destroy()

                self.verificar_administrador_inicial()

                self.nombre_usuario.set(
                    usuario_creado
                )

                self.clave.set("")
                self.entry_clave.focus_set()

            else:

                messagebox.showwarning(
                    "No fue posible crear",
                    mensaje,
                    parent=ventana
                )

        frame_botones = tk.Frame(
            frame
        )

        frame_botones.grid(
            row=5,
            column=0,
            columnspan=2,
            pady=(10, 0)
        )

        ttk.Button(
            frame_botones,
            text="Crear administrador",
            command=guardar_administrador
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        ttk.Button(
            frame_botones,
            text="Cancelar",
            command=ventana.destroy
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        entry_nombre.bind(
            "<Return>",
            lambda event: entry_clave.focus_set()
        )

        entry_clave.bind(
            "<Return>",
            lambda event: entry_confirmar.focus_set()
        )

        entry_confirmar.bind(
            "<Return>",
            lambda event: guardar_administrador()
        )

        entry_nombre.focus_set()