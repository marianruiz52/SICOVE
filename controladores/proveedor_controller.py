import pyodbc

from config.conexion import Conexion
from modelos.proveedor import Proveedor


class ProveedorController:

    # ======================================
    # CONSULTA BASE
    # ======================================

    SELECT_PROVEEDORES = """
        SELECT
            IdProveedor,
            Nombre,
            RTN,
            Direccion,
            Telefono,
            Correo,
            Estado
        FROM Proveedores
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
    # CREAR PROVEEDOR DESDE UNA FILA
    # ======================================

    def _crear_proveedor_desde_fila(self, fila):

        return Proveedor(
            id_proveedor=fila[0],
            nombre=fila[1],
            rtn=fila[2] or "",
            direccion=fila[3] or "",
            telefono=fila[4] or "",
            correo=fila[5] or "",
            estado=bool(fila[6])
        )

    # ======================================
    # VALIDAR PROVEEDOR
    # ======================================

    def validar_proveedor(self, proveedor):

        nombre = proveedor.nombre.strip()
        rtn = proveedor.rtn.strip()
        telefono = proveedor.telefono.strip()
        correo = proveedor.correo.strip()

        if not nombre:
            return False, "El nombre del proveedor es obligatorio."

        if len(nombre) < 3:
            return False, (
                "El nombre del proveedor debe contener "
                "al menos 3 caracteres."
            )

        if len(nombre) > 100:
            return False, (
                "El nombre del proveedor no puede superar "
                "los 100 caracteres."
            )

        if rtn:

            rtn_limpio = rtn.replace("-", "").replace(" ", "")

            if not rtn_limpio.isdigit():
                return False, (
                    "El RTN solo puede contener números."
                )

            if len(rtn_limpio) != 14:
                return False, (
                    "El RTN debe contener 14 dígitos."
                )

        if telefono:

            telefono_limpio = (
                telefono.replace("-", "").replace(" ", "")
            )

            if not telefono_limpio.isdigit():
                return False, (
                    "El teléfono solo puede contener números."
                )

            if len(telefono_limpio) < 8:
                return False, (
                    "El teléfono debe contener al menos 8 dígitos."
                )

        if correo:

            if "@" not in correo or "." not in correo:
                return False, (
                    "El correo electrónico no tiene un formato válido."
                )

            if correo.count("@") != 1:
                return False, (
                    "El correo electrónico no tiene un formato válido."
                )

        return True, ""

    # ======================================
    # COMPROBAR RTN DUPLICADO
    # ======================================

    def existe_rtn(
        self,
        rtn,
        id_proveedor_excluir=None
    ):

        conexion = None
        cursor = None

        rtn = rtn.strip()

        if not rtn:
            return False

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT COUNT(*)
                FROM Proveedores
                WHERE LTRIM(RTRIM(RTN)) = LTRIM(RTRIM(?))
            """

            parametros = [rtn]

            if id_proveedor_excluir is not None:

                consulta += """
                    AND IdProveedor <> ?
                """

                parametros.append(id_proveedor_excluir)

            cursor.execute(
                consulta,
                parametros
            )

            cantidad = cursor.fetchone()[0]

            return cantidad > 0

        except (pyodbc.Error, Exception) as error:

            print("Error al comprobar el RTN:")
            print(error)

            return False

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # GUARDAR PROVEEDOR
    # ======================================

    def guardar_proveedor(self, proveedor):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_proveedor(proveedor)

        if not valido:
            return False, mensaje

        if self.existe_rtn(proveedor.rtn):

            return False, (
                "Ya existe un proveedor registrado con ese RTN."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                INSERT INTO Proveedores (
                    Nombre,
                    RTN,
                    Direccion,
                    Telefono,
                    Correo,
                    Estado
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """

            cursor.execute(
                consulta,
                proveedor.nombre.strip(),
                proveedor.rtn.strip(),
                proveedor.direccion.strip(),
                proveedor.telefono.strip(),
                proveedor.correo.strip(),
                1 if proveedor.estado else 0
            )

            conexion.commit()

            return True, "Proveedor registrado correctamente."

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al guardar el proveedor:")
            print(error)

            return False, (
                "Ocurrió un error al guardar el proveedor."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR PROVEEDORES
    # ======================================

    def listar_proveedores(self, incluir_inactivos=True):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_PROVEEDORES

            if not incluir_inactivos:

                consulta += """
                    WHERE Estado = 1
                """

            consulta += """
                ORDER BY Nombre
            """

            cursor.execute(consulta)

            filas = cursor.fetchall()

            proveedores = []

            for fila in filas:

                proveedores.append(
                    self._crear_proveedor_desde_fila(fila)
                )

            return proveedores

        except (pyodbc.Error, Exception) as error:

            print("Error al listar los proveedores:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER PROVEEDOR POR ID
    # ======================================

    def obtener_proveedor(self, id_proveedor):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_PROVEEDORES + """
                WHERE IdProveedor = ?
            """

            cursor.execute(
                consulta,
                id_proveedor
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            return self._crear_proveedor_desde_fila(fila)

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener el proveedor:")
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # BUSCAR PROVEEDORES
    # ======================================

    def buscar_proveedores(self, texto):

        conexion = None
        cursor = None

        texto = texto.strip()

        if not texto:
            return self.listar_proveedores()

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_PROVEEDORES + """
                WHERE Nombre LIKE ?
                    OR RTN LIKE ?
                    OR Telefono LIKE ?
                ORDER BY Nombre
            """

            cursor.execute(
                consulta,
                f"%{texto}%",
                f"%{texto}%",
                f"%{texto}%"
            )

            filas = cursor.fetchall()

            proveedores = []

            for fila in filas:

                proveedores.append(
                    self._crear_proveedor_desde_fila(fila)
                )

            return proveedores

        except (pyodbc.Error, Exception) as error:

            print("Error al buscar proveedores:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ACTUALIZAR PROVEEDOR
    # ======================================

    def actualizar_proveedor(self, proveedor):

        conexion = None
        cursor = None

        if proveedor.id_proveedor is None:

            return False, (
                "Debe seleccionar un proveedor "
                "antes de modificarlo."
            )

        valido, mensaje = self.validar_proveedor(proveedor)

        if not valido:
            return False, mensaje

        if self.existe_rtn(
            proveedor.rtn,
            proveedor.id_proveedor
        ):

            return False, (
                "Ya existe otro proveedor registrado con ese RTN."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                UPDATE Proveedores
                SET
                    Nombre = ?,
                    RTN = ?,
                    Direccion = ?,
                    Telefono = ?,
                    Correo = ?,
                    Estado = ?
                WHERE IdProveedor = ?
            """

            cursor.execute(
                consulta,
                proveedor.nombre.strip(),
                proveedor.rtn.strip(),
                proveedor.direccion.strip(),
                proveedor.telefono.strip(),
                proveedor.correo.strip(),
                1 if proveedor.estado else 0,
                proveedor.id_proveedor
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, (
                    "No se encontró el proveedor "
                    "que desea modificar."
                )

            conexion.commit()

            return True, "Proveedor modificado correctamente."

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al actualizar el proveedor:")
            print(error)

            return False, (
                "Ocurrió un error al modificar el proveedor."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CAMBIAR ESTADO
    # ======================================

    def cambiar_estado(self, id_proveedor, nuevo_estado):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                UPDATE Proveedores
                SET Estado = ?
                WHERE IdProveedor = ?
            """

            cursor.execute(
                consulta,
                1 if nuevo_estado else 0,
                id_proveedor
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, "No se encontró el proveedor."

            conexion.commit()

            estado_texto = (
                "activado"
                if nuevo_estado
                else "desactivado"
            )

            return True, (
                f"Proveedor {estado_texto} correctamente."
            )

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al cambiar el estado:")
            print(error)

            return False, (
                "No fue posible cambiar el estado del proveedor."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # DESACTIVAR PROVEEDOR
    # ======================================

    def desactivar_proveedor(self, id_proveedor):

        return self.cambiar_estado(
            id_proveedor,
            False
        )

    # ======================================
    # ACTIVAR PROVEEDOR
    # ======================================

    def activar_proveedor(self, id_proveedor):

        return self.cambiar_estado(
            id_proveedor,
            True
        )
