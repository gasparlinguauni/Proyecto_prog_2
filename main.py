import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import QFile, QIODevice, Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHeaderView,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)


def Limpiador(Archivo):
    #Filtra el archivo para solo tomar mediciones válidas y lo retorna.#
    Archivo = Archivo[Archivo["potencia_dbm"] != -900]
    Archivo = Archivo[Archivo["potencia_dbm"] <= 0]
    Archivo = Archivo[Archivo["potencia_dbm"] != -999]
    Archivo = Archivo[Archivo["potencia_dbm"] < 0]
    Archivo = Archivo[Archivo["estado_sensor"] == "OK"]
    return Archivo


def Mediciones(Archivo, Canal):
    #Filtra el archivo por el canal del usuario y devuelve una lista con sus mediciones.#
    Mediciones_Grafica = Archivo[Archivo["canal"] == Canal]["potencia_dbm"].tolist()
    return Mediciones_Grafica


def Umbral(Archivo, Umbral, Canal):
    #Calcula la ocupación porcentual por canal y los conteos para el canal elegido.#
    Archivo_filtado = Limpiador(Archivo)
    Archivo_Filtado_Umbral = Archivo_filtado[Archivo_filtado["potencia_dbm"] > Umbral]

    Ocupacion = (
        Archivo_Filtado_Umbral.groupby("canal").size()
        / Archivo_filtado.groupby("canal").size()
    ) * 100

    return (
        Ocupacion,
        len(Archivo_filtado[Archivo_filtado["canal"] == Canal]),
        len(Archivo_Filtado_Umbral[Archivo_Filtado_Umbral["canal"] == Canal]),
    )


def Promedio(Archivo, Canal, Cantidad):
    #Calcula el promedio de potencia por hora según 'Cantidad' de mediciones.#
    if Cantidad < 1:
        Cantidad = 1

    Archivo = Archivo.copy()
    Archivo["timestamp"] = pd.to_datetime(Archivo["timestamp"], errors="coerce")

    Mediciones_estacion = Archivo[Archivo["canal"] == Canal].copy()
    if Mediciones_estacion.empty:
        return []

    Mediciones_estacion["hora"] = Mediciones_estacion["timestamp"].dt.floor("h")
    Mediciones_estacion["potencia_w"] = 10 ** ((Mediciones_estacion["potencia_dbm"] - 30) / 10)

    Promedio_serie = (
        Mediciones_estacion
        .groupby("hora")
        .head(Cantidad)
        .groupby("hora")["potencia_dbm"]
        .mean()
    )

    Mediciones_estacion["potencia_w"] = 10 * np.log10(Mediciones_estacion["potencia_w"]) + 30
    return Promedio_serie.tolist()


def Errores(Archivo, Canal):
    #Filtra mediciones inválidas en todo el archivo y cuenta errores del canal.#
    Archivo_Canal_usuario = Archivo[Archivo["canal"] == Canal]

    Archivo_Mediciones_Error = Archivo[Archivo["potencia_dbm"] == -999]
    Archivo_Potencia_Invalidas = Archivo[Archivo["potencia_dbm"] >= 0]
    Archivo_Estado_Desactivado = Archivo[Archivo["estado_sensor"] != "OK"]

    Errores_Canal_usuario = (
        (Archivo_Canal_usuario["potencia_dbm"] == -999)
        | (Archivo_Canal_usuario["potencia_dbm"] >= 0)
        | (Archivo_Canal_usuario["estado_sensor"].astype(str).str.strip().str.upper() != "OK")
    )

    Total_Errores_Usuario = int(Errores_Canal_usuario.sum())
    return (
        Archivo_Mediciones_Error,
        Archivo_Potencia_Invalidas,
        Archivo_Estado_Desactivado,
        Total_Errores_Usuario,
    )


