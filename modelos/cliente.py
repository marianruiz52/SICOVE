class Cliente:

    def __init__(
        self,
        identidad,
        nombre,
        rtn=None,
        direccion=None,
        telefono=None,
        correo=None,
        estado=True,
        id_cliente=None
    ):

        self.id_cliente = id_cliente
        self.identidad = identidad
        self.rtn = rtn
        self.nombre = nombre
        self.direccion = direccion
        self.telefono = telefono
        self.correo = correo
        self.estado = estado