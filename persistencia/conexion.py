import os
import psycopg
from excepciones.gimnasio_error import GimnasioError

class Conexion:
    BASE="mass_gym"

    def abrir(self):
        #usa las variables de entorno PGUSER y PGPASSWORD, si no existen entra con el usuario app
        try:
            self.con=psycopg.connect(host="localhost",port=5432,dbname=self.BASE,user=os.environ.get("PGUSER","app"),
                                     password=os.environ.get("PGPASSWORD","secreto"),autocommit=True,connect_timeout=5)
        except psycopg.Error as e:raise GimnasioError(f"No se pudo abrir la base de datos.\n{e}")

    def ejecutar(self,sql,datos=None):
        try:return self.con.execute(sql,datos)
        except psycopg.errors.UniqueViolation:raise GimnasioError("Ese registro ya existe.")
        except psycopg.Error as e:raise GimnasioError(str(e))

    def filas(self,sql,datos=None):return self.ejecutar(sql,datos).fetchall()
    def fila(self,sql,datos=None):return self.ejecutar(sql,datos).fetchone()

    #BEGIN al entrar, COMMIT al salir y ROLLBACK si hay un error
    def transaccion(self):return self.con.transaction()
