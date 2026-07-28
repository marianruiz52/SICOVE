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
    
    # Cerramos la conexión
    conexion.close()

except pyodbc.Error as ex:
    print("Ocurrió un error al conectar con SQL Server:")
    print(ex)