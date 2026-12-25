import sys
from PyQt6 import QtCore,QtWidgets
from excepciones.gimnasio_error import GimnasioError
from vista.vista import Vista
from vista.vista_gimnasio import VistaAcceso,VistaSocio,VistaClase,VistaVenta,VistaReporte
from vista.ventanas.MainWindow import Ui_MainWindow

class VistaMenu(QtWidgets.QMainWindow,Ui_MainWindow):
    """menú principal, cada opción se abre encima"""
    def __init__(self,controlador):
        super().__init__()
        self.controlador=controlador
        self.setupUi(self)
        self._conectar(self.actAcceso,VistaAcceso)
        self._conectar(self.actSocios,VistaSocio)
        self._conectar(self.actClases,VistaClase)
        self._conectar(self.actTienda,VistaVenta)
        self._conectar(self.actReportes,VistaReporte)
        self.actSalir.triggered.connect(self.close)

    def _conectar(self,accion,pantalla):accion.triggered.connect(lambda:self.abrir(pantalla))

    def abrir(self,pantalla):
        self.pantalla=pantalla(self.controlador)
        self.pantalla.setWindowModality(QtCore.Qt.WindowModality.ApplicationModal)   #el menú queda atrás
        self.pantalla.show()
        self.pantalla._ejecutar(self.pantalla.mostrar)


class VistaPrincipal:
    def __init__(self,controlador):self.controlador=controlador

    def mostrar(self):
        aplicacion=QtWidgets.QApplication(sys.argv)
        #en modo oscuro no se leen las letras
        aplicacion.styleHints().setColorScheme(QtCore.Qt.ColorScheme.Light)
        try:self.controlador.conectar()
        except GimnasioError as e:
            QtWidgets.QMessageBox.critical(None,Vista.TITULO+" Error",str(e))
            return
        ventana=VistaMenu(self.controlador)
        ventana.show()
        aplicacion.exec()
