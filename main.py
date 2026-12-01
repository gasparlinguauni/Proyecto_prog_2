import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import QFile, QIODevice
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox


def limpiador(df: pd.DataFrame) -> pd.DataFrame:
    """Filtra mediciones válidas del CSV."""
    estado_ok = df["estado_sensor"].astype(str).str.strip().str.upper() == "OK"
    filtrado = df[
        estado_ok
        & (df["potencia_dbm"] != -900)
        & (df["potencia_dbm"] != -999)
        & (df["potencia_dbm"] < 0)
    ].copy()
    return filtrado


def mediciones_canal(df: pd.DataFrame, canal: str) -> list[float]:
    """Devuelve las mediciones de potencia en dBm para un canal."""
    return df[df["canal"] == canal]["potencia_dbm"].tolist()


def calcular_umbral(
    df: pd.DataFrame, umbral: float, canal: str
) -> tuple[pd.Series, int, int]:
    """Calcula el porcentaje de ocupación por canal y conteos del canal elegido."""
    df_limpio = limpiador(df)
    totales_por_canal = df_limpio.groupby("canal").size()

    df_umbral = df_limpio[df_limpio["potencia_dbm"] > umbral]
    superan_por_canal = df_umbral.groupby("canal").size().reindex(totales_por_canal.index, fill_value=0)

    ocupacion = (superan_por_canal / totales_por_canal.replace(0, np.nan)) * 100
    ocupacion = ocupacion.fillna(0.0)

    total_canal = int(totales_por_canal.get(canal, 0))
    umbral_canal = int(superan_por_canal.get(canal, 0))
    return ocupacion, total_canal, umbral_canal


def calcular_promedio(df: pd.DataFrame, canal: str, cantidad: int) -> list[float]:
    """Calcula el promedio de potencia por hora tomando hasta 'cantidad' muestras."""
    if cantidad < 1:
        cantidad = 1

    df_canal = df[df["canal"] == canal].copy()
    if df_canal.empty:
        return []

    df_canal["timestamp"] = pd.to_datetime(df_canal["timestamp"], errors="coerce")
    df_canal = df_canal.dropna(subset=["timestamp"]).sort_values("timestamp")
    df_canal["hora"] = df_canal["timestamp"].dt.floor("h")

    promedio = (
        df_canal.groupby("hora", as_index=True)
        .head(cantidad)
        .groupby("hora")["potencia_dbm"]
        .mean()
    )
    return promedio.tolist()


def calcular_errores(
    df: pd.DataFrame, canal: str
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, int]:
    """Identifica mediciones anómalas y cuenta errores del canal seleccionado."""
    estado_ok = df["estado_sensor"].astype(str).str.strip().str.upper() == "OK"

    mediciones_error = df[df["potencia_dbm"] == -999]
    potencias_invalidas = df[df["potencia_dbm"] >= 0]
    estado_desactivado = df[~estado_ok]

    df_canal = df[df["canal"] == canal]
    estado_canal_ok = df_canal["estado_sensor"].astype(str).str.strip().str.upper() == "OK"
    errores_canal = (
        (df_canal["potencia_dbm"] == -999)
        | (df_canal["potencia_dbm"] >= 0)
        | (~estado_canal_ok)
    )
    total_errores_usuario = int(errores_canal.sum())

    return mediciones_error, potencias_invalidas, estado_desactivado, total_errores_usuario


