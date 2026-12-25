from datetime import date
from PyQt6 import QtWidgets
from excepciones.gimnasio_error import GimnasioError

class Vista(QtWidgets.QWidget):
    """base de las pantallas"""
    TITULO="::MASS GYM::"

    def __init__(self,controlador):
        super().__init__()
        self.controlador=controlador
        self.setupUi(self)
        self.btnVolver.clicked.connect(self.close)

    def mostrar(self):raise NotImplementedError

    def mostrar_mensaje(self,mensaje):QtWidgets.QMessageBox.information(self,self.TITULO+" Aviso",mensaje)
    def mostrar_error(self,error):QtWidgets.QMessageBox.warning(self,self.TITULO+" Error",str(error))

    def _conectar(self,boton,accion):boton.clicked.connect(lambda:self._ejecutar(accion))
    def _ejecutar(self,accion):
        try:accion()
        except GimnasioError as e:self.mostrar_error(e)

    def _llenar_tabla(self,tabla,filas):
        tabla.setRowCount(0)
        for numero,fila in enumerate(filas):
            tabla.insertRow(numero)
            for columna,valor in enumerate(fila):
                if valor is None:valor="-"
                if isinstance(valor,date):valor=valor.strftime("%d/%m/%Y")
                tabla.setItem(numero,columna,QtWidgets.QTableWidgetItem(str(valor)))

    def _id_elegido(self,tabla):
        """primera columna de la fila elegida"""
        if not tabla.selectedItems():raise GimnasioError("Primero elija un registro de la tabla.")
        return int(tabla.item(tabla.currentRow(),0).text())
