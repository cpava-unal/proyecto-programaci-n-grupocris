import sys
from PyQt5.QtWidgets import QApplication
from interfaz import VentanaGsales


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = VentanaGsales()
    ventana.show()
    sys.exit(app.exec_())
