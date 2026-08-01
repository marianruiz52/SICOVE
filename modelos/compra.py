class DetalleCompra:

    def __init__(
        self,
        id_producto,
        cantidad,
        precio_unitario,
        id_detalle_compra=None,
        id_compra=None,
        codigo_producto="",
        nombre_producto=""
    ):

        self.id_detalle_compra = id_detalle_compra
        self.id_compra = id_compra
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


class Compra:

    IMPUESTO = 0.15

    def __init__(
        self,
        id_proveedor,
        id_usuario,
        detalles=None,
        id_compra=None,
        fecha=None,
        estado="Completada",
        nombre_proveedor="",
        subtotal=0,
        impuesto=0,
        total=0
    ):

        self.id_compra = id_compra
        self.id_proveedor = id_proveedor
        self.id_usuario = id_usuario

        self.nombre_proveedor = nombre_proveedor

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
    # AGREGAR UN PRODUCTO A LA COMPRA
    # ======================================

    def agregar_detalle(self, detalle):

        self.detalles.append(detalle)

    # ======================================
    # QUITAR UN PRODUCTO DE LA COMPRA
    # ======================================

    def quitar_detalle(self, posicion):

        if 0 <= posicion < len(self.detalles):

            self.detalles.pop(posicion)

    # ======================================
    # CÁLCULOS DE LA COMPRA
    # ======================================

    def calcular_subtotal(self):

        subtotal = 0

        for detalle in self.detalles:

            subtotal += detalle.calcular_subtotal()

        return round(subtotal, 2)

    def calcular_impuesto(self):

        return round(
            self.calcular_subtotal() * self.IMPUESTO,
            2
        )

    def calcular_total(self):

        return round(
            self.calcular_subtotal()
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
            f"Compra {self.id_compra} - "
            f"{self.nombre_proveedor}"
        )
