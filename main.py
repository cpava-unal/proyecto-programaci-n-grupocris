import sys
import pandas as pd
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QPushButton,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QLineEdit,
    QTextEdit,
    QCheckBox,
)
from PyQt5.QtGui import QFont, QPixmap, QImage
from PyQt5.QtCore import Qt

import analisis


class VentanaGsales(QWidget):
    def __init__(self):
        super().__init__()
        self.inicializar_ui()

    def inicializar_ui(self):
        self.setWindowTitle("Proyecto Final Programacion")
        self.setFixedSize(950, 540)

        layout_principal = QHBoxLayout()

        # --- COLUMNA IZQUIERDA ---
        layout_izquierdo = QVBoxLayout()

        titulo_menu = QLabel("Gsales")
        titulo_menu.setFont(QFont("Arial", 14, QFont.Bold))
        titulo_menu.setAlignment(Qt.AlignCenter)
        layout_izquierdo.addWidget(titulo_menu)

        layout_izquierdo.addStretch()

        nombres_botones = [
            "Buscar",
            "Filtrar",
            "Top Juegos",
            "Estadísticas",
            "Historial",
            "Gráficos",
        ]

        self.botones = {}

        for indice, nombre in enumerate(nombres_botones):
            boton = QPushButton(nombre)
            boton.setMinimumHeight(40)
            boton.setMinimumWidth(150)
            boton.clicked.connect(lambda checked, idx=indice: self.cambiar_vista(idx))
            layout_izquierdo.addWidget(boton)
            self.botones[nombre] = boton

        layout_izquierdo.addStretch()

        # --- COLUMNA DERECHA ---
        layout_derecho = QVBoxLayout()

        self.panel_vistas = QStackedWidget()
        self.panel_vistas.addWidget(self.crear_vista_buscar())                          # Índice 0
        self.panel_vistas.addWidget(self.crear_vista_vacia("Filtrar por Condición"))     # Índice 1
        self.panel_vistas.addWidget(self.crear_vista_top())                               # Índice 2
        self.panel_vistas.addWidget(self.crear_vista_estadisticas())                     # Índice 3
        self.panel_vistas.addWidget(self.crear_vista_historial())                        # Índice 4
        self.panel_vistas.addWidget(self.crear_vista_graficos())                         # Índice 5

        layout_derecho.addWidget(self.panel_vistas)

        layout_inferior_derecho = QHBoxLayout()
        layout_inferior_derecho.addStretch()

        boton_salir = QPushButton("Salir")
        boton_salir.setMinimumHeight(40)
        boton_salir.setMinimumWidth(110)
        boton_salir.clicked.connect(self.close)

        layout_inferior_derecho.addWidget(boton_salir)
        layout_derecho.addLayout(layout_inferior_derecho)

        layout_principal.addLayout(layout_izquierdo)
        layout_principal.addLayout(layout_derecho, stretch=1)

        self.setLayout(layout_principal)

    def cambiar_vista(self, indice):
        self.panel_vistas.setCurrentIndex(indice)
        if indice == 3:
            self.label_estadisticas.setText(analisis.estadist())
        elif indice == 4:
            self.cargar_historial()
        elif indice == 5:
            self.mostrar_graficos()

    # --- VISTA BASE PARA FUNCIONES PENDIENTES ---

    def crear_vista_vacia(self, texto_titulo):
        widget = QWidget()
        layout = QVBoxLayout()

        titulo = QLabel(texto_titulo)
        titulo.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(titulo)
        layout.addStretch()

        widget.setLayout(layout)
        return widget

    # --- VISTA DE BÚSQUEDA ---

    def crear_vista_buscar(self):
        widget = QWidget()
        layout = QVBoxLayout()

        titulo = QLabel("Búsqueda en Dataset")
        titulo.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(titulo)

        fila_input = QHBoxLayout()
        self.input_buscar = QLineEdit()
        self.input_buscar.setPlaceholderText("Ingrese palabra clave (ej. Mario, Wii, Action)...")
        self.input_buscar.returnPressed.connect(self.ejecutar_busqueda)

        self.check_guardar = QCheckBox("Guardar CSV")
        btn_ejecutar = QPushButton("Buscar")
        btn_ejecutar.clicked.connect(self.ejecutar_busqueda)

        fila_input.addWidget(self.input_buscar)
        fila_input.addWidget(self.check_guardar)
        fila_input.addWidget(btn_ejecutar)
        layout.addLayout(fila_input)

        self.salida_buscar = QTextEdit()
        self.salida_buscar.setReadOnly(True)
        self.salida_buscar.setLineWrapMode(QTextEdit.NoWrap)
        self.salida_buscar.setFont(QFont("Courier New", 9))
        layout.addWidget(self.salida_buscar)

        self.label_estado_buscar = QLabel("")
        self.label_estado_buscar.setFont(QFont("Arial", 10, QFont.Bold))
        layout.addWidget(self.label_estado_buscar)

        widget.setLayout(layout)
        return widget

    def ejecutar_busqueda(self):
        tabla, resumen = analisis.buscar(self.input_buscar.text(), self.check_guardar.isChecked())
        self.salida_buscar.setPlainText(tabla)
        self.label_estado_buscar.setText(resumen)

    def crear_vista_top(self):
        widget = QWidget()
        layout = QVBoxLayout()

        titulo = QLabel("Top Juegos Más Vendidos")
        titulo.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(titulo)

        fila_input = QHBoxLayout()
        self.input_top = QLineEdit()
        self.input_top.setPlaceholderText("Ingrese cantidad del top (ej. 10, 50)...")
        self.input_top.returnPressed.connect(self.ejecutar_top)

        btn_consultar = QPushButton("Consultar")
        btn_consultar.clicked.connect(self.ejecutar_top)

        fila_input.addWidget(self.input_top)
        fila_input.addWidget(btn_consultar)
        layout.addLayout(fila_input)

        self.salida_top = QTextEdit()
        self.salida_top.setReadOnly(True)
        self.salida_top.setLineWrapMode(QTextEdit.NoWrap)
        self.salida_top.setFont(QFont("Courier New", 9))
        layout.addWidget(self.salida_top)

        widget.setLayout(layout)
        return widget

    def ejecutar_top(self):
        self.salida_top.setPlainText(analisis.topgames(self.input_top.text()))
    
    # --- VISTA DE ESTADÍSTICAS ---

    def crear_vista_estadisticas(self):
        widget = QWidget()
        layout = QVBoxLayout()

        titulo = QLabel("Estadísticas del Dataset")
        titulo.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(titulo)

        layout.addStretch()

        self.label_estadisticas = QLabel("")
        self.label_estadisticas.setFont(QFont("Arial", 10))
        layout.addWidget(self.label_estadisticas)

        layout.addStretch()

        widget.setLayout(layout)
        return widget
    # --- VISTA DE HISTORIAL CON PANDAS ---

    def crear_vista_historial(self):
        widget = QWidget()
        layout = QVBoxLayout()

        titulo = QLabel("Historial de Búsquedas")
        titulo.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(titulo)

        self.salida_historial = QTextEdit()
        self.salida_historial.setReadOnly(True)
        self.salida_historial.setFont(QFont("Courier New", 9))
        layout.addWidget(self.salida_historial)

        widget.setLayout(layout)
        return widget

    def cargar_historial(self):
        try:
            df = pd.read_csv("historial.csv")
            self.salida_historial.setPlainText(df.to_string(index=False))
        except Exception:
            self.salida_historial.setPlainText("Aún no hay registros en historial.csv.")

    def crear_vista_graficos(self):
        widget = QWidget()
        layout = QVBoxLayout()

        titulo = QLabel("Gráficos del Dataset")
        titulo.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(titulo)

        self.label_graficos = QLabel()
        self.label_graficos.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label_graficos, stretch=1)

        widget.setLayout(layout)
        return widget

    def mostrar_graficos(self):
        datos_rgba, ancho, alto = analisis.generar_graficos()
        imagen_qt = QImage(datos_rgba, ancho, alto, ancho * 4, QImage.Format_RGBA8888)
        self.label_graficos.setPixmap(QPixmap.fromImage(imagen_qt))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = VentanaGsales()
    ventana.show()
    sys.exit(app.exec_())