class MplCanvas(FigureCanvasQTAgg):
    """Canvas de Matplotlib embebido en un layout de Qt."""

    def __init__(self, width: float = 5.0, height: float = 2.0, dpi: int = 100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.fig.tight_layout()


class MonitorEspectroApp:
    def __init__(self, ui_path: str):
        self.app = QApplication.instance() or QApplication(sys.argv)
        self.window = self._cargar_ui(ui_path)
        self.df: pd.DataFrame | None = None

        self._configurar_controles()
        self._configurar_graficos()
        self._conectar_senales()

    def _cargar_ui(self, ui_path: str):
        loader = QUiLoader()
        ui_file = QFile(ui_path)
        if not ui_file.open(QIODevice.OpenModeFlag.ReadOnly):
            raise FileNotFoundError(f"No se pudo abrir el archivo UI: {ui_path}")
        window = loader.load(ui_file)
        ui_file.close()
        if window is None:
            raise RuntimeError("QUiLoader devolvió None al cargar Grafico.ui")
        return window

    def _configurar_controles(self) -> None:
        self.window.setWindowTitle("Monitor de Ocupación del Espectro Radioeléctrico")

        self.window.doubleSpinBox.setRange(-200.0, 20.0)
        self.window.doubleSpinBox.setDecimals(1)
        self.window.doubleSpinBox.setValue(-85.0)

        self.window.spinBox.setRange(1, 10000)
        self.window.spinBox.setValue(5)

        ruta_defecto = Path("espectro.csv")
        if ruta_defecto.exists():
            self.window.lineEdit.setText(str(ruta_defecto.resolve()))
            self._cargar_csv(str(ruta_defecto.resolve()), mostrar_error=False)

    def _configurar_graficos(self) -> None:
        self.canvas_potencia = MplCanvas(width=4.6, height=1.6, dpi=100)
        self.window.verticalLayout.addWidget(self.canvas_potencia)

        self.canvas_ocupacion = MplCanvas(width=4.6, height=1.6, dpi=100)
        self.window.verticalLayout_2.addWidget(self.canvas_ocupacion)

    def _conectar_senales(self) -> None:
        self.window.pushButton_2.clicked.connect(self.seleccionar_archivo)
        self.window.pushButton.clicked.connect(self.analizar)
        self.window.comboBox.currentTextChanged.connect(self.actualizar_vista_canal)
        self.window.lineEdit.editingFinished.connect(
            lambda: self._cargar_csv(self.window.lineEdit.text().strip(), mostrar_error=False)
        )

    def seleccionar_archivo(self) -> None:
        archivo, _ = QFileDialog.getOpenFileName(
            self.window,
            "Seleccionar archivo CSV de espectro",
            "",
            "Archivos CSV (*.csv);;Todos los archivos (*)",
        )
        if archivo:
            self.window.lineEdit.setText(archivo)
            self._cargar_csv(archivo, mostrar_error=True)

    def _cargar_csv(self, ruta: str, mostrar_error: bool = True) -> bool:
        if not ruta:
            if mostrar_error:
                QMessageBox.warning(self.window, "Archivo faltante", "Indicá una ruta de CSV.")
            return False

        try:
            df = pd.read_csv(ruta)
            columnas_requeridas = {"canal", "potencia_dbm", "estado_sensor", "timestamp"}
            faltantes = columnas_requeridas - set(df.columns)
            if faltantes:
                raise ValueError(f"Faltan columnas en el CSV: {', '.join(sorted(faltantes))}")
        except Exception as exc:
            if mostrar_error:
                QMessageBox.critical(self.window, "Error al leer CSV", str(exc))
            return False

        self.df = df
        canales = sorted(self.df["canal"].dropna().astype(str).unique().tolist())

        canal_actual = self.window.comboBox.currentText()
        self.window.comboBox.blockSignals(True)
        self.window.comboBox.clear()
        self.window.comboBox.addItems(canales)
        if "C04" in canales:
            self.window.comboBox.setCurrentText("C04")
        elif canal_actual in canales:
            self.window.comboBox.setCurrentText(canal_actual)
        self.window.comboBox.blockSignals(False)

        self.window.lbl_catidad_canales_grafica.setText(str(len(canales)))
        return True

    def analizar(self) -> None:
        ruta = self.window.lineEdit.text().strip()
        if not self._cargar_csv(ruta, mostrar_error=True):
            return
        self.actualizar_vista_canal()

    def actualizar_vista_canal(self) -> None:
        if self.df is None or self.df.empty:
            return

        canal = self.window.comboBox.currentText().strip()
        if not canal:
            return

        umbral = float(self.window.doubleSpinBox.value())
        ventana = int(self.window.spinBox.value())

        df_limpio = limpiador(self.df)
        mediciones = mediciones_canal(df_limpio, canal)
        promedios = calcular_promedio(df_limpio, canal, ventana)
        ocupacion, total_canal, umbral_canal = calcular_umbral(self.df, umbral, canal)
        _, _, _, total_errores = calcular_errores(self.df, canal)

        ocupacion_canal = float(ocupacion.get(canal, 0.0))
        canales_totales = int(self.df["canal"].dropna().nunique())

        self.window.lbl_catidad_canales_grafica.setText(str(canales_totales))
        self.window.lbl_promedio_grafica.setText(f"{ocupacion_canal:.1f} %")
        self.window.lbl_fallos_cantidad_grafica.setText(str(total_errores))

        self.window.label_17.setText(
            f"Canal: {canal} | Ocupación: {ocupacion_canal:.1f}%\n"
            f"Muestras > {umbral:.1f} dBm: {umbral_canal}/{total_canal}\n"
            f"Errores en canal: {total_errores}"
        )

        self._dibujar_potencia(canal, mediciones, promedios, umbral)
        self._dibujar_ocupacion(ocupacion, canal, umbral)

    def _dibujar_potencia(
        self, canal: str, mediciones: list[float], promedios: list[float], umbral: float
    ) -> None:
        ax = self.canvas_potencia.ax
        ax.clear()

        if mediciones:
            ax.plot(mediciones, label="Potencia (dBm)", linewidth=1.2)
        if promedios:
            x_prom = np.linspace(0, max(len(mediciones) - 1, 0), num=len(promedios))
            ax.plot(x_prom, promedios, marker="o", markersize=3, linewidth=1.5, label="Prom. hora")

        ax.axhline(umbral, linestyle="--", linewidth=1.0, label=f"Umbral ({umbral:.1f} dBm)")
        ax.set_title(f"Canal {canal} - Potencia y promedio", fontsize=9)
        ax.set_ylabel("dBm", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.grid(True, linestyle=":", alpha=0.5)
        ax.legend(fontsize=7, loc="best")

        self.canvas_potencia.fig.tight_layout()
        self.canvas_potencia.draw()

    def _dibujar_ocupacion(self, ocupacion: pd.Series, canal_activo: str, umbral: float) -> None:
        ax = self.canvas_ocupacion.ax
        ax.clear()

        if not ocupacion.empty:
            canales = ocupacion.index.astype(str).tolist()
            valores = ocupacion.values.astype(float)
            colores = ["#a855f7" if c == canal_activo else "#0284c7" for c in canales]
            ax.bar(canales, valores, color=colores)

        ax.set_title(f"Ocupación por canal (Umbral: {umbral:.1f} dBm)", fontsize=9)
        ax.set_ylabel("%", fontsize=8)
        ax.set_ylim(0, 105)
        ax.tick_params(labelsize=7)
        ax.grid(True, axis="y", linestyle=":", alpha=0.5)

        self.canvas_ocupacion.fig.tight_layout()
        self.canvas_ocupacion.draw()

    def run(self) -> int:
        self.window.show()
        return self.app.exec()


if __name__ == "__main__":
    ui_file_path = str(Path(__file__).with_name("Grafico.ui"))
    app = MonitorEspectroApp(ui_file_path)
    sys.exit(app.run())