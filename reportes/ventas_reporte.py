from datetime import datetime

import os


class ReporteVentas:

    def __init__(self):

        self.ruta_reportes = "reportes_generados"

        if not os.path.exists(
            self.ruta_reportes
        ):

            os.makedirs(
                self.ruta_reportes
            )

    # ==========================================
    # ARMAR EL NOMBRE DEL ARCHIVO
    # ==========================================

    def _armar_ruta(self, nombre_reporte, extension):

        fecha = datetime.now().strftime(
            "%d-%m-%Y_%H%M%S"
        )

        nombre = (
            nombre_reporte
            .lower()
            .replace(" ", "_")
            .replace(".", "")
        )

        return (
            f"{self.ruta_reportes}/"
            f"{nombre}_{fecha}.{extension}"
        )

    # ==========================================
    # EXPORTAR A CSV (EXCEL)
    # ==========================================

    def exportar_csv(self, nombre_reporte, resultado):

        archivo = None

        if not resultado["filas"]:

            return False, (
                "El reporte no tiene datos para exportar."
            ), ""

        try:

            ruta = self._armar_ruta(
                nombre_reporte,
                "csv"
            )

            archivo = open(
                ruta,
                "w",
                encoding="utf-8-sig"
            )

            archivo.write(
                f"{nombre_reporte}\n"
            )

            archivo.write(
                "Generado el "
                + datetime.now().strftime("%d/%m/%Y %I:%M %p")
                + "\n\n"
            )

            archivo.write(
                ";".join(resultado["columnas"]) + "\n"
            )

            for fila in resultado["filas"]:

                valores = []

                for valor in fila:

                    valores.append(
                        str(valor).replace(";", ",")
                    )

                archivo.write(
                    ";".join(valores) + "\n"
                )

            if resultado["totales"]:

                archivo.write("\n")

                for nombre, valor in resultado["totales"].items():

                    archivo.write(
                        f"{nombre};{valor}\n"
                    )

            return True, (
                "El reporte fue exportado correctamente."
            ), os.path.abspath(ruta)

        except Exception as error:

            print("Error al exportar el reporte:")
            print(error)

            return False, (
                "No fue posible exportar el reporte."
            ), ""

        finally:

            if archivo is not None:
                archivo.close()

    # ==========================================
    # EXPORTAR A PDF
    # ==========================================

    def exportar_pdf(self, nombre_reporte, resultado):

        if not resultado["filas"]:

            return False, (
                "El reporte no tiene datos para exportar."
            ), ""

        try:

            from reportlab.lib.pagesizes import letter, landscape
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import (
                SimpleDocTemplate,
                Table,
                TableStyle,
                Paragraph,
                Spacer
            )

        except ImportError:

            return False, (
                "Para exportar en PDF debe instalar reportlab.\n\n"
                "Escriba en la terminal:\n"
                "pip install reportlab"
            ), ""

        try:

            ruta = self._armar_ruta(
                nombre_reporte,
                "pdf"
            )

            documento = SimpleDocTemplate(
                ruta,
                pagesize=landscape(letter)
            )

            elementos = []

            estilos = getSampleStyleSheet()

            elementos.append(
                Paragraph(
                    f"SICOVE - {nombre_reporte}",
                    estilos["Title"]
                )
            )

            elementos.append(
                Paragraph(
                    "Generado el "
                    + datetime.now().strftime("%d/%m/%Y %I:%M %p"),
                    estilos["Normal"]
                )
            )

            elementos.append(
                Spacer(1, 20)
            )

            datos = [
                list(resultado["columnas"])
            ]

            for fila in resultado["filas"]:

                datos.append(
                    [str(valor) for valor in fila]
                )

            tabla = Table(datos)

            tabla.setStyle(
                TableStyle(
                    [
                        (
                            "GRID",
                            (0, 0),
                            (-1, -1),
                            0.5,
                            None
                        ),
                        (
                            "FONTSIZE",
                            (0, 0),
                            (-1, -1),
                            8
                        )
                    ]
                )
            )

            elementos.append(tabla)

            if resultado["totales"]:

                elementos.append(
                    Spacer(1, 20)
                )

                for nombre, valor in resultado["totales"].items():

                    elementos.append(
                        Paragraph(
                            f"{nombre}: {valor}",
                            estilos["Normal"]
                        )
                    )

            documento.build(elementos)

            return True, (
                "El reporte fue exportado correctamente."
            ), os.path.abspath(ruta)

        except Exception as error:

            print("Error al exportar el reporte en PDF:")
            print(error)

            return False, (
                "No fue posible exportar el reporte en PDF."
            ), ""
