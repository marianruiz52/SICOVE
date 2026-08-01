class Producto:

    def __init__(
        self,
        codigo,
        nombre,
        id_categoria,
        precio_compra,
        precio_venta,
        descripcion="",
        id_producto=None,
        estado=True,
        nombre_categoria=None,
        existencia_actual=0,
        existencia_minima=5
    ):

        self.id_producto = id_producto
        self.codigo = codigo
        self.nombre = nombre
        self.descripcion = descripcion
        self.id_categoria = id_categoria
        self.nombre_categoria = nombre_categoria
        self.precio_compra = precio_compra
        self.precio_venta = precio_venta
        self.estado = estado

        # Estos datos pertenecen a la tabla Inventario,
        # pero se incluyen para mostrar la información
        # completa del producto en la interfaz.
        self.existencia_actual = existencia_actual
        self.existencia_minima = existencia_minima

    def __str__(self):

        return f"{self.codigo} - {self.nombre}"