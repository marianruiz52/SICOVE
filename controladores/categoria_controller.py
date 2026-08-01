import pyodbc

from config.conexion import Conexion
from modelos.categoria import Categoria


class CategoriaController:

    # ======================================
    # CONSULTA BASE
    # ======================================

    SELECT_CATEGORIAS = """
        SELECT
            IdCategoria,
            NombreCategoria,
            Estado
        FROM Categorias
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
    # VALIDAR CATEGORÍA
    # ======================================

    def validar_categoria(self, categoria):

        nombre = categoria.nombre_categoria.strip()

        if not nombre:
            return False, "El nombre de la categoría es obligatorio."

        if len(nombre) < 2:
            return False, (
                "El nombre de la categoría debe contener "
                "al menos 2 caracteres."
            )

        if len(nombre) > 100:
            return False, (
                "El nombre de la categoría no puede superar "
                "los 100 caracteres."
            )

        return True, ""

    # ======================================
    # COMPROBAR NOMBRE DUPLICADO
    # ======================================

    def existe_nombre(
        self,
        nombre_categoria,
        id_categoria_excluir=None
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT COUNT(*)
                FROM Categorias
                WHERE UPPER(LTRIM(RTRIM(NombreCategoria)))
                    = UPPER(LTRIM(RTRIM(?)))
            """

            parametros = [nombre_categoria]

            if id_categoria_excluir is not None:

                consulta += """
                    AND IdCategoria <> ?
                """

                parametros.append(id_categoria_excluir)

            cursor.execute(
                consulta,
                parametros
            )

            cantidad = cursor.fetchone()[0]

            return cantidad > 0

        except (pyodbc.Error, Exception) as error:

            print("Error al comprobar la categoría:")
            print(error)

            return False

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # GUARDAR CATEGORÍA
    # ======================================

    def guardar_categoria(self, categoria):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_categoria(categoria)

        if not valido:
            return False, mensaje

        nombre = categoria.nombre_categoria.strip()

        if self.existe_nombre(nombre):

            return False, (
                "Ya existe una categoría registrada "
                "con ese nombre."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                INSERT INTO Categorias (
                    NombreCategoria,
                    Estado
                )
                VALUES (?, ?)
            """

            cursor.execute(
                consulta,
                nombre,
                1 if categoria.estado else 0
            )

            conexion.commit()

            return True, "Categoría registrada correctamente."

        except pyodbc.IntegrityError:

            if conexion is not None:
                conexion.rollback()

            return False, (
                "Ya existe una categoría registrada "
                "con ese nombre."
            )

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al guardar la categoría:")
            print(error)

            return False, (
                "Ocurrió un error al guardar la categoría."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR CATEGORÍAS
    # ======================================

    def listar_categorias(self, incluir_inactivas=True):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_CATEGORIAS

            if not incluir_inactivas:

                consulta += """
                    WHERE Estado = 1
                """

            consulta += """
                ORDER BY NombreCategoria
            """

            cursor.execute(consulta)

            filas = cursor.fetchall()

            categorias = []

            for fila in filas:

                categoria = Categoria(
                    id_categoria=fila[0],
                    nombre_categoria=fila[1],
                    estado=bool(fila[2])
                )

                categorias.append(categoria)

            return categorias

        except (pyodbc.Error, Exception) as error:

            print("Error al listar las categorías:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER CATEGORÍA POR ID
    # ======================================

    def obtener_categoria(self, id_categoria):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_CATEGORIAS + """
                WHERE IdCategoria = ?
            """

            cursor.execute(
                consulta,
                id_categoria
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            return Categoria(
                id_categoria=fila[0],
                nombre_categoria=fila[1],
                estado=bool(fila[2])
            )

        except (pyodbc.Error, Exception) as error:

            print("Error al obtener la categoría:")
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # BUSCAR CATEGORÍAS
    # ======================================

    def buscar_categorias(self, texto):

        conexion = None
        cursor = None

        texto = texto.strip()

        if not texto:
            return self.listar_categorias()

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_CATEGORIAS + """
                WHERE NombreCategoria LIKE ?
                ORDER BY NombreCategoria
            """

            cursor.execute(
                consulta,
                f"%{texto}%"
            )

            filas = cursor.fetchall()

            categorias = []

            for fila in filas:

                categoria = Categoria(
                    id_categoria=fila[0],
                    nombre_categoria=fila[1],
                    estado=bool(fila[2])
                )

                categorias.append(categoria)

            return categorias

        except (pyodbc.Error, Exception) as error:

            print("Error al buscar categorías:")
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ACTUALIZAR CATEGORÍA
    # ======================================

    def actualizar_categoria(self, categoria):

        conexion = None
        cursor = None

        if categoria.id_categoria is None:

            return False, (
                "Debe seleccionar una categoría "
                "antes de modificarla."
            )

        valido, mensaje = self.validar_categoria(categoria)

        if not valido:
            return False, mensaje

        nombre = categoria.nombre_categoria.strip()

        if self.existe_nombre(
            nombre,
            categoria.id_categoria
        ):

            return False, (
                "Ya existe otra categoría registrada "
                "con ese nombre."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                UPDATE Categorias
                SET
                    NombreCategoria = ?,
                    Estado = ?
                WHERE IdCategoria = ?
            """

            cursor.execute(
                consulta,
                nombre,
                1 if categoria.estado else 0,
                categoria.id_categoria
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, (
                    "No se encontró la categoría "
                    "que desea modificar."
                )

            conexion.commit()

            return True, "Categoría modificada correctamente."

        except pyodbc.IntegrityError:

            if conexion is not None:
                conexion.rollback()

            return False, (
                "Ya existe otra categoría registrada "
                "con ese nombre."
            )

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al actualizar la categoría:")
            print(error)

            return False, (
                "Ocurrió un error al modificar la categoría."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CAMBIAR ESTADO
    # ======================================

    def cambiar_estado(self, id_categoria, nuevo_estado):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                UPDATE Categorias
                SET Estado = ?
                WHERE IdCategoria = ?
            """

            cursor.execute(
                consulta,
                1 if nuevo_estado else 0,
                id_categoria
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, "No se encontró la categoría."

            conexion.commit()

            estado_texto = (
                "activada"
                if nuevo_estado
                else "desactivada"
            )

            return True, (
                f"Categoría {estado_texto} correctamente."
            )

        except (pyodbc.Error, Exception) as error:

            if conexion is not None:
                conexion.rollback()

            print("Error al cambiar el estado:")
            print(error)

            return False, (
                "No fue posible cambiar el estado "
                "de la categoría."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # DESACTIVAR CATEGORÍA
    # ======================================

    def desactivar_categoria(self, id_categoria):

        return self.cambiar_estado(
            id_categoria,
            False
        )

    # ======================================
    # ACTIVAR CATEGORÍA
    # ======================================

    def activar_categoria(self, id_categoria):

        return self.cambiar_estado(
            id_categoria,
            True
        )