def Estados(Archivo, Canal, umbral_dbm):
    #Determina el estado operativo y de ocupación para un canal.#
    df_canal_raw = Archivo[Archivo["canal"] == Canal]
    cantidad_de_mediciones_totales = len(df_canal_raw)
    cantidad_de_mediciones_limpias = len(Limpiador(df_canal_raw))

    if cantidad_de_mediciones_totales > 0:
        if ((cantidad_de_mediciones_totales - cantidad_de_mediciones_limpias) / cantidad_de_mediciones_totales) > 0.10:
            print("Reportes Faltantes")

    Ocupacion_de_estaciones = Umbral(Archivo, umbral_dbm, Canal)[0]
    ocupacion_canal = float(Ocupacion_de_estaciones.get(Canal, 0.0))

    if ocupacion_canal > 50:
        return "Ocupacion Persistente"

    Mediciones_Canal = df_canal_raw.copy()
    Mediciones_Canal["hora"] = pd.to_datetime(Mediciones_Canal["timestamp"], errors="coerce").dt.hour

    Cantidad_Mediciones_Dia = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 6) & (Mediciones_Canal["hora"] < 18)
    ]
    Cantidad_Mediciones_Noche = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 18) | (Mediciones_Canal["hora"] < 6)
    ]

    if len(Cantidad_Mediciones_Dia) > len(Cantidad_Mediciones_Noche):
        return "Actividad Horaria"
    return "actividad Nocturna"


def Estados_Todos(Archivo, Umbral_Usuario):
    #Devuelve la lista de estados para todos los canales del archivo.#
    Lista_Estados = []
    Canales = Archivo["canal"].dropna().unique()

    for Canal in Canales:
        Estado_Canal = Estados(Archivo, Canal, Umbral_Usuario)
        Lista_Estados.append(Estado_Canal)

    return Lista_Estados

# CLASE PARA INTEGRAR GRÁFICOS DE MATPLOTLIB EN PYside6
class CanvasGrafico(FigureCanvasQTAgg):
    #Se recibe el ancho, alto y la resolucion del grafico  
    def __init__(self, width=4.6, height=1.6, dpi=100):
        #Se crea la figura Matplotlib con las dimensiones y resolucines especificas
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        #Se agerega un sistema de ejes a la figura
        # el argumento 111, indica una fila,una columna y una posicion 
        self.ax = self.fig.add_subplot(111)
        # Se inicializa FigureCanvas para integrar la figura
        super().__init__(self.fig)
        # Se ajustan automáticamente los márgenes y espacios
        # para evitar que los elementos del gráfico se superpongan.
        self.fig.tight_layout()

