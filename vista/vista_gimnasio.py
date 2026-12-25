from PyQt6 import QtGui
from vista.vista import Vista
from vista.ventanas.frmAcceso import Ui_frmAcceso
from vista.ventanas.frmSocio import Ui_frmSocio
from vista.ventanas.frmClase import Ui_frmClase
from vista.ventanas.frmVenta import Ui_frmVenta
from vista.ventanas.frmReporte import Ui_frmReporte

class VistaAcceso(Vista,Ui_frmAcceso):
    DIAS_DE_AVISO=5

    def __init__(self,controlador):
        super().__init__(controlador)
        self._conectar(self.btnRegistrar,self.registrar)
        self.txtCedula.returnPressed.connect(self.btnRegistrar.click)

    def mostrar(self):self.txtCedula.setFocus()

    def registrar(self):
        nombre,dias=self.controlador.registrar_entrada(self.txtCedula.text().strip())
        if dias<0:imagen,mensaje="vencida","Membresía vencida, no puede entrar."
        elif dias<=self.DIAS_DE_AVISO:imagen,mensaje="alerta",f"Puede entrar. Vence en {dias} días."
        else:imagen,mensaje="ok",f"Puede entrar. Le quedan {dias} días."
        self.lblImagen.setPixmap(QtGui.QPixmap(f"images/{imagen}.png"))
        self.lblMensaje.setText(f"{nombre}\n{mensaje}")
        self.txtCedula.clear()


class VistaSocio(Vista,Ui_frmSocio):
    def __init__(self,controlador):
        super().__init__(controlador)
        self._conectar(self.btnGuardar,self.guardar)
        self._conectar(self.btnRenovar,self.renovar)

    def mostrar(self):
        for id,nombre in self.controlador.listar_planes():self.cmbPlan.addItem(nombre,id)
        self.refrescar()

    def refrescar(self):self._llenar_tabla(self.tblSocios,self.controlador.listar_socios())

    def guardar(self):
        textos=(self.txtCedula,self.txtNombres,self.txtApellidos,self.txtTelefono,self.txtCorreo)
        self.controlador.registrar_socio(*map(lambda t:t.text().strip(),textos))
        for texto in textos:texto.clear()
        self.refrescar()
        self.mostrar_mensaje("Socio registrado.")

    def renovar(self):
        fin=self.controlador.renovar(self._id_elegido(self.tblSocios),self.cmbPlan.currentData(),self.cmbMetodo.currentText())
        self.refrescar()
        self.mostrar_mensaje(f"Pago registrado. Vence el {fin:%d/%m/%Y}.")


class VistaClase(Vista,Ui_frmClase):
    def __init__(self,controlador):
        super().__init__(controlador)
        self._conectar(self.btnInscribir,self.inscribir)

    def mostrar(self):
        self._llenar_tabla(self.tblClases,self.controlador.listar_clases())
        self._llenar_tabla(self.tblRutinas,self.controlador.listar_rutinas())

    def inscribir(self):
        self.controlador.inscribir(self.txtCedula.text().strip(),self._id_elegido(self.tblClases))
        self.mostrar()
        self.mostrar_mensaje("Socio inscrito en la clase.")


class VistaVenta(Vista,Ui_frmVenta):
    def __init__(self,controlador):
        super().__init__(controlador)
        self._conectar(self.btnAgregar,self.agregar)
        self._conectar(self.btnLimpiar,self.mostrar)
        self._conectar(self.btnCobrar,self.cobrar)

    def mostrar(self):
        """empieza una venta nueva"""
        self.detalle={}   #id del producto: [nombre,precio,cantidad]
        self.cmbProducto.clear()
        for id,nombre,precio,stock in self.controlador.listar_productos():
            self.cmbProducto.addItem(f"{nombre} - ${precio} (quedan {stock})",(id,nombre,precio))
        self.txtCedula.clear()
        self.mostrar_detalle()

    def mostrar_detalle(self):
        filas=[[nombre,precio,cantidad,precio*cantidad] for nombre,precio,cantidad in self.detalle.values()]
        self._llenar_tabla(self.tblDetalle,filas)
        self.lblTotal.setText(f"Total: ${sum(map(lambda f:f[3],filas)):.2f}")

    def agregar(self):
        id,nombre,precio=self.cmbProducto.currentData()
        anterior=self.detalle[id][2] if id in self.detalle else 0
        self.detalle[id]=[nombre,precio,anterior+self.spnCantidad.value()]
        self.spnCantidad.setValue(1)
        self.mostrar_detalle()

    def cobrar(self):
        detalle=[(id,datos[2]) for id,datos in self.detalle.items()]
        total=self.controlador.registrar_venta(self.txtCedula.text().strip(),self.cmbMetodo.currentText(),detalle)
        self.mostrar()
        self.mostrar_mensaje(f"Venta registrada. Total: ${total}")


class VistaReporte(Vista,Ui_frmReporte):
    def __init__(self,controlador):
        super().__init__(controlador)
        self._conectar(self.btnGenerar,self.mostrar)

    def mostrar(self):
        columnas,filas=self.controlador.generar_reporte(self.cmbReporte.currentIndex())
        self.tblReporte.setColumnCount(len(columnas))
        self.tblReporte.setHorizontalHeaderLabels(columnas)
        self._llenar_tabla(self.tblReporte,filas)
