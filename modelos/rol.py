class Rol:

    def __init__(
        self,
        nombre_rol,
        id_rol=None
    ):
        self.id_rol = id_rol
        self.nombre_rol = nombre_rol

    def __str__(self):
        return self.nombre_rol