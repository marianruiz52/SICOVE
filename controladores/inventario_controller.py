import pyodbc

from config.conexion import Conexion
from modelos.inventario import Inventario
from modelos.movimiento_inventario import MovimientoInventario


class InventarioController:

    # ======================================
    # CONSULTA BASE DEL INVENTARIO
    # ======================================

    SELECT_INVENTARIO = """
        SELECT
            I.IdInventario,
            P.IdProducto,
            P.Codigo,
            P.Nombre,
            C.NombreCategoria,
            ISNULL(I.ExistenciaActual, 0) AS ExistenciaActual,
            ISNULL(I.ExistenciaMinima, 5) AS ExistenciaMinima,
            P.Estado
        FROM Productos AS P
        INNER JOIN Categorias AS C
            ON P.IdCategoria = C.IdCategoria
        LEFT JOIN Inventario AS I
            ON P.IdProducto = I.IdProducto
    """

    # ======================================
    # CONSULTA BASE DE MOVIMIENTOS
    # ======================================

    SELECT_MOVIMIENTOS = """
        SELECT
            M.IdMovimiento,
            M.IdProducto,
            P.Codigo,
            P.Nombre,
            M.TipoMovimiento,
            M.Cantidad,
            M.Fecha,
            M.Motivo
        FROM MovimientosInventario AS M
        INNER JOIN Productos AS P
            ON M.IdProducto = P.IdProducto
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
    # CONVERTIR FILA EN INVENTARIO
    # ======================================

    def _crear_inventario_desde_fila(self, fila):

        return Inventario(
            id_inventario=fila[0],
            id_producto=fila[1],
            codigo_producto=fila[2],
            nombre_producto=fila[3],
            nombre_categoria=fila[4],
            existencia_actual=int(fila[5]),
            existencia_minima=int(fila[6]),
            estado_producto=bool(fila[7])
        )

    # ======================================
    # CONVERTIR FILA EN MOVIMIENTO
    # ======================================

    def _crear_movimiento_desde_fila(self, fila):

        return MovimientoInventario(
            id_movimiento=fila[0],
            id_producto=fila[1],
            codigo_producto=fila[2],
            nombre_producto=fila[3],
            tipo_movimiento=fila[4],
            cantidad=int(fila[5]),
            fecha=fila[6],
            motivo=fila[7] or ""
        )

    # ======================================
    # NORMALIZAR TIPO DE MOVIMIENTO
    # ======================================

    def _normalizar_tipo_movimiento(self, tipo):

        tipos = {
            "entrada": "Entrada",
            "salida": "Salida",
            "ajuste": "Ajuste"
        }

        texto = str(tipo or "").strip().lower()

        return tipos.get(texto)

    # ======================================
    # VALIDAR MOVIMIENTO
    # ======================================

    def validar_movimiento(self, movimiento):

        try:

            id_producto = int(
                movimiento.id_producto
            )

        except (ValueError, TypeError):

            return False, (
                "Debe seleccionar un producto válido."
            )

        if id_producto <= 0:

            return False, (
                "Debe seleccionar un producto válido."
            )

        tipo = self._normalizar_tipo_movimiento(
            movimiento.tipo_movimiento
        )

        if tipo is None:

            return False, (
                "El tipo de movimiento debe ser "
                "Entrada, Salida o Ajuste."
            )

        try:

            cantidad = int(
                movimiento.cantidad
            )

        except (ValueError, TypeError):

            return False, (
                "La cantidad debe ser un número entero."
            )

        if tipo in ("Entrada", "Salida") and cantidad <= 0:

            return False, (
                "La cantidad debe ser mayor que cero."
            )

        if tipo == "Ajuste" and cantidad < 0:

            return False, (
                "La nueva existencia no puede ser negativa."
            )

        motivo = str(
            movimiento.motivo or ""
        ).strip()

        if len(motivo) > 255:

            return False, (
                "El motivo no puede superar "
                "los 255 caracteres."
            )

        movimiento.id_producto = id_producto
        movimiento.tipo_movimiento = tipo
        movimiento.cantidad = cantidad
        movimiento.motivo = motivo

        return True, ""

    # ======================================
    # CONSULTAR INVENTARIO
    # ======================================

    def _consultar_inventario(
        self,
        condicion="",
        parametros=None
    ):

        conexion = None
        cursor = None

        if parametros is None:
            parametros = []

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_INVENTARIO

            if condicion:

                consulta += f"""
                    WHERE {condicion}
                """

            consulta += """
                ORDER BY P.Nombre
            """

            cursor.execute(
                consulta,
                *parametros
            )

            filas = cursor.fetchall()

            return [
                self._crear_inventario_desde_fila(fila)
                for fila in filas
            ]

        except Exception as error:

            print("Error al consultar el inventario:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR INVENTARIO
    # ======================================

    def listar_inventario(
        self,
        incluir_inactivos=True
    ):

        if incluir_inactivos:

            return self._consultar_inventario()

        return self._consultar_inventario(
            condicion="P.Estado = 1"
        )

    # ======================================
    # BUSCAR EN INVENTARIO
    # ======================================

    def buscar_inventario(
        self,
        texto,
        incluir_inactivos=True
    ):

        texto = str(texto or "").strip()

        if not texto:

            return self.listar_inventario(
                incluir_inactivos
            )

        patron = f"%{texto}%"

        condicion = """
            (
                P.Codigo LIKE ?
                OR P.Nombre LIKE ?
                OR C.NombreCategoria LIKE ?
            )
        """

        parametros = [
            patron,
            patron,
            patron
        ]

        if not incluir_inactivos:

            condicion += """
                AND P.Estado = 1
            """

        return self._consultar_inventario(
            condicion=condicion,
            parametros=parametros
        )

    # ======================================
    # LISTAR PRODUCTOS AGOTADOS
    # ======================================

    def listar_agotados(
        self,
        incluir_inactivos=False
    ):

        condicion = """
            ISNULL(I.ExistenciaActual, 0) <= 0
        """

        if not incluir_inactivos:

            condicion += """
                AND P.Estado = 1
            """

        return self._consultar_inventario(
            condicion=condicion
        )

    # ======================================
    # LISTAR PRODUCTOS CON EXISTENCIA MÍNIMA
    # ======================================

    def listar_existencia_minima(
        self,
        incluir_inactivos=False
    ):

        condicion = """
            ISNULL(I.ExistenciaActual, 0) > 0
            AND ISNULL(I.ExistenciaActual, 0)
                <= ISNULL(I.ExistenciaMinima, 5)
        """

        if not incluir_inactivos:

            condicion += """
                AND P.Estado = 1
            """

        return self._consultar_inventario(
            condicion=condicion
        )

    # ======================================
    # OBTENER INVENTARIO POR PRODUCTO
    # ======================================

    def obtener_inventario_producto(
        self,
        id_producto
    ):

        resultados = self._consultar_inventario(
            condicion="P.IdProducto = ?",
            parametros=[id_producto]
        )

        if not resultados:
            return None

        return resultados[0]

    # ======================================
    # ASEGURAR REGISTRO DE INVENTARIO
    # ======================================

    def _asegurar_inventario_producto(
        self,
        cursor,
        id_producto
    ):

        consulta = """
            SELECT
                IdInventario,
                ExistenciaActual,
                ExistenciaMinima
            FROM Inventario WITH (
                UPDLOCK,
                HOLDLOCK
            )
            WHERE IdProducto = ?
        """

        cursor.execute(
            consulta,
            id_producto
        )

        fila = cursor.fetchone()

        if fila is not None:

            return (
                int(fila[0]),
                int(fila[1]),
                int(fila[2])
            )

        consulta_insertar = """
            INSERT INTO Inventario (
                IdProducto,
                ExistenciaActual,
                ExistenciaMinima
            )
            OUTPUT
                INSERTED.IdInventario,
                INSERTED.ExistenciaActual,
                INSERTED.ExistenciaMinima
            VALUES (?, 0, 5)
        """

        cursor.execute(
            consulta_insertar,
            id_producto
        )

        nueva_fila = cursor.fetchone()

        return (
            int(nueva_fila[0]),
            int(nueva_fila[1]),
            int(nueva_fila[2])
        )

    # ======================================
    # REGISTRAR MOVIMIENTO
    # ======================================

    def registrar_movimiento(
        self,
        movimiento
    ):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_movimiento(
            movimiento
        )

        if not valido:
            return False, mensaje

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            # Comprobar que el producto exista
            consulta_producto = """
                SELECT
                    Nombre,
                    Estado
                FROM Productos
                WHERE IdProducto = ?
            """

            cursor.execute(
                consulta_producto,
                movimiento.id_producto
            )

            producto = cursor.fetchone()

            if producto is None:

                return False, (
                    "No se encontró el producto seleccionado."
                )

            if not bool(producto[1]):

                return False, (
                    "No se pueden registrar movimientos "
                    "para un producto inactivo."
                )

            (
                id_inventario,
                existencia_actual,
                existencia_minima
            ) = self._asegurar_inventario_producto(
                cursor,
                movimiento.id_producto
            )

            # Calcular la nueva existencia
            if movimiento.tipo_movimiento == "Entrada":

                nueva_existencia = (
                    existencia_actual
                    + movimiento.cantidad
                )

                cantidad_registrada = (
                    movimiento.cantidad
                )

                motivo_guardado = (
                    movimiento.motivo
                    or "Entrada manual de inventario"
                )

            elif movimiento.tipo_movimiento == "Salida":

                if movimiento.cantidad > existencia_actual:

                    conexion.rollback()

                    return False, (
                        "No hay suficiente existencia para "
                        "registrar la salida.\n\n"
                        f"Existencia actual: {existencia_actual}\n"
                        f"Cantidad solicitada: {movimiento.cantidad}"
                    )

                nueva_existencia = (
                    existencia_actual
                    - movimiento.cantidad
                )

                cantidad_registrada = (
                    movimiento.cantidad
                )

                motivo_guardado = (
                    movimiento.motivo
                    or "Salida manual de inventario"
                )

            else:

                # Ajuste establece una existencia exacta
                nueva_existencia = (
                    movimiento.cantidad
                )

                cantidad_registrada = (
                    nueva_existencia
                )

                detalle_ajuste = (
                    f"Ajuste de {existencia_actual} "
                    f"a {nueva_existencia}"
                )

                if movimiento.motivo:

                    motivo_guardado = (
                        f"{movimiento.motivo}. "
                        f"{detalle_ajuste}"
                    )

                else:

                    motivo_guardado = detalle_ajuste

            motivo_guardado = motivo_guardado[:255]

            # Actualizar inventario
            consulta_actualizar = """
                UPDATE Inventario
                SET ExistenciaActual = ?
                WHERE IdInventario = ?
            """

            cursor.execute(
                consulta_actualizar,
                nueva_existencia,
                id_inventario
            )

            # Registrar historial
            consulta_movimiento = """
                INSERT INTO MovimientosInventario (
                    IdProducto,
                    TipoMovimiento,
                    Cantidad,
                    Fecha,
                    Motivo
                )
                VALUES (?, ?, ?, GETDATE(), ?)
            """

            cursor.execute(
                consulta_movimiento,
                movimiento.id_producto,
                movimiento.tipo_movimiento,
                cantidad_registrada,
                motivo_guardado
            )

            conexion.commit()

            return True, (
                "Movimiento registrado correctamente.\n\n"
                f"Existencia anterior: {existencia_actual}\n"
                f"Existencia actual: {nueva_existencia}"
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al registrar el movimiento "
                "de inventario:"
            )
            print(error)

            return False, (
                "Ocurrió un error al registrar "
                "el movimiento de inventario."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ACTUALIZAR EXISTENCIA MÍNIMA
    # ======================================

    def actualizar_existencia_minima(
        self,
        id_producto,
        nueva_existencia_minima
    ):

        conexion = None
        cursor = None

        try:

            id_producto = int(id_producto)
            nueva_existencia_minima = int(
                nueva_existencia_minima
            )

        except (ValueError, TypeError):

            return False, (
                "La existencia mínima debe ser "
                "un número entero."
            )

        if nueva_existencia_minima < 0:

            return False, (
                "La existencia mínima no puede ser negativa."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM Productos
                WHERE IdProducto = ?
                """,
                id_producto
            )

            existe_producto = cursor.fetchone()[0]

            if existe_producto == 0:

                return False, (
                    "No se encontró el producto."
                )

            self._asegurar_inventario_producto(
                cursor,
                id_producto
            )

            cursor.execute(
                """
                UPDATE Inventario
                SET ExistenciaMinima = ?
                WHERE IdProducto = ?
                """,
                nueva_existencia_minima,
                id_producto
            )

            conexion.commit()

            return True, (
                "Existencia mínima actualizada "
                "correctamente."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al actualizar la existencia mínima:"
            )
            print(error)

            return False, (
                "No fue posible actualizar "
                "la existencia mínima."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR MOVIMIENTOS
    # ======================================

    def listar_movimientos(
        self,
        id_producto=None,
        tipo_movimiento=None,
        texto="",
        limite=200
    ):

        conexion = None
        cursor = None

        try:

            limite = int(limite)

        except (ValueError, TypeError):

            limite = 200

        if limite <= 0:
            limite = 200

        if limite > 1000:
            limite = 1000

        condiciones = []
        parametros = []

        if id_producto is not None:

            condiciones.append(
                "M.IdProducto = ?"
            )

            parametros.append(
                int(id_producto)
            )

        if tipo_movimiento:

            tipo = self._normalizar_tipo_movimiento(
                tipo_movimiento
            )

            if tipo is None:
                return []

            condiciones.append(
                "M.TipoMovimiento = ?"
            )

            parametros.append(tipo)

        texto = str(texto or "").strip()

        if texto:

            patron = f"%{texto}%"

            condiciones.append(
                """
                (
                    P.Codigo LIKE ?
                    OR P.Nombre LIKE ?
                    OR M.Motivo LIKE ?
                )
                """
            )

            parametros.extend([
                patron,
                patron,
                patron
            ])

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = f"""
                SELECT TOP {limite}
                    M.IdMovimiento,
                    M.IdProducto,
                    P.Codigo,
                    P.Nombre,
                    M.TipoMovimiento,
                    M.Cantidad,
                    M.Fecha,
                    M.Motivo
                FROM MovimientosInventario AS M
                INNER JOIN Productos AS P
                    ON M.IdProducto = P.IdProducto
            """

            if condiciones:

                consulta += """
                    WHERE
                """

                consulta += " AND ".join(
                    condiciones
                )

            consulta += """
                ORDER BY
                    M.Fecha DESC,
                    M.IdMovimiento DESC
            """

            cursor.execute(
                consulta,
                *parametros
            )

            filas = cursor.fetchall()

            return [
                self._crear_movimiento_desde_fila(fila)
                for fila in filas
            ]

        except Exception as error:

            print(
                "Error al listar movimientos "
                "de inventario:"
            )
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER RESUMEN DEL INVENTARIO
    # ======================================

    def obtener_resumen(self):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT
                    COUNT(P.IdProducto) AS TotalProductos,

                    SUM(
                        CASE
                            WHEN ISNULL(I.ExistenciaActual, 0) <= 0
                            THEN 1
                            ELSE 0
                        END
                    ) AS Agotados,

                    SUM(
                        CASE
                            WHEN ISNULL(I.ExistenciaActual, 0) > 0
                             AND ISNULL(I.ExistenciaActual, 0)
                                 <= ISNULL(I.ExistenciaMinima, 5)
                            THEN 1
                            ELSE 0
                        END
                    ) AS ExistenciaMinima,

                    SUM(
                        ISNULL(I.ExistenciaActual, 0)
                    ) AS UnidadesDisponibles

                FROM Productos AS P
                LEFT JOIN Inventario AS I
                    ON P.IdProducto = I.IdProducto
                WHERE P.Estado = 1
            """

            cursor.execute(consulta)

            fila = cursor.fetchone()

            return {
                "total_productos": int(
                    fila[0] or 0
                ),
                "agotados": int(
                    fila[1] or 0
                ),
                "existencia_minima": int(
                    fila[2] or 0
                ),
                "unidades_disponibles": int(
                    fila[3] or 0
                )
            }

        except Exception as error:

            print(
                "Error al obtener el resumen "
                "del inventario:"
            )
            print(error)

            return {
                "total_productos": 0,
                "agotados": 0,
                "existencia_minima": 0,
                "unidades_disponibles": 0
            }

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()