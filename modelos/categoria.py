class Categoria:

    def __init__(
        self,
        nombre_categoria,
        id_categoria=None,
        estado=True
    ):

        self.id_categoria = id_categoria
        self.nombre_categoria = nombre_categoria
        self.estado = estado

    def __str__(self):

        return self.nombre_categoria