# VENTANA PRINCIPAL 
class VentanaPrincipal:
    #Constructor:Muestra la ventana y prepara los componentes 
    def __init__(self, ui_path: str):
        #Carga la interfaz grafica
        self.window = self._cargar_ui(ui_path)
        #Almacena los datos del archiivo Espectro.CSV
        self.df: pd.DataFrame | None = None
        #Se crean los graficos de potencia y ocupacion
        self.canvas_potencia = CanvasGrafico(width=4.6, height=1.6, dpi=100)
        self.canvas_ocupacion = CanvasGrafico(width=4.6, height=1.6, dpi=100)
        #Coloca los graficos dentro de la interfaz layaout
        self.window.verticalLayout.addWidget(self.canvas_potencia)
        self.window.verticalLayout_2.addWidget(self.canvas_ocupacion)
        #Configuracion de controles y cambios
        self._configurar_controles()
        self._conectar_senales()
    # CARGA DE LA INTERFAZ GRÁFICA
    def _cargar_ui(self, ui_path: str):
        #Se crea el cargador de archvio
        loader = QUiLoader()
        #Se obtine el archivo 
        ui_file = QFile(ui_path)
        #Se intenta abrir el archivo en modo lectura,si esta correcto se abre,
        #si no, mandara un mensaje. 
        if not ui_file.open(QIODevice.OpenModeFlag.ReadOnly):
            raise FileNotFoundError(f"No se pudo abrir {ui_path}")
        win = loader.load(ui_file)
        ui_file.close()
        if win is None:
            raise RuntimeError("No se pudo cargar Grafico.ui")
        return win
     # CONFIGURACIÓN INICIAL DE LOS CONTROLES
    def _configurar_controles(self):
        #Coloca el titulo de la ventana 
        self.window.setWindowTitle("Monitor de Ocupación del Espectro Radioeléctrico")
        #Configura el umbral de potencia
        #permitiendo de un rango de -200 a 0 dBm, sin incluirlo  
        self.window.doubleSpinBox.setRange(-999.0,0)
        #Se establece una cifra decimal 
        self.window.doubleSpinBox.setDecimals(1)
        #El valor inicial del umbral
        self.window.doubleSpinBox.setValue(-85.0)

        # Configuración de la ventana utilizada para calcular promedios.
        self.window.spinBox.setRange(1, 10000)
        #Valor incial de la ventana promedio 
        self.window.spinBox.setValue(5)
        #Se configura la tabla donde mostrara los resultados 
        self._configurar_frame_4()
        #Verifica si existe el archivo
        ruta_default = Path("espectro.csv")
        if ruta_default.exists():
            self.window.lineEdit.setText(str(ruta_default.resolve()))
            self._cargar_csv(str(ruta_default.resolve()), mostrar_error=False)

        self._aplicar_estilos_lectura()
    # CONFIGURACIÓN DE LA TABLA
    def _configurar_frame_4(self):
        # Se comprueba si el contenedor ya tiene un diseño establecido
        if self.window.frame_4.layout() is None:
            #Se crea el diseño vertical para colocar la tabla 
            layout_f4 = QVBoxLayout(self.window.frame_4)
            #Los margenes de la tabla 
            layout_f4.setContentsMargins(6, 6, 6, 6)
            #Se establace la separacion de los elementos
            layout_f4.setSpacing(0)
        else:
            #Si ya existe el diseño se reutiliza
            layout_f4 = self.window.frame_4.layout()
        #Se crea la tabla donde mostrara los resultados de cada canal
        self.tabla_estados = QTableWidget(self.window.frame_4)
        #Se establecen las cuatro columnas
        self.tabla_estados.setColumnCount(4)
        # Se les coloca los nombres
        self.tabla_estados.setHorizontalHeaderLabels(
            ["Canal", "Ocupación", "Errores", "Estado"]
        )
        self.tabla_estados.verticalHeader().setVisible(False)
        #Se impide que el usuario cambie los datos de la tabla
        self.tabla_estados.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        #Al tocar una celda, seleciona toda una fila
        self.tabla_estados.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        #Colores para la mejor visualizacion
        self.tabla_estados.setAlternatingRowColors(True)
        #Obtiene el encabezado horizontal de la tabla
        header = self.tabla_estados.horizontalHeader()
        #Las columnas se ajustan a los datos
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        #Toda la parte visual de la tabla
        self.tabla_estados.setStyleSheet("""
            
            QTableWidget {
                background-color: #ffffff;
                alternate-background-color: #f8fafc;
                color: #000000;
                border: none;
                gridline-color: #cbd5e1;
                font-family: "Noto Sans";
                font-size: 9pt;
            }
            QTableWidget::item {
                color: #000000;
                padding: 2px 4px;
            }
            QTableWidget::item:selected {
                background-color: #a855f7;
                color: #ffffff;
            }
            QHeaderView::section {
                background-color: #0284c7;
                color: #ffffff;
                font-family: "Noto Sans";
                font-size: 9pt;
                font-weight: bold;
                border: none;
                padding: 3px 4px;
            }
        """)

        layout_f4.addWidget(self.tabla_estados)
     # APLICACIÓN DE ESTILOS VISUALES
    # APLICACIÓN DE ESTILOS VISUALES
    def _aplicar_estilos_lectura(self):
        #El selector de canales
        # El selector de canales
        combo = self.window.comboBox
        #Lo estetico 

        # Estética del selector
        combo.setStyleSheet("""
            QComboBox {
                background-color: #ffffff;
                color: #000000;
                border: 2px solid #0284c7;
                border-radius: 4px;
                padding: 2px 6px;
                font-family: "Noto Sans";
                font-size: 11pt;
                font-weight: 600;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #000000;
                selection-background-color: #a855f7;
                selection-color: #ffffff;
            }
        """)
        #Se obtiene la paleta de colores del selector

        # Se obtiene la paleta de colores del selector
        pal = combo.palette()
        pal.setColor(QPalette.ColorRole.Text, QColor(Qt.GlobalColor.black))
        pal.setColor(QPalette.ColorRole.WindowText, QColor(Qt.GlobalColor.black))
        pal.setColor(QPalette.ColorRole.ButtonText, QColor(Qt.GlobalColor.black))
        #Se coloca fondo blanco 
        pal.setColor(QPalette.ColorRole.Base, QColor(Qt.GlobalColor.white))
        pal.setColor(QPalette.ColorRole.Button, QColor(Qt.GlobalColor.white))
        #Se aplica la paleta de colores 

        # Se aplica la paleta
        combo.setPalette(pal)
        # Se obtiene la vista desplegable del selector.

        # Se obtiene la vista desplegable del selector
        vista = combo.view()
        #Se configura los colores 

        # Se obtiene la paleta de colores de la lista desplegable
        v_pal = vista.palette()

        # Se configuran los colores
        v_pal.setColor(QPalette.ColorRole.Text, QColor(Qt.GlobalColor.black))
        v_pal.setColor(QPalette.ColorRole.Base, QColor(Qt.GlobalColor.white))

        # Se aplica la paleta
        vista.setPalette(v_pal)
        #Se personaliza el estilo

        # Se personaliza el estilo de la etiqueta
        self.window.label_17.setStyleSheet("""
            QLabel {
                background-color: transparent;
                border: none;
                color: #000000;
                font-family: "Noto Sans";
                font-size: 10pt;
                font-weight: 600;
            }
        """)
    # CONEXIÓN DE EVENTOS Y BOTONES
    def _conectar_senales(self):
        #Conecta con el boton de busqueda con la seleccion del archivo CSv
        self.window.pushButton_2.clicked.connect(self.buscar_csv)
        self.window.pushButton.clicked.connect(self.ejecutar_analisis)
        #Actualiza los graficos, cuando cambia el canal que se selecciono 
        self.window.comboBox.currentTextChanged.connect(self.actualizar_grafico)
    # SELECCIÓN DEL ARCHIVO CSV
    def buscar_csv(self):
        # Abre el explorador de archivos para seleccionar un CSV
        archivo, _ = QFileDialog.getOpenFileName(
            self.window,
            "Seleccionar archivo CSV",
            "",
            "Archivos CSV (*.csv);;Todos los archivos (*)",
        )
        #Si se abre, se procesa su ubicacion 
        if archivo:
            #Se muestra la ruta
            self.window.lineEdit.setText(archivo)
            #Carga el archivo 
            self._cargar_csv(archivo, mostrar_error=True)
    # LECTURA Y PROCESAMIENTO INICIAL DEL CSV

    # LECTURA Y PROCESAMIENTO INICIAL DEL CSV   
    def _cargar_csv(self, ruta: str, mostrar_error: bool = True) -> bool:
        
        # Se verifica que se haya indicado una ruta
        if not ruta:
            if mostrar_error:
                QMessageBox.warning(self.window, "Archivo", "Ingresá o seleccioná un archivo CSV.")
            return False

        try:
            ## Pandas lee el archivo CSV y almacena sus datos en un DataFrame
            df = pd.read_csv(ruta)
        except Exception as exc:
            if mostrar_error:
                #Si ocurre un error, lo anuncia
                QMessageBox.critical(self.window, "Error al leer CSV", str(exc))
            return False

        #Se guardan los datos
        self.df = df
        # Se obtienen los canales disponibles
        # Se eliminan valores nulos, se convierten a texto
        # y se eliminan los canales repetidos
        canales = sorted(self.df["canal"].dropna().astype(str).unique().tolist())

        #Se guarda el canal que estaba seleccionado anteriormente
        canal_previo = self.window.comboBox.currentText()
        #Se bloquea las señales del selector temporalmente 
        self.window.comboBox.blockSignals(True)
        #Se eliminan los canales anteriores, limpiando
        self.window.comboBox.clear()
        #Añade nuevos canales
        self.window.comboBox.addItems(canales)
        if "C04" in canales:
            #Aca se coloca como ejemplo en canal 4
            #se seleciona y se ve, si esta disponible
            self.window.comboBox.setCurrentText("C04")
            #En caso de no estar disponible, se conserva el canal anterior
        elif canal_previo in canales:
            self.window.comboBox.setCurrentText(canal_previo)
            #Se habilitan las señales
        self.window.comboBox.blockSignals(False)

        # Se actualiza la cantidad de canales, que ahora mostrara en la pantalla
        self.window.lbl_catidad_canales_grafica.setText(str(len(canales)))
        return True

    # EJECUCIÓN DEL ANÁLISIS
    def ejecutar_analisis(self):
        ruta = self.window.lineEdit.text().strip()
        if not self._cargar_csv(ruta, mostrar_error=True):
            return
        self.actualizar_grafico()

    def actualizar_grafico(self):
        if self.df is None or self.df.empty:
            return

        Canal_Usuario = self.window.comboBox.currentText().strip()
        if not Canal_Usuario:
            return

        Ventana_Usuario = int(self.window.spinBox.value())
        Umbral_Usuario = float(self.window.doubleSpinBox.value())

        Archivo_Limpio = Limpiador(self.df)
        Mediciones_Graficas = Mediciones(Archivo_Limpio, Canal_Usuario)
        Promedio_Grafica = Promedio(Archivo_Limpio, Canal_Usuario, Ventana_Usuario)
        Ocupacion_por_canal, Mediciones_totales, Mediciones_Umbral = Umbral(
            self.df, Umbral_Usuario, Canal_Usuario
        )
        _, _, _, Total_Errores_Usuario = Errores(self.df, Canal_Usuario)
        estado_canal = Estados(self.df, Canal_Usuario, Umbral_Usuario)
        Lista = Estados_Todos(self.df, Umbral_Usuario)

        ocupacion_valor = float(Ocupacion_por_canal.get(Canal_Usuario, 0.0))
        canales_totales = int(self.df["canal"].dropna().nunique())

        self.window.lbl_catidad_canales_grafica.setText(str(canales_totales))
        self.window.lbl_promedio_grafica.setText(f"{ocupacion_valor:.1f} %")
        self.window.lbl_fallos_cantidad_grafica.setText(str(Total_Errores_Usuario))

        self.window.label_17.setText(
            f"Canal: {Canal_Usuario} | {ocupacion_valor:.1f}%\n"
            f"Muestras > {Umbral_Usuario:.1f}: {Mediciones_Umbral}/{Mediciones_totales}\n"
            f"Errores: {Total_Errores_Usuario} | {estado_canal}"
        )

        canales_unicos = self.df["canal"].dropna().astype(str).unique().tolist()
        self.tabla_estados.setRowCount(len(canales_unicos))

        fila_canal_activo = -1
        for fila, canal_item in enumerate(canales_unicos):
            ocup_val = float(Ocupacion_por_canal.get(canal_item, 0.0))
            _, _, _, err_val = Errores(self.df, canal_item)
            estado_val = Lista[fila] if fila < len(Lista) else Estados(self.df, canal_item, Umbral_Usuario)

            item_canal = QTableWidgetItem(canal_item)
            item_ocup = QTableWidgetItem(f"{ocup_val:.1f}%")
            item_err = QTableWidgetItem(str(err_val))
            item_estado = QTableWidgetItem(estado_val)

            item_canal.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_ocup.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            item_err.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_estado.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

            self.tabla_estados.setItem(fila, 0, item_canal)
            self.tabla_estados.setItem(fila, 1, item_ocup)
            self.tabla_estados.setItem(fila, 2, item_err)
            self.tabla_estados.setItem(fila, 3, item_estado)

            if canal_item == Canal_Usuario:
                fila_canal_activo = fila

        if fila_canal_activo >= 0:
            self.tabla_estados.selectRow(fila_canal_activo)
            self.tabla_estados.scrollToItem(self.tabla_estados.item(fila_canal_activo, 0))

        ax1 = self.canvas_potencia.ax
        ax1.clear()
        if Mediciones_Graficas:
            ax1.plot(Mediciones_Graficas, label="Potencia (dBm)", linewidth=1.2)
        if Promedio_Grafica:
            x_prom = np.linspace(0, max(len(Mediciones_Graficas) - 1, 0), num=len(Promedio_Grafica))
            ax1.plot(x_prom, Promedio_Grafica, marker="o", markersize=3, linewidth=1.5, label="Promedio")
        ax1.axhline(Umbral_Usuario, linestyle="--", linewidth=1.0, label=f"Umbral ({Umbral_Usuario:.1f})")
        ax1.set_title(f"Canal {Canal_Usuario} - Potencia y promedio", fontsize=9)
        ax1.set_ylabel("dBm", fontsize=8)
        ax1.tick_params(labelsize=7)
        ax1.grid(True, linestyle=":", alpha=0.5)
        ax1.legend(fontsize=7, loc="best")
        self.canvas_potencia.fig.tight_layout()
        self.canvas_potencia.draw()

        ax2 = self.canvas_ocupacion.ax
        ax2.clear()
        if not Ocupacion_por_canal.empty:
            canales_idx = Ocupacion_por_canal.index.astype(str).tolist()
            valores = Ocupacion_por_canal.values.astype(float)
            colores = ["#a855f7" if c == Canal_Usuario else "#0284c7" for c in canales_idx]
            ax2.bar(canales_idx, valores, color=colores)
        ax2.set_title("Ocupación por canal (%)", fontsize=9)
        ax2.set_ylabel("%", fontsize=8)
        ax2.set_ylim(0, 105)
        ax2.tick_params(labelsize=7)
        ax2.grid(True, axis="y", linestyle=":", alpha=0.5)
        self.canvas_ocupacion.fig.tight_layout()
        self.canvas_ocupacion.draw()


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    app.setStyle("Fusion")

    ui_path = str(Path(__file__).with_name("Grafico.ui"))

    gui = VentanaPrincipal(ui_path)
    gui.window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()