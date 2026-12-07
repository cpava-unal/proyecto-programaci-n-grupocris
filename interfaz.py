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
    QFileDialog,
    QMessageBox,
    QComboBox,
)
from PyQt5.QtGui import QFont, QPixmap, QImage
from PyQt5.QtCore import Qt

import analisis
from archivos import exportar_csv_interfaz


class VentanaGsales(QWidget):
    def __init__(self):
        super().__init__()
        self.inicializar_ui()
        # Variable que almacena los últimos resultados consultados en la interfaz
        self.resultados_actuales = []

    def obtener_filas_desde_vista_actual(self):
        """
        Extrae las filas visibles en la pestaña activa (Buscar, Top Juegos o Historial)
        y las convierte en una lista de filas para enviarlas a exportar_csv_interfaz.
        """
        indice = self.panel_vistas.currentIndex()
        texto_tabla = ""

        # Detectar qué pestaña está viendo el usuario en este momento
        if indice == 0:
         texto_tabla = self.salida_buscar.toPlainText().strip()
        elif indice == 1:
         texto_tabla = self.salida_filtrar.toPlainText().strip()
        elif indice == 2:
         texto_tabla = self.salida_top.toPlainText().strip()
        elif indice == 4:
         texto_tabla = self.salida_historial.toPlainText().strip() 
        

        if not texto_tabla:
            return []

        filas = []
        for linea in texto_tabla.splitlines():
            linea_limpia = linea.strip()
            # Ignorar líneas separadoras decorativas
            if not linea_limpia or set(linea_limpia) <= {"-", "=", "+"}:
                continue
            # Separar columnas si vienen divididas por '|' o por espacios múltiples
            if "|" in linea_limpia:
                columnas = [col.strip() for col in linea_limpia.split("|") if col.strip()]
            else:
                columnas = [col.strip() for col in linea_limpia.split("  ") if col.strip()]
            if columnas:
                filas.append(columnas)

        # Omitir la fila de encabezados si ya viene en el texto, porque exportar_csv_interfaz
        # ya escribe setdatos[0] automaticamente como primera fila del csv
        if len(filas) > 1 and filas[0][0].lower() in ("name", "nombre", "rank"):
            filas = filas[1:]

        return filas

    def accion_exportar_csv(self):
        """
        Abre el explorador de archivos para elegir dónde guardar el CSV
        y llama a la función de archivos.py sin mezclar lógica en la interfaz.
        """
        self.resultados_actuales = self.obtener_filas_desde_vista_actual()
        if not self.resultados_actuales:
            QMessageBox.warning(
                self,
                "Sin datos para exportar",
                "Primero realiza una búsqueda o filtro para tener resultados que exportar."
            )
            return

        ruta_destino, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar resultados como CSV",
            "resultados_gsales.csv",
            "Archivos CSV (*.csv)"
        )

        if ruta_destino:
            exito, mensaje = exportar_csv_interfaz(self.resultados_actuales, ruta_destino)
            if exito:
                QMessageBox.information(self, "Exportación exitosa", mensaje)
            else:
                QMessageBox.critical(self, "Error al exportar", mensaje)

    def accion_salir(self):
        """
        Solicita confirmación antes de cerrar la aplicación PyQt5.
        """
        respuesta = QMessageBox.question(
            self,
            "Confirmar salida",
            "¿Estás seguro de que deseas salir de DataLab Hub?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if respuesta == QMessageBox.Yes:
            self.close()

    def inicializar_ui(self):
        self.setWindowTitle("GSales")
        self.setFixedSize(950, 540)

        layout_principal = QHBoxLayout()

        # --- COLUMNA IZQUIERDA ---
        layout_izquierdo = QVBoxLayout()

        titulo_menu = QLabel("Analisis del dataset")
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
        '''
        Se dividieron los botones en dos columnas, la primera con los botones de las funciones en el lado izquierdo de la ventana, en el centro y debajo del titulo.
        La segunda esta en la aprte inferiror derecha, donde esta el boton de salida del programa y el de exportar a csv los resultados
        
        '''
        # --- COLUMNA IZQUIERDA ---
        layout_derecho = QVBoxLayout()

        self.panel_vistas = QStackedWidget()
        self.panel_vistas.addWidget(self.crear_vista_buscar())                          # Indice 0
        self.panel_vistas.addWidget(self.crear_vista_filtrar())                         # Indice 1
        self.panel_vistas.addWidget(self.crear_vista_top())                             # Indice 2
        self.panel_vistas.addWidget(self.crear_vista_estadisticas())                    # Indice 3
        self.panel_vistas.addWidget(self.crear_vista_historial())                       # Indice 4
        self.panel_vistas.addWidget(self.crear_vista_graficos())                        # Indice 5

        layout_derecho.addWidget(self.panel_vistas)

        layout_inferior_derecho = QHBoxLayout()
        layout_inferior_derecho.addStretch()
        
        # --- COLUMNA DERECHA ---
        #Botón para exportar resultados a CSV 
        self.btn_exportar_csv = QPushButton("Exportar resultados a CSV")
        self.btn_exportar_csv.setMinimumHeight(40)
        self.btn_exportar_csv.setMinimumWidth(180)
        self.btn_exportar_csv.clicked.connect(self.accion_exportar_csv)

        #Botón de salida con confirmación (Aporte individual)
        self.btn_salir = QPushButton("Salir")
        self.btn_salir.setMinimumHeight(40)
        self.btn_salir.setMinimumWidth(110)
        self.btn_salir.clicked.connect(self.accion_salir)

        layout_inferior_derecho.addWidget(self.btn_exportar_csv)
        layout_inferior_derecho.addWidget(self.btn_salir)
        layout_derecho.addLayout(layout_inferior_derecho)

        layout_principal.addLayout(layout_izquierdo)
        layout_principal.addLayout(layout_derecho, stretch=1)

        self.setLayout(layout_principal)
    '''
    Esta funcion cambia el panel de la derechad e losb otones a su respectiva opcion
    '''
    def cambiar_vista(self, indice):
        self.panel_vistas.setCurrentIndex(indice)
        if indice == 3:
            self.label_estadisticas.setText(analisis.estadist())
        elif indice == 4:
            self.cargar_historial()
        elif indice == 5:
            self.mostrar_graficos()
    '''
    a continuacion se definen como cada funcion se interpreta y se muestra en la interfaz, las opciones que ocupan input del usuario tienen otra opcion 
    que refresca el panel con la nueva informacion

    las que ponene el panel empiezan con crear y las que lo actualizan con ejecutar
    '''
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

        
        btn_ejecutar = QPushButton("Buscar")
        btn_ejecutar.clicked.connect(self.ejecutar_busqueda)

        fila_input.addWidget(self.input_buscar)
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
        tabla, resumen = analisis.buscar(self.input_buscar.text())
        self.salida_buscar.setPlainText(tabla)
        self.label_estado_buscar.setText(resumen)

    #VISTA DE FILTRAR POR CONDICIÓN 
    def crear_vista_filtrar(self):
        widget = QWidget()
        layout = QVBoxLayout()

        titulo = QLabel("Filtrar por Condición Numérica")
        titulo.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(titulo)

        fila_controles = QHBoxLayout()

        self.combo_columna_filtrar = QComboBox()
        self.combo_columna_filtrar.addItem("Ventas Totales en millones (Total_Shipped)", 7)
        self.combo_columna_filtrar.addItem("Calificación de la Crítica (Critic_Score)", 5)
        self.combo_columna_filtrar.addItem("Calificación de Usuarios (User_Score)", 6)
        self.combo_columna_filtrar.addItem("Año de Lanzamiento (Year)", 8)

        self.input_limite_filtrar = QLineEdit()
        self.input_limite_filtrar.setPlaceholderText("Valor límite (ej. 20.0, 8.5, 2010)...")
        self.input_limite_filtrar.returnPressed.connect(self.ejecutar_filtro)

        btn_filtrar = QPushButton("Filtrar")
        btn_filtrar.clicked.connect(self.ejecutar_filtro)

        fila_controles.addWidget(self.combo_columna_filtrar)
        fila_controles.addWidget(self.input_limite_filtrar)
        fila_controles.addWidget(btn_filtrar)
        layout.addLayout(fila_controles)

        self.salida_filtrar = QTextEdit()
        self.salida_filtrar.setReadOnly(True)
        self.salida_filtrar.setLineWrapMode(QTextEdit.NoWrap)
        self.salida_filtrar.setFont(QFont("Courier New", 9))
        layout.addWidget(self.salida_filtrar)

        self.label_estado_filtrar = QLabel("")
        self.label_estado_filtrar.setFont(QFont("Arial", 10, QFont.Bold))
        layout.addWidget(self.label_estado_filtrar)

        widget.setLayout(layout)
        return widget

    def ejecutar_filtro(self):
        indice_col = self.combo_columna_filtrar.currentData()
        texto_limite = self.input_limite_filtrar.text()
        tabla, resumen = analisis.filtrar_interfaz(indice_col, texto_limite)
        self.salida_filtrar.setPlainText(tabla)
        self.label_estado_filtrar.setText(resumen)        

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

        self.salida_historial = QTextEdit()
        self.salida_historial.setReadOnly(True)
        self.salida_historial.setFont(QFont("Courier New", 9))
        layout.addWidget(self.salida_historial)

        fila_inferior = QHBoxLayout()
        fila_inferior.addStretch()

        boton_json = QPushButton("Generar JSON")
        boton_json.setMinimumHeight(35)
        boton_json.setMinimumWidth(130)
        boton_json.clicked.connect(self.ejecutar_resumen_json)

        fila_inferior.addWidget(boton_json)
        layout.addLayout(fila_inferior)
        
        widget.setLayout(layout)
        return widget

    def cargar_historial(self):
        try:
            df = pd.read_csv("historial.csv")
            self.salida_historial.setPlainText(df.to_string(index=False))
        except Exception:
            self.salida_historial.setPlainText("Aún no hay registros en historial.csv.")

    def ejecutar_resumen_json(self):
        resultado = archivos.generar_resumen_json(archivos.setdatos)
        if resultado is not None:
            QMessageBox.information(
                self,
                "Resumen JSON",
                "El archivo 'resumen.json' se generó correctamente.",
            )
        else:
            QMessageBox.warning(
                self,
                "Resumen JSON",
                "No se pudo generar el archivo porque el dataset está vacío.",
            )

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
