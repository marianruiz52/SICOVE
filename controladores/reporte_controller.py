import pyodbc

from config.conexion import Conexion


class ReporteController:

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
    # RESULTADO VACÍO
    # ======================================

    def _resultado_vacio(self, columnas):

        return {
            "columnas": columnas,
            "filas": [],
            "totales": {}
        }

    # ======================================
    # EJECUTAR UNA CONSULTA
    # ======================================

    def _ejecutar(self, consulta, parametros=None):

        conexion = None
        cursor = None

        if parametros is None:
            parametros = []

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                consulta,
                parametros
            )

            return cursor.fetchall()

        except (pyodbc.Error, Exception) as error:

            print("Error al generar el reporte:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # 1. VENTAS POR FECHA
    # ======================================

    def ventas_por_fecha(self, fecha_inicio, fecha_fin):

        columnas = (
            "No. Venta",
            "Fecha",
            "Cliente",
            "Vendedor",
            "Método de pago",
            "Total"
        )

        consulta = """
            SELECT
                V.IdVenta,
                V.Fecha,
                CL.Nombre,
                U.NombreUsuario,
                MP.NombreMetodo,
                V.Total
            FROM Ventas AS V
            INNER JOIN Clientes AS CL
                ON V.IdCliente = CL.IdCliente
            INNER JOIN Usuarios AS U
                ON V.IdUsuario = U.IdUsuario
            INNER JOIN MetodosPago AS MP
                ON V.IdMetodoPago = MP.IdMetodoPago
            WHERE V.Estado = 'Completada'
                AND CONVERT(DATE, V.Fecha) BETWEEN ? AND ?
            ORDER BY V.Fecha
        """

        resultado = self._resultado_vacio(columnas)

        total_vendido = 0

        for fila in self._ejecutar(
            consulta,
            [fecha_inicio, fecha_fin]
        ):

            total_vendido += float(fila[5])

            resultado["filas"].append(
                (
                    fila[0],
                    fila[1].strftime("%d/%m/%Y %I:%M %p"),
                    fila[2],
                    fila[3],
                    fila[4],
                    f"{float(fila[5]):,.2f}"
                )
            )

        resultado["totales"] = {
            "Cantidad de ventas": len(resultado["filas"]),
            "Total vendido": f"L. {total_vendido:,.2f}"
        }

        return resultado

    # ======================================
    # 2. COMPRAS POR PROVEEDOR
    # ======================================

    def compras_por_proveedor(self, fecha_inicio, fecha_fin):

        columnas = (
            "Proveedor",
            "Cantidad de compras",
            "Total comprado"
        )

        consulta = """
            SELECT
                P.Nombre,
                COUNT(C.IdCompra),
                SUM(C.Total)
            FROM Compras AS C
            INNER JOIN Proveedores AS P
                ON C.IdProveedor = P.IdProveedor
            WHERE C.Estado = 'Completada'
                AND CONVERT(DATE, C.Fecha) BETWEEN ? AND ?
            GROUP BY P.Nombre
            ORDER BY SUM(C.Total) DESC
        """

        resultado = self._resultado_vacio(columnas)

        total_comprado = 0

        for fila in self._ejecutar(
            consulta,
            [fecha_inicio, fecha_fin]
        ):

            total_comprado += float(fila[2])

            resultado["filas"].append(
                (
                    fila[0],
                    int(fila[1]),
                    f"{float(fila[2]):,.2f}"
                )
            )

        resultado["totales"] = {
            "Proveedores": len(resultado["filas"]),
            "Total comprado": f"L. {total_comprado:,.2f}"
        }

        return resultado

    # ======================================
    # 3. PRODUCTOS MÁS VENDIDOS
    # ======================================

    def productos_mas_vendidos(
        self,
        fecha_inicio,
        fecha_fin,
        cantidad_maxima=15
    ):

        columnas = (
            "Código",
            "Producto",
            "Unidades vendidas",
            "Total vendido"
        )

        consulta = f"""
            SELECT TOP {int(cantidad_maxima)}
                P.Codigo,
                P.Nombre,
                SUM(D.Cantidad),
                SUM(D.Cantidad * D.PrecioUnitario)
            FROM DetalleVenta AS D
            INNER JOIN Ventas AS V
                ON D.IdVenta = V.IdVenta
            INNER JOIN Productos AS P
                ON D.IdProducto = P.IdProducto
            WHERE V.Estado = 'Completada'
                AND CONVERT(DATE, V.Fecha) BETWEEN ? AND ?
            GROUP BY P.Codigo, P.Nombre
            ORDER BY SUM(D.Cantidad) DESC
        """

        resultado = self._resultado_vacio(columnas)

        total_unidades = 0

        for fila in self._ejecutar(
            consulta,
            [fecha_inicio, fecha_fin]
        ):

            total_unidades += int(fila[2])

            resultado["filas"].append(
                (
                    fila[0],
                    fila[1],
                    int(fila[2]),
                    f"{float(fila[3]):,.2f}"
                )
            )

        resultado["totales"] = {
            "Productos": len(resultado["filas"]),
            "Unidades vendidas": total_unidades
        }

        return resultado

    # ======================================
    # 4. PRODUCTOS CON POCAS EXISTENCIAS
    # ======================================

    def productos_pocas_existencias(self):

        columnas = (
            "Código",
            "Producto",
            "Existencia actual",
            "Existencia mínima",
            "Estado"
        )

        consulta = """
            SELECT
                P.Codigo,
                P.Nombre,
                ISNULL(I.ExistenciaActual, 0),
                ISNULL(I.ExistenciaMinima, 5)
            FROM Productos AS P
            LEFT JOIN Inventario AS I
                ON P.IdProducto = I.IdProducto
            WHERE P.Estado = 1
                AND ISNULL(I.ExistenciaActual, 0)
                    <= ISNULL(I.ExistenciaMinima, 5)
            ORDER BY ISNULL(I.ExistenciaActual, 0)
        """

        resultado = self._resultado_vacio(columnas)

        agotados = 0

        for fila in self._ejecutar(consulta):

            existencia = int(fila[2])

            if existencia <= 0:
                estado = "Agotado"
                agotados += 1
            else:
                estado = "Existencia mínima"

            resultado["filas"].append(
                (
                    fila[0],
                    fila[1],
                    existencia,
                    int(fila[3]),
                    estado
                )
            )

        resultado["totales"] = {
            "Productos en alerta": len(resultado["filas"]),
            "Productos agotados": agotados
        }

        return resultado

    # ======================================
    # 5. UTILIDAD ESTIMADA
    # ======================================

    def utilidad_estimada(self, fecha_inicio, fecha_fin):

        columnas = (
            "Código",
            "Producto",
            "Unidades",
            "Venta",
            "Costo",
            "Utilidad"
        )

        consulta = """
            SELECT
                P.Codigo,
                P.Nombre,
                SUM(D.Cantidad),
                SUM(D.Cantidad * D.PrecioUnitario),
                SUM(D.Cantidad * P.PrecioCompra)
            FROM DetalleVenta AS D
            INNER JOIN Ventas AS V
                ON D.IdVenta = V.IdVenta
            INNER JOIN Productos AS P
                ON D.IdProducto = P.IdProducto
            WHERE V.Estado = 'Completada'
                AND CONVERT(DATE, V.Fecha) BETWEEN ? AND ?
            GROUP BY P.Codigo, P.Nombre
            ORDER BY P.Nombre
        """

        resultado = self._resultado_vacio(columnas)

        total_venta = 0
        total_costo = 0

        for fila in self._ejecutar(
            consulta,
            [fecha_inicio, fecha_fin]
        ):

            venta = float(fila[3])
            costo = float(fila[4])
            utilidad = venta - costo

            total_venta += venta
            total_costo += costo

            resultado["filas"].append(
                (
                    fila[0],
                    fila[1],
                    int(fila[2]),
                    f"{venta:,.2f}",
                    f"{costo:,.2f}",
                    f"{utilidad:,.2f}"
                )
            )

        utilidad_total = total_venta - total_costo

        porcentaje = 0

        if total_venta > 0:
            porcentaje = (utilidad_total / total_venta) * 100

        resultado["totales"] = {
            "Total vendido": f"L. {total_venta:,.2f}",
            "Costo total": f"L. {total_costo:,.2f}",
            "Utilidad estimada": f"L. {utilidad_total:,.2f}",
            "Margen": f"{porcentaje:,.2f} %"
        }

        return resultado

    # ======================================
    # 6. VENTAS POR VENDEDOR
    # ======================================

    def ventas_por_vendedor(self, fecha_inicio, fecha_fin):

        columnas = (
            "Vendedor",
            "Cantidad de ventas",
            "Total vendido"
        )

        consulta = """
            SELECT
                U.NombreUsuario,
                COUNT(V.IdVenta),
                SUM(V.Total)
            FROM Ventas AS V
            INNER JOIN Usuarios AS U
                ON V.IdUsuario = U.IdUsuario
            WHERE V.Estado = 'Completada'
                AND CONVERT(DATE, V.Fecha) BETWEEN ? AND ?
            GROUP BY U.NombreUsuario
            ORDER BY SUM(V.Total) DESC
        """

        resultado = self._resultado_vacio(columnas)

        total_vendido = 0

        for fila in self._ejecutar(
            consulta,
            [fecha_inicio, fecha_fin]
        ):

            total_vendido += float(fila[2])

            resultado["filas"].append(
                (
                    fila[0],
                    int(fila[1]),
                    f"{float(fila[2]):,.2f}"
                )
            )

        resultado["totales"] = {
            "Vendedores": len(resultado["filas"]),
            "Total vendido": f"L. {total_vendido:,.2f}"
        }

        return resultado

    # ======================================
    # 7. CIERRE DIARIO DE CAJA
    # ======================================

    def cierre_diario_caja(self, fecha_inicio, fecha_fin):

        columnas = (
            "No. Caja",
            "Apertura",
            "Cierre",
            "Monto inicial",
            "Esperado",
            "Contado",
            "Diferencia",
            "Estado"
        )

        consulta = """
            SELECT
                IdCaja,
                FechaApertura,
                FechaCierre,
                MontoInicial,
                MontoEsperado,
                MontoFinal,
                Diferencia,
                Estado
            FROM Cajas
            WHERE CONVERT(DATE, FechaApertura) BETWEEN ? AND ?
            ORDER BY IdCaja
        """

        resultado = self._resultado_vacio(columnas)

        total_diferencia = 0

        for fila in self._ejecutar(
            consulta,
            [fecha_inicio, fecha_fin]
        ):

            if fila[2] is None:
                fecha_cierre = "Sin cerrar"
            else:
                fecha_cierre = fila[2].strftime("%d/%m/%Y %I:%M %p")

            diferencia = 0

            if fila[6] is not None:
                diferencia = float(fila[6])
                total_diferencia += diferencia

            resultado["filas"].append(
                (
                    fila[0],
                    fila[1].strftime("%d/%m/%Y %I:%M %p"),
                    fecha_cierre,
                    f"{float(fila[3]):,.2f}",
                    (
                        f"{float(fila[4]):,.2f}"
                        if fila[4] is not None
                        else "-"
                    ),
                    (
                        f"{float(fila[5]):,.2f}"
                        if fila[5] is not None
                        else "-"
                    ),
                    f"{diferencia:,.2f}",
                    fila[7]
                )
            )

        resultado["totales"] = {
            "Cajas": len(resultado["filas"]),
            "Diferencia acumulada": f"L. {total_diferencia:,.2f}"
        }

        return resultado

    # ======================================
    # ======================================

    def ventas_por_dia(self, fecha_inicio, fecha_fin):

        consulta = """
            SELECT
                CONVERT(DATE, V.Fecha),
                SUM(V.Total)
            FROM Ventas AS V
            WHERE V.Estado = 'Completada'
                AND CONVERT(DATE, V.Fecha) BETWEEN ? AND ?
            GROUP BY CONVERT(DATE, V.Fecha)
            ORDER BY CONVERT(DATE, V.Fecha)
        """

        datos = []

        for fila in self._ejecutar(
            consulta,
            [fecha_inicio, fecha_fin]
        ):

            datos.append(
                (
                    fila[0].strftime("%d/%m"),
                    float(fila[1])
                )
            )

        return datos

    # ======================================
    # RESUMEN GENERAL (ESTADÍSTICAS)
    # ======================================

    def obtener_estadisticas(self, fecha_inicio, fecha_fin):

        estadisticas = {
            "ventas": 0,
            "total_vendido": 0,
            "compras": 0,
            "total_comprado": 0,
            "productos_alerta": 0,
            "ticket_promedio": 0
        }

        filas = self._ejecutar(
            """
                SELECT
                    COUNT(IdVenta),
                    ISNULL(SUM(Total), 0)
                FROM Ventas
                WHERE Estado = 'Completada'
                    AND CONVERT(DATE, Fecha) BETWEEN ? AND ?
            """,
            [fecha_inicio, fecha_fin]
        )

        if filas:

            estadisticas["ventas"] = int(filas[0][0])
            estadisticas["total_vendido"] = float(filas[0][1])

        filas = self._ejecutar(
            """
                SELECT
                    COUNT(IdCompra),
                    ISNULL(SUM(Total), 0)
                FROM Compras
                WHERE Estado = 'Completada'
                    AND CONVERT(DATE, Fecha) BETWEEN ? AND ?
            """,
            [fecha_inicio, fecha_fin]
        )

        if filas:

            estadisticas["compras"] = int(filas[0][0])
            estadisticas["total_comprado"] = float(filas[0][1])

        filas = self._ejecutar(
            """
                SELECT COUNT(*)
                FROM Productos AS P
                LEFT JOIN Inventario AS I
                    ON P.IdProducto = I.IdProducto
                WHERE P.Estado = 1
                    AND ISNULL(I.ExistenciaActual, 0)
                        <= ISNULL(I.ExistenciaMinima, 5)
            """
        )

        if filas:

            estadisticas["productos_alerta"] = int(filas[0][0])

        if estadisticas["ventas"] > 0:

            estadisticas["ticket_promedio"] = round(
                estadisticas["total_vendido"]
                / estadisticas["ventas"],
                2
            )

        return estadisticas
