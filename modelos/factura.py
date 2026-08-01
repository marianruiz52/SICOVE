class LineaFactura:

    def __init__(
        self,
        nombre_producto,
        cantidad,
        precio_unitario,
        codigo_producto=""
    ):

        self.codigo_producto = codigo_producto
        self.nombre_producto = nombre_producto
        self.cantidad = cantidad
        self.precio_unitario = precio_unitario

    # ======================================
    # SUBTOTAL DE LA LÍNEA
    # ======================================

    def calcular_subtotal(self):

        return round(
            self.cantidad * self.precio_unitario,
            2
        )

    def __str__(self):

        return (
            f"{self.cantidad} x "
            f"{self.nombre_producto}"
        )


class Factura:

    def __init__(
        self,
        numero_factura,
        id_venta,
        id_factura=None,
        fecha=None,
        estado="Activa",
        nombre_cliente="",
        identidad_cliente="",
        rtn_cliente="",
        direccion_cliente="",
        telefono_cliente="",
        nombre_metodo_pago="",
        nombre_vendedor="",
        subtotal=0,
        descuento=0,
        impuesto=0,
        total=0,
        detalles=None
    ):

        self.id_factura = id_factura
        self.numero_factura = numero_factura
        self.id_venta = id_venta
        self.fecha = fecha
        self.estado = estado

        self.nombre_cliente = nombre_cliente
        self.identidad_cliente = identidad_cliente
        self.rtn_cliente = rtn_cliente
        self.direccion_cliente = direccion_cliente
        self.telefono_cliente = telefono_cliente

        self.nombre_metodo_pago = nombre_metodo_pago
        self.nombre_vendedor = nombre_vendedor

        self.subtotal = subtotal
        self.descuento = descuento
        self.impuesto = impuesto
        self.total = total

        if detalles is None:
            self.detalles = []
        else:
            self.detalles = detalles

    # ======================================
    # COMPROBAR SI ESTÁ ACTIVA
    # ======================================

    def esta_activa(self):

        return self.estado == "Activa"

    # ======================================
    # FECHA EN TEXTO
    # ======================================

    def obtener_fecha_texto(self):

        if self.fecha is None:
            return ""

        return self.fecha.strftime(
            "%d/%m/%Y %I:%M %p"
        )

    # ======================================
    # CANTIDAD DE PRODUCTOS FACTURADOS
    # ======================================

    def contar_articulos(self):

        cantidad = 0

        for detalle in self.detalles:

            cantidad += detalle.cantidad

        return cantidad

    def __str__(self):

        return (
            f"{self.numero_factura} - "
            f"{self.nombre_cliente}"
        )
