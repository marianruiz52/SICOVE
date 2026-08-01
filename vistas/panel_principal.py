import tkinter as tk
from tkinter import ttk, messagebox

from vistas.clientes import VistaClientes
from vistas.categorias import VistaCategorias
from vistas.productos import VistaProductos
from vistas.inventarios import VistaInventario
from vistas.usuarios import VistaUsuarios
from vistas.proveedores import VistaProveedores
from vistas.compras import VistaCompras
from vistas.ventas_view import VistaVentas
from vistas.caja import VistaCaja
from vistas.reportes_view import VistaReportes


class PanelPrincipal:

    # ==================================================
    # PERMISOS POR ROL
    # ==================================================

    PERMISOS_POR_ROL = {

        "administrador": {
            "inicio",
            "usuarios",
            "categorias",
            "productos",
            "proveedores",
            "clientes",
            "compras",
            "ventas",
            "inventario",
            "caja",
            "reportes"
        },

        "vendedor": {
            "inicio",
            "clientes",
            "ventas",
            "caja",
            "reportes"
        },

        "encargado de bodega": {
            "inicio",
            "categorias",
            "productos",
            "proveedores",
            "compras",
            "inventario",
            "reportes"
        },

        "bodega": {
            "inicio",
            "categorias",
            "productos",
            "proveedores",
            "compras",
            "inventario",
            "reportes"
        }
    }

    # ==================================================
    # CONSTRUCTOR
    # ==================================================

    def __init__(
        self,
        root,
        usuario=None,
        al_cerrar_sesion=None
    ):

        self.root = root
        self.usuario = usuario
        self.al_cerrar_sesion = al_cerrar_sesion

        self.vista_actual = None

        # Obtener permisos según el rol del usuario
        self.permisos = self.obtener_permisos_usuario()

        self.root.title(
            "SICOVE - Panel principal"
        )

        self.root.geometry(
            "1200x700"
        )

        self.root.minsize(
            1000,
            600
        )

        self.configurar_estilos()
        self.crear_interfaz()
        self.mostrar_inicio()

    # ==================================================
    # PERMISOS
    # ==================================================

    def obtener_permisos_usuario(self):

        nombre_rol = self.obtener_rol_usuario()

        nombre_rol = str(
            nombre_rol or ""
        ).strip().lower()

        return self.PERMISOS_POR_ROL.get(
            nombre_rol,
            {"inicio"}
        )

    def tiene_permiso(self, permiso):

        return permiso in self.permisos

    def verificar_permiso(self, permiso):

        if self.tiene_permiso(permiso):
            return True

        messagebox.showwarning(
            "Acceso denegado",
            (
                "Su usuario no tiene permiso para "
                "acceder a este módulo."
            ),
            parent=self.root
        )

        return False

    # ==================================================
    # ESTILOS
    # ==================================================

    def configurar_estilos(self):

        estilo = ttk.Style()

        try:
            estilo.theme_use("clam")

        except tk.TclError:
            pass

        estilo.configure(
            "Menu.TButton",
            font=("Arial", 11),
            padding=(15, 10),
            anchor="w"
        )

        estilo.configure(
            "Titulo.TLabel",
            font=("Arial", 20, "bold")
        )

        estilo.configure(
            "Subtitulo.TLabel",
            font=("Arial", 11)
        )

    # ==================================================
    # INTERFAZ PRINCIPAL
    # ==================================================

    def crear_interfaz(self):

        self.root.grid_rowconfigure(
            0,
            weight=0
        )

        self.root.grid_rowconfigure(
            1,
            weight=1
        )

        self.root.grid_columnconfigure(
            0,
            weight=0
        )

        self.root.grid_columnconfigure(
            1,
            weight=1
        )

        self.crear_encabezado()
        self.crear_menu_lateral()
        self.crear_contenedor()

    # ==================================================
    # ENCABEZADO
    # ==================================================

    def crear_encabezado(self):

        encabezado = tk.Frame(
            self.root,
            bg="#1f2937",
            height=70
        )

        encabezado.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="nsew"
        )

        encabezado.grid_propagate(False)

        encabezado.grid_columnconfigure(
            1,
            weight=1
        )

        lbl_titulo = tk.Label(
            encabezado,
            text="SICOVE",
            font=("Arial", 22, "bold"),
            bg="#1f2937",
            fg="white"
        )

        lbl_titulo.grid(
            row=0,
            column=0,
            padx=25,
            pady=18,
            sticky="w"
        )

        nombre_usuario = (
            self.obtener_nombre_usuario()
        )

        nombre_rol = (
            self.obtener_rol_usuario()
        )

        lbl_usuario = tk.Label(
            encabezado,
            text=(
                f"Usuario: {nombre_usuario}  |  "
                f"Rol: {nombre_rol}"
            ),
            font=("Arial", 11),
            bg="#1f2937",
            fg="white"
        )

        lbl_usuario.grid(
            row=0,
            column=1,
            padx=25,
            pady=18,
            sticky="e"
        )

    # ==================================================
    # MENÚ LATERAL
    # ==================================================

    def crear_menu_lateral(self):

        self.menu_lateral = tk.Frame(
            self.root,
            bg="#e5e7eb",
            width=220
        )

        self.menu_lateral.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.menu_lateral.grid_propagate(
            False
        )

        self.menu_lateral.grid_columnconfigure(
            0,
            weight=1
        )

        opciones = [
            (
                "Inicio",
                "inicio",
                self.mostrar_inicio
            ),
            (
                "Usuarios",
                "usuarios",
                self.mostrar_usuarios
            ),
            (
                "Categorías",
                "categorias",
                self.mostrar_categorias
            ),
            (
                "Productos",
                "productos",
                self.mostrar_productos
            ),
            (
                "Proveedores",
                "proveedores",
                self.mostrar_proveedores
            ),
            (
                "Clientes",
                "clientes",
                self.mostrar_clientes
            ),
            (
                "Compras",
                "compras",
                self.mostrar_compras
            ),
            (
                "Ventas y facturación",
                "ventas",
                self.mostrar_ventas
            ),
            (
                "Inventario",
                "inventario",
                self.mostrar_inventario
            ),
            (
                "Caja",
                "caja",
                self.mostrar_caja
            ),
            (
                "Reportes",
                "reportes",
                self.mostrar_reportes
            )
        ]

        fila_visible = 0

        for texto, permiso, comando in opciones:

            if not self.tiene_permiso(
                permiso
            ):
                continue

            boton = ttk.Button(
                self.menu_lateral,
                text=texto,
                command=comando,
                style="Menu.TButton"
            )

            boton.grid(
                row=fila_visible,
                column=0,
                padx=10,
                pady=3,
                sticky="ew"
            )

            fila_visible += 1

        boton_salir = ttk.Button(
            self.menu_lateral,
            text="Cerrar sesión",
            command=self.cerrar_sesion,
            style="Menu.TButton"
        )

        boton_salir.grid(
            row=fila_visible,
            column=0,
            padx=10,
            pady=(25, 5),
            sticky="ew"
        )

    # ==================================================
    # CONTENEDOR CENTRAL
    # ==================================================

    def crear_contenedor(self):

        self.contenedor = tk.Frame(
            self.root,
            bg="#f9fafb"
        )

        self.contenedor.grid(
            row=1,
            column=1,
            sticky="nsew"
        )

        self.contenedor.grid_rowconfigure(
            0,
            weight=1
        )

        self.contenedor.grid_columnconfigure(
            0,
            weight=1
        )

    def limpiar_contenedor(self):

        for widget in self.contenedor.winfo_children():

            widget.destroy()

        self.vista_actual = None

    # ==================================================
    # INICIO
    # ==================================================

    def mostrar_inicio(self):

        if not self.verificar_permiso(
            "inicio"
        ):
            return

        self.limpiar_contenedor()

        frame_inicio = tk.Frame(
            self.contenedor,
            bg="#f9fafb"
        )

        frame_inicio.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=30,
            pady=30
        )

        ttk.Label(
            frame_inicio,
            text="Panel principal",
            style="Titulo.TLabel"
        ).pack(
            anchor="w"
        )

        ttk.Label(
            frame_inicio,
            text=(
                "Sistema de Control de Inventario, "
                "Compras y Ventas"
            ),
            style="Subtitulo.TLabel"
        ).pack(
            anchor="w",
            pady=(5, 30)
        )

        if self.tiene_permiso("clientes"):

            self.crear_tarjeta(
                frame_inicio,
                "Clientes",
                "Consultar y administrar clientes."
            )

        if self.tiene_permiso("ventas"):

            self.crear_tarjeta(
                frame_inicio,
                "Ventas",
                "Registrar ventas y generar facturas."
            )

        if self.tiene_permiso("inventario"):

            self.crear_tarjeta(
                frame_inicio,
                "Inventario",
                "Consultar existencias y movimientos."
            )

        if self.tiene_permiso("usuarios"):

            self.crear_tarjeta(
                frame_inicio,
                "Usuarios",
                "Administrar usuarios, roles y contraseñas."
            )

    def crear_tarjeta(
        self,
        padre,
        titulo,
        descripcion
    ):

        tarjeta = ttk.LabelFrame(
            padre,
            text=titulo,
            padding=20
        )

        tarjeta.pack(
            fill="x",
            pady=8
        )

        ttk.Label(
            tarjeta,
            text=descripcion,
            font=("Arial", 11)
        ).pack(
            anchor="w"
        )

    # ==================================================
    # MÓDULO PENDIENTE
    # ==================================================

    def mostrar_modulo_pendiente(
        self,
        nombre_modulo
    ):

        self.limpiar_contenedor()

        frame = tk.Frame(
            self.contenedor,
            bg="#f9fafb"
        )

        frame.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        ttk.Label(
            frame,
            text=nombre_modulo,
            style="Titulo.TLabel"
        ).pack(
            pady=(80, 10)
        )

        ttk.Label(
            frame,
            text=(
                "Este módulo se encuentra "
                "pendiente de integración."
            ),
            font=("Arial", 12)
        ).pack()

    # ==================================================
    # USUARIOS
    # ==================================================

    def mostrar_usuarios(self):

        if not self.verificar_permiso(
            "usuarios"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaUsuarios(
            self.contenedor
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # CATEGORÍAS
    # ==================================================

    def mostrar_categorias(self):

        if not self.verificar_permiso(
            "categorias"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaCategorias(
            self.contenedor
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # PRODUCTOS
    # ==================================================

    def mostrar_productos(self):

        if not self.verificar_permiso(
            "productos"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaProductos(
            self.contenedor
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # PROVEEDORES
    # ==================================================

    def mostrar_proveedores(self):

        if not self.verificar_permiso(
            "proveedores"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaProveedores(
            self.contenedor,
            usuario=self.usuario
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # CLIENTES
    # ==================================================

    def mostrar_clientes(self):

        if not self.verificar_permiso(
            "clientes"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaClientes(
            self.contenedor
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # COMPRAS
    # ==================================================

    def mostrar_compras(self):

        if not self.verificar_permiso(
            "compras"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaCompras(
            self.contenedor,
            usuario=self.usuario
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # VENTAS
    # ==================================================

    def mostrar_ventas(self):

        if not self.verificar_permiso(
            "ventas"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaVentas(
            self.contenedor,
            usuario=self.usuario
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # INVENTARIO
    # ==================================================

    def mostrar_inventario(self):

        if not self.verificar_permiso(
            "inventario"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaInventario(
            self.contenedor
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # CAJA
    # ==================================================

    def mostrar_caja(self):

        if not self.verificar_permiso(
            "caja"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaCaja(
            self.contenedor,
            usuario=self.usuario
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # REPORTES
    # ==================================================

    def mostrar_reportes(self):

        if not self.verificar_permiso(
            "reportes"
        ):
            return

        self.limpiar_contenedor()

        self.vista_actual = VistaReportes(
            self.contenedor,
            usuario=self.usuario
        )

        self.vista_actual.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

    # ==================================================
    # USUARIO Y SESIÓN
    # ==================================================

    def obtener_nombre_usuario(self):

        if self.usuario is None:
            return "Usuario"

        if isinstance(
            self.usuario,
            dict
        ):

            return self.usuario.get(
                "nombre_usuario",
                self.usuario.get(
                    "nombre",
                    "Usuario"
                )
            )

        return getattr(
            self.usuario,
            "nombre_usuario",
            getattr(
                self.usuario,
                "nombre",
                "Usuario"
            )
        )

    def obtener_rol_usuario(self):

        if self.usuario is None:
            return "Sin rol"

        if isinstance(
            self.usuario,
            dict
        ):

            return self.usuario.get(
                "nombre_rol",
                self.usuario.get(
                    "rol",
                    "Sin rol"
                )
            )

        return getattr(
            self.usuario,
            "nombre_rol",
            "Sin rol"
        )

    def cerrar_sesion(self):

        respuesta = messagebox.askyesno(
            "Cerrar sesión",
            "¿Desea cerrar la sesión actual?",
            parent=self.root
        )

        if not respuesta:
            return

        if self.al_cerrar_sesion is not None:

            self.al_cerrar_sesion()

        else:

            self.root.destroy()