class Proveedor:

    def __init__(
        self,
        nombre,
        rtn="",
        direccion="",
        telefono="",
        correo="",
        id_proveedor=None,
        estado=True
    ):

        self.id_proveedor = id_proveedor
        self.nombre = nombre
        self.rtn = rtn
        self.direccion = direccion
        self.telefono = telefono
        self.correo = correo
        self.estado = estado

    # ======================================
    # ESTADO EN TEXTO
    # ======================================

    def obtener_estado_texto(self):

        if self.estado:
            return "Activo"

        return "Inactivo"

    def __str__(self):

        return self.nombre
