from decimal import Decimal, InvalidOperation

import pyodbc

from config.conexion import Conexion
from modelos.producto import Producto
from modelos.categoria import Categoria


class ProductoController:

    # ======================================
    # CONSULTA BASE
    # ======================================

    SELECT_PRODUCTOS = """
        SELECT
            P.IdProducto,
            P.Codigo,
            P.Nombre,
            P.Descripcion,
            P.IdCategoria,
            C.NombreCategoria,
            P.PrecioCompra,
            P.PrecioVenta,
            P.Estado,
            ISNULL(I.ExistenciaActual, 0) AS ExistenciaActual,
            ISNULL(I.ExistenciaMinima, 5) AS ExistenciaMinima
        FROM Productos AS P
        INNER JOIN Categorias AS C
            ON P.IdCategoria = C.IdCategoria
        LEFT JOIN Inventario AS I
            ON P.IdProducto = I.IdProducto
    """

    # ======================================
    # OBTENER CONEXIÓN
    # ======================================

    def _obtener_conexion(self):

        conexion = Conexion().conectar()

        if conexion is None:
            raise Exception(
                "No fue posible conectar con la base de datos."
            )

        return conexion

    # ======================================
    # CONVERTIR FILA A PRODUCTO
    # ======================================

    def _crear_producto_desde_fila(self, fila):

        return Producto(
            id_producto=fila[0],
            codigo=fila[1],
            nombre=fila[2],
            descripcion=fila[3] or "",
            id_categoria=fila[4],
            nombre_categoria=fila[5],
            precio_compra=fila[6],
            precio_venta=fila[7],
            estado=bool(fila[8]),
            existencia_actual=fila[9],
            existencia_minima=fila[10]
        )

    # ======================================
    # CONVERTIR A DECIMAL
    # ======================================

    def _convertir_decimal(self, valor):

        try:

            return Decimal(
                str(valor).strip().replace(",", ".")
            )

        except (
            InvalidOperation,
            ValueError,
            TypeError
        ):

            return None

    # ======================================
    # VALIDAR PRODUCTO
    # ======================================

    def validar_producto(self, producto):

        codigo = str(producto.codigo).strip()
        nombre = str(producto.nombre).strip()
        descripcion = str(
            producto.descripcion or ""
        ).strip()

        if not codigo:

            return False, (
                "El código del producto es obligatorio."
            )

        if len(codigo) > 20:

            return False, (
                "El código no puede superar "
                "los 20 caracteres."
            )

        if not nombre:

            return False, (
                "El nombre del producto es obligatorio."
            )

        if len(nombre) < 2:

            return False, (
                "El nombre debe contener al menos "
                "2 caracteres."
            )

        if len(nombre) > 100:

            return False, (
                "El nombre no puede superar "
                "los 100 caracteres."
            )

        if len(descripcion) > 255:

            return False, (
                "La descripción no puede superar "
                "los 255 caracteres."
            )

        if producto.id_categoria is None:

            return False, (
                "Debe seleccionar una categoría."
            )

        precio_compra = self._convertir_decimal(
            producto.precio_compra
        )

        if precio_compra is None:

            return False, (
                "El precio de compra debe ser "
                "un número válido."
            )

        precio_venta = self._convertir_decimal(
            producto.precio_venta
        )

        if precio_venta is None:

            return False, (
                "El precio de venta debe ser "
                "un número válido."
            )

        if precio_compra < 0:

            return False, (
                "El precio de compra no puede "
                "ser negativo."
            )

        if precio_venta < 0:

            return False, (
                "El precio de venta no puede "
                "ser negativo."
            )

        try:

            existencia_minima = int(
                producto.existencia_minima
            )

        except (ValueError, TypeError):

            return False, (
                "La existencia mínima debe ser "
                "un número entero."
            )

        if existencia_minima < 0:

            return False, (
                "La existencia mínima no puede "
                "ser negativa."
            )

        # Guardamos los valores ya convertidos
        producto.codigo = codigo
        producto.nombre = nombre
        producto.descripcion = descripcion
        producto.precio_compra = precio_compra
        producto.precio_venta = precio_venta
        producto.existencia_minima = existencia_minima

        return True, ""

    # ======================================
    # COMPROBAR CÓDIGO DUPLICADO
    # ======================================

    def existe_codigo(
        self,
        codigo,
        id_producto_excluir=None
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT COUNT(*)
                FROM Productos
                WHERE UPPER(LTRIM(RTRIM(Codigo)))
                    = UPPER(LTRIM(RTRIM(?)))
            """

            parametros = [codigo]

            if id_producto_excluir is not None:

                consulta += """
                    AND IdProducto <> ?
                """

                parametros.append(
                    id_producto_excluir
                )

            cursor.execute(
                consulta,
                *parametros
            )

            cantidad = cursor.fetchone()[0]

            return cantidad > 0

        except Exception as error:

            print(
                "Error al comprobar el código "
                "del producto:"
            )
            print(error)

            return False

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # COMPROBAR CATEGORÍA ACTIVA
    # ======================================

    def categoria_activa(self, id_categoria):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT COUNT(*)
                FROM Categorias
                WHERE IdCategoria = ?
                  AND Estado = 1
            """

            cursor.execute(
                consulta,
                id_categoria
            )

            cantidad = cursor.fetchone()[0]

            return cantidad > 0

        except Exception as error:

            print(
                "Error al comprobar la categoría:"
            )
            print(error)

            return False

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR CATEGORÍAS ACTIVAS
    # ======================================

    def listar_categorias_activas(self):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT
                    IdCategoria,
                    NombreCategoria,
                    Estado
                FROM Categorias
                WHERE Estado = 1
                ORDER BY NombreCategoria
            """

            cursor.execute(consulta)

            filas = cursor.fetchall()

            categorias = []

            for fila in filas:

                categorias.append(
                    Categoria(
                        id_categoria=fila[0],
                        nombre_categoria=fila[1],
                        estado=bool(fila[2])
                    )
                )

            return categorias

        except Exception as error:

            print(
                "Error al listar las categorías:"
            )
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # GUARDAR PRODUCTO
    # ======================================

    def guardar_producto(self, producto):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_producto(
            producto
        )

        if not valido:
            return False, mensaje

        if self.existe_codigo(producto.codigo):

            return False, (
                "Ya existe un producto registrado "
                "con ese código."
            )

        if not self.categoria_activa(
            producto.id_categoria
        ):

            return False, (
                "La categoría seleccionada no existe "
                "o se encuentra inactiva."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            # Registrar el producto y obtener su ID
            consulta_producto = """
                INSERT INTO Productos (
                    Codigo,
                    Nombre,
                    Descripcion,
                    IdCategoria,
                    PrecioCompra,
                    PrecioVenta,
                    Estado
                )
                OUTPUT INSERTED.IdProducto
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """

            cursor.execute(
                consulta_producto,
                producto.codigo,
                producto.nombre,
                producto.descripcion or None,
                producto.id_categoria,
                producto.precio_compra,
                producto.precio_venta,
                1 if producto.estado else 0
            )

            id_producto = int(
                cursor.fetchone()[0]
            )

            # Crear automáticamente el inventario
            consulta_inventario = """
                INSERT INTO Inventario (
                    IdProducto,
                    ExistenciaActual,
                    ExistenciaMinima
                )
                VALUES (?, ?, ?)
            """

            cursor.execute(
                consulta_inventario,
                id_producto,
                0,
                producto.existencia_minima
            )

            conexion.commit()

            return (
                True,
                "Producto registrado correctamente."
            )

        except pyodbc.IntegrityError as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error de integridad al guardar "
                "el producto:"
            )
            print(error)

            return False, (
                "No se pudo registrar el producto. "
                "Verifique que el código no esté repetido."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al guardar el producto:")
            print(error)

            return False, (
                "Ocurrió un error al guardar "
                "el producto."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR PRODUCTOS
    # ======================================

    def listar_productos(
        self,
        incluir_inactivos=True
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_PRODUCTOS

            if not incluir_inactivos:

                consulta += """
                    WHERE P.Estado = 1
                """

            consulta += """
                ORDER BY P.Nombre
            """

            cursor.execute(consulta)

            filas = cursor.fetchall()

            return [
                self._crear_producto_desde_fila(fila)
                for fila in filas
            ]

        except Exception as error:

            print("Error al listar los productos:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER PRODUCTO POR ID
    # ======================================

    def obtener_producto(self, id_producto):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_PRODUCTOS + """
                WHERE P.IdProducto = ?
            """

            cursor.execute(
                consulta,
                id_producto
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            return self._crear_producto_desde_fila(
                fila
            )

        except Exception as error:

            print("Error al obtener el producto:")
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER PRODUCTO POR CÓDIGO
    # ======================================

    def obtener_por_codigo(self, codigo):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_PRODUCTOS + """
                WHERE UPPER(LTRIM(RTRIM(P.Codigo)))
                    = UPPER(LTRIM(RTRIM(?)))
            """

            cursor.execute(
                consulta,
                codigo
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            return self._crear_producto_desde_fila(
                fila
            )

        except Exception as error:

            print(
                "Error al buscar el producto "
                "por código:"
            )
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # BUSCAR PRODUCTOS
    # ======================================

    def buscar_productos(self, texto):

        texto = str(texto).strip()

        if not texto:

            return self.listar_productos(
                incluir_inactivos=True
            )

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_PRODUCTOS + """
                WHERE
                    P.Codigo LIKE ?
                    OR P.Nombre LIKE ?
                    OR C.NombreCategoria LIKE ?
                ORDER BY P.Nombre
            """

            patron = f"%{texto}%"

            cursor.execute(
                consulta,
                patron,
                patron,
                patron
            )

            filas = cursor.fetchall()

            return [
                self._crear_producto_desde_fila(fila)
                for fila in filas
            ]

        except Exception as error:

            print("Error al buscar productos:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ACTUALIZAR PRODUCTO
    # ======================================

    def actualizar_producto(self, producto):

        conexion = None
        cursor = None

        if producto.id_producto is None:

            return False, (
                "Debe seleccionar un producto "
                "antes de modificarlo."
            )

        valido, mensaje = self.validar_producto(
            producto
        )

        if not valido:
            return False, mensaje

        if self.existe_codigo(
            producto.codigo,
            producto.id_producto
        ):

            return False, (
                "Ya existe otro producto registrado "
                "con ese código."
            )

        if not self.categoria_activa(
            producto.id_categoria
        ):

            return False, (
                "La categoría seleccionada no existe "
                "o se encuentra inactiva."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta_producto = """
                UPDATE Productos
                SET
                    Codigo = ?,
                    Nombre = ?,
                    Descripcion = ?,
                    IdCategoria = ?,
                    PrecioCompra = ?,
                    PrecioVenta = ?,
                    Estado = ?
                WHERE IdProducto = ?
            """

            cursor.execute(
                consulta_producto,
                producto.codigo,
                producto.nombre,
                producto.descripcion or None,
                producto.id_categoria,
                producto.precio_compra,
                producto.precio_venta,
                1 if producto.estado else 0,
                producto.id_producto
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, (
                    "No se encontró el producto "
                    "que desea modificar."
                )

            # Actualizar la existencia mínima
            consulta_inventario = """
                UPDATE Inventario
                SET ExistenciaMinima = ?
                WHERE IdProducto = ?
            """

            cursor.execute(
                consulta_inventario,
                producto.existencia_minima,
                producto.id_producto
            )

            # Si el producto no tiene inventario,
            # se crea automáticamente.
            if cursor.rowcount == 0:

                cursor.execute(
                    """
                    INSERT INTO Inventario (
                        IdProducto,
                        ExistenciaActual,
                        ExistenciaMinima
                    )
                    VALUES (?, 0, ?)
                    """,
                    producto.id_producto,
                    producto.existencia_minima
                )

            conexion.commit()

            return (
                True,
                "Producto modificado correctamente."
            )

        except pyodbc.IntegrityError as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error de integridad al actualizar:"
            )
            print(error)

            return False, (
                "No fue posible modificar el producto. "
                "Verifique que el código no esté repetido."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al actualizar el producto:")
            print(error)

            return False, (
                "Ocurrió un error al modificar "
                "el producto."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CAMBIAR ESTADO
    # ======================================

    def cambiar_estado(
        self,
        id_producto,
        nuevo_estado
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                UPDATE Productos
                SET Estado = ?
                WHERE IdProducto = ?
            """

            cursor.execute(
                consulta,
                1 if nuevo_estado else 0,
                id_producto
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, (
                    "No se encontró el producto."
                )

            conexion.commit()

            estado_texto = (
                "activado"
                if nuevo_estado
                else "desactivado"
            )

            return (
                True,
                f"Producto {estado_texto} correctamente."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al cambiar el estado "
                "del producto:"
            )
            print(error)

            return False, (
                "No fue posible cambiar el estado "
                "del producto."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ACTIVAR PRODUCTO
    # ======================================

    def activar_producto(self, id_producto):

        return self.cambiar_estado(
            id_producto,
            True
        )

    # ======================================
    # DESACTIVAR PRODUCTO
    # ======================================

    def desactivar_producto(self, id_producto):

        return self.cambiar_estado(
            id_producto,
            False
        )