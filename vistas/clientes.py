import tkinter as tk
from tkinter import ttk, messagebox

from modelos.cliente import Cliente
from controladores.cliente_controller import ClienteController


class VistaClientes(tk.Frame):

    def __init__(self, parent):

        super().__init__(
            parent,
            bg="#f9fafb"
        )

        self.controller = ClienteController()
        self.id_cliente = None

        # Crear el área desplazable
        self.crear_area_scroll()

        # Crear todos los controles dentro del frame desplazable
        self.crear_interfaz()
        self.cargar_clientes()

    # ======================================
    # ÁREA CON SCROLL
    # ======================================

    def crear_area_scroll(self):

        # El Frame principal ocupará todo el contenedor
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Canvas que permitirá el desplazamiento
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

        # Barra vertical
        self.scroll_vertical = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview
        )

        self.scroll_vertical.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        self.canvas.configure(
            yscrollcommand=self.scroll_vertical.set
        )

        # Frame que contendrá todos los controles
        self.contenido = tk.Frame(
            self.canvas,
            bg="#f9fafb"
        )

        # Insertar el Frame dentro del Canvas
        self.ventana_canvas = self.canvas.create_window(
            (0, 0),
            window=self.contenido,
            anchor="nw"
        )

        # Conservamos este nombre para no modificar el resto
        # del código existente.
        self.ventana = self.contenido

        # Actualizar el área desplazable
        self.contenido.bind(
            "<Configure>",
            self.actualizar_area_scroll
        )

        # Hacer que el contenido tenga el mismo ancho del Canvas
        self.canvas.bind(
            "<Configure>",
            self.ajustar_ancho_contenido
        )

        # Activar la rueda del mouse
        self.canvas.bind_all(
            "<MouseWheel>",
            self.desplazar_con_rueda
        )

    def actualizar_area_scroll(self, event=None):

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def ajustar_ancho_contenido(self, event):

        self.canvas.itemconfigure(
            self.ventana_canvas,
            width=event.width
        )

    def desplazar_con_rueda(self, event):

        if self.winfo_exists():

            self.canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )



    # ======================================
    # CREAR INTERFAZ
    # ======================================

    def crear_interfaz(self):


        # ==========================
        # FRAME FORMULARIO
        # ==========================

        frame_form = tk.LabelFrame(
            self.ventana,
            text="Información del Cliente",
            padx=10,
            pady=10
        )

        frame_form.pack(
            padx=10,
            pady=10,
            fill="x"
        )


        # Variables

        self.identidad = tk.StringVar()
        self.rtn = tk.StringVar()
        self.nombre = tk.StringVar()
        self.direccion = tk.StringVar()
        self.telefono = tk.StringVar()
        self.correo = tk.StringVar()



        # Campos

        campos = [

            ("Identidad", self.identidad),
            ("RTN", self.rtn),
            ("Nombre", self.nombre),
            ("Dirección", self.direccion),
            ("Teléfono", self.telefono),
            ("Correo", self.correo)

        ]



        fila = 0


        for texto, variable in campos:


            tk.Label(
                frame_form,
                text=texto
            ).grid(
                row=fila,
                column=0,
                padx=5,
                pady=5
            )


            tk.Entry(
                frame_form,
                textvariable=variable,
                width=40
            ).grid(
                row=fila,
                column=1,
                padx=5,
                pady=5
            )


            fila +=1





        # ==========================
        # BOTONES
        # ==========================


        frame_botones = tk.Frame(
            self.ventana
        )

        frame_botones.pack()



        tk.Button(
            frame_botones,
            text="Guardar",
            width=15,
            command=self.guardar
        ).grid(
            row=0,
            column=0,
            padx=5
        )



        tk.Button(
            frame_botones,
            text="Modificar",
            width=15,
            command=self.modificar
        ).grid(
            row=0,
            column=1,
            padx=5
        )



        tk.Button(
            frame_botones,
            text="Eliminar",
            width=15,
            command=self.eliminar
        ).grid(
            row=0,
            column=2,
            padx=5
        )



        tk.Button(
            frame_botones,
            text="Limpiar",
            width=15,
            command=self.limpiar
        ).grid(
            row=0,
            column=3,
            padx=5
        )





        # ==========================
        # BUSQUEDA
        # ==========================


        frame_busqueda = tk.Frame(
            self.ventana
        )

        frame_busqueda.pack(
            pady=10
        )


        self.buscar = tk.StringVar()



        tk.Entry(
            frame_busqueda,
            textvariable=self.buscar,
            width=40
        ).grid(
            row=0,
            column=0
        )



        tk.Button(
            frame_busqueda,
            text="Buscar",
            command=self.buscar_cliente
        ).grid(
            row=0,
            column=1,
            padx=5
        )





        # ==========================
        # TABLA CLIENTES
        # ==========================


        columnas = (

            "ID",
            "Identidad",
            "RTN",
            "Nombre",
            "Telefono",
            "Correo"

        )



        self.tabla = ttk.Treeview(
            self.ventana,
            columns=columnas,
            show="headings"
        )



        for col in columnas:

            self.tabla.heading(
                col,
                text=col
            )


            self.tabla.column(
                col,
                width=120
            )



        self.tabla.pack(
            fill="both",
            expand=True,
            padx=10
        )



        self.tabla.bind(
            "<<TreeviewSelect>>",
            self.seleccionar_cliente
        )





        # ==========================
        # HISTORIAL
        # ==========================


        frame_historial = tk.LabelFrame(
            self.ventana,
            text="Historial de Compras"
        )


        frame_historial.pack(
            fill="both",
            padx=10,
            pady=10
        )



        columnas_historial=(

            "Venta",
            "Fecha",
            "Total"

        )



        self.tabla_historial = ttk.Treeview(

            frame_historial,

            columns=columnas_historial,

            show="headings",

            height=5

        )



        for col in columnas_historial:

            self.tabla_historial.heading(
                col,
                text=col
            )


        self.tabla_historial.pack(
            fill="x"
        )





    # ======================================
    # GUARDAR
    # ======================================
    def guardar(self):
        # 1. Obtener y limpiar los valores del formulario
        val_identidad = self.identidad.get().strip()
        val_nombre = self.nombre.get().strip()
        val_rtn = self.rtn.get().strip()
        val_direccion = self.direccion.get().strip()
        val_telefono = self.telefono.get().strip()
        val_correo = self.correo.get().strip()

        # 2. VALIDACIÓN: Campos obligatorios vacíos
        if not val_identidad or not val_nombre:
            messagebox.showwarning(
                "Campos Incompletos",
                "Por favor, ingresa al menos la 'Identidad' y el 'Nombre'. Son obligatorios."
            )
            return

        # 3. VALIDACIÓN: Longitud exacta de la Identidad (13 dígitos)
        if len(val_identidad) != 13 or not val_identidad.isdigit():
            messagebox.showwarning(
                "Identidad Inválida",
                "La identidad debe contener exactamente 13 dígitos numéricos."
            )
            return

        # 4. VALIDACIÓN: Longitud exacta del RTN (14 dígitos, si lo ingresan)
        if val_rtn and (len(val_rtn) != 14 or not val_rtn.isdigit()):
            messagebox.showwarning(
                "RTN Inválido",
                "El RTN debe contener exactamente 14 dígitos numéricos."
            )
            return

        # 5. VALIDACIÓN: Identidad duplicada (Verificar si ya existe en la BD)
        cliente_existente = self.controller.obtener_por_identidad(val_identidad)
        if cliente_existente:
            messagebox.showerror(
                "Identidad Duplicada",
                f"No se puede guardar. Ya existe un cliente registrado con la identidad:\n{val_identidad}"
            )
            return

        # 6. Crear el objeto Cliente y enviarlo al controlador
        cliente = Cliente(
            identidad=val_identidad,
            rtn=val_rtn,
            nombre=val_nombre,
            direccion=val_direccion,
            telefono=val_telefono,
            correo=val_correo
        )

        if self.controller.guardar_cliente(cliente):
            messagebox.showinfo(
                "Éxito",
                "¡El cliente ha sido registrado correctamente!"
            )
            self.cargar_clientes()
            self.limpiar()
        else:
            messagebox.showerror(
                "Error",
                "No se pudo guardar el cliente en la base de datos. Verifica que el RTN o Correo no se repitan."
            )




    # ======================================
    # CARGAR CLIENTES
    # ======================================


    def cargar_clientes(self):


        for fila in self.tabla.get_children():

            self.tabla.delete(fila)



        clientes = self.controller.listar_clientes()



        for cliente in clientes:


            self.tabla.insert(

                "",

                "end",

                values=(

                    cliente[0],
                    cliente[1],
                    cliente[2],
                    cliente[3],
                    cliente[5],
                    cliente[6]

                )

            )





    # ======================================
    # BUSCAR
    # ======================================


    def buscar_cliente(self):


        texto = self.buscar.get()



        resultados = self.controller.buscar_cliente(texto)



        for fila in self.tabla.get_children():

            self.tabla.delete(fila)



        for cliente in resultados:


            self.tabla.insert(

                "",

                "end",

                values=(

                    cliente[0],
                    cliente[1],
                    cliente[2],
                    cliente[3],
                    cliente[5],
                    cliente[6]

                )

            )





    # ======================================
    # SELECCIONAR CLIENTE
    # ======================================


    def seleccionar_cliente(self, event=None):

        seleccionado = self.tabla.selection()

        if seleccionado:

            datos = self.tabla.item(
            seleccionado[0]
        )

        valores = datos["values"]

        self.id_cliente = valores[0]

        cliente = self.controller.obtener_cliente(
            self.id_cliente
        )

        self.identidad.set(cliente.identidad)
        self.rtn.set(cliente.rtn or "")
        self.nombre.set(cliente.nombre)
        self.direccion.set(cliente.direccion or "")
        self.telefono.set(cliente.telefono or "")
        self.correo.set(cliente.correo or "")

        self.cargar_historial()





    # ======================================
    # MODIFICAR
    # ======================================
    def modificar(self):
        # 1. VALIDACIÓN: Verificar si seleccionó un cliente de la tabla
        if not self.id_cliente:
            messagebox.showwarning(
                "Aviso",
                "Primero debes seleccionar un cliente de la tabla para poder modificarlo."
            )
            return

        # 2. Obtener y limpiar los valores
        val_identidad = self.identidad.get().strip()
        val_nombre = self.nombre.get().strip()
        val_rtn = self.rtn.get().strip()
        val_direccion = self.direccion.get().strip()
        val_telefono = self.telefono.get().strip()
        val_correo = self.correo.get().strip()

        # 3. VALIDACIÓN: Campos obligatorios vacíos
        if not val_identidad or not val_nombre:
            messagebox.showwarning(
                "Campos Incompletos",
                "La 'Identidad' y el 'Nombre' no pueden quedar vacíos."
            )
            return

        # 4. VALIDACIÓN: Longitud exacta de la Identidad (13 dígitos)
        if len(val_identidad) != 13 or not val_identidad.isdigit():
            messagebox.showwarning(
                "Identidad Inválida",
                "La identidad debe contener exactamente 13 dígitos numéricos."
            )
            return

        # 5. VALIDACIÓN: Longitud exacta del RTN (14 dígitos, si lo ingresan)
        if val_rtn and (len(val_rtn) != 14 or not val_rtn.isdigit()):
            messagebox.showwarning(
                "RTN Inválido",
                "El RTN debe contener exactamente 14 dígitos numéricos."
            )
            return

        # 6. VALIDACIÓN: Evitar duplicar identidad con OTRO cliente distinto
        cliente_existente = self.controller.obtener_por_identidad(val_identidad)
        if cliente_existente and cliente_existente.id_cliente != self.id_cliente:
            messagebox.showerror(
                "Choque de Identidad",
                f"No puedes usar la identidad {val_identidad} porque ya le pertenece a otro cliente registrado."
            )
            return

        # 7. Crear objeto y actualizar
        cliente = Cliente(
            id_cliente=self.id_cliente,
            identidad=val_identidad,
            rtn=val_rtn,
            nombre=val_nombre,
            direccion=val_direccion,
            telefono=val_telefono,
            correo=val_correo
        )

        if self.controller.actualizar_cliente(cliente):
            messagebox.showinfo(
                "Éxito",
                "¡Los datos del cliente se actualizaron correctamente!"
            )
            self.cargar_clientes()
        else:
            messagebox.showerror(
                "Error",
                "No se pudo actualizar el cliente. Verifica los datos e intenta nuevamente."
            )




    # ======================================
    # ELIMINAR
    # ======================================


    def eliminar(self):


        if self.id_cliente:


            self.controller.eliminar_cliente(
                self.id_cliente
            )


            self.cargar_clientes()

            self.limpiar()





    # ======================================
    # HISTORIAL
    # ======================================


    def cargar_historial(self):


        for fila in self.tabla_historial.get_children():

            self.tabla_historial.delete(fila)



        datos = self.controller.historial_compras(
            self.id_cliente
        )



        for compra in datos:


            self.tabla_historial.insert(

                "",

                "end",

                values=compra

            )





    # ======================================
    # LIMPIAR
    # ======================================


    def limpiar(self):


        self.identidad.set("")

        self.rtn.set("")

        self.nombre.set("")

        self.direccion.set("")

        self.telefono.set("")

        self.correo.set("")

        self.id_cliente=None