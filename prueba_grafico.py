import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.dates as mdates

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
    QDialog
)


# ==========================================================
# FUNCIÓN PARA LIMPIAR LOS DATOS DEL ARCHIVO CSV
# ==========================================================

def Limpiador(Archivo):

    Archivo = Archivo[Archivo["potencia_dbm"] != -900]
    Archivo = Archivo[Archivo["potencia_dbm"] != -999]

    Archivo = Archivo[Archivo["potencia_dbm"] <= 0]
    Archivo = Archivo[Archivo["potencia_dbm"] < 0]

    Archivo = Archivo[
        Archivo["estado_sensor"].astype(str).str.strip().str.upper() == "OK"
    ]

    return Archivo


# ==========================================================
# FUNCIÓN PARA OBTENER LAS MEDICIONES DE UN CANAL
# ==========================================================

def Mediciones(Archivo, Canal):

    Mediciones_Grafica = Archivo[
        Archivo["canal"] == Canal
    ]["potencia_dbm"].tolist()

    return Mediciones_Grafica


# ==========================================================
# FUNCIÓN PARA CALCULAR LA OCUPACIÓN DEL ESPECTRO
# ==========================================================

def Umbral(Archivo, Umbral, Canal):

    Archivo_filtrado = Limpiador(Archivo)

    Archivo_Filtrado_Umbral = Archivo_filtrado[
        Archivo_filtrado["potencia_dbm"] > Umbral
    ]

    Ocupacion = (
        Archivo_Filtrado_Umbral.groupby("canal").size()
        / Archivo_filtrado.groupby("canal").size()
    ) * 100

    return (
        Ocupacion,
        len(Archivo_filtrado[Archivo_filtrado["canal"] == Canal]),
        len(Archivo_Filtrado_Umbral[
            Archivo_Filtrado_Umbral["canal"] == Canal
        ]),
    )


# ==========================================================
# FUNCIÓN PARA CALCULAR EL PROMEDIO DE POTENCIA
# ==========================================================

def Promedio(Archivo, Canal, Cantidad):

    # Se evita trabajar con una cantidad menor a una medición.
    if Cantidad < 1:
        Cantidad = 1

    # Se crea una copia para no modificar el archivo original.
    Archivo = Archivo.copy()

    # Se convierten las fechas.
    Archivo["timestamp"] = pd.to_datetime(
        Archivo["timestamp"],
        errors="coerce"
    )

    # Se seleccionan las mediciones del canal correspondiente.
    Mediciones_estacion = Archivo[
        Archivo["canal"].astype(str) == str(Canal)
    ].copy()

    # Se eliminan las fechas inválidas.
    Mediciones_estacion = Mediciones_estacion.dropna(
        subset=["timestamp"]
    )

    # Se ordenan cronológicamente.
    Mediciones_estacion = Mediciones_estacion.sort_values(
        "timestamp"
    )

    # Se calcula el promedio móvil según la ventana seleccionada.
    Promedio_serie = (
        Mediciones_estacion
        .set_index("timestamp")["potencia_dbm"]
        .rolling(
            window=Cantidad,
            min_periods=1
        )
        .mean()
    )

    return Promedio_serie


# ==========================================================
# FUNCIÓN PARA IDENTIFICAR Y CONTAR ERRORES
# ==========================================================

def Errores(Archivo, Canal):

    Archivo_Canal_usuario = Archivo[
        Archivo["canal"] == Canal
    ]

    Archivo_Mediciones_Error = Archivo[
        Archivo["potencia_dbm"] == -999
    ]

    Archivo_Potencia_Invalidas = Archivo[
        (Archivo["potencia_dbm"] >= 0) |
        (Archivo["potencia_dbm"] == -999)
    ]

    Archivo_Estado_Desactivado = Archivo[
        Archivo["estado_sensor"]
        .astype(str)
        .str.strip()
        .str.upper() != "OK"
    ]

    Errores_Canal_usuario = (
        (Archivo_Canal_usuario["potencia_dbm"] == -999) |
        (Archivo_Canal_usuario["potencia_dbm"] >= 0) |
        (
            Archivo_Canal_usuario["estado_sensor"]
            .astype(str)
            .str.strip()
            .str.upper() != "OK"
        )
    )

    Total_Errores_Usuario = int(Errores_Canal_usuario.sum())

    return (
        Archivo_Mediciones_Error,
        Archivo_Potencia_Invalidas,
        Archivo_Estado_Desactivado,
        Total_Errores_Usuario,
    )


