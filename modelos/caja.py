class MovimientoCaja:

    TIPOS_VALIDOS = (
        "Ingreso",
        "Egreso"
    )

    def __init__(
        self,
        id_caja,
        tipo_movimiento,
        monto,
        concepto,
        id_movimiento_caja=None,
        fecha=None
    ):

        self.id_movimiento_caja = id_movimiento_caja
        self.id_caja = id_caja
        self.tipo_movimiento = tipo_movimiento
        self.monto = monto
        self.concepto = concepto
        self.fecha = fecha

    # ======================================
    # COMPROBAR TIPO DE MOVIMIENTO
    # ======================================

    def tipo_valido(self):

        return (
            self.tipo_movimiento
            in self.TIPOS_VALIDOS
        )

    def es_ingreso(self):

        return self.tipo_movimiento == "Ingreso"

    def __str__(self):

        return (
            f"{self.tipo_movimiento} - "
            f"L. {self.monto} - "
            f"{self.concepto}"
        )


class Caja:

    def __init__(
        self,
        monto_inicial,
        id_caja=None,
        fecha_apertura=None,
        fecha_cierre=None,
        monto_final=None,
        monto_esperado=None,
        diferencia=None,
        estado="Abierta"
    ):

        self.id_caja = id_caja
        self.monto_inicial = monto_inicial
        self.fecha_apertura = fecha_apertura
        self.fecha_cierre = fecha_cierre
        self.monto_final = monto_final
        self.monto_esperado = monto_esperado
        self.diferencia = diferencia
        self.estado = estado

    # ======================================
    # COMPROBAR SI LA CAJA ESTÁ ABIERTA
    # ======================================

    def esta_abierta(self):

        return self.estado == "Abierta"

    # ======================================
    # CALCULAR DIFERENCIA DEL CIERRE
    # ======================================

    def calcular_diferencia(self, monto_contado):

        if self.monto_esperado is None:
            return 0

        return round(
            monto_contado - self.monto_esperado,
            2
        )

    # ======================================
    # TEXTO DE LA DIFERENCIA
    # ======================================

    def obtener_estado_diferencia(self):

        if self.diferencia is None:
            return "Sin cierre"

        if self.diferencia == 0:
            return "Cuadrada"

        if self.diferencia > 0:
            return "Sobrante"

        return "Faltante"

    def __str__(self):

        return (
            f"Caja {self.id_caja} - "
            f"{self.estado}"
        )
