class MovimientoInventario:

    TIPOS_VALIDOS = (
        "Entrada",
        "Salida",
        "Ajuste"
    )

    def __init__(
        self,
        id_producto,
        tipo_movimiento,
        cantidad,
        motivo="",
        id_movimiento=None,
        fecha=None,
        codigo_producto="",
        nombre_producto=""
    ):

        self.id_movimiento = id_movimiento
        self.id_producto = id_producto

        self.codigo_producto = codigo_producto
        self.nombre_producto = nombre_producto

        self.tipo_movimiento = tipo_movimiento
        self.cantidad = cantidad
        self.fecha = fecha
        self.motivo = motivo

    # ======================================
    # COMPROBAR TIPO DE MOVIMIENTO
    # ======================================

    def tipo_valido(self):

        return (
            self.tipo_movimiento
            in self.TIPOS_VALIDOS
        )

    def __str__(self):

        return (
            f"{self.tipo_movimiento} - "
            f"{self.nombre_producto} - "
            f"{self.cantidad}"
        )