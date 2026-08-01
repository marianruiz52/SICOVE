class Inventario:

    def __init__(
        self,
        id_producto,
        existencia_actual=0,
        existencia_minima=5,
        id_inventario=None,
        codigo_producto="",
        nombre_producto="",
        nombre_categoria="",
        estado_producto=True
    ):

        self.id_inventario = id_inventario
        self.id_producto = id_producto

        self.codigo_producto = codigo_producto
        self.nombre_producto = nombre_producto
        self.nombre_categoria = nombre_categoria

        self.existencia_actual = existencia_actual
        self.existencia_minima = existencia_minima
        self.estado_producto = estado_producto

    # ======================================
    # COMPROBAR SI ESTÁ AGOTADO
    # ======================================

    def esta_agotado(self):

        return self.existencia_actual <= 0

    # ======================================
    # COMPROBAR EXISTENCIA MÍNIMA
    # ======================================

    def tiene_existencia_minima(self):

        return (
            self.existencia_actual
            <= self.existencia_minima
        )

    # ======================================
    # ESTADO DEL INVENTARIO
    # ======================================

    def obtener_estado_inventario(self):

        if self.existencia_actual <= 0:
            return "Agotado"

        if (
            self.existencia_actual
            <= self.existencia_minima
        ):
            return "Existencia mínima"

        return "Disponible"

    def __str__(self):

        return (
            f"{self.codigo_producto} - "
            f"{self.nombre_producto}"
        )