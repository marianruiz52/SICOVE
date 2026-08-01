class Usuario:

    def __init__(
        self,
        nombre_usuario,
        id_rol,
        clave="",
        id_usuario=None,
        nombre_rol="",
        estado=True
    ):
        self.id_usuario = id_usuario
        self.nombre_usuario = nombre_usuario
        self.clave = clave

        self.id_rol = id_rol
        self.nombre_rol = nombre_rol

        self.estado = estado

    def esta_activo(self):
        return bool(self.estado)

    def es_administrador(self):
        return self.nombre_rol.lower() == "administrador"

    def es_vendedor(self):
        return self.nombre_rol.lower() == "vendedor"

    def es_bodega(self):
        return self.nombre_rol.lower() in (
            "encargado de bodega",
            "bodega"
        )

    def __str__(self):
        return self.nombre_usuario