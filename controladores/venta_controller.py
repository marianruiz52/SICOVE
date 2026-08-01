import pyodbc

from config.conexion import Conexion
from modelos.venta import Venta, DetalleVenta
from modelos.factura import Factura, LineaFactura


class VentaController:

    # ======================================
    # CONSULTAS BASE
    # ======================================

    SELECT_VENTAS = """
        SELECT
            V.IdVenta,
            V.Fecha,
            V.IdCliente,
            CL.Nombre,
            V.IdUsuario,
            V.IdCaja,
            V.IdMetodoPago,
            MP.NombreMetodo,
            V.Subtotal,
            V.Descuento,
            V.Impuesto,
            V.Total,
            V.Estado
        FROM Ventas AS V
        INNER JOIN Clientes AS CL
            ON V.IdCliente = CL.IdCliente
        INNER JOIN MetodosPago AS MP
            ON V.IdMetodoPago = MP.IdMetodoPago
    """

    SELECT_FACTURAS = """
        SELECT
            F.IdFactura,
            F.NumeroFactura,
            F.IdVenta,
            F.Fecha,
            F.Estado,
            CL.Nombre,
            V.Total
        FROM Facturas AS F
        INNER JOIN Ventas AS V
            ON F.IdVenta = V.IdVenta
        INNER JOIN Clientes AS CL
            ON V.IdCliente = CL.IdCliente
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
    # CONVERTIR FILA A VENTA
    # ======================================

    def _crear_venta_desde_fila(self, fila):

        return Venta(
            id_venta=fila[0],
            fecha=fila[1],
            id_cliente=fila[2],
            nombre_cliente=fila[3],
            id_usuario=fila[4],
            id_caja=fila[5],
            id_metodo_pago=fila[6],
            nombre_metodo_pago=fila[7],
            subtotal=float(fila[8]),
            descuento=float(fila[9]),
            impuesto=float(fila[10]),
            total=float(fila[11]),
            estado=fila[12]
        )

    # ======================================
    # LISTAR MÉTODOS DE PAGO
    # ======================================

    def listar_metodos_pago(self):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                    SELECT
                        IdMetodoPago,
                        NombreMetodo
                    FROM MetodosPago
                    ORDER BY NombreMetodo
                """
            )

            metodos = []

            for fila in cursor.fetchall():

                metodos.append(
                    (int(fila[0]), fila[1])
                )

            return metodos

        except (pyodbc.Error, Exception) as error:

            print("Error al listar los métodos de pago:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CONSULTAR EXISTENCIA DE UN PRODUCTO
    # ======================================

    def obtener_existencia(self, id_producto):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                    SELECT ISNULL(ExistenciaActual, 0)
                    FROM Inventario
                    WHERE IdProducto = ?
                """,
                id_producto
            )

            fila = cursor.fetchone()

            if fila is None:
                return 0

            return int(fila[0])

        except (pyodbc.Error, Exception) as error:

            print("Error al consultar la existencia:")
            print(error)

            return 0

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # VALIDAR UNA LÍNEA DEL CARRITO
    # ======================================

    def validar_detalle(
        self,
        id_producto,
        cantidad_texto,
        cantidad_en_carrito=0
    ):

        if id_producto is None:
            return False, "Debe seleccionar un producto.", 0

        cantidad_texto = str(cantidad_texto).strip()

        if not cantidad_texto:
            return False, "Debe escribir la cantidad.", 0

        try:

            cantidad = int(cantidad_texto)

        except ValueError:

            return False, (
                "La cantidad debe ser un número entero."
            ), 0

        if cantidad <= 0:
            return False, (
                "La cantidad debe ser mayor que cero."
            ), 0

        existencia = self.obtener_existencia(id_producto)

        if existencia <= 0:

            return False, (
                "El producto seleccionado está agotado."
            ), 0

        if (cantidad + cantidad_en_carrito) > existencia:

            return False, (
                "No hay existencia suficiente.\n\n"
                f"Existencia disponible: {existencia}\n"
                f"Ya agregado al carrito: {cantidad_en_carrito}"
            ), 0

        return True, "", cantidad

    # ======================================
    # VALIDAR LA VENTA COMPLETA
    # ======================================

    def validar_venta(self, venta):

        if venta.id_cliente is None:
            return False, "Debe seleccionar un cliente."

        if venta.id_metodo_pago is None:
            return False, "Debe seleccionar el método de pago."

        if venta.id_caja is None:
            return False, (
                "No hay ninguna caja abierta. "
                "Debe aperturar la caja antes de vender."
            )

        if venta.id_usuario is None:
            return False, (
                "No se pudo identificar el usuario "
                "que registra la venta."
            )

        if venta.esta_vacia():
            return False, (
                "Debe agregar al menos un producto al carrito."
            )

        if venta.descuento < 0:
            return False, (
                "El descuento no puede ser negativo."
            )

        if venta.descuento > venta.calcular_subtotal():
            return False, (
                "El descuento no puede ser mayor que el subtotal."
            )

        return True, ""

    # ======================================
    # REGISTRAR VENTA
    # ======================================

    def registrar_venta(self, venta):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_venta(venta)

        if not valido:
            return False, mensaje, None

        try:

            conexion = self._obtener_conexion()

            conexion.autocommit = False

            cursor = conexion.cursor()

            cursor.execute(
                """
                    SELECT Estado
                    FROM Cajas
                    WHERE IdCaja = ?
                """,
                venta.id_caja
            )

            fila_caja = cursor.fetchone()

            if fila_caja is None or fila_caja[0] != "Abierta":

                conexion.rollback()

                return False, (
                    "La caja ya no se encuentra abierta."
                ), None


            for detalle in venta.detalles:

                cursor.execute(
                    """
                        SELECT
                            P.Nombre,
                            ISNULL(I.ExistenciaActual, 0)
                        FROM Productos AS P
                        LEFT JOIN Inventario AS I
                            ON P.IdProducto = I.IdProducto
                        WHERE P.IdProducto = ?
                    """,
                    detalle.id_producto
                )

                fila_producto = cursor.fetchone()

                if fila_producto is None:

                    conexion.rollback()

                    return False, (
                        "Uno de los productos ya no existe."
                    ), None

                if int(fila_producto[1]) < detalle.cantidad:

                    conexion.rollback()

                    return False, (
                        "No hay existencia suficiente del producto "
                        f"{fila_producto[0]}.\n"
                        f"Existencia actual: {int(fila_producto[1])}"
                    ), None


            cursor.execute(
                """
                    INSERT INTO Ventas (
                        IdCliente,
                        IdUsuario,
                        IdCaja,
                        IdMetodoPago,
                        Subtotal,
                        Descuento,
                        Impuesto,
                        Total,
                        Estado
                    )
                    OUTPUT INSERTED.IdVenta
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Completada')
                """,
                venta.id_cliente,
                venta.id_usuario,
                venta.id_caja,
                venta.id_metodo_pago,
                venta.calcular_subtotal(),
                venta.descuento,
                venta.calcular_impuesto(),
                venta.calcular_total()
            )

            id_venta = int(cursor.fetchone()[0])


            for detalle in venta.detalles:

                cursor.execute(
                    """
                        INSERT INTO DetalleVenta (
                            IdVenta,
                            IdProducto,
                            Cantidad,
                            PrecioUnitario
                        )
                        VALUES (?, ?, ?, ?)
                    """,
                    id_venta,
                    detalle.id_producto,
                    detalle.cantidad,
                    detalle.precio_unitario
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
                    f"Venta No. {id_venta}"
                )


            if self._es_efectivo(cursor, venta.id_metodo_pago):

                cursor.execute(
                    """
                        INSERT INTO MovimientosCaja (
                            IdCaja,
                            TipoMovimiento,
                            Monto,
                            Concepto
                        )
                        VALUES (?, 'Ingreso', ?, ?)
                    """,
                    venta.id_caja,
                    venta.calcular_total(),
                    f"Venta No. {id_venta}"
                )

            conexion.commit()

            return True, (
                f"Venta No. {id_venta} registrada correctamente.\n"
                f"Total: L. {venta.calcular_total():,.2f}"
            ), id_venta

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al registrar la venta:")
            print(error)

            return False, (
                "Ocurrió un error al registrar la venta."
            ), None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # COMPROBAR SI EL PAGO ES EN EFECTIVO
    # ======================================

    def _es_efectivo(self, cursor, id_metodo_pago):

        cursor.execute(
            """
                SELECT NombreMetodo
                FROM MetodosPago
                WHERE IdMetodoPago = ?
            """,
            id_metodo_pago
        )

        fila = cursor.fetchone()

        if fila is None:
            return False

        return "efectivo" in str(fila[0]).lower()

    # ======================================
    # LISTAR VENTAS
    # ======================================

    def listar_ventas(self):

        return self.buscar_ventas()

    # ======================================
    # BUSCAR VENTAS
    # ======================================

    def buscar_ventas(
        self,
        texto="",
        fecha_inicio=None,
        fecha_fin=None,
        solo_sin_factura=False
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_VENTAS + """
                WHERE 1 = 1
            """

            parametros = []

            texto = str(texto).strip()

            if texto:

                consulta += """
                    AND CL.Nombre LIKE ?
                """

                parametros.append(f"%{texto}%")

            if fecha_inicio is not None:

                consulta += """
                    AND CONVERT(DATE, V.Fecha) >= ?
                """

                parametros.append(fecha_inicio)

            if fecha_fin is not None:

                consulta += """
                    AND CONVERT(DATE, V.Fecha) <= ?
                """

                parametros.append(fecha_fin)

            if solo_sin_factura:

                consulta += """
                    AND V.Estado = 'Completada'
                    AND V.IdVenta NOT IN (
                        SELECT IdVenta FROM Facturas
                    )
                """

            consulta += """
                ORDER BY V.IdVenta DESC
            """

            cursor.execute(
                consulta,
                parametros
            )

            ventas = []

            for fila in cursor.fetchall():

                ventas.append(
                    self._crear_venta_desde_fila(fila)
                )

            return ventas

        except (pyodbc.Error, Exception) as error:

            print("Error al buscar las ventas:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # VENTAS QUE TODAVÍA NO TIENEN FACTURA
    # ======================================

    def listar_ventas_sin_factura(self):

        return self.buscar_ventas(
            solo_sin_factura=True
        )

    # ======================================
    # OBTENER VENTA POR ID
    # ======================================

    def obtener_venta(self, id_venta):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_VENTAS + """
                WHERE V.IdVenta = ?
            """

            cursor.execute(
                consulta,
                id_venta
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            return self._crear_venta_desde_fila(fila)

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener la venta:")
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # DETALLE DE UNA VENTA
    # ======================================

    def obtener_detalle(self, id_venta):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT
                    D.IdDetalleVenta,
                    D.IdVenta,
                    D.IdProducto,
                    P.Codigo,
                    P.Nombre,
                    D.Cantidad,
                    D.PrecioUnitario
                FROM DetalleVenta AS D
                INNER JOIN Productos AS P
                    ON D.IdProducto = P.IdProducto
                WHERE D.IdVenta = ?
                ORDER BY D.IdDetalleVenta
            """

            cursor.execute(
                consulta,
                id_venta
            )

            detalles = []

            for fila in cursor.fetchall():

                detalles.append(
                    DetalleVenta(
                        id_detalle_venta=fila[0],
                        id_venta=fila[1],
                        id_producto=fila[2],
                        codigo_producto=fila[3],
                        nombre_producto=fila[4],
                        cantidad=int(fila[5]),
                        precio_unitario=float(fila[6])
                    )
                )

            return detalles

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener el detalle de la venta:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ==================================================
    # FACTURACIÓN
    # ==================================================

    # ======================================
    # GENERAR EL NÚMERO DE FACTURA
    # ======================================

    def generar_numero_factura(self, cursor):

        cursor.execute(
            """
                SELECT ISNULL(MAX(IdFactura), 0)
                FROM Facturas
            """
        )

        ultimo = int(cursor.fetchone()[0])

        correlativo = ultimo + 1

        return "FAC-" + str(correlativo).zfill(6)

    # ======================================
    # GENERAR FACTURA DE UNA VENTA
    # ======================================

    def generar_factura(self, id_venta):

        conexion = None
        cursor = None

        if id_venta is None:
            return False, "Debe seleccionar una venta.", None

        try:

            conexion = self._obtener_conexion()
            conexion.autocommit = False

            cursor = conexion.cursor()

            cursor.execute(
                """
                    SELECT Estado
                    FROM Ventas
                    WHERE IdVenta = ?
                """,
                id_venta
            )

            fila_venta = cursor.fetchone()

            if fila_venta is None:

                conexion.rollback()

                return False, "No se encontró la venta.", None

            if fila_venta[0] == "Anulada":

                conexion.rollback()

                return False, (
                    "No se puede facturar una venta anulada."
                ), None

            cursor.execute(
                """
                    SELECT NumeroFactura
                    FROM Facturas
                    WHERE IdVenta = ?
                """,
                id_venta
            )

            fila_factura = cursor.fetchone()

            if fila_factura is not None:

                conexion.rollback()

                return False, (
                    "Esa venta ya tiene la factura "
                    f"{fila_factura[0]} generada."
                ), None

            numero = self.generar_numero_factura(cursor)

            cursor.execute(
                """
                    INSERT INTO Facturas (
                        NumeroFactura,
                        IdVenta,
                        Estado
                    )
                    OUTPUT INSERTED.IdFactura
                    VALUES (?, ?, 'Activa')
                """,
                numero,
                id_venta
            )

            id_factura = int(cursor.fetchone()[0])

            conexion.commit()

            return True, (
                f"Factura {numero} generada correctamente."
            ), id_factura

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al generar la factura:")
            print(error)

            return False, (
                "No fue posible generar la factura."
            ), None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR FACTURAS
    # ======================================

    def listar_facturas(self, texto=""):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_FACTURAS

            parametros = []

            texto = str(texto).strip()

            if texto:

                consulta += """
                    WHERE F.NumeroFactura LIKE ?
                        OR CL.Nombre LIKE ?
                """

                parametros.append(f"%{texto}%")
                parametros.append(f"%{texto}%")

            consulta += """
                ORDER BY F.IdFactura DESC
            """

            cursor.execute(
                consulta,
                parametros
            )

            facturas = []

            for fila in cursor.fetchall():

                facturas.append(
                    Factura(
                        id_factura=fila[0],
                        numero_factura=fila[1],
                        id_venta=fila[2],
                        fecha=fila[3],
                        estado=fila[4],
                        nombre_cliente=fila[5],
                        total=float(fila[6])
                    )
                )

            return facturas

        except (pyodbc.Error, Exception) as error:

            print("Error al listar las facturas:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER UNA FACTURA COMPLETA
    # ======================================

    def obtener_factura(self, id_factura):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT
                    F.IdFactura,
                    F.NumeroFactura,
                    F.IdVenta,
                    F.Fecha,
                    F.Estado,
                    CL.Nombre,
                    CL.Identidad,
                    CL.RTN,
                    CL.Direccion,
                    CL.Telefono,
                    MP.NombreMetodo,
                    U.NombreUsuario,
                    V.Subtotal,
                    V.Descuento,
                    V.Impuesto,
                    V.Total
                FROM Facturas AS F
                INNER JOIN Ventas AS V
                    ON F.IdVenta = V.IdVenta
                INNER JOIN Clientes AS CL
                    ON V.IdCliente = CL.IdCliente
                INNER JOIN MetodosPago AS MP
                    ON V.IdMetodoPago = MP.IdMetodoPago
                INNER JOIN Usuarios AS U
                    ON V.IdUsuario = U.IdUsuario
                WHERE F.IdFactura = ?
            """

            cursor.execute(
                consulta,
                id_factura
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            factura = Factura(
                id_factura=fila[0],
                numero_factura=fila[1],
                id_venta=fila[2],
                fecha=fila[3],
                estado=fila[4],
                nombre_cliente=fila[5],
                identidad_cliente=fila[6] or "",
                rtn_cliente=fila[7] or "",
                direccion_cliente=fila[8] or "",
                telefono_cliente=fila[9] or "",
                nombre_metodo_pago=fila[10],
                nombre_vendedor=fila[11],
                subtotal=float(fila[12]),
                descuento=float(fila[13]),
                impuesto=float(fila[14]),
                total=float(fila[15])
            )

            for detalle in self.obtener_detalle(factura.id_venta):

                factura.detalles.append(
                    LineaFactura(
                        codigo_producto=detalle.codigo_producto,
                        nombre_producto=detalle.nombre_producto,
                        cantidad=detalle.cantidad,
                        precio_unitario=detalle.precio_unitario
                    )
                )

            return factura

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener la factura:")
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER LA FACTURA DE UNA VENTA
    # ======================================

    def obtener_factura_de_venta(self, id_venta):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                    SELECT IdFactura
                    FROM Facturas
                    WHERE IdVenta = ?
                """,
                id_venta
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            return int(fila[0])

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener la factura de la venta:")
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ANULAR VENTA Y SU FACTURA
    # ======================================

    def anular_venta(self, id_venta):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            conexion.autocommit = False

            cursor = conexion.cursor()

            cursor.execute(
                """
                    SELECT
                        V.Estado,
                        V.IdCaja,
                        V.Total,
                        MP.NombreMetodo,
                        C.Estado
                    FROM Ventas AS V
                    INNER JOIN MetodosPago AS MP
                        ON V.IdMetodoPago = MP.IdMetodoPago
                    INNER JOIN Cajas AS C
                        ON V.IdCaja = C.IdCaja
                    WHERE V.IdVenta = ?
                """,
                id_venta
            )

            fila = cursor.fetchone()

            if fila is None:

                conexion.rollback()

                return False, "No se encontró la venta."

            if fila[0] == "Anulada":

                conexion.rollback()

                return False, "La venta ya se encuentra anulada."

            id_caja = int(fila[1])
            total = float(fila[2])
            es_efectivo = "efectivo" in str(fila[3]).lower()
            caja_abierta = (fila[4] == "Abierta")


            cursor.execute(
                """
                    SELECT
                        IdProducto,
                        Cantidad
                    FROM DetalleVenta
                    WHERE IdVenta = ?
                """,
                id_venta
            )

            detalles = cursor.fetchall()

            for detalle in detalles:

                cursor.execute(
                    """
                        UPDATE Inventario
                        SET ExistenciaActual = ExistenciaActual + ?
                        WHERE IdProducto = ?
                    """,
                    int(detalle[1]),
                    detalle[0]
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
                    detalle[0],
                    int(detalle[1]),
                    f"Anulación de la venta No. {id_venta}"
                )


            if es_efectivo and caja_abierta:

                cursor.execute(
                    """
                        INSERT INTO MovimientosCaja (
                            IdCaja,
                            TipoMovimiento,
                            Monto,
                            Concepto
                        )
                        VALUES (?, 'Egreso', ?, ?)
                    """,
                    id_caja,
                    total,
                    f"Anulación de la venta No. {id_venta}"
                )


            cursor.execute(
                """
                    UPDATE Ventas
                    SET Estado = 'Anulada'
                    WHERE IdVenta = ?
                """,
                id_venta
            )

            cursor.execute(
                """
                    UPDATE Facturas
                    SET Estado = 'Anulada'
                    WHERE IdVenta = ?
                """,
                id_venta
            )

            conexion.commit()

            mensaje = (
                "La venta fue anulada y los productos "
                "regresaron al inventario."
            )

            if es_efectivo and not caja_abierta:

                mensaje += (
                    "\n\nLa caja de esa venta ya está cerrada, "
                    "por eso no se registró el egreso."
                )

            return True, mensaje

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al anular la venta:")
            print(error)

            return False, "No fue posible anular la venta."

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()
