from datetime import timedelta
from excepciones.gimnasio_error import GimnasioError
from persistencia.conexion import Conexion
from vista.vista_principal import VistaPrincipal

class ControladorGimnasio:
    def __init__(self):self.bd=Conexion()

    def iniciar(self):VistaPrincipal(self).mostrar()

    def conectar(self):
        self.bd.abrir()
        self.bd.ejecutar("UPDATE membresia SET estado='Vencida' WHERE estado='Activa' AND fecha_fin<CURRENT_DATE")

    #---- socios ----
    def buscar_socio(self,cedula):
        socio=self.bd.fila("SELECT id_socio,nombres||' '||apellidos FROM socio WHERE identificacion=%s",(cedula,))
        if not socio:raise GimnasioError("No existe un socio con esa cédula.")
        return socio

    def listar_socios(self):
        return self.bd.filas("""SELECT s.id_socio,s.identificacion,s.nombres,s.apellidos,s.telefono,MAX(m.fecha_fin),
                                CASE WHEN MAX(m.fecha_fin)>=CURRENT_DATE THEN 'Vigente' ELSE 'Vencida' END
                                FROM socio s LEFT JOIN membresia m ON m.id_socio=s.id_socio AND m.estado<>'Cancelada'
                                GROUP BY s.id_socio ORDER BY s.id_socio""")

    def registrar_socio(self,cedula,nombres,apellidos,telefono,correo):
        if not (cedula and nombres and apellidos):raise GimnasioError("Llene cédula, nombres y apellidos.")
        self.bd.ejecutar("INSERT INTO socio(identificacion,nombres,apellidos,telefono,correo) VALUES(%s,%s,%s,%s,%s)",
                         (cedula,nombres,apellidos,telefono or None,correo or None))

    def listar_planes(self):
        return self.bd.filas("SELECT id_plan,nombre||' - $'||precio_base FROM plan_membresia WHERE activo ORDER BY id_plan")

    def renovar(self,id_socio,id_plan,metodo):
        """guarda la membresía con su pago y devuelve hasta cuándo dura"""
        dias,precio=self.bd.fila("SELECT duracion_dias,precio_base FROM plan_membresia WHERE id_plan=%s",(id_plan,))
        #si todavía está vigente empieza cuando termine la anterior
        inicio=self.bd.fila("""SELECT GREATEST(CURRENT_DATE,MAX(fecha_fin)+1) FROM membresia
                               WHERE id_socio=%s AND estado<>'Cancelada'""",(id_socio,))[0]
        fin=inicio+timedelta(dias-1)
        with self.bd.transaccion():
            id=self.bd.fila("""INSERT INTO membresia(id_socio,id_plan,fecha_inicio,fecha_fin)
                               VALUES(%s,%s,%s,%s) RETURNING id_membresia""",(id_socio,id_plan,inicio,fin))[0]
            self.bd.ejecutar("INSERT INTO pago(id_membresia,monto,metodo_pago) VALUES(%s,%s,%s)",(id,precio,metodo))
        return fin

    #---- acceso ----
    def registrar_entrada(self,cedula):
        """devuelve el nombre y los días que le quedan, si está vencido no registra"""
        id,nombre=self.buscar_socio(cedula)
        dias=self.bd.fila("""SELECT MAX(fecha_fin)-CURRENT_DATE FROM membresia
                             WHERE id_socio=%s AND estado<>'Cancelada' AND fecha_inicio<=CURRENT_DATE""",(id,))[0]
        if dias is None:dias=-1
        if dias>=0:self.bd.ejecutar("INSERT INTO asistencia(id_socio) VALUES(%s)",(id,))
        return nombre,dias

    #---- clases ----
    def listar_clases(self):
        return self.bd.filas("""SELECT c.id_clase,c.nombre,c.dia_semana,c.hora_inicio,c.hora_fin,e.nombres||' '||e.apellidos,
                                COUNT(i.id_socio)||' de '||c.cupo_maximo
                                FROM clase c JOIN entrenador e ON e.id_entrenador=c.id_entrenador
                                LEFT JOIN inscripcion_clase i ON i.id_clase=c.id_clase AND i.estado='Inscrito'
                                GROUP BY c.id_clase,e.id_entrenador ORDER BY c.id_clase""")

    def listar_rutinas(self):
        return self.bd.filas("""SELECT r.nombre,COALESCE(s.nombres||' '||s.apellidos,'General'),e.nombre,
                                re.series,re.repeticiones,re.peso_sugerido
                                FROM rutina r LEFT JOIN socio s ON s.id_socio=r.id_socio
                                JOIN rutina_ejercicio re ON re.id_rutina=r.id_rutina
                                JOIN ejercicio e ON e.id_ejercicio=re.id_ejercicio ORDER BY r.id_rutina,re.orden""")

    def inscribir(self,cedula,id_clase):
        id=self.buscar_socio(cedula)[0]
        with self.bd.transaccion():
            cupo=self.bd.fila("SELECT cupo_maximo FROM clase WHERE id_clase=%s FOR UPDATE",(id_clase,))[0]
            inscritos=self.bd.fila("SELECT COUNT(*) FROM inscripcion_clase WHERE id_clase=%s AND estado='Inscrito'",(id_clase,))[0]
            if inscritos>=cupo:raise GimnasioError("La clase ya no tiene cupos.")
            self.bd.ejecutar("INSERT INTO inscripcion_clase(id_socio,id_clase) VALUES(%s,%s)",(id,id_clase))

    #---- tienda ----
    def listar_productos(self):
        return self.bd.filas("SELECT id_producto,nombre,precio_actual,stock_actual FROM producto WHERE activo ORDER BY nombre")

    def registrar_venta(self,cedula,metodo,detalle):
        """detalle es una lista de (id_producto,cantidad), devuelve el total"""
        if not detalle:raise GimnasioError("Agregue al menos un producto.")
        id_socio=self.buscar_socio(cedula)[0] if cedula else None
        with self.bd.transaccion():
            id=self.bd.fila("INSERT INTO venta(id_socio,metodo_pago) VALUES(%s,%s) RETURNING id_venta",(id_socio,metodo))[0]
            for id_producto,cantidad in detalle:
                precio=self.bd.fila("""UPDATE producto SET stock_actual=stock_actual-%s
                                       WHERE id_producto=%s AND stock_actual>=%s RETURNING precio_actual""",(cantidad,id_producto,cantidad))
                if not precio:raise GimnasioError("No hay stock suficiente, no se guardó la venta.")
                self.bd.ejecutar("INSERT INTO detalle_venta(id_venta,id_producto,cantidad,precio_unitario) VALUES(%s,%s,%s,%s)",
                                 (id,id_producto,cantidad,precio[0]))
            return self.bd.fila("""UPDATE venta SET total=(SELECT SUM(subtotal) FROM detalle_venta WHERE id_venta=%s)
                                   WHERE id_venta=%s RETURNING total""",(id,id))[0]

    #---- reportes ----
    def generar_reporte(self,numero):
        """ejecuta una de las 5 consultas de sql/3_consultas.sql, devuelve columnas y filas"""
        with open("sql/3_consultas.sql",encoding="utf-8") as f:consultas=f.read().split(";")
        resultado=self.bd.ejecutar(consultas[numero])
        return [c.name for c in resultado.description],resultado.fetchall()