# ==========================================================
# FUNCIÓN PARA DETERMINAR EL ESTADO DE CADA CANAL
# ==========================================================

def Estados(Archivo, Canal, umbral_dbm):

    df_canal_raw = Archivo[
        Archivo["canal"] == Canal
    ]

    cantidad_de_mediciones_totales = len(df_canal_raw)
    cantidad_de_mediciones_limpias = len(
        Limpiador(df_canal_raw)
    )

    if cantidad_de_mediciones_totales > 0:

        if (
            (cantidad_de_mediciones_totales - cantidad_de_mediciones_limpias)
            / cantidad_de_mediciones_totales
        ) > 0.10:

            print("Reportes Faltantes")

    Ocupacion_de_estaciones = Umbral(
        Archivo,
        umbral_dbm,
        Canal
    )[0]

    ocupacion_canal = float(
        Ocupacion_de_estaciones.get(Canal, 0.0)
    )

    if ocupacion_canal > 50:
        return "Ocupacion Persistente"

    Mediciones_Canal = df_canal_raw.copy()

    Mediciones_Canal["hora"] = pd.to_datetime(
        Mediciones_Canal["timestamp"],
        errors="coerce"
    ).dt.hour

    Cantidad_Mediciones_Dia = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 6) &
        (Mediciones_Canal["hora"] < 18)
    ]

    Cantidad_Mediciones_Noche = Mediciones_Canal[
        (Mediciones_Canal["hora"] >= 18) |
        (Mediciones_Canal["hora"] < 6)
    ]

    if len(Cantidad_Mediciones_Dia) > len(Cantidad_Mediciones_Noche):
        return "Actividad Horaria"

    return "Actividad Nocturna"


# ==========================================================
# FUNCIÓN PARA OBTENER LA FRECUENCIA DE CADA CANAL
# ==========================================================

def Frecuencia(Archivo):

    Frecuencia = Archivo.groupby("canal")[
        "frecuencia_mhz"
    ].first()

    return Frecuencia


# ==========================================================
# FUNCIÓN PARA OBTENER LOS ESTADOS DE TODOS LOS CANALES
# ==========================================================

def Estados_Todos(Archivo, Umbral_Usuario):

    Lista_Estados = []

    Canales = Archivo["canal"].dropna().unique()

    for Canal in Canales:

        Estado_Canal = Estados(
            Archivo,
            Canal,
            Umbral_Usuario
        )

        Lista_Estados.append(Estado_Canal)

    return Lista_Estados


# ==========================================================
# CLASE PARA INTEGRAR GRÁFICOS DE MATPLOTLIB EN PYSIDE6
# ==========================================================

class CanvasGrafico(FigureCanvasQTAgg):

    def __init__(self, width=4.6, height=2.6, dpi=100):

        self.fig = Figure(
            figsize=(width, height),
            dpi=dpi
        )

        self.ax = self.fig.add_subplot(111)

        super().__init__(self.fig)

        self.fig.tight_layout()



# ==========================================================
# VENTANA PRINCIPAL
# ==========================================================

