import re

import pyodbc

from config.conexion import Conexion
from modelos.usuario import Usuario
from modelos.rol import Rol
from servicios.seguridad import Seguridad


class UsuarioController:

    # ======================================
    # CONSULTA BASE
    # ======================================

    SELECT_USUARIOS = """
        SELECT
            U.IdUsuario,
            U.NombreUsuario,
            U.IdRol,
            R.NombreRol,
            U.Estado
        FROM Usuarios AS U
        INNER JOIN Roles AS R
            ON U.IdRol = R.IdRol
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
    # CONVERTIR FILA EN USUARIO
    # ======================================

    def _crear_usuario_desde_fila(self, fila):

        return Usuario(
            id_usuario=fila[0],
            nombre_usuario=fila[1],
            id_rol=fila[2],
            nombre_rol=fila[3],
            estado=bool(fila[4])
        )

    # ======================================
    # VALIDAR NOMBRE DE USUARIO
    # ======================================

    def validar_nombre_usuario(self, nombre_usuario):

        nombre_usuario = str(
            nombre_usuario or ""
        ).strip()

        if not nombre_usuario:

            return False, (
                "El nombre de usuario es obligatorio."
            )

        if len(nombre_usuario) < 3:

            return False, (
                "El nombre de usuario debe contener "
                "al menos 3 caracteres."
            )

        if len(nombre_usuario) > 50:

            return False, (
                "El nombre de usuario no puede superar "
                "los 50 caracteres."
            )

        patron = r"^[A-Za-z0-9._-]+$"

        if not re.fullmatch(
            patron,
            nombre_usuario
        ):

            return False, (
                "El nombre de usuario solo puede contener "
                "letras, números, puntos, guiones y guiones bajos."
            )

        return True, ""

    # ======================================
    # VALIDAR CONTRASEÑA
    # ======================================

    def validar_clave(self, clave):

        clave = str(
            clave or ""
        )

        if not clave:

            return False, (
                "La contraseña es obligatoria."
            )

        if len(clave) < 8:

            return False, (
                "La contraseña debe contener "
                "al menos 8 caracteres."
            )

        if len(clave) > 100:

            return False, (
                "La contraseña no puede superar "
                "los 100 caracteres."
            )

        if not any(
            caracter.isalpha()
            for caracter in clave
        ):

            return False, (
                "La contraseña debe contener "
                "al menos una letra."
            )

        if not any(
            caracter.isdigit()
            for caracter in clave
        ):

            return False, (
                "La contraseña debe contener "
                "al menos un número."
            )

        return True, ""

    # ======================================
    # VALIDAR USUARIO
    # ======================================

    def validar_usuario(
        self,
        usuario,
        validar_clave=False
    ):

        valido, mensaje = (
            self.validar_nombre_usuario(
                usuario.nombre_usuario
            )
        )

        if not valido:
            return False, mensaje

        try:

            id_rol = int(
                usuario.id_rol
            )

        except (ValueError, TypeError):

            return False, (
                "Debe seleccionar un rol válido."
            )

        if id_rol <= 0:

            return False, (
                "Debe seleccionar un rol válido."
            )

        if validar_clave:

            valido, mensaje = self.validar_clave(
                usuario.clave
            )

            if not valido:
                return False, mensaje

        usuario.nombre_usuario = (
            usuario.nombre_usuario.strip()
        )

        usuario.id_rol = id_rol

        return True, ""

    # ======================================
    # COMPROBAR NOMBRE DUPLICADO
    # ======================================

    def existe_nombre_usuario(
        self,
        nombre_usuario,
        id_usuario_excluir=None
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT COUNT(*)
                FROM Usuarios
                WHERE UPPER(
                    LTRIM(RTRIM(NombreUsuario))
                ) = UPPER(
                    LTRIM(RTRIM(?))
                )
            """

            parametros = [
                nombre_usuario
            ]

            if id_usuario_excluir is not None:

                consulta += """
                    AND IdUsuario <> ?
                """

                parametros.append(
                    id_usuario_excluir
                )

            cursor.execute(
                consulta,
                *parametros
            )

            cantidad = cursor.fetchone()[0]

            return cantidad > 0

        except Exception as error:

            print(
                "Error al comprobar el nombre "
                "del usuario:"
            )
            print(error)

            return False

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # COMPROBAR QUE EL ROL EXISTA
    # ======================================

    def rol_existe(self, id_rol):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM Roles
                WHERE IdRol = ?
                """,
                id_rol
            )

            return cursor.fetchone()[0] > 0

        except Exception as error:

            print(
                "Error al comprobar el rol:"
            )
            print(error)

            return False

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR ROLES
    # ======================================

    def listar_roles(self):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                SELECT
                    IdRol,
                    NombreRol
                FROM Roles
                ORDER BY NombreRol
                """
            )

            filas = cursor.fetchall()

            return [
                Rol(
                    id_rol=fila[0],
                    nombre_rol=fila[1]
                )
                for fila in filas
            ]

        except Exception as error:

            print(
                "Error al listar los roles:"
            )
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # GUARDAR USUARIO
    # ======================================

    def guardar_usuario(
        self,
        usuario,
        confirmar_clave
    ):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_usuario(
            usuario,
            validar_clave=True
        )

        if not valido:
            return False, mensaje

        if usuario.clave != confirmar_clave:

            return False, (
                "Las contraseñas no coinciden."
            )

        if self.existe_nombre_usuario(
            usuario.nombre_usuario
        ):

            return False, (
                "Ya existe un usuario registrado "
                "con ese nombre."
            )

        if not self.rol_existe(
            usuario.id_rol
        ):

            return False, (
                "El rol seleccionado no existe."
            )

        try:

            clave_protegida = (
                Seguridad.generar_hash(
                    usuario.clave
                )
            )

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                INSERT INTO Usuarios (
                    NombreUsuario,
                    Clave,
                    IdRol,
                    Estado
                )
                VALUES (?, ?, ?, ?)
            """

            cursor.execute(
                consulta,
                usuario.nombre_usuario,
                clave_protegida,
                usuario.id_rol,
                1 if usuario.estado else 0
            )

            conexion.commit()

            return True, (
                "Usuario registrado correctamente."
            )

        except pyodbc.IntegrityError:

            if conexion is not None:
                conexion.rollback()

            return False, (
                "Ya existe un usuario registrado "
                "con ese nombre."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al guardar el usuario:"
            )
            print(error)

            return False, (
                "Ocurrió un error al registrar "
                "el usuario."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # LISTAR USUARIOS
    # ======================================

    def listar_usuarios(
        self,
        incluir_inactivos=True
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_USUARIOS

            if not incluir_inactivos:

                consulta += """
                    WHERE U.Estado = 1
                """

            consulta += """
                ORDER BY U.NombreUsuario
            """

            cursor.execute(consulta)

            filas = cursor.fetchall()

            return [
                self._crear_usuario_desde_fila(fila)
                for fila in filas
            ]

        except Exception as error:

            print(
                "Error al listar los usuarios:"
            )
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # BUSCAR USUARIOS
    # ======================================

    def buscar_usuarios(self, texto):

        texto = str(
            texto or ""
        ).strip()

        if not texto:

            return self.listar_usuarios(
                incluir_inactivos=True
            )

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            patron = f"%{texto}%"

            consulta = self.SELECT_USUARIOS + """
                WHERE
                    U.NombreUsuario LIKE ?
                    OR R.NombreRol LIKE ?
                ORDER BY U.NombreUsuario
            """

            cursor.execute(
                consulta,
                patron,
                patron
            )

            filas = cursor.fetchall()

            return [
                self._crear_usuario_desde_fila(fila)
                for fila in filas
            ]

        except Exception as error:

            print(
                "Error al buscar usuarios:"
            )
            print(error)

            return []

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # OBTENER USUARIO POR ID
    # ======================================

    def obtener_usuario(self, id_usuario):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = self.SELECT_USUARIOS + """
                WHERE U.IdUsuario = ?
            """

            cursor.execute(
                consulta,
                id_usuario
            )

            fila = cursor.fetchone()

            if fila is None:
                return None

            return self._crear_usuario_desde_fila(
                fila
            )

        except Exception as error:

            print(
                "Error al obtener el usuario:"
            )
            print(error)

            return None

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ACTUALIZAR USUARIO
    # ======================================

    def actualizar_usuario(self, usuario):

        conexion = None
        cursor = None

        if usuario.id_usuario is None:

            return False, (
                "Debe seleccionar un usuario."
            )

        valido, mensaje = self.validar_usuario(
            usuario,
            validar_clave=False
        )

        if not valido:
            return False, mensaje

        if self.existe_nombre_usuario(
            usuario.nombre_usuario,
            usuario.id_usuario
        ):

            return False, (
                "Ya existe otro usuario registrado "
                "con ese nombre."
            )

        if not self.rol_existe(
            usuario.id_rol
        ):

            return False, (
                "El rol seleccionado no existe."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                UPDATE Usuarios
                SET
                    NombreUsuario = ?,
                    IdRol = ?,
                    Estado = ?
                WHERE IdUsuario = ?
            """

            cursor.execute(
                consulta,
                usuario.nombre_usuario,
                usuario.id_rol,
                1 if usuario.estado else 0,
                usuario.id_usuario
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, (
                    "No se encontró el usuario "
                    "que desea modificar."
                )

            conexion.commit()

            return True, (
                "Usuario modificado correctamente."
            )

        except pyodbc.IntegrityError:

            if conexion is not None:
                conexion.rollback()

            return False, (
                "Ya existe otro usuario registrado "
                "con ese nombre."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al actualizar el usuario:"
            )
            print(error)

            return False, (
                "Ocurrió un error al modificar "
                "el usuario."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CAMBIAR CONTRASEÑA
    # ======================================

    def cambiar_clave(
        self,
        id_usuario,
        nueva_clave,
        confirmar_clave
    ):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_clave(
            nueva_clave
        )

        if not valido:
            return False, mensaje

        if nueva_clave != confirmar_clave:

            return False, (
                "Las contraseñas no coinciden."
            )

        try:

            clave_protegida = (
                Seguridad.generar_hash(
                    nueva_clave
                )
            )

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                UPDATE Usuarios
                SET Clave = ?
                WHERE IdUsuario = ?
                """,
                clave_protegida,
                id_usuario
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, (
                    "No se encontró el usuario."
                )

            conexion.commit()

            return True, (
                "Contraseña actualizada correctamente."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al cambiar la contraseña:"
            )
            print(error)

            return False, (
                "No fue posible cambiar "
                "la contraseña."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CAMBIAR CONTRASEÑA PERSONAL
    # ======================================

    def cambiar_clave_personal(
        self,
        id_usuario,
        clave_actual,
        nueva_clave,
        confirmar_clave
    ):

        conexion = None
        cursor = None

        valido, mensaje = self.validar_clave(
            nueva_clave
        )

        if not valido:
            return False, mensaje

        if nueva_clave != confirmar_clave:

            return False, (
                "Las contraseñas nuevas no coinciden."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                SELECT Clave
                FROM Usuarios
                WHERE IdUsuario = ?
                  AND Estado = 1
                """,
                id_usuario
            )

            fila = cursor.fetchone()

            if fila is None:

                return False, (
                    "No se encontró el usuario activo."
                )

            clave_guardada = fila[0]

            if not Seguridad.verificar_clave(
                clave_actual,
                clave_guardada
            ):

                return False, (
                    "La contraseña actual es incorrecta."
                )

            nueva_clave_protegida = (
                Seguridad.generar_hash(
                    nueva_clave
                )
            )

            cursor.execute(
                """
                UPDATE Usuarios
                SET Clave = ?
                WHERE IdUsuario = ?
                """,
                nueva_clave_protegida,
                id_usuario
            )

            conexion.commit()

            return True, (
                "Contraseña actualizada correctamente."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al cambiar la contraseña personal:"
            )
            print(error)

            return False, (
                "No fue posible cambiar "
                "la contraseña."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # INICIAR SESIÓN
    # ======================================

    def autenticar(
        self,
        nombre_usuario,
        clave
    ):

        nombre_usuario = str(
            nombre_usuario or ""
        ).strip()

        clave = str(
            clave or ""
        )

        if not nombre_usuario or not clave:

            return (
                False,
                "Ingrese el usuario y la contraseña.",
                None
            )

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            consulta = """
                SELECT
                    U.IdUsuario,
                    U.NombreUsuario,
                    U.Clave,
                    U.IdRol,
                    R.NombreRol,
                    U.Estado
                FROM Usuarios AS U
                INNER JOIN Roles AS R
                    ON U.IdRol = R.IdRol
                WHERE UPPER(
                    LTRIM(RTRIM(U.NombreUsuario))
                ) = UPPER(
                    LTRIM(RTRIM(?))
                )
            """

            cursor.execute(
                consulta,
                nombre_usuario
            )

            fila = cursor.fetchone()

            if fila is None:

                return (
                    False,
                    "Usuario o contraseña incorrectos.",
                    None
                )

            if not bool(fila[5]):

                return (
                    False,
                    "El usuario se encuentra inactivo.",
                    None
                )

            clave_guardada = fila[2]

            if not Seguridad.verificar_clave(
                clave,
                clave_guardada
            ):

                return (
                    False,
                    "Usuario o contraseña incorrectos.",
                    None
                )

            usuario = Usuario(
                id_usuario=fila[0],
                nombre_usuario=fila[1],
                clave="",
                id_rol=fila[3],
                nombre_rol=fila[4],
                estado=bool(fila[5])
            )

            return (
                True,
                "Inicio de sesión correcto.",
                usuario
            )

        except Exception as error:

            print(
                "Error al iniciar sesión:"
            )
            print(error)

            return (
                False,
                "Ocurrió un error al iniciar sesión.",
                None
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # COMPROBAR ÚLTIMO ADMINISTRADOR
    # ======================================

    def _es_ultimo_administrador_activo(
        self,
        cursor,
        id_usuario
    ):

        cursor.execute(
            """
            SELECT
                R.NombreRol,
                U.Estado
            FROM Usuarios AS U
            INNER JOIN Roles AS R
                ON U.IdRol = R.IdRol
            WHERE U.IdUsuario = ?
            """,
            id_usuario
        )

        fila = cursor.fetchone()

        if fila is None:
            return False

        nombre_rol = str(
            fila[0]
        ).strip().lower()

        usuario_activo = bool(
            fila[1]
        )

        if (
            nombre_rol != "administrador"
            or not usuario_activo
        ):
            return False

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM Usuarios AS U
            INNER JOIN Roles AS R
                ON U.IdRol = R.IdRol
            WHERE U.Estado = 1
              AND LOWER(R.NombreRol) = 'administrador'
            """
        )

        cantidad = cursor.fetchone()[0]

        return cantidad <= 1

    # ======================================
    # CAMBIAR ESTADO
    # ======================================

    def cambiar_estado(
        self,
        id_usuario,
        nuevo_estado
    ):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            if not nuevo_estado:

                if self._es_ultimo_administrador_activo(
                    cursor,
                    id_usuario
                ):

                    return False, (
                        "No puede desactivar el último "
                        "administrador activo del sistema."
                    )

            cursor.execute(
                """
                UPDATE Usuarios
                SET Estado = ?
                WHERE IdUsuario = ?
                """,
                1 if nuevo_estado else 0,
                id_usuario
            )

            if cursor.rowcount == 0:

                conexion.rollback()

                return False, (
                    "No se encontró el usuario."
                )

            conexion.commit()

            estado_texto = (
                "activado"
                if nuevo_estado
                else "desactivado"
            )

            return True, (
                f"Usuario {estado_texto} correctamente."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al cambiar el estado "
                "del usuario:"
            )
            print(error)

            return False, (
                "No fue posible cambiar el estado "
                "del usuario."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # ACTIVAR USUARIO
    # ======================================

    def activar_usuario(self, id_usuario):

        return self.cambiar_estado(
            id_usuario,
            True
        )

    # ======================================
    # DESACTIVAR USUARIO
    # ======================================

    def desactivar_usuario(self, id_usuario):

        return self.cambiar_estado(
            id_usuario,
            False
        )

    # ======================================
    # CONTAR USUARIOS
    # ======================================

    def contar_usuarios(self):

        conexion = None
        cursor = None

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM Usuarios
                """
            )

            return int(
                cursor.fetchone()[0]
            )

        except Exception as error:

            print(
                "Error al contar usuarios:"
            )
            print(error)

            return 0

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    # ======================================
    # CREAR ADMINISTRADOR INICIAL
    # ======================================

    def crear_administrador_inicial(
        self,
        nombre_usuario,
        clave,
        confirmar_clave
    ):

        conexion = None
        cursor = None

        if self.contar_usuarios() > 0:

            return False, (
                "Ya existen usuarios registrados "
                "en el sistema."
            )

        valido, mensaje = (
            self.validar_nombre_usuario(
                nombre_usuario
            )
        )

        if not valido:
            return False, mensaje

        valido, mensaje = self.validar_clave(
            clave
        )

        if not valido:
            return False, mensaje

        if clave != confirmar_clave:

            return False, (
                "Las contraseñas no coinciden."
            )

        try:

            conexion = self._obtener_conexion()
            cursor = conexion.cursor()

            cursor.execute(
                """
                SELECT IdRol
                FROM Roles
                WHERE LOWER(NombreRol) = 'administrador'
                """
            )

            fila_rol = cursor.fetchone()

            if fila_rol is None:

                cursor.execute(
                    """
                    INSERT INTO Roles (
                        NombreRol
                    )
                    OUTPUT INSERTED.IdRol
                    VALUES ('Administrador')
                    """
                )

                id_rol = int(
                    cursor.fetchone()[0]
                )

            else:

                id_rol = int(
                    fila_rol[0]
                )

            clave_protegida = (
                Seguridad.generar_hash(
                    clave
                )
            )

            cursor.execute(
                """
                INSERT INTO Usuarios (
                    NombreUsuario,
                    Clave,
                    IdRol,
                    Estado
                )
                VALUES (?, ?, ?, 1)
                """,
                nombre_usuario.strip(),
                clave_protegida,
                id_rol
            )

            conexion.commit()

            return True, (
                "Administrador inicial creado correctamente."
            )

        except Exception as error:

            if conexion is not None:
                conexion.rollback()

            print(
                "Error al crear el administrador inicial:"
            )
            print(error)

            return False, (
                "No fue posible crear "
                "el administrador inicial."
            )

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close() 