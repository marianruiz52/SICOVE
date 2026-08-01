import pyodbc

from config.conexion import Conexion
from modelos.caja import Caja, MovimientoCaja


class CajaController:

    # ======================================
    # CONSULTAS BASE
    # ======================================

    SELECT_CAJAS = """
        SELECT
            IdCaja,
            FechaApertura,
            FechaCierre,
            MontoInicial,
            MontoFinal,
            MontoEsperado,
            Diferencia,
            Estado
        FROM Cajas
    """

    SELECT_MOVIMIENTOS = """
        SELECT
            IdMovimientoCaja,
            IdCaja,
            TipoMovimiento,
            Monto,
            Concepto,
            Fecha
        FROM MovimientosCaja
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
    # CREAR OBJETOS DESDE UNA FILA
    # ======================================

    def _crear_caja_desde_fila(self, fila):

        return Caja(
            id_caja=fila[0],
            fecha_apertura=fila[1],
            fecha_cierre=fila[2],
            monto_inicial=float(fila[3]),
            monto_final=(
                float(fila[4])
                if fila[4] is not None
                else None
            ),
            monto_esperado=(
                float(fila[5])
                if fila[5] is not None
                else None
            ),
            diferencia=(
                float(fila[6])
                if fila[6] is not None
                else None
            ),
            estado=fila[7]
        )

    def _crear_movimiento_desde_fila(self, fila):

        return MovimientoCaja(
            id_movimiento_caja=fila[0],
            id_caja=fila[1],
            tipo_movimiento=fila[2],
            monto=float(fila[3]),
            concepto=fila[4],
            fecha=fila[5]
        )

    # ======================================
    # CONVERTIR UN TEXTO A NÚMERO
    # ======================================

    def convertir_monto(self, texto):

        texto = str(texto).strip()

        if not texto:
            return False, 0, "Debe escribir un monto."

        try:

            monto = float(texto)

        except ValueError:

            return False, 0, "El monto solo puede contener números."

        if monto < 0:
            return False, 0, "El monto no puede ser negativo."

        return True, round(monto, 2), ""

    # ======================================
    # OBTENER LA CAJA ABIERTA
    # ======================================

    def obtener_caja_abierta(self):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_CAJAS + """
                WHERE Estado = 'Abierta'
                ORDER BY IdCaja DESC
            """

            cursor.execute(consulta)

            fila = cursor.fetchone()

            if fila is None:
                return None

            return self._crear_caja_desde_fila(fila)

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener la caja abierta:")
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ABRIR CAJA
    # ======================================

    def abrir_caja(self, monto_inicial):

        conexion = None
        cursor = None

        valido, monto, mensaje = self.convertir_monto(
            monto_inicial
        )

        if not valido:
            return False, mensaje

        if self.obtener_caja_abierta() is not None:

            return False, (
                "Ya existe una caja abierta. "
                "Debe cerrarla antes de abrir otra."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                INSERT INTO Cajas (
                    MontoInicial,
                    Estado
                )
                VALUES (?, 'Abierta')
            """

            cursor.execute(
                consulta,
                monto
            )

            conexion.commit()

            return True, (
                "Caja aperturada correctamente con "
                f"L. {monto:,.2f}"
            )

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al abrir la caja:")
            print(error)

            return False, "No fue posible abrir la caja."

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # VALIDAR MOVIMIENTO DE CAJA
    # ======================================

    def validar_movimiento(self, movimiento):

        if not movimiento.tipo_valido():

            return False, (
                "El tipo de movimiento debe ser "
                "Ingreso o Egreso."
            )

        if movimiento.monto <= 0:

            return False, (
                "El monto del movimiento debe ser mayor que cero."
            )

        concepto = str(movimiento.concepto).strip()

        if not concepto:
            return False, "El concepto es obligatorio."

        if len(concepto) < 3:
            return False, (
                "El concepto debe contener al menos 3 caracteres."
            )

        return True, ""

    # ======================================
    # REGISTRAR MOVIMIENTO DE CAJA
    # ======================================

    def registrar_movimiento(self, movimiento):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_movimiento(movimiento)

        if not valido:
            return False, mensaje

        caja = self.obtener_caja_abierta()

        if caja is None:

            return False, (
                "No hay ninguna caja abierta. "
                "Debe aperturar la caja primero."
            )

        if caja.id_caja != movimiento.id_caja:

            return False, (
                "Solo se pueden registrar movimientos "
                "en la caja que está abierta."
            )

        if not movimiento.es_ingreso():

            esperado = self.calcular_monto_esperado(
                movimiento.id_caja
            )

            if movimiento.monto > esperado:

                return False, (
                    "El egreso no puede ser mayor que el "
                    f"efectivo disponible (L. {esperado:,.2f})."
                )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                INSERT INTO MovimientosCaja (
                    IdCaja,
                    TipoMovimiento,
                    Monto,
                    Concepto
                )
                VALUES (?, ?, ?, ?)
            """

            cursor.execute(
                consulta,
                movimiento.id_caja,
                movimiento.tipo_movimiento,
                movimiento.monto,
                str(movimiento.concepto).strip()
            )

            conexion.commit()

            return True, (
                f"{movimiento.tipo_movimiento} registrado "
                "correctamente."
            )

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al registrar el movimiento de caja:")
            print(error)

            return False, (
                "No fue posible registrar el movimiento."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR MOVIMIENTOS DE UNA CAJA
    # ======================================

    def listar_movimientos(self, id_caja):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_MOVIMIENTOS + """
                WHERE IdCaja = ?
                ORDER BY IdMovimientoCaja
            """

            cursor.execute(
                consulta,
                id_caja
            )

            filas = cursor.fetchall()

            movimientos = []

            for fila in filas:

                movimientos.append(
                    self._crear_movimiento_desde_fila(fila)
                )

            return movimientos

        except (pyodbc.Error, Exception) as error:

            print("Error al listar los movimientos de caja:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # RESUMEN DE INGRESOS Y EGRESOS
    # ======================================

    def obtener_resumen(self, id_caja):

        resumen = {
            "monto_inicial": 0,
            "ingresos": 0,
            "egresos": 0,
            "esperado": 0,
            "cantidad_movimientos": 0
        }

        caja = self.obtener_caja(id_caja)

        if caja is None:
            return resumen

        movimientos = self.listar_movimientos(id_caja)

        ingresos = 0
        egresos = 0

        for movimiento in movimientos:

            if movimiento.es_ingreso():
                ingresos += movimiento.monto
            else:
                egresos += movimiento.monto

        resumen["monto_inicial"] = caja.monto_inicial
        resumen["ingresos"] = round(ingresos, 2)
        resumen["egresos"] = round(egresos, 2)

        resumen["esperado"] = round(
            caja.monto_inicial + ingresos - egresos,
            2
        )

        resumen["cantidad_movimientos"] = len(movimientos)

        return resumen

    # ======================================
    # MONTO ESPERADO EN CAJA
    # ======================================

    def calcular_monto_esperado(self, id_caja):

        resumen = self.obtener_resumen(id_caja)

        return resumen["esperado"]

    # ======================================
    # OBTENER CAJA POR ID
    # ======================================

    def obtener_caja(self, id_caja):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_CAJAS + """
                WHERE IdCaja = ?
            """

            cursor.execute(
                consulta,
                id_caja
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            return self._crear_caja_desde_fila(fila)

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener la caja:")
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR TODAS LAS CAJAS
    # ======================================

    def listar_cajas(self):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_CAJAS + """
                ORDER BY IdCaja DESC
            """

            cursor.execute(consulta)

            filas = cursor.fetchall()

            cajas = []

            for fila in filas:

                cajas.append(
                    self._crear_caja_desde_fila(fila)
                )

            return cajas

        except (pyodbc.Error, Exception) as error:

            print("Error al listar las cajas:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CERRAR CAJA
    # ======================================

    def cerrar_caja(self, id_caja, monto_contado):

        conexion = None
        cursor = None

        valido, monto, mensaje = self.convertir_monto(
            monto_contado
        )

        if not valido:
            return False, mensaje

        caja = self.obtener_caja(id_caja)

        if caja is None:
            return False, "No se encontró la caja."

        if not caja.esta_abierta():
            return False, "La caja ya se encuentra cerrada."

        esperado = self.calcular_monto_esperado(id_caja)

        diferencia = round(monto - esperado, 2)

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                UPDATE Cajas
                SET
                    FechaCierre = GETDATE(),
                    MontoFinal = ?,
                    MontoEsperado = ?,
                    Diferencia = ?,
                    Estado = 'Cerrada'
                WHERE IdCaja = ?
                    AND Estado = 'Abierta'
            """

            cursor.execute(
                consulta,
                monto,
                esperado,
                diferencia,
                id_caja
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, (
                    "No fue posible cerrar la caja."
                )

            conexion.commit()

            if diferencia == 0:
                texto_diferencia = "La caja quedó cuadrada."

            elif diferencia > 0:
                texto_diferencia = (
                    f"Hay un sobrante de L. {diferencia:,.2f}"
                )

            else:
                texto_diferencia = (
                    "Hay un faltante de "
                    f"L. {abs(diferencia):,.2f}"
                )

            return True, (
                "Caja cerrada correctamente.\n\n"
                f"Efectivo esperado: L. {esperado:,.2f}\n"
                f"Efectivo contado:  L. {monto:,.2f}\n"
                f"{texto_diferencia}"
            )

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al cerrar la caja:")
            print(error)

            return False, "No fue posible cerrar la caja."

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CIERRE DIARIO (PARA REPORTES)
    # ======================================

    def obtener_cierre_diario(self, fecha):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_CAJAS + """
                WHERE CONVERT(DATE, FechaApertura) = ?
                ORDER BY IdCaja
            """

            cursor.execute(
                consulta,
                fecha
            )

            filas = cursor.fetchall()

            cajas = []

            for fila in filas:

                cajas.append(
                    self._crear_caja_desde_fila(fila)
                )

            return cajas

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener el cierre diario:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()
