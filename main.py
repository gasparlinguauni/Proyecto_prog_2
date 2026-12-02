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


# FUNCIÓN PARA LIMPIAR LOS DATOS DEL ARCHIVO CSV
def Limpiador(Archivo):
    # Filtra el archivo para solo tomar mediciones válidas y lo retorna.
    # Se eliminan los valores que representan errores o potencias fuera del rango esperado.
    Archivo = Archivo[Archivo["potencia_dbm"] != -900]
    Archivo = Archivo[Archivo["potencia_dbm"] <= 0]
    Archivo = Archivo[Archivo["potencia_dbm"] != -999]
    Archivo = Archivo[Archivo["potencia_dbm"] < 0]
    Archivo = Archivo[Archivo["estado_sensor"] == "OK"]
    return Archivo


# FUNCIÓN PARA OBTENER LAS MEDICIONES DE UN CANAL
def Mediciones(Archivo, Canal):
    # Filtra el archivo por el canal del usuario y devuelve una lista con sus mediciones.
    Mediciones_Grafica = Archivo[Archivo["canal"] == Canal]["potencia_dbm"].tolist()
    return Mediciones_Grafica


# FUNCIÓN PARA CALCULAR LA OCUPACIÓN DEL ESPECTRO
def Umbral(Archivo, Umbral, Canal):
    # Calcula la ocupación porcentual por canal y los conteos para el canal elegido.
    # Primero se eliminan las mediciones que no son válidas.
    Archivo_filtado = Limpiador(Archivo)

    # Se seleccionan las mediciones cuya potencia supera el umbral establecido por el usuario.
    Archivo_Filtado_Umbral = Archivo_filtado[Archivo_filtado["potencia_dbm"] > Umbral]

    # Se calcula el porcentaje de ocupación de cada canal.
    # Para ello, se divide la cantidad de mediciones que superan el umbral
    # por la cantidad total de mediciones válidas de cada canal.
    Ocupacion = (
        Archivo_Filtado_Umbral.groupby("canal").size()
        / Archivo_filtado.groupby("canal").size()
    ) * 100

    # Se devuelve el porcentaje de ocupación junto con la cantidad total
    # de mediciones válidas y las que superan el umbral para el canal elegido.
    return (
        Ocupacion,
        len(Archivo_filtado[Archivo_filtado["canal"] == Canal]),
        len(Archivo_Filtado_Umbral[Archivo_Filtado_Umbral["canal"] == Canal]),
    )


# FUNCIÓN PARA CALCULAR EL PROMEDIO DE POTENCIA
def Promedio(Archivo, Canal, Cantidad):
    # Calcula el promedio de potencia por hora según 'Cantidad' de mediciones.
    # Se evita trabajar con una cantidad menor a una medición.
    if Cantidad < 1:
        Cantidad = 1

    # Se crea una copia para trabajar con los datos sin modificar el archivo original.
    Archivo = Archivo.copy()

    # Se convierten las fechas al formato correspondiente para poder trabajar con las horas.
    Archivo["timestamp"] = pd.to_datetime(Archivo["timestamp"], errors="coerce")

    # Se seleccionan únicamente las mediciones correspondientes al canal elegido.
    Mediciones_estacion = Archivo[Archivo["canal"] == Canal].copy()

    # Si el canal no contiene mediciones, se devuelve una lista vacía.
    if Mediciones_estacion.empty:
        return []

    # Se agrupan las mediciones según la hora en la que fueron registradas.
    Mediciones_estacion["hora"] = Mediciones_estacion["timestamp"].dt.floor("h")

    # Se convierte la potencia expresada en dBm a watts.
    Mediciones_estacion["potencia_w"] = 10 ** ((Mediciones_estacion["potencia_dbm"] - 30) / 10)

    # Se toman las primeras mediciones de cada hora según la cantidad indicada
    # y se calcula el promedio de potencia expresado en dBm.
    Promedio_serie = (
        Mediciones_estacion
        .groupby("hora")
        .head(Cantidad)
        .groupby("hora")["potencia_dbm"]
        .mean()
    )

    # Se realiza la conversión de la potencia y se devuelve la lista de promedios.
    Mediciones_estacion["potencia_w"] = 10 * np.log10(Mediciones_estacion["potencia_w"]) + 30
    return Promedio_serie.tolist()


