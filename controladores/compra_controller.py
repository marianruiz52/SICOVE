import pyodbc

from config.conexion import Conexion
from modelos.compra import Compra, DetalleCompra


class CompraController:

    # ======================================
    # CONSULTA BASE
    # ======================================

    SELECT_COMPRAS = """
        SELECT
            C.IdCompra,
            C.Fecha,
            C.IdProveedor,
            P.Nombre,
            C.IdUsuario,
            C.Subtotal,
            C.Impuesto,
            C.Total,
            C.Estado
        FROM Compras AS C
        INNER JOIN Proveedores AS P
            ON C.IdProveedor = P.IdProveedor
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
    # CONVERTIR FILA A COMPRA
    # ======================================

    def _crear_compra_desde_fila(self, fila):

        return Compra(
            id_compra=fila[0],
            fecha=fila[1],
            id_proveedor=fila[2],
            nombre_proveedor=fila[3],
            id_usuario=fila[4],
            subtotal=float(fila[5]),
            impuesto=float(fila[6]),
            total=float(fila[7]),
            estado=fila[8]
        )

    # ======================================
    # VALIDAR UNA LÍNEA DE LA COMPRA
    # ======================================

    def validar_detalle(
        self,
        id_producto,
        cantidad_texto,
        precio_texto
    ):

        if id_producto is None:
            return False, "Debe seleccionar un producto.", 0, 0

        cantidad_texto = str(cantidad_texto).strip()
        precio_texto = str(precio_texto).strip()

        if not cantidad_texto:
            return False, "Debe escribir la cantidad.", 0, 0

        if not precio_texto:
            return False, "Debe escribir el precio de compra.", 0, 0

        try:

            cantidad = int(cantidad_texto)

        except ValueError:

            return False, (
                "La cantidad debe ser un número entero."
            ), 0, 0

        try:

            precio = float(precio_texto)

        except ValueError:

            return False, (
                "El precio solo puede contener números."
            ), 0, 0

        if cantidad <= 0:
            return False, (
                "La cantidad debe ser mayor que cero."
            ), 0, 0

        if cantidad > 10000:
            return False, (
                "La cantidad no puede ser mayor que 10,000."
            ), 0, 0

        if precio <= 0:
            return False, (
                "El precio debe ser mayor que cero."
            ), 0, 0

        return True, "", cantidad, round(precio, 2)

    # ======================================
    # VALIDAR LA COMPRA COMPLETA
    # ======================================

    def validar_compra(self, compra):

        if compra.id_proveedor is None:
            return False, "Debe seleccionar un proveedor."

        if compra.id_usuario is None:
            return False, (
                "No se pudo identificar el usuario "
                "que registra la compra."
            )

        if len(compra.detalles) == 0:
            return False, (
                "Debe agregar al menos un producto a la compra."
            )

        return True, ""

    # ======================================
    # REGISTRAR COMPRA
    # ======================================

    def registrar_compra(self, compra):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_compra(compra)

        if not valido:
            return False, mensaje, None

        try:

            conexion = self._obtener_conexion()

            conexion.autocommit = False

            cursor = conexion.cursor()

            cursor.execute(
                """
                    SELECT Estado
                    FROM Proveedores
                    WHERE IdProveedor = ?
                """,
                compra.id_proveedor
            )

            fila_proveedor = cursor.fetchone()

            if fila_proveedor is None:

                conexion.rollback()

                return False, (
                    "No se encontró el proveedor seleccionado."
                ), None

            if not bool(fila_proveedor[0]):

                conexion.rollback()

                return False, (
                    "El proveedor seleccionado está inactivo."
                ), None


            consulta_compra = """
                INSERT INTO Compras (
                    IdProveedor,
                    IdUsuario,
                    Subtotal,
                    Impuesto,
                    Total,
                    Estado
                )
                OUTPUT INSERTED.IdCompra
                VALUES (?, ?, ?, ?, ?, 'Completada')
            """

            cursor.execute(
                consulta_compra,
                compra.id_proveedor,
                compra.id_usuario,
                compra.calcular_subtotal(),
                compra.calcular_impuesto(),
                compra.calcular_total()
            )

            id_compra = int(cursor.fetchone()[0])


            for detalle in compra.detalles:

                cursor.execute(
                    """
                        INSERT INTO DetalleCompra (
                            IdCompra,
                            IdProducto,
                            Cantidad,
                            PrecioUnitario
                        )
                        VALUES (?, ?, ?, ?)
                    """,
                    id_compra,
                    detalle.id_producto,
                    detalle.cantidad,
                    detalle.precio_unitario
                )

                self._sumar_existencia(
                    cursor,
                    detalle.id_producto,
                    detalle.cantidad
                )

                cursor.execute(
                    """
                        INSERT INTO MovimientosInventario (
                            IdProducto,
                            TipoMovimiento,
                            Cantidad,
                            Motivo
                        )
                        VALUES (?, 'Entrada', ?, ?)
                    """,
                    detalle.id_producto,
                    detalle.cantidad,
                    f"Compra No. {id_compra}"
                )

            conexion.commit()

            return True, (
                f"Compra No. {id_compra} registrada correctamente.\n"
                f"Total: L. {compra.calcular_total():,.2f}"
            ), id_compra

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al registrar la compra:")
            print(error)

            return False, (
                "Ocurrió un error al registrar la compra."
            ), None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # SUMAR EXISTENCIA AL INVENTARIO
    # ======================================

    def _sumar_existencia(
        self,
        cursor,
        id_producto,
        cantidad
    ):

        cursor.execute(
            """
                SELECT IdInventario
                FROM Inventario
                WHERE IdProducto = ?
            """,
            id_producto
        )

        fila = cursor.fetchone()

        if fila is None:

            cursor.execute(
                """
                    INSERT INTO Inventario (
                        IdProducto,
                        ExistenciaActual,
                        ExistenciaMinima
                    )
                    VALUES (?, ?, 5)
                """,
                id_producto,
                cantidad
            )

            return

        cursor.execute(
            """
                UPDATE Inventario
                SET ExistenciaActual = ExistenciaActual + ?
                WHERE IdProducto = ?
            """,
            cantidad,
            id_producto
        )

    # ======================================
    # LISTAR COMPRAS
    # ======================================

    def listar_compras(self):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_COMPRAS + """
                ORDER BY C.IdCompra DESC
            """

            cursor.execute(consulta)

            filas = cursor.fetchall()

            compras = []

            for fila in filas:

                compras.append(
                    self._crear_compra_desde_fila(fila)
                )

            return compras

        except (pyodbc.Error, Exception) as error:

            print("Error al listar las compras:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # BUSCAR COMPRAS POR PROVEEDOR O FECHA
    # ======================================

    def buscar_compras(
        self,
        texto="",
        fecha_inicio=None,
        fecha_fin=None
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_COMPRAS + """
                WHERE 1 = 1
            """

            parametros = []

            texto = str(texto).strip()

            if texto:

                consulta += """
                    AND P.Nombre LIKE ?
                """

                parametros.append(f"%{texto}%")

            if fecha_inicio is not None:

                consulta += """
                    AND CONVERT(DATE, C.Fecha) >= ?
                """

                parametros.append(fecha_inicio)

            if fecha_fin is not None:

                consulta += """
                    AND CONVERT(DATE, C.Fecha) <= ?
                """

                parametros.append(fecha_fin)

            consulta += """
                ORDER BY C.IdCompra DESC
            """

            cursor.execute(
                consulta,
                parametros
            )

            filas = cursor.fetchall()

            compras = []

            for fila in filas:

                compras.append(
                    self._crear_compra_desde_fila(fila)
                )

            return compras

        except (pyodbc.Error, Exception) as error:

            print("Error al buscar las compras:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER EL DETALLE DE UNA COMPRA
    # ======================================

    def obtener_detalle(self, id_compra):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT
                    D.IdDetalleCompra,
                    D.IdCompra,
                    D.IdProducto,
                    P.Codigo,
                    P.Nombre,
                    D.Cantidad,
                    D.PrecioUnitario
                FROM DetalleCompra AS D
                INNER JOIN Productos AS P
                    ON D.IdProducto = P.IdProducto
                WHERE D.IdCompra = ?
                ORDER BY D.IdDetalleCompra
            """

            cursor.execute(
                consulta,
                id_compra
            )

            filas = cursor.fetchall()

            detalles = []

            for fila in filas:

                detalle = DetalleCompra(
                    id_detalle_compra=fila[0],
                    id_compra=fila[1],
                    id_producto=fila[2],
                    codigo_producto=fila[3],
                    nombre_producto=fila[4],
                    cantidad=int(fila[5]),
                    precio_unitario=float(fila[6])
                )

                detalles.append(detalle)

            return detalles

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener el detalle de la compra:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ANULAR COMPRA
    # ======================================

    def anular_compra(self, id_compra):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            conexion.autocommit = False

            cursor = conexion.cursor()

            cursor.execute(
                """
                    SELECT Estado
                    FROM Compras
                    WHERE IdCompra = ?
                """,
                id_compra
            )

            fila = cursor.fetchone()

            if fila is None:

                conexion.rollback()

                return False, "No se encontró la compra."

            if fila[0] == "Anulada":

                conexion.rollback()

                return False, "La compra ya se encuentra anulada."

            cursor.execute(
                """
                    SELECT
                        D.IdProducto,
                        P.Nombre,
                        D.Cantidad
                    FROM DetalleCompra AS D
                    INNER JOIN Productos AS P
                        ON D.IdProducto = P.IdProducto
                    WHERE D.IdCompra = ?
                """,
                id_compra
            )

            detalles = []

            for fila_detalle in cursor.fetchall():

                detalles.append(
                    DetalleCompra(
                        id_producto=fila_detalle[0],
                        nombre_producto=fila_detalle[1],
                        cantidad=int(fila_detalle[2]),
                        precio_unitario=0
                    )
                )

            for detalle in detalles:

                cursor.execute(
                    """
                        SELECT ISNULL(ExistenciaActual, 0)
                        FROM Inventario
                        WHERE IdProducto = ?
                    """,
                    detalle.id_producto
                )

                fila_inventario = cursor.fetchone()

                existencia = 0

                if fila_inventario is not None:
                    existencia = int(fila_inventario[0])

                if existencia < detalle.cantidad:

                    conexion.rollback()

                    return False, (
                        "No se puede anular la compra porque el "
                        f"producto {detalle.nombre_producto} ya no "
                        "tiene existencia suficiente."
                    )

                cursor.execute(
                    """
                        UPDATE Inventario
                        SET ExistenciaActual = ExistenciaActual - ?
                        WHERE IdProducto = ?
                    """,
                    detalle.cantidad,
                    detalle.id_producto
                )

                cursor.execute(
                    """
                        INSERT INTO MovimientosInventario (
                            IdProducto,
                            TipoMovimiento,
                            Cantidad,
                            Motivo
                        )
                        VALUES (?, 'Salida', ?, ?)
                    """,
                    detalle.id_producto,
                    detalle.cantidad,
                    f"Anulación de la compra No. {id_compra}"
                )

            cursor.execute(
                """
                    UPDATE Compras
                    SET Estado = 'Anulada'
                    WHERE IdCompra = ?
                """,
                id_compra
            )

            conexion.commit()

            return True, "La compra fue anulada correctamente."

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al anular la compra:")
            print(error)

            return False, "No fue posible anular la compra."

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()
