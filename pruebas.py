#pruebas de validación: compara lo esperado con lo obtenido y al final deshace todo (ROLLBACK)
import os
from datetime import date,timedelta
import psycopg
from excepciones.gimnasio_error import GimnasioError
from controlador.controlador_gimnasio import ControladorGimnasio

class Pruebas:
    ARCHIVO="docs/resultados_pruebas.md"

    def __init__(self):
        self.c=ControladorGimnasio()
        self.resultados=[]

    def probar(self,tipo,caso,esperado,accion):
        """guarda lo que devuelve la acción o el error que da"""
        try:
            with self.c.bd.transaccion():obtenido=accion()
        except GimnasioError as e:obtenido=e
        except psycopg.Error as e:obtenido=f"Error {type(e).__name__}"
        esperado,obtenido=str(esperado),str(obtenido)
        self.resultados.append((len(self.resultados)+1,tipo,caso,esperado,obtenido,"Correcto" if esperado==obtenido else "FALLA"))

    #ejecuta SQL directo para que se vea el error que da PostgreSQL
    def sql(self,texto,*datos):return self.c.bd.con.execute(texto,datos)
    def valor(self,texto,*datos):return self.sql(texto,*datos).fetchone()[0]
    def rechazar(self,caso,error,texto,*datos):
        self.probar("Restricción",caso,"Error "+error,lambda:self.sql(texto,*datos).rowcount)

    def ejecutar(self):
        self.c.conectar()
        with self.c.bd.transaccion():
            self.preparar()
            self.probar_operaciones()
            self.probar_restricciones()
            self.probar_consultas()
            raise psycopg.Rollback
        self.guardar()

    def preparar(self):
        #registros propios de la prueba, así no depende de lo que haya en la base
        nuevo=lambda cedula:self.valor("INSERT INTO socio(identificacion,nombres,apellidos) VALUES(%s,'Prueba','Prueba') RETURNING id_socio",cedula)
        self.ana,self.beto,self.caro=map(nuevo,("PRUEBA-1","PRUEBA-2","PRUEBA-3"))
        entrenador=self.valor("INSERT INTO entrenador(identificacion,nombres,apellidos) VALUES('PRUEBA-E','Prueba','Prueba') RETURNING id_entrenador")
        self.clase=self.valor("""INSERT INTO clase(id_entrenador,nombre,dia_semana,hora_inicio,hora_fin,cupo_maximo)
                                 VALUES(%s,'Prueba','Lunes','08:00','09:00',2) RETURNING id_clase""",entrenador)
        producto="INSERT INTO producto(nombre,categoria,precio_actual,stock_actual) VALUES(%s,'Bebida',2,10) RETURNING id_producto"
        self.agua,self.jugo=self.valor(producto,"Prueba agua"),self.valor(producto,"Prueba jugo")
        self.plan=self.valor("INSERT INTO plan_membresia(nombre,duracion_dias,precio_base) VALUES('Prueba 30',30,25) RETURNING id_plan")
        #Beto queda con la membresía vencida ayer
        self.sql("""INSERT INTO membresia(id_socio,id_plan,fecha_inicio,fecha_fin,estado)
                    VALUES(%s,%s,CURRENT_DATE-30,CURRENT_DATE-1,'Vencida')""",self.beto,self.plan)

    def probar_operaciones(self):
        c,hoy=self.c,self.valor("SELECT CURRENT_DATE")
        asistencias=lambda id:self.valor("SELECT COUNT(*) FROM asistencia WHERE id_socio=%s",id)
        stock=lambda:self.valor("SELECT stock_actual FROM producto WHERE id_producto=%s",self.agua)
        ventas=lambda:self.valor("SELECT COUNT(*) FROM venta")
        valida=lambda *datos:self.probar("Operación válida",*datos)
        invalida=lambda *datos:self.probar("Operación inválida",*datos)

        valida("Contratar un plan de 30 días: vence el día 30",hoy+timedelta(29),lambda:c.renovar(self.ana,self.plan,"Efectivo"))
        valida("El pago guarda el precio del plan","25.00",lambda:self.valor("SELECT monto FROM pago JOIN membresia USING(id_membresia) WHERE id_socio=%s",self.ana))
        valida("Renovar estando vigente: se suman 30 días",hoy+timedelta(59),lambda:c.renovar(self.ana,self.plan,"Tarjeta"))
        valida("Entrada de un socio vigente: se registra","1 asistencia",lambda:(c.registrar_entrada("PRUEBA-1"),f"{asistencias(self.ana)} asistencia")[1])
        invalida("Entrada de un socio vencido: no se registra","0 asistencias",lambda:(c.registrar_entrada("PRUEBA-2"),f"{asistencias(self.beto)} asistencias")[1])
        invalida("Entrada con una cédula que no existe","No existe un socio con esa cédula.",lambda:c.registrar_entrada("NO-EXISTE"))
        invalida("Inyección SQL en la cédula: se trata como texto","No existe un socio con esa cédula.",lambda:c.buscar_socio("' OR '1'='1"))
        invalida("Socio sin nombres","Llene cédula, nombres y apellidos.",lambda:c.registrar_socio("PRUEBA-9","","Prueba","",""))

        inscritos=lambda:self.valor("SELECT COUNT(*) FROM inscripcion_clase WHERE id_clase=%s",self.clase)
        valida("Inscribir en una clase con cupo","1 inscrito",lambda:(c.inscribir("PRUEBA-1",self.clase),f"{inscritos()} inscrito")[1])
        invalida("Inscribir dos veces al mismo socio","Ese registro ya existe.",lambda:c.inscribir("PRUEBA-1",self.clase))
        valida("Inscribir al segundo socio (cupo 2)","2 inscritos",lambda:(c.inscribir("PRUEBA-2",self.clase),f"{inscritos()} inscritos")[1])
        invalida("Inscribir cuando la clase está llena","La clase ya no tiene cupos.",lambda:c.inscribir("PRUEBA-3",self.clase))

        valida("Vender 3 unidades a $2","6.00",lambda:c.registrar_venta("","Efectivo",[(self.agua,3)]))
        valida("La venta descuenta el stock (10-3)",7,stock)
        antes=ventas()
        invalida("Vender 2 productos y del segundo no hay stock","No hay stock suficiente, no se guardó la venta.",
                 lambda:c.registrar_venta("","Efectivo",[(self.agua,1),(self.jugo,99)]))
        valida("ROLLBACK: la venta fallida no dejó cambios","stock 7, 0 ventas nuevas",lambda:f"stock {stock()}, {ventas()-antes} ventas nuevas")
        self.sql("UPDATE producto SET precio_actual=5 WHERE id_producto=%s",self.agua)
        valida("Al subir el precio, la venta anterior lo conserva","2.00",
               lambda:self.valor("SELECT precio_unitario FROM detalle_venta WHERE id_producto=%s",self.agua))

    def probar_restricciones(self):
        r=self.rechazar
        r("UNIQUE: cédula repetida","UniqueViolation","INSERT INTO socio(identificacion,nombres,apellidos) VALUES('PRUEBA-1','A','B')")
        r("NOT NULL: socio sin nombres","NotNullViolation","INSERT INTO socio(identificacion,apellidos) VALUES('PRUEBA-9','B')")
        r("FK: membresía de un socio inexistente","ForeignKeyViolation","INSERT INTO membresia(id_socio,id_plan,fecha_fin) VALUES(-1,%s,CURRENT_DATE)",self.plan)
        r("FK: cambiar el id de un socio con membresías","ForeignKeyViolation","UPDATE socio SET id_socio=-1 WHERE id_socio=%s",self.ana)
        r("CHECK: membresía que termina antes de empezar","CheckViolation","INSERT INTO membresia(id_socio,id_plan,fecha_fin) VALUES(%s,%s,CURRENT_DATE-1)",self.ana,self.plan)
        r("CHECK: pago negativo","CheckViolation","INSERT INTO pago(id_membresia,monto,metodo_pago) SELECT MAX(id_membresia),-5,'Efectivo' FROM membresia")
        r("CHECK: método de pago no permitido","CheckViolation","INSERT INTO venta(metodo_pago) VALUES('Cheque')")
        r("CHECK: stock negativo","CheckViolation","UPDATE producto SET stock_actual=-1 WHERE id_producto=%s",self.agua)
        r("CHECK: día de la semana inválido","CheckViolation","UPDATE clase SET dia_semana='Feriado' WHERE id_clase=%s",self.clase)
        r("PK compuesta: producto repetido en una venta","UniqueViolation","""INSERT INTO detalle_venta(id_venta,id_producto,cantidad,precio_unitario)
             SELECT id_venta,id_producto,1,2 FROM detalle_venta WHERE id_producto=%s""",self.agua)
        r("Columna calculada: escribir el subtotal a mano","GeneratedAlways","UPDATE detalle_venta SET subtotal=1 WHERE id_producto=%s",self.agua)
        r("Permisos: el usuario app no puede borrar","InsufficientPrivilege","DELETE FROM socio WHERE id_socio=%s",self.caro)

    def probar_consultas(self):
        consulta=lambda *datos:self.probar("Consulta",*datos)
        filas=lambda numero:self.c.generar_reporte(numero)[1]
        aparece=lambda numero,cedula:"Aparece" if any(map(lambda f:f[0]==cedula,filas(numero))) else "No aparece"
        #suma de la última columna en las filas que empiezan con esos datos
        total=lambda numero,*clave:sum(map(lambda f:f[-1],filter(lambda f:f[:-1]==clave,filas(numero))))
        ayer="INSERT INTO asistencia(id_socio,fecha_hora_entrada) VALUES(%s,CURRENT_DATE-1+TIME '03:15')"

        consulta("1. Socio con la membresía vencida ayer","Aparece",lambda:aparece(0,"PRUEBA-2"))
        consulta("1. Socio con la membresía vigente","No aparece",lambda:aparece(0,"PRUEBA-1"))
        self.c.renovar(self.beto,self.plan,"Efectivo")
        consulta("1. El vencido renueva: tiene otra vigente","No aparece",lambda:aparece(0,"PRUEBA-2"))
        mes=self.valor("SELECT TO_CHAR(CURRENT_DATE,'YYYY-MM')")
        consulta("2. Tres pagos de $25 del plan de prueba este mes","75.00",lambda:total(1,mes,"Prueba 30"))
        antes=total(2,3)
        for i in range(3):self.sql(ayer,self.beto)
        consulta("3. Tres entradas a las 03:15 suman en la hora 3",antes+3,lambda:total(2,3))
        consulta("4. Socio que nunca ha asistido","Aparece",lambda:aparece(3,"PRUEBA-3"))
        self.sql("INSERT INTO asistencia(id_socio,fecha_hora_entrada) VALUES(%s,CURRENT_DATE-31)",self.caro)
        consulta("4. Última entrada hace 31 días","Aparece",lambda:aparece(3,"PRUEBA-3"))
        self.sql(ayer,self.caro)
        consulta("4. Última entrada ayer","No aparece",lambda:aparece(3,"PRUEBA-3"))
        consulta("5. Unidades vendidas del producto de prueba",3,lambda:total(4,"Prueba agua"))

    def guardar(self):
        correctas=len(list(filter(lambda r:r[5]=="Correcto",self.resultados)))
        resumen=f"{correctas} de {len(self.resultados)} pruebas correctas"
        with open(self.ARCHIVO,"w",encoding="utf-8") as f:
            f.write(f"# Resultados de las pruebas\n\nEjecutadas el {date.today():%d/%m/%Y} con `python pruebas.py`: **{resumen}**.\n\n")
            f.write("| N.º | Tipo | Caso | Esperado | Obtenido | Resultado |\n|---|---|---|---|---|---|\n")
            for r in self.resultados:f.write("| "+" | ".join(map(str,r))+" |\n")
        for r in self.resultados:print(f"{r[0]:>2} {r[5]:<9}{r[2]}\n     esperado: {r[3]}\n     obtenido: {r[4]}")
        print(resumen)

if __name__=="__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    Pruebas().ejecutar()