# FUNCIÓN PARA IDENTIFICAR Y CONTAR ERRORES
def Errores(Archivo, Canal):
    # Filtra mediciones inválidas en todo el archivo y cuenta errores del canal.

    # Se obtienen todas las mediciones correspondientes al canal seleccionado.
    Archivo_Canal_usuario = Archivo[Archivo["canal"] == Canal]

    # Se identifican las mediciones que contienen valores de error.
    Archivo_Mediciones_Error = Archivo[Archivo["potencia_dbm"] == -999]

    # Se identifican las potencias que están fuera del rango permitido.
    Archivo_Potencia_Invalidas = Archivo[Archivo["potencia_dbm"] >= 0]

    # Se identifican los registros donde el sensor no se encuentra en estado correcto.
    Archivo_Estado_Desactivado = Archivo[Archivo["estado_sensor"] != "OK"]

    # Se comprueban las tres condiciones de error para el canal seleccionado.
    # El operador OR permite identificar cualquiera de estas situaciones.
    Errores_Canal_usuario = (
        (Archivo_Canal_usuario["potencia_dbm"] == -999)
        | (Archivo_Canal_usuario["potencia_dbm"] >= 0)
        | (Archivo_Canal_usuario["estado_sensor"].astype(str).str.strip().str.upper() != "OK")
    )

    # Se cuenta la cantidad total de errores encontrados en el canal.
    Total_Errores_Usuario = int(Errores_Canal_usuario.sum())

    # Se devuelven los registros de error y el total correspondiente al canal.
    return (
        Archivo_Mediciones_Error,
        Archivo_Potencia_Invalidas,
        Archivo_Estado_Desactivado,
        Total_Errores_Usuario,
    )


# FUNCIÓN PARA DETERMINAR EL ESTADO DE CADA CANAL
def Estados(Archivo, Canal, umbral_dbm):
    # Determina el estado operativo y de ocupación para un canal.

    # Se obtienen las mediciones del canal seleccionado.
    df_canal_raw = Archivo[Archivo["canal"] == Canal]

    # Se calcula la cantidad total de mediciones y las que se encuentran en buen estado.
    cantidad_de_mediciones_totales = len(df_canal_raw)
    cantidad_de_mediciones_limpias = len(Limpiador(df_canal_raw))

    # Se comprueba si más del 10% de las mediciones del canal presentan problemas.
    if cantidad_de_mediciones_totales > 0:
        if ((cantidad_de_mediciones_totales - cantidad_de_mediciones_limpias) / cantidad_de_mediciones_totales) > 0.10:
            print("Reportes Faltantes")

    # Se obtiene el porcentaje de ocupación correspondiente al canal.
    Ocupacion_de_estaciones = Umbral(Archivo, umbral_dbm, Canal)[0]
    ocupacion_canal = float(Ocupacion_de_estaciones.get(Canal, 0.0))

    # Si la ocupación supera el 50%, se considera que existe una ocupación persistente.
    if ocupacion_canal > 50:
        return "Ocupacion Persistente"

    # Se convierten las fechas para poder diferenciar las mediciones del día y de la noche.
    Mediciones_Canal = df_canal_raw.copy()
    Mediciones_Canal["hora"] = pd.to_datetime(Mediciones_Canal["timestamp"], errors="coerce").dt.hour

    # Se consideran mediciones diurnas las registradas entre las 6 y las 18 horas.
    Cantidad_Mediciones_Dia = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 6) & (Mediciones_Canal["hora"] < 18)
    ]

    # Se consideran mediciones nocturnas las registradas desde las 18 hasta las 6 horas.
    Cantidad_Mediciones_Noche = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 18) | (Mediciones_Canal["hora"] < 6)
    ]

    # Se compara la cantidad de mediciones para determinar el período de mayor actividad.
    if len(Cantidad_Mediciones_Dia) > len(Cantidad_Mediciones_Noche):
        return "Actividad Horaria"

    return "actividad Nocturna"


