import os
from controlador.controlador_gimnasio import ControladorGimnasio

if __name__=="__main__":
    #las imágenes y el sql se buscan junto a main.py
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    ControladorGimnasio().iniciar()
