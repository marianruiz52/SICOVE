class DetalleVenta:

    def __init__(
        self,
        id_producto,
        cantidad,
        precio_unitario,
        id_detalle_venta=None,
        id_venta=None,
        codigo_producto="",
        nombre_producto=""
    ):

        self.id_detalle_venta = id_detalle_venta
        self.id_venta = id_venta
        self.id_producto = id_producto

        self.codigo_producto = codigo_producto
        self.nombre_producto = nombre_producto

        self.cantidad = cantidad
        self.precio_unitario = precio_unitario

    # ======================================
    # SUBTOTAL DE LA LÍNEA
    # ======================================

    def calcular_subtotal(self):

        return self.cantidad * self.precio_unitario

    def __str__(self):

        return (
            f"{self.cantidad} x "
            f"{self.nombre_producto}"
        )


class Venta:

    IMPUESTO = 0.15

    def __init__(
        self,
        id_cliente,
        id_usuario,
        id_caja,
        id_metodo_pago,
        detalles=None,
        descuento=0,
        id_venta=None,
        fecha=None,
        estado="Completada",
        nombre_cliente="",
        nombre_metodo_pago="",
        subtotal=0,
        impuesto=0,
        total=0
    ):

        self.id_venta = id_venta
        self.id_cliente = id_cliente
        self.id_usuario = id_usuario
        self.id_caja = id_caja
        self.id_metodo_pago = id_metodo_pago

        self.nombre_cliente = nombre_cliente
        self.nombre_metodo_pago = nombre_metodo_pago

        self.descuento = descuento
        self.fecha = fecha
        self.estado = estado

        self.subtotal = subtotal
        self.impuesto = impuesto
        self.total = total

        if detalles is None:
            self.detalles = []
        else:
            self.detalles = detalles

    # ======================================
    # CARRITO DE VENTA
    # ======================================

    def agregar_detalle(self, detalle):

        for linea in self.detalles:

            if linea.id_producto == detalle.id_producto:

                linea.cantidad += detalle.cantidad

                return

        self.detalles.append(detalle)

    def quitar_detalle(self, posicion):

        if 0 <= posicion < len(self.detalles):

            self.detalles.pop(posicion)

    def vaciar_carrito(self):

        self.detalles = []

    def esta_vacia(self):

        return len(self.detalles) == 0

    # ======================================
    # CÁLCULOS DE LA VENTA
    # ======================================

    def calcular_subtotal(self):

        subtotal = 0

        for detalle in self.detalles:

            subtotal += detalle.calcular_subtotal()

        return round(subtotal, 2)

    def calcular_base_imponible(self):

        base = (
            self.calcular_subtotal()
            - self.descuento
        )

        if base < 0:
            base = 0

        return round(base, 2)

    def calcular_impuesto(self):

        return round(
            self.calcular_base_imponible() * self.IMPUESTO,
            2
        )

    def calcular_total(self):

        return round(
            self.calcular_base_imponible()
            + self.calcular_impuesto(),
            2
        )

    # ======================================
    # COMPROBAR SI ESTÁ ANULADA
    # ======================================

    def esta_anulada(self):

        return self.estado == "Anulada"

    def __str__(self):

        return (
            f"Venta {self.id_venta} - "
            f"{self.nombre_cliente}"
        )