# FUNCIÓN PARA OBTENER LOS ESTADOS DE TODOS LOS CANALES
def Estados_Todos(Archivo, Umbral_Usuario):
    # Devuelve la lista de estados para todos los canales del archivo.
    Lista_Estados = []

    # Se obtiene la lista de canales disponibles, evitando valores vacíos.
    Canales = Archivo["canal"].dropna().unique()

    # Se recorre cada canal y se determina su estado utilizando el umbral seleccionado.
    for Canal in Canales:
        Estado_Canal = Estados(Archivo, Canal, Umbral_Usuario)
        Lista_Estados.append(Estado_Canal)

    return Lista_Estados


# CLASE PARA INTEGRAR GRÁFICOS DE MATPLOTLIB EN PYSIDE6
class CanvasGrafico(FigureCanvasQTAgg):

    # Se recibe el ancho, alto y la resolución del gráfico.
    def __init__(self, width=4.6, height=1.6, dpi=100):

        # Se crea la figura Matplotlib con las dimensiones y resoluciones específicas.
        self.fig = Figure(figsize=(width, height), dpi=dpi)

        # Se agrega un sistema de ejes a la figura.
        # El argumento 111 indica una fila, una columna y una posición.
        self.ax = self.fig.add_subplot(111)

        # Se inicializa FigureCanvas para integrar la figura.
        super().__init__(self.fig)

        # Se ajustan automáticamente los márgenes y espacios
        # para evitar que los elementos del gráfico se superpongan.
        self.fig.tight_layout()


