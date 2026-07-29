import pyodbc

servidor = r'MARIAN\SQLEXPRESS'
base_datos = 'SICOVE_BD'

try:
    conexion = pyodbc.connect(
        f"DRIVER={{SQL Server}};"
        f"SERVER={servidor};"
        f"DATABASE={base_datos};"
        f"Trusted_Connection=yes;"
        f"TrustServerCertificate=yes;"
    )
    print("¡Conexión exitosa a la base de datos de Marian!")

    cursor = conexion.cursor()  # el cursor ejecuta las consultas y trae los resultados

    cursor.execute("SELECT id_producto, codigo, nombre, precio_venta, existencia_actual FROM productos")

    for fila in cursor.fetchall():  # fetchall trae todas las filas en una lista
        print(fila[0], fila[1], fila[2], fila[3], fila[4])  # cada valor se accede por posición

    cursor.close()
    conexion.close()  # Cerramos la conexión

except pyodbc.Error as ex:
    print("Ocurrió un error al conectar con SQL Server:")
    print(ex)
