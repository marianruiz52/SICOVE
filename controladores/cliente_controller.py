from config.conexion import Conexion
from modelos.cliente import Cliente

class ClienteController:

    # ======================================
    # REGISTRAR CLIENTE
    # ======================================
    def guardar_cliente(self, cliente):
        try:
            conexion = Conexion().conectar()
            cursor = conexion.cursor()

            sql = """
            INSERT INTO Clientes
            (Identidad, RTN, Nombre, Direccion, Telefono, Correo)
            VALUES (?,?,?,?,?,?)
            """
            
            cursor.execute(
                sql,
                cliente.identidad,
                cliente.rtn,
                cliente.nombre,
                cliente.direccion,
                cliente.telefono,
                cliente.correo
            )

            conexion.commit()
            cursor.close()
            conexion.close()

            return True

        except Exception as error:
            print("Error al guardar cliente:", error)
            return False

    # ======================================
    # LISTAR CLIENTES
    # ======================================
    def listar_clientes(self):
        clientes = []
        try:
            conexion = Conexion().conectar()
            cursor = conexion.cursor()

            sql = """
            SELECT
                IdCliente,
                Identidad,
                RTN,
                Nombre,
                Direccion,
                Telefono,
                Correo,
                Estado
            FROM Clientes
            WHERE Estado = 1
            ORDER BY Nombre
            """

            cursor.execute(sql)
            clientes = cursor.fetchall()

            cursor.close()
            conexion.close()

        except Exception as error:
            print("Error al listar clientes:", error)

        return clientes

    # ======================================
    # OBTENER CLIENTE POR IDENTIDAD (Validaciones)
    # ======================================
    def obtener_por_identidad(self, identidad):
        cliente = None
        try:
            conexion = Conexion().conectar()
            cursor = conexion.cursor()

            sql = """
            SELECT 
                IdCliente, 
                Identidad, 
                RTN, 
                Nombre, 
                Direccion, 
                Telefono, 
                Correo, 
                Estado
            FROM Clientes 
            WHERE Identidad = ?
            """
            
            cursor.execute(sql, identidad)
            dato = cursor.fetchone()

            if dato:
                cliente = Cliente(
                    identidad=dato[1],
                    rtn=dato[2],
                    nombre=dato[3],
                    direccion=dato[4],
                    telefono=dato[5],
                    correo=dato[6],
                    estado=dato[7],
                    id_cliente=dato[0]
                )

            cursor.close()
            conexion.close()

        except Exception as error:
            print("Error buscando cliente por identidad:", error)

        return cliente

    # ======================================
    # OBTENER CLIENTE POR ID (Para la tabla / Cargar en cajas)
    # ======================================
    def obtener_cliente(self, id_cliente):
        cliente = None
        try:
            conexion = Conexion().conectar()
            cursor = conexion.cursor()

            sql = """
            SELECT
                IdCliente,
                Identidad,
                RTN,
                Nombre,
                Direccion,
                Telefono,
                Correo,
                Estado
            FROM Clientes
            WHERE IdCliente = ?
            """

            cursor.execute(sql, id_cliente)
            dato = cursor.fetchone()

            if dato:
                cliente = Cliente(
                    identidad=dato[1],
                    rtn=dato[2],
                    nombre=dato[3],
                    direccion=dato[4],
                    telefono=dato[5],
                    correo=dato[6],
                    estado=dato[7],
                    id_cliente=dato[0]
                )

            cursor.close()
            conexion.close()

        except Exception as error:
            print("Error obteniendo cliente:", error)

        return cliente

    # ======================================
    # ACTUALIZAR CLIENTE
    # ======================================
    def actualizar_cliente(self, cliente):
        try:
            conexion = Conexion().conectar()
            cursor = conexion.cursor()

            sql = """
            UPDATE Clientes
            SET
                Identidad=?,
                RTN=?,
                Nombre=?,
                Direccion=?,
                Telefono=?,
                Correo=?
            WHERE IdCliente=?
            """

            cursor.execute(
                sql,
                cliente.identidad,
                cliente.rtn,
                cliente.nombre,
                cliente.direccion,
                cliente.telefono,
                cliente.correo,
                cliente.id_cliente
            )

            conexion.commit()
            cursor.close()
            conexion.close()

            return True

        except Exception as error:
            print("Error actualizando cliente:", error)
            return False

    # ======================================
    # ELIMINAR CLIENTE (DESACTIVAR)
    # ======================================
    def eliminar_cliente(self, id_cliente):
        try:
            conexion = Conexion().conectar()
            cursor = conexion.cursor()

            sql = """
            UPDATE Clientes
            SET Estado = 0
            WHERE IdCliente = ?
            """

            cursor.execute(sql, id_cliente)
            conexion.commit()

            cursor.close()
            conexion.close()

            return True

        except Exception as error:
            print("Error eliminando cliente:", error)
            return False

    # ======================================
    # BUSCAR CLIENTES (Para la barra de búsqueda)
    # ======================================
    def buscar_cliente(self, texto):
        clientes = []
        try:
            conexion = Conexion().conectar()
            cursor = conexion.cursor()

            sql = """
            SELECT
                IdCliente,
                Identidad,
                RTN,
                Nombre,
                Direccion,
                Telefono,
                Correo,
                Estado
            FROM Clientes
            WHERE Estado = 1 AND (Nombre LIKE ? OR Identidad LIKE ?)
            ORDER BY Nombre
            """

            parametro = f"%{texto}%"
            cursor.execute(sql, parametro, parametro)
            clientes = cursor.fetchall()

            cursor.close()
            conexion.close()

        except Exception as error:
            print("Error al buscar clientes:", error)

        return clientes