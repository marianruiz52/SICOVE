import pyodbc


class Conexion:


    def conectar(self):

        try:

            servidor = r'DESKTOP-US9C69J'
            base_datos = 'SICOVE_BD'


            conexion = pyodbc.connect(

                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={servidor};"
                f"DATABASE={base_datos};"
                f"Trusted_Connection=yes;"
                f"Encrypt=yes;"
                f"TrustServerCertificate=yes;"
                f"MARS_Connection=no;"
                f"Connection Timeout=30;"

            )


            return conexion



        except pyodbc.Error as error:

            print("Error al conectar con SQL Server:")
            print(error)

            return None