class VentanaPrincipal:

    def __init__(self, ui_path: str):

        self.window = self._cargar_ui(ui_path)

        self.df: pd.DataFrame | None = None

        self.canvas_potencia = CanvasGrafico(
            width=4.6,
            height=2.6,
            dpi=100
        )

        self.canvas_ocupacion = CanvasGrafico(
            width=4.6,
            height=2.6,
            dpi=100
        )

        self.window.verticalLayout.addWidget(
            self.canvas_potencia
        )

        self.window.verticalLayout_2.addWidget(
            self.canvas_ocupacion
        )

        self._configurar_controles()

        self._conectar_senales()
        self.canvas_potencia.mpl_connect(
            "button_press_event",
            self.abrir_grafico_ampliado
        )

    # ======================================================
    # CARGA DE LA INTERFAZ GRÁFICA
    # ======================================================

    def _cargar_ui(self, ui_path: str):

        loader = QUiLoader()

        ui_file = QFile(ui_path)

        if not ui_file.open(
            QIODevice.OpenModeFlag.ReadOnly
        ):

            raise FileNotFoundError(
                f"No se pudo abrir {ui_path}"
            )

        win = loader.load(ui_file)

        ui_file.close()

        if win is None:
            raise RuntimeError(
                "No se pudo cargar Grafico.ui"
            )

        return win

    # ======================================================
    # CONFIGURACIÓN INICIAL DE LOS CONTROLES
    # ======================================================

    def _configurar_controles(self):

        self.window.setWindowTitle(
            "Monitor de Ocupación del Espectro Radioeléctrico"
        )

        self.window.doubleSpinBox.setRange(
            -999.0,
            0
        )

        self.window.doubleSpinBox.setDecimals(1)

        self.window.doubleSpinBox.setValue(-85.0)

        self.window.spinBox.setRange(
            1,
            10000
        )

        self.window.spinBox.setValue(5)

        self._configurar_frame_4()

        self._configurar_tabla_errores()

        ruta_default = Path("espectro.csv")

        if ruta_default.exists():

            self.window.lineEdit.setText(
                str(ruta_default.resolve())
            )

            self._cargar_csv(
                str(ruta_default.resolve()),
                mostrar_error=False
            )

        self._aplicar_estilos_lectura()

    # ======================================================
    # CONFIGURACIÓN DE LA TABLA DE ESTADOS
    # ======================================================

    def _configurar_frame_4(self):

        if self.window.frame_4.layout() is None:

            layout_f4 = QVBoxLayout(
                self.window.frame_4
            )

            layout_f4.setContentsMargins(
                6, 6, 6, 6
            )

            layout_f4.setSpacing(0)

        else:

            layout_f4 = self.window.frame_4.layout()

        self.tabla_estados = QTableWidget(
            self.window.frame_4
        )

        self.tabla_estados.setColumnCount(5)

        self.tabla_estados.setHorizontalHeaderLabels([
            "Canal",
            "Frecuencia (MHz)",
            "Ocupación",
            "Errores",
            "Estado"
        ])

        self.tabla_estados.verticalHeader().setVisible(False)

        self.tabla_estados.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.tabla_estados.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.tabla_estados.setAlternatingRowColors(True)

        header = self.tabla_estados.horizontalHeader()

        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            4, QHeaderView.ResizeMode.Stretch
        )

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

        layout_f4.addWidget(
            self.tabla_estados
        )

    # ======================================================
    # CONFIGURACIÓN DE LA TABLA DE ERRORES
    # ======================================================

    def _configurar_tabla_errores(self):

        tab_widget = self.window.tabWidget

        segunda_pestana = tab_widget.widget(1)

        if segunda_pestana.layout() is None:

            layout = QVBoxLayout(
                segunda_pestana
            )

            layout.setContentsMargins(
                6, 6, 6, 6
            )

        else:

            layout = segunda_pestana.layout()

        self.tabla_errores = QTableWidget(
            segunda_pestana
        )

        self.tabla_errores.setColumnCount(3)

        self.tabla_errores.setHorizontalHeaderLabels([
            "Canal",
            "Hora",
            "Motivo"
        ])

        self.tabla_errores.verticalHeader().setVisible(False)

        self.tabla_errores.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.tabla_errores.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.tabla_errores.setAlternatingRowColors(True)

        header = self.tabla_errores.horizontalHeader()

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Stretch
        )

        self.tabla_errores.setStyleSheet("""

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
                padding: 4px;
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
                padding: 5px;
            }

        """)

        layout.addWidget(
            self.tabla_errores
        )

    # ======================================================
    # ACTUALIZAR TABLA DE ERRORES DE TODOS LOS CANALES
    # ======================================================

    def Actualizar_Tabla_Errores(self):

        if self.df is None or self.df.empty:
            self.tabla_errores.setRowCount(0)
            return

        (
            Archivo_Mediciones_Error,
            Archivo_Potencia_Invalidas,
            Archivo_Estado_Desactivado,
            Total_Errores_Usuario
        ) = Errores(
            self.df,
            self.window.comboBox.currentText()
        )

        Errores_Potencia = Archivo_Potencia_Invalidas.copy()

        Errores_Estado = Archivo_Estado_Desactivado.copy()

        Errores_Potencia["motivo"] = "Potencia inválida"

        Errores_Estado["motivo"] = "Sensor desactivado"

        Tabla_Errores = pd.concat(
            [
                Errores_Potencia,
                Errores_Estado
            ],
            ignore_index=True
        )

        Tabla_Errores = Tabla_Errores.drop_duplicates(
            subset=["canal", "timestamp", "motivo"]
        )

        Tabla_Errores["timestamp"] = pd.to_datetime(
            Tabla_Errores["timestamp"],
            errors="coerce"
        )

        Tabla_Errores = Tabla_Errores.sort_values(
            by="timestamp",
            na_position="last"
        )

        self.tabla_errores.setRowCount(
            len(Tabla_Errores)
        )

        for fila, registro in enumerate(
            Tabla_Errores.itertuples(index=False)
        ):

            canal = str(registro.canal)

            hora = (
                registro.timestamp.strftime("%H:%M:%S")
                if pd.notna(registro.timestamp)
                else "Sin hora"
            )

            motivo = str(registro.motivo)

            item_canal = QTableWidgetItem(canal)

            item_hora = QTableWidgetItem(hora)

            item_motivo = QTableWidgetItem(motivo)

            item_canal.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            item_hora.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            item_motivo.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.tabla_errores.setItem(
                fila, 0, item_canal
            )

            self.tabla_errores.setItem(
                fila, 1, item_hora
            )

            self.tabla_errores.setItem(
                fila, 2, item_motivo
            )

        self.tabla_errores.resizeColumnsToContents()

    # ======================================================
    # APLICACIÓN DE ESTILOS VISUALES
    # ======================================================

    def _aplicar_estilos_lectura(self):

        combo = self.window.comboBox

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

        pal = combo.palette()

        pal.setColor(
            QPalette.ColorRole.Text,
            QColor(Qt.GlobalColor.black)
        )

        pal.setColor(
            QPalette.ColorRole.WindowText,
            QColor(Qt.GlobalColor.black)
        )

        pal.setColor(
            QPalette.ColorRole.ButtonText,
            QColor(Qt.GlobalColor.black)
        )

        pal.setColor(
            QPalette.ColorRole.Base,
            QColor(Qt.GlobalColor.white)
        )

        pal.setColor(
            QPalette.ColorRole.Button,
            QColor(Qt.GlobalColor.white)
        )

        combo.setPalette(pal)

        vista = combo.view()

        v_pal = vista.palette()

        v_pal.setColor(
            QPalette.ColorRole.Text,
            QColor(Qt.GlobalColor.black)
        )

        v_pal.setColor(
            QPalette.ColorRole.Base,
            QColor(Qt.GlobalColor.white)
        )

        vista.setPalette(v_pal)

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

    # ======================================================
    # CONEXIÓN DE EVENTOS Y BOTONES
    # ======================================================

    def _conectar_senales(self):

        self.window.pushButton_2.clicked.connect(
            self.buscar_csv
        )

        self.window.pushButton.clicked.connect(
            self.ejecutar_analisis
        )

        self.window.comboBox.currentTextChanged.connect(
            self.actualizar_grafico

        )

    # ======================================================
    # SELECCIÓN DEL ARCHIVO CSV
    # ======================================================

    def buscar_csv(self):

        archivo, _ = QFileDialog.getOpenFileName(
            self.window,
            "Seleccionar archivo CSV",
            "",
            "Archivos CSV (*.csv);;Todos los archivos (*)"
        )

        if archivo:

            self.window.lineEdit.setText(archivo)

            self._cargar_csv(
                archivo,
                mostrar_error=True
            )

    # ======================================================
    # LECTURA Y PROCESAMIENTO INICIAL DEL CSV
    # ======================================================

    def _cargar_csv(
        self,
        ruta: str,
        mostrar_error: bool = True
    ) -> bool:

        if not ruta:

            if mostrar_error:

                QMessageBox.warning(
                    self.window,
                    "Archivo",
                    "Ingresá o seleccioná un archivo CSV."
                )

            return False

        try:

            df = pd.read_csv(ruta)

            columnas_necesarias = [
                "canal",
                "potencia_dbm",
                "estado_sensor",
                "timestamp",
                "frecuencia_mhz"
            ]

            columnas_faltantes = [
                columna
                for columna in columnas_necesarias
                if columna not in df.columns
            ]

            if columnas_faltantes:

                raise ValueError(
                    "Faltan columnas en el CSV: "
                    + ", ".join(columnas_faltantes)
                )

            df["potencia_dbm"] = pd.to_numeric(
                df["potencia_dbm"],
                errors="coerce"
            )

            df["frecuencia_mhz"] = pd.to_numeric(
                df["frecuencia_mhz"],
                errors="coerce"
            )

        except Exception as exc:

            if mostrar_error:

                QMessageBox.critical(
                    self.window,
                    "Error al leer CSV",
                    str(exc)
                )

            return False

        self.df = df

        canales = sorted(
            self.df["canal"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        canal_previo = self.window.comboBox.currentText()

        self.window.comboBox.blockSignals(True)

        self.window.comboBox.clear()

        self.window.comboBox.addItems(canales)

        if canal_previo in canales:

            self.window.comboBox.setCurrentText(
                canal_previo
            )

        self.window.comboBox.blockSignals(False)

        self.window.lbl_catidad_canales_grafica.setText(
            str(len(canales))
        )

        self.Actualizar_Tabla_Errores()

        return True

    # ======================================================
    # EJECUCIÓN DEL ANÁLISIS
    # ======================================================

    def ejecutar_analisis(self):

        ruta = self.window.lineEdit.text().strip()

        if not self._cargar_csv(
            ruta,
            mostrar_error=True
        ):
            return

        self.actualizar_grafico()


    # ======================================================
    # ACTUALIZACIÓN DE GRÁFICOS Y RESULTADOS
    # ======================================================
    # ==========================================================
    # ABRIR GRÁFICO DE POTENCIA EN UNA VENTANA AMPLIADA
    # ==========================================================

    def abrir_grafico_ampliado(self, event):

        # Se comprueba que el clic se haya realizado dentro del gráfico.
        if event.inaxes != self.canvas_potencia.ax:
            return

        # Se comprueba que existan datos.
        if not hasattr(self, "datos_ampliados"):
            return

        # Se crea una ventana independiente.
        self.ventana_grafico = QDialog(self.window)

        self.ventana_grafico.setWindowTitle(
            f"Análisis ampliado - Canal {self.canal_ampliado}"
        )

        # Se establece un tamaño mayor.
        self.ventana_grafico.resize(1200, 750)

        # Se crea un gráfico de mayor resolución.
        self.canvas_ampliado = CanvasGrafico(
            width=11,
            height=6.5,
            dpi=110
        )

        # Se crea el diseño de la ventana.
        layout = QVBoxLayout(self.ventana_grafico)

        layout.addWidget(
            self.canvas_ampliado
        )

        ax = self.canvas_ampliado.ax

        # Se obtienen los datos originales.
        datos = self.datos_ampliados

        # Se dibujan todas las mediciones.
        if not datos.empty:

            ax.plot(
                datos["timestamp"],
                datos["potencia_dbm"],
                label="Potencia (dBm)",
                linewidth=0.9
            )

        # Se dibuja el promedio móvil.
        if not self.promedio_ampliado.empty:

            ax.plot(
                self.promedio_ampliado.index,
                self.promedio_ampliado.values,
                marker="o",
                markersize=3,
                linewidth=1.8,
                label="Promedio móvil"
            )

        # Se dibuja el umbral.
        ax.axhline(
            self.umbral_ampliado,
            linestyle="--",
            linewidth=1.0,
            color="red",
            label=f"Umbral ({self.umbral_ampliado:.1f})"
        )

        # Se configura el título.
        ax.set_title(
            f"Canal {self.canal_ampliado} - Potencia y promedio",
            fontsize=13
        )

        ax.set_xlabel(
            "Fecha y hora",
            fontsize=11
        )

        ax.set_ylabel(
            "Potencia (dBm)",
            fontsize=11
        )

        # Se configura el eje temporal.
        localizador = mdates.AutoDateLocator(
            minticks=8,
            maxticks=15
        )

        ax.xaxis.set_major_locator(
            localizador
        )

        ax.xaxis.set_major_formatter(
            mdates.DateFormatter("%d/%m\n%H:%M")
        )

        # Se mejora la visualización de las fechas.
        ax.tick_params(
            axis="x",
            labelsize=9
        )

        ax.tick_params(
            axis="y",
            labelsize=9
        )

        # Se agrega la cuadrícula.
        ax.grid(
            True,
            linestyle=":",
            alpha=0.5
        )

        # Se coloca la leyenda a la derecha.
        ax.legend(
            fontsize=10,
            loc="center left",
            bbox_to_anchor=(1.02, 0.5)
        )

        # Se reserva espacio para la leyenda.
        self.canvas_ampliado.fig.subplots_adjust(
            right=0.80,
            bottom=0.15
        )

        # Se actualiza el gráfico.
        self.canvas_ampliado.draw()

        # Se muestra la ventana.
        self.ventana_grafico.exec()
    def actualizar_grafico(self):

        if self.df is None or self.df.empty:
            return

        Canal_Usuario = self.window.comboBox.currentText().strip()

        if not Canal_Usuario:
            return

        Ventana_Usuario = int(
            self.window.spinBox.value()
        )

        Umbral_Usuario = float(
            self.window.doubleSpinBox.value()
        )

        Archivo_Limpio = Limpiador(self.df)

        Mediciones_Graficas = Mediciones(
            Archivo_Limpio,
            Canal_Usuario
        )

        Promedio_Grafica = Promedio(
            Archivo_Limpio,
            Canal_Usuario,
            Ventana_Usuario
        )

        (
            Ocupacion_por_canal,
            Mediciones_totales,
            Mediciones_Umbral
        ) = Umbral(
            self.df,
            Umbral_Usuario,
            Canal_Usuario
        )

        _, _, _, Total_Errores_Usuario = Errores(
            self.df,
            Canal_Usuario
        )

        self.Actualizar_Tabla_Errores()

        estado_canal = Estados(
            self.df,
            Canal_Usuario,
            Umbral_Usuario
        )

        Lista = Estados_Todos(
            self.df,
            Umbral_Usuario
        )

        ocupacion_valor = float(
            Ocupacion_por_canal.get(
                Canal_Usuario,
                0.0
            )
        )

        canales_totales = int(
            self.df["canal"].dropna().nunique()
        )

        self.window.lbl_catidad_canales_grafica.setText(
            str(canales_totales)
        )

        self.window.lbl_promedio_grafica.setText(
            f"{ocupacion_valor:.1f} %"
        )

        self.window.lbl_fallos_cantidad_grafica.setText(
            str(Total_Errores_Usuario)
        )

        self.window.label_17.setText(

            f"Canal: {Canal_Usuario} | {ocupacion_valor:.1f}%\n"

            f"Muestras > {Umbral_Usuario:.1f}: "
            f"{Mediciones_Umbral}/{Mediciones_totales}\n"

            f"Errores: {Total_Errores_Usuario} | {estado_canal}"

        )

        # ==================================================
        # ACTUALIZACIÓN DE LA TABLA DE ESTADOS
        # ==================================================

        canales_unicos = (
            self.df["canal"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        frecuencias = Frecuencia(self.df)

        self.tabla_estados.setRowCount(
            len(canales_unicos)
        )

        fila_canal_activo = -1

        for fila, canal_item in enumerate(canales_unicos):

            ocup_val = float(
                Ocupacion_por_canal.get(
                    canal_item,
                    0.0
                )
            )

            _, _, _, err_val = Errores(
                self.df,
                canal_item
            )

            estado_val = Lista[fila]

            frecuencia_val = frecuencias.get(
                canal_item,
                0
            )

            item_canal = QTableWidgetItem(
                canal_item
            )

            item_frecuencia = QTableWidgetItem(
                f"{frecuencia_val:.2f}"
            )

            item_ocup = QTableWidgetItem(
                f"{ocup_val:.1f}%"
            )

            item_err = QTableWidgetItem(
                str(err_val)
            )

            item_estado = QTableWidgetItem(
                estado_val
            )

            item_canal.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            item_frecuencia.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            item_ocup.setTextAlignment(
                Qt.AlignmentFlag.AlignRight |
                Qt.AlignmentFlag.AlignVCenter
            )

            item_err.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            item_estado.setTextAlignment(
                Qt.AlignmentFlag.AlignLeft |
                Qt.AlignmentFlag.AlignVCenter
            )

            self.tabla_estados.setItem(
                fila, 0, item_canal
            )

            self.tabla_estados.setItem(
                fila, 1, item_frecuencia
            )

            self.tabla_estados.setItem(
                fila, 2, item_ocup
            )

            self.tabla_estados.setItem(
                fila, 3, item_err
            )

            self.tabla_estados.setItem(
                fila, 4, item_estado
            )

            if canal_item == Canal_Usuario:

                fila_canal_activo = fila

        if fila_canal_activo >= 0:

            self.tabla_estados.selectRow(
                fila_canal_activo
            )

            self.tabla_estados.scrollToItem(
                self.tabla_estados.item(
                    fila_canal_activo,
                    0
                )
            )

        # ==================================================
        # GRÁFICO DE POTENCIA Y PROMEDIO
        # ==================================================

        ax1 = self.canvas_potencia.ax

        ax1.clear()

        datos_canal = Archivo_Limpio[
            Archivo_Limpio["canal"].astype(str) == str(Canal_Usuario)
        ].copy()

        datos_canal["timestamp"] = pd.to_datetime(
            datos_canal["timestamp"],
            errors="coerce"
        )

        datos_canal = datos_canal.dropna(
            subset=["timestamp"]
        )

        datos_canal = datos_canal.sort_values(
            "timestamp"
        )

        # Se guardan los datos para mostrarlos en la ventana ampliada.
        self.datos_ampliados = datos_canal.copy()
        self.promedio_ampliado = Promedio_Grafica.copy()
        self.umbral_ampliado = Umbral_Usuario
        self.canal_ampliado = Canal_Usuario

        if not datos_canal.empty:

            ax1.plot(
                datos_canal["timestamp"],
                datos_canal["potencia_dbm"],
                label="Potencia (dBm)",
                linewidth=0.9
            )

        if not Promedio_Grafica.empty:

            ax1.plot(
                Promedio_Grafica.index,
                Promedio_Grafica.values,
                marker="o",
                markersize=3,
                linewidth=1.8,
                label="Promedio móvil"
            )

        ax1.axhline(
            Umbral_Usuario,
            linestyle="--",
            linewidth=1.0,
            color="red",
            label=f"Umbral ({Umbral_Usuario:.1f})"
        )

        ax1.set_title(
            f"Canal {Canal_Usuario} - Potencia y promedio",
            fontsize=9
        )

        ax1.set_xlabel(
            "Fecha y hora",
            fontsize=8
        )

        ax1.set_ylabel(
            "Potencia (dBm)",
            fontsize=8
        )

        # Se configura el eje temporal.
        localizador = mdates.AutoDateLocator(
            minticks=6,
            maxticks=10
        )

        ax1.xaxis.set_major_locator(
            localizador
        )

        ax1.xaxis.set_major_formatter(
            mdates.DateFormatter("%d/%m\n%H:%M")
        )

        # Se mejora la visualización de las fechas.
        ax1.tick_params(
            axis="x",
            labelsize=7,
            rotation=0
        )

        ax1.tick_params(
            labelsize=7
        )

        ax1.grid(
            True,
            linestyle=":",
            alpha=0.5
        )

        ax1.legend(
            fontsize=7,
            loc="best"
        )

        self.canvas_potencia.fig.tight_layout()

        self.canvas_potencia.draw()

        # ==================================================
        # GRÁFICO DE OCUPACIÓN POR CANAL
        # ==================================================

        ax2 = self.canvas_ocupacion.ax

        ax2.clear()

        if not Ocupacion_por_canal.empty:

            canales_idx = (
                Ocupacion_por_canal.index
                .astype(str)
                .tolist()
            )

            valores = (
                Ocupacion_por_canal.values
                .astype(float)
            )

            colores = [
                "#a855f7" if c == Canal_Usuario
                else "#0284c7"
                for c in canales_idx
            ]

            ax2.bar(
                canales_idx,
                valores,
                color=colores
            )

        ax2.set_title(
            "Ocupación por canal (%)",
            fontsize=9
        )

        ax2.set_ylabel(
            "%",
            fontsize=8
        )

        ax2.set_ylim(
            0,
            105
        )

        ax2.tick_params(
            labelsize=7
        )

        ax2.grid(
            True,
            axis="y",
            linestyle=":",
            alpha=0.5
        )

        self.canvas_ocupacion.fig.tight_layout()

        self.canvas_ocupacion.draw()


# ==========================================================
# FUNCIÓN PRINCIPAL DEL PROGRAMA
# ==========================================================

def main():

    app = QApplication.instance() or QApplication(sys.argv)

    app.setStyle("Fusion")

    ui_path = str(
        Path(__file__).with_name("Grafico.ui")
    )

    gui = VentanaPrincipal(ui_path)

    gui.window.show()

    sys.exit(
        app.exec()
    )


# ==========================================================
# COMPROBACIÓN DEL INICIO DEL PROGRAMA
# ==========================================================

if __name__ == "__main__":

    main()
