from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet

from datetime import datetime

import os



class ReporteClientes:



    def __init__(self):

        self.ruta_reportes = "reportes_generados"


        if not os.path.exists(
            self.ruta_reportes
        ):

            os.makedirs(
                self.ruta_reportes
            )





    # ==========================================
    # REPORTE GENERAL DE CLIENTES
    # ==========================================

    def generar_reporte_clientes(
            self,
            clientes
    ):


        fecha = datetime.now().strftime(
            "%d-%m-%Y"
        )


        archivo = (

            f"{self.ruta_reportes}/"
            f"clientes_{fecha}.pdf"

        )


        documento = SimpleDocTemplate(

            archivo,

            pagesize=letter

        )



        elementos = []



        estilos = getSampleStyleSheet()



        titulo = Paragraph(

            "Reporte de Clientes SICOVE",

            estilos["Title"]

        )


        elementos.append(titulo)



        elementos.append(
            Spacer(1,20)
        )




        datos = [

            [

                "ID",
                "Identidad",
                "Nombre",
                "RTN",
                "Teléfono"

            ]

        ]



        for cliente in clientes:


            datos.append(

                [

                    str(cliente[0]),

                    cliente[1],

                    cliente[3],

                    cliente[2],

                    cliente[5]

                ]

            )





        tabla = Table(datos)



        tabla.setStyle(

            TableStyle(

                [

                    (
                    "GRID",
                    (0,0),
                    (-1,-1),
                    1,
                    None
                    ),


                    (
                    "BACKGROUND",
                    (0,0),
                    (-1,0),
                    None
                    )

                ]

            )

        )



        elementos.append(tabla)



        documento.build(
            elementos
        )



        return archivo





    # ==========================================
    # REPORTE HISTORIAL DE COMPRAS
    # ==========================================

    def generar_historial_cliente(
            self,
            cliente,
            historial
    ):


        fecha = datetime.now().strftime(
            "%d-%m-%Y"
        )



        archivo=(

            f"{self.ruta_reportes}/"
            f"historial_cliente_{cliente.id_cliente}_{fecha}.pdf"

        )



        documento = SimpleDocTemplate(

            archivo,

            pagesize=letter

        )



        elementos=[]



        estilos=getSampleStyleSheet()



        titulo=Paragraph(

            "Historial de Compras",

            estilos["Title"]

        )


        elementos.append(titulo)



        elementos.append(

            Spacer(1,20)

        )




        informacion_cliente = Paragraph(

            f"""
            Cliente: {cliente.nombre}<br/>
            Identidad: {cliente.identidad}<br/>
            RTN: {cliente.rtn}
            """,

            estilos["Normal"]

        )


        elementos.append(
            informacion_cliente
        )


        elementos.append(
            Spacer(1,20)
        )



        datos=[

            [

                "Venta",
                "Fecha",
                "Total"

            ]

        ]



        for venta in historial:


            datos.append(

                [

                    venta[0],

                    venta[1].strftime(
                        "%d/%m/%Y"
                    ),

                    f"L. {venta[2]}"

                ]

            )




        tabla=Table(datos)



        tabla.setStyle(

            TableStyle(

                [

                    (
                    "GRID",
                    (0,0),
                    (-1,-1),
                    1,
                    None
                    )

                ]

            )

        )



        elementos.append(
            tabla
        )



        documento.build(
            elementos
        )



        return archivo