from datetime import datetime

import os


class ReporteFactura:

    ANCHO = 54

    def __init__(self):

        self.ruta_reportes = "reportes_generados"

        if not os.path.exists(
            self.ruta_reportes
        ):

            os.makedirs(
                self.ruta_reportes
            )

    # ==========================================
    # LÍNEAS DE ADORNO
    # ==========================================

    def _linea(self, caracter="-"):

        return caracter * self.ANCHO + "\n"

    def _centrar(self, texto):

        return texto.center(self.ANCHO) + "\n"

    # ==========================================
    # ARMAR EL TEXTO DE LA FACTURA
    # ==========================================

    def armar_texto(self, factura):

        if factura is None:
            return "No se encontró la factura."

        texto = ""

        texto += self._linea("=")
        texto += self._centrar("SICOVE")
        texto += self._centrar("FACTURA DE VENTA")
        texto += self._linea("=")

        texto += f"Factura:  {factura.numero_factura}\n"
        texto += f"Fecha:    {factura.obtener_fecha_texto()}\n"
        texto += f"Venta:    No. {factura.id_venta}\n"
        texto += f"Estado:   {factura.estado}\n"
        texto += f"Atendió:  {factura.nombre_vendedor}\n"

        texto += self._linea()

        texto += f"Cliente:   {factura.nombre_cliente}\n"
        texto += f"Identidad: {factura.identidad_cliente}\n"
        texto += f"RTN:       {factura.rtn_cliente}\n"
        texto += f"Teléfono:  {factura.telefono_cliente}\n"
        texto += f"Dirección: {factura.direccion_cliente}\n"
        texto += f"Pago:      {factura.nombre_metodo_pago}\n"

        texto += self._linea()

        texto += (
            "CANT".ljust(6)
            + "PRODUCTO".ljust(22)
            + "PRECIO".rjust(12)
            + "IMPORTE".rjust(14)
            + "\n"
        )

        texto += self._linea()

        for linea in factura.detalles:

            texto += str(linea.cantidad).ljust(6)
            texto += linea.nombre_producto[:21].ljust(22)
            texto += f"{linea.precio_unitario:,.2f}".rjust(12)
            texto += f"{linea.calcular_subtotal():,.2f}".rjust(14)
            texto += "\n"

        texto += self._linea()

        texto += (
            "Subtotal:".ljust(20)
            + f"L. {factura.subtotal:,.2f}".rjust(34)
            + "\n"
        )

        texto += (
            "Descuento:".ljust(20)
            + f"L. {factura.descuento:,.2f}".rjust(34)
            + "\n"
        )

        texto += (
            "ISV 15%:".ljust(20)
            + f"L. {factura.impuesto:,.2f}".rjust(34)
            + "\n"
        )

        texto += (
            "TOTAL:".ljust(20)
            + f"L. {factura.total:,.2f}".rjust(34)
            + "\n"
        )

        texto += self._linea("=")

        texto += self._centrar(
            f"Artículos: {factura.contar_articulos()}"
        )

        if not factura.esta_activa():

            texto += self._centrar("*** FACTURA ANULADA ***")

        texto += self._centrar("Gracias por su compra")
        texto += self._linea("=")

        return texto

    # ==========================================
    # EXPORTAR LA FACTURA A UN ARCHIVO
    # ==========================================

    def exportar_factura(self, factura):

        archivo = None

        if factura is None:
            return False, "No se encontró la factura.", ""

        try:

            fecha = datetime.now().strftime(
                "%d-%m-%Y"
            )

            ruta = (
                f"{self.ruta_reportes}/"
                f"{factura.numero_factura}_{fecha}.txt"
            )

            archivo = open(
                ruta,
                "w",
                encoding="utf-8"
            )

            archivo.write(
                self.armar_texto(factura)
            )

            return True, (
                "La factura fue exportada correctamente."
            ), os.path.abspath(ruta)

        except Exception as error:

            print("Error al exportar la factura:")
            print(error)

            return False, (
                "No fue posible exportar la factura."
            ), ""

        finally:

            if archivo is not None:
                archivo.close()