# VENTANA PRINCIPAL
class VentanaPrincipal:

    # Constructor: muestra la ventana y prepara los componentes.
    def __init__(self, ui_path: str):

        # Se carga la interfaz gráfica diseñada previamente.
        self.window = self._cargar_ui(ui_path)

        # Se prepara una variable para almacenar los datos del archivo Espectro.CSV.
        self.df: pd.DataFrame | None = None

        # Se crean los gráficos que mostrarán la potencia y la ocupación del espectro.
        self.canvas_potencia = CanvasGrafico(width=4.6, height=1.6, dpi=100)
        self.canvas_ocupacion = CanvasGrafico(width=4.6, height=1.6, dpi=100)

        # Se colocan los gráficos dentro de los layouts correspondientes de la interfaz.
        self.window.verticalLayout.addWidget(self.canvas_potencia)
        self.window.verticalLayout_2.addWidget(self.canvas_ocupacion)

        # Se configuran los controles y se conectan los eventos de los botones.
        self._configurar_controles()
        self._conectar_senales()

    # CARGA DE LA INTERFAZ GRÁFICA
    def _cargar_ui(self, ui_path: str):

        # Se crea el cargador encargado de leer el archivo de la interfaz.
        loader = QUiLoader()

        # Se obtiene el archivo de diseño que contiene la ventana gráfica.
        ui_file = QFile(ui_path)

        # Se intenta abrir el archivo en modo lectura.
        # Si no se puede abrir, se informa que no fue posible encontrarlo.
        if not ui_file.open(QIODevice.OpenModeFlag.ReadOnly):
            raise FileNotFoundError(f"No se pudo abrir {ui_path}")

        # Se carga la interfaz gráfica y luego se cierra el archivo.
        win = loader.load(ui_file)
        ui_file.close()

        # Se comprueba que la interfaz se haya cargado correctamente.
        if win is None:
            raise RuntimeError("No se pudo cargar Grafico.ui")

        return win

    # CONFIGURACIÓN INICIAL DE LOS CONTROLES
    def _configurar_controles(self):

        # Se coloca el título que aparecerá en la ventana principal.
        self.window.setWindowTitle("Monitor de Ocupación del Espectro Radioeléctrico")

        # Se configura el rango permitido para establecer el umbral de potencia.
        self.window.doubleSpinBox.setRange(-999.0,0)

        # Se establece que el valor del umbral se muestre con una cifra decimal.
        self.window.doubleSpinBox.setDecimals(1)

        # Se coloca -85 dBm como valor inicial del umbral.
        self.window.doubleSpinBox.setValue(-85.0)

        # Se configura el rango de valores para la cantidad de mediciones del promedio.
        self.window.spinBox.setRange(1, 10000)

        # Se establece una cantidad inicial de cinco mediciones.
        self.window.spinBox.setValue(5)

        # Se configura la tabla donde se mostrarán los resultados de cada canal.
        self._configurar_frame_4()

        # Se comprueba si existe un archivo CSV predeterminado en la carpeta del proyecto.
        ruta_default = Path("espectro.csv")

        # Si el archivo existe, se carga automáticamente al iniciar el programa.
        if ruta_default.exists():
            self.window.lineEdit.setText(str(ruta_default.resolve()))
            self._cargar_csv(str(ruta_default.resolve()), mostrar_error=False)

        # Se aplican los estilos visuales a los controles de la interfaz.
        self._aplicar_estilos_lectura()

    # CONFIGURACIÓN DE LA TABLA
    def _configurar_frame_4(self):

        # Se comprueba si el contenedor ya tiene un diseño establecido.
        if self.window.frame_4.layout() is None:

            # Se crea el diseño vertical para colocar la tabla.
            layout_f4 = QVBoxLayout(self.window.frame_4)

            # Se establecen los márgenes de la tabla.
            layout_f4.setContentsMargins(6, 6, 6, 6)

            # Se establece la separación entre los elementos.
            layout_f4.setSpacing(0)

        else:
            # Si ya existe un diseño, se reutiliza.
            layout_f4 = self.window.frame_4.layout()

        # Se crea la tabla donde se mostrarán los resultados de cada canal.
        self.tabla_estados = QTableWidget(self.window.frame_4)

        # Se establecen las cuatro columnas que tendrá la tabla.
        self.tabla_estados.setColumnCount(4)

        # Se colocan los nombres que identificarán cada columna.
        self.tabla_estados.setHorizontalHeaderLabels(
            ["Canal", "Ocupación", "Errores", "Estado"]
        )

        # Se ocultan los números que aparecen al costado de las filas.
        self.tabla_estados.verticalHeader().setVisible(False)

        # Se impide que el usuario pueda modificar los datos de la tabla.
        self.tabla_estados.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        # Al seleccionar una celda, se marca la fila completa.
        self.tabla_estados.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        # Se alternan los colores de las filas para facilitar la lectura.
        self.tabla_estados.setAlternatingRowColors(True)

        # Se obtiene el encabezado horizontal de la tabla.
        header = self.tabla_estados.horizontalHeader()

        # Las primeras tres columnas ajustan su tamaño según el contenido.
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

        # La última columna ocupa el espacio restante disponible.
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        # Se establecen los colores, bordes, tamaños y estilos de la tabla.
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

        # Se agrega la tabla al diseño del contenedor.
        layout_f4.addWidget(self.tabla_estados)

    # APLICACIÓN DE ESTILOS VISUALES
    def _aplicar_estilos_lectura(self):

        # Se obtiene el selector que permite elegir los canales disponibles.
        combo = self.window.comboBox

        # Se establecen los colores, bordes, márgenes y tipografía del selector.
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

        # Se obtiene la paleta de colores utilizada por el selector.
        pal = combo.palette()

        # Se configura el color negro para los textos y elementos del selector.
        pal.setColor(QPalette.ColorRole.Text, QColor(Qt.GlobalColor.black))
        pal.setColor(QPalette.ColorRole.WindowText, QColor(Qt.GlobalColor.black))
        pal.setColor(QPalette.ColorRole.ButtonText, QColor(Qt.GlobalColor.black))

        # Se coloca un fondo blanco para mejorar la visualización.
        pal.setColor(QPalette.ColorRole.Base, QColor(Qt.GlobalColor.white))
        pal.setColor(QPalette.ColorRole.Button, QColor(Qt.GlobalColor.white))

        # Se aplica la paleta de colores al selector.
        combo.setPalette(pal)

        # Se obtiene la vista desplegable que muestra los canales disponibles.
        vista = combo.view()

        # Se obtiene la paleta de colores de la lista desplegable.
        v_pal = vista.palette()

        # Se configuran los colores del texto y del fondo de la lista.
        v_pal.setColor(QPalette.ColorRole.Text, QColor(Qt.GlobalColor.black))
        v_pal.setColor(QPalette.ColorRole.Base, QColor(Qt.GlobalColor.white))

        # Se aplica la paleta de colores a la lista desplegable.
        vista.setPalette(v_pal)

        # Se personaliza la etiqueta donde se muestran los resultados del análisis.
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

        # Se conecta el botón de búsqueda con la función que permite seleccionar un archivo CSV.
        self.window.pushButton_2.clicked.connect(self.buscar_csv)

        # Se conecta el botón de análisis con la función que procesa los datos.
        self.window.pushButton.clicked.connect(self.ejecutar_analisis)

        # Se actualizan los gráficos automáticamente cuando el usuario cambia de canal.
        self.window.comboBox.currentTextChanged.connect(self.actualizar_grafico)

    # SELECCIÓN DEL ARCHIVO CSV
    def buscar_csv(self):

        # Se abre el explorador de archivos para que el usuario pueda seleccionar un CSV.
        archivo, _ = QFileDialog.getOpenFileName(
            self.window,
            "Seleccionar archivo CSV",
            "",
            "Archivos CSV (*.csv);;Todos los archivos (*)",
        )

        # Si se seleccionó un archivo, se procesa su ubicación.
        if archivo:

            # Se muestra la ruta del archivo seleccionado en la interfaz.
            self.window.lineEdit.setText(archivo)

            # Se carga el archivo para obtener sus datos.
            self._cargar_csv(archivo, mostrar_error=True)

    # LECTURA Y PROCESAMIENTO INICIAL DEL CSV
    def _cargar_csv(self, ruta: str, mostrar_error: bool = True) -> bool:

        # Se verifica que se haya indicado una ruta para el archivo.
        if not ruta:
            if mostrar_error:
                QMessageBox.warning(self.window, "Archivo", "Ingresá o seleccioná un archivo CSV.")
            return False

        try:
            # Pandas lee el archivo CSV y almacena sus datos en un DataFrame.
            df = pd.read_csv(ruta)

        except Exception as exc:
            # Si ocurre un error durante la lectura, se muestra un mensaje al usuario.
            if mostrar_error:
                QMessageBox.critical(self.window, "Error al leer CSV", str(exc))
            return False

        # Se guardan los datos del archivo para utilizarlos en los análisis posteriores.
        self.df = df

        # Se obtienen los canales disponibles.
        # Se eliminan valores nulos, se convierten a texto y se eliminan los canales repetidos.
        canales = sorted(self.df["canal"].dropna().astype(str).unique().tolist())

        # Se guarda el canal que estaba seleccionado anteriormente.
        canal_previo = self.window.comboBox.currentText()

        # Se bloquean temporalmente las señales del selector para evitar actualizaciones innecesarias.
        self.window.comboBox.blockSignals(True)

        # Se eliminan los canales anteriores.
        self.window.comboBox.clear()

        # Se agregan los nuevos canales encontrados en el archivo.
        self.window.comboBox.addItems(canales)

        # Si existe el canal C04, se selecciona automáticamente.
        if "C04" in canales:
            self.window.comboBox.setCurrentText("C04")

        # Si no está disponible C04, se intenta conservar el canal que estaba seleccionado.
        elif canal_previo in canales:
            self.window.comboBox.setCurrentText(canal_previo)

        # Se habilitan nuevamente las señales del selector.
        self.window.comboBox.blockSignals(False)

        # Se actualiza la cantidad de canales disponibles que se muestra en pantalla.
        self.window.lbl_catidad_canales_grafica.setText(str(len(canales)))

        return True

    # EJECUCIÓN DEL ANÁLISIS
    def ejecutar_analisis(self):

        # Se obtiene la ruta del archivo ingresada o seleccionada por el usuario.
        ruta = self.window.lineEdit.text().strip()

        # Si el archivo no se puede cargar, se detiene el análisis.
        if not self._cargar_csv(ruta, mostrar_error=True):
            return

        # Si la carga fue correcta, se actualizan los gráficos y resultados.
        self.actualizar_grafico()

    # ACTUALIZACIÓN DE GRÁFICOS Y RESULTADOS
    def actualizar_grafico(self):

        # Se comprueba que exista información cargada antes de realizar los cálculos.
        if self.df is None or self.df.empty:
            return

        # Se obtiene el canal seleccionado por el usuario.
        Canal_Usuario = self.window.comboBox.currentText().strip()

        # Si no hay ningún canal seleccionado, no se continúa con el análisis.
        if not Canal_Usuario:
            return

        # Se obtienen los valores ingresados por el usuario desde los controles.
        Ventana_Usuario = int(self.window.spinBox.value())
        Umbral_Usuario = float(self.window.doubleSpinBox.value())

        # Se limpian las mediciones para trabajar únicamente con datos válidos.
        Archivo_Limpio = Limpiador(self.df)

        # Se obtienen las mediciones de potencia correspondientes al canal seleccionado.
        Mediciones_Graficas = Mediciones(Archivo_Limpio, Canal_Usuario)

        # Se calcula el promedio de potencia según la cantidad de mediciones indicada.
        Promedio_Grafica = Promedio(Archivo_Limpio, Canal_Usuario, Ventana_Usuario)

        # Se calcula la ocupación de todos los canales y los conteos del canal seleccionado.
        Ocupacion_por_canal, Mediciones_totales, Mediciones_Umbral = Umbral(
            self.df, Umbral_Usuario, Canal_Usuario
        )

        # Se obtiene la cantidad de errores registrados en el canal seleccionado.
        _, _, _, Total_Errores_Usuario = Errores(self.df, Canal_Usuario)

        # Se determina el estado actual del canal seleccionado.
        estado_canal = Estados(self.df, Canal_Usuario, Umbral_Usuario)

        # Se calculan los estados de todos los canales disponibles.
        Lista = Estados_Todos(self.df, Umbral_Usuario)

        # Se obtiene el porcentaje de ocupación del canal elegido.
        ocupacion_valor = float(Ocupacion_por_canal.get(Canal_Usuario, 0.0))

        # Se cuenta la cantidad total de canales diferentes presentes en el archivo.
        canales_totales = int(self.df["canal"].dropna().nunique())

        # Se actualizan los indicadores numéricos de la interfaz.
        self.window.lbl_catidad_canales_grafica.setText(str(canales_totales))
        self.window.lbl_promedio_grafica.setText(f"{ocupacion_valor:.1f} %")
        self.window.lbl_fallos_cantidad_grafica.setText(str(Total_Errores_Usuario))

        # Se muestra un resumen con la información principal del canal seleccionado.
        self.window.label_17.setText(
            f"Canal: {Canal_Usuario} | {ocupacion_valor:.1f}%\n"
            f"Muestras > {Umbral_Usuario:.1f}: {Mediciones_Umbral}/{Mediciones_totales}\n"
            f"Errores: {Total_Errores_Usuario} | {estado_canal}"
        )

        # Se obtiene la lista de canales para completar la tabla de resultados.
        canales_unicos = self.df["canal"].dropna().astype(str).unique().tolist()

        # Se establece la cantidad de filas que tendrá la tabla.
        self.tabla_estados.setRowCount(len(canales_unicos))

        # Se inicializa una variable para identificar la fila del canal seleccionado.
        fila_canal_activo = -1

        # Se recorre cada canal para completar la información de la tabla.
        for fila, canal_item in enumerate(canales_unicos):

            # Se obtiene el porcentaje de ocupación del canal actual.
            ocup_val = float(Ocupacion_por_canal.get(canal_item, 0.0))

            # Se calcula la cantidad de errores correspondientes a ese canal.
            _, _, _, err_val = Errores(self.df, canal_item)

            # Se obtiene el estado del canal desde la lista calculada anteriormente.
            estado_val = Lista[fila] if fila < len(Lista) else Estados(self.df, canal_item, Umbral_Usuario)

            # Se crean los elementos que se mostrarán en cada columna.
            item_canal = QTableWidgetItem(canal_item)
            item_ocup = QTableWidgetItem(f"{ocup_val:.1f}%")
            item_err = QTableWidgetItem(str(err_val))
            item_estado = QTableWidgetItem(estado_val)

            # Se alinean los textos para mejorar la presentación de los resultados.
            item_canal.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_ocup.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            item_err.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_estado.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

            # Se colocan los datos en las columnas correspondientes de la tabla.
            self.tabla_estados.setItem(fila, 0, item_canal)
            self.tabla_estados.setItem(fila, 1, item_ocup)
            self.tabla_estados.setItem(fila, 2, item_err)
            self.tabla_estados.setItem(fila, 3, item_estado)

            # Si el canal actual coincide con el seleccionado, se guarda su posición.
            if canal_item == Canal_Usuario:
                fila_canal_activo = fila

        # Si se encontró el canal seleccionado, se marca su fila y se desplaza la tabla hasta ella.
        if fila_canal_activo >= 0:
            self.tabla_estados.selectRow(fila_canal_activo)
            self.tabla_estados.scrollToItem(self.tabla_estados.item(fila_canal_activo, 0))

        # GRÁFICO DE POTENCIA Y PROMEDIO
        # Se obtiene el sistema de ejes del primer gráfico y se limpian los datos anteriores.
        ax1 = self.canvas_potencia.ax
        ax1.clear()

        # Se dibujan las mediciones de potencia del canal seleccionado.
        if Mediciones_Graficas:
            ax1.plot(Mediciones_Graficas, label="Potencia (dBm)", linewidth=1.2)

        # Se agrega la línea correspondiente al promedio de potencia.
        if Promedio_Grafica:
            x_prom = np.linspace(0, max(len(Mediciones_Graficas) - 1, 0), num=len(Promedio_Grafica))
            ax1.plot(x_prom, Promedio_Grafica, marker="o", markersize=3, linewidth=1.5, label="Promedio")

        # Se dibuja una línea horizontal que representa el umbral establecido por el usuario.
        ax1.axhline(Umbral_Usuario, linestyle="--", linewidth=1.0, label=f"Umbral ({Umbral_Usuario:.1f})")

        # Se configuran el título, los nombres de los ejes, la cuadrícula y la leyenda.
        ax1.set_title(f"Canal {Canal_Usuario} - Potencia y promedio", fontsize=9)
        ax1.set_ylabel("dBm", fontsize=8)
        ax1.tick_params(labelsize=7)
        ax1.grid(True, linestyle=":", alpha=0.5)
        ax1.legend(fontsize=7, loc="best")

        # Se ajusta el tamaño del gráfico y se actualiza su visualización en la interfaz.
        self.canvas_potencia.fig.tight_layout()
        self.canvas_potencia.draw()

        # GRÁFICO DE OCUPACIÓN POR CANAL
        # Se obtiene el sistema de ejes del segundo gráfico y se eliminan los datos anteriores.
        ax2 = self.canvas_ocupacion.ax
        ax2.clear()

        # Se comprueba que existan datos de ocupación para representar.
        if not Ocupacion_por_canal.empty:

            # Se obtienen los nombres de los canales y sus respectivos porcentajes de ocupación.
            canales_idx = Ocupacion_por_canal.index.astype(str).tolist()
            valores = Ocupacion_por_canal.values.astype(float)

            # Se asigna un color diferente al canal seleccionado para destacarlo.
            colores = ["#a855f7" if c == Canal_Usuario else "#0284c7" for c in canales_idx]

            # Se construye el gráfico de barras con los porcentajes de ocupación.
            ax2.bar(canales_idx, valores, color=colores)

        # Se configuran el título, el nombre del eje vertical y el rango del gráfico.
        ax2.set_title("Ocupación por canal (%)", fontsize=9)
        ax2.set_ylabel("%", fontsize=8)
        ax2.set_ylim(0, 105)
        ax2.tick_params(labelsize=7)
        ax2.grid(True, axis="y", linestyle=":", alpha=0.5)

        # Se ajusta el tamaño del gráfico y se actualiza su visualización.
        self.canvas_ocupacion.fig.tight_layout()
        self.canvas_ocupacion.draw()


# FUNCIÓN PRINCIPAL DEL PROGRAMA
def main():

    # Se crea la aplicación de PySide6 o se reutiliza una instancia existente.
    app = QApplication.instance() or QApplication(sys.argv)

    # Se establece el estilo visual general de la aplicación.
    app.setStyle("Fusion")

    # Se obtiene la ubicación del archivo Grafico.ui dentro de la carpeta del proyecto.
    ui_path = str(Path(__file__).with_name("Grafico.ui"))

    # Se crea la ventana principal utilizando la interfaz gráfica cargada.
    gui = VentanaPrincipal(ui_path)

    # Se muestra la ventana en pantalla.
    gui.window.show()

    # Se inicia el ciclo de ejecución de la aplicación.
    sys.exit(app.exec())


# COMPROBACIÓN DEL INICIO DEL PROGRAMA
if __name__ == "__main__":

    # Se llama a la función principal cuando se ejecuta este archivo directamente.
    main()