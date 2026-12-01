import sys
from pathlib import Path
import numpy as np

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from analisis_rssi import RUTA_CSV_DEFAULT, analizar_csv


class GraficoPotencia(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.datos = np.array([], dtype=float)
        self.umbral = -85.0
        self.promedio = None
        self.setMinimumHeight(140)

    def actualizar(self, datos, umbral, promedio=None):
        self.datos = np.asarray(datos, dtype=float)
        self.umbral = float(umbral)
        self.promedio = float(promedio) if promedio is not None and not np.isnan(promedio) else None
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect().adjusted(44, 10, -14, -22)
        if rect.width() <= 10 or rect.height() <= 10 or self.datos.size < 2:
            return

        y_min, y_max = -105.0, -40.0

        def to_y(val):
            ratio = (val - y_min) / (y_max - y_min)
            ratio = max(0.0, min(1.0, ratio))
            return rect.bottom() - ratio * rect.height()

        font = painter.font()
        font.setPointSize(8)
        painter.setFont(font)

        for val in (-100, -80, -60, -40):
            y = int(to_y(val))
            painter.setPen(QPen(QColor("#e2e8f0"), 1))
            painter.drawLine(rect.left(), y, rect.right(), y)
            painter.setPen(QPen(QColor("#64748b"), 1))
            painter.drawText(4, y + 4, f"{val}")

        for idx, hora in enumerate((0, 24, 48, 72, 96, 120, 144)):
            x = int(rect.left() + (rect.width() * idx) / 6)
            painter.drawText(x - 8, rect.bottom() + 15, f"{hora}")

        # Línea de umbral (roja punteada)
        y_umb = int(to_y(self.umbral))
        painter.setPen(QPen(QColor("#ef4444"), 1.5, Qt.DashLine))
        painter.drawLine(rect.left(), y_umb, rect.right(), y_umb)

        # Línea de promedio (verde con guiones y puntos)
        if self.promedio is not None:
            y_prom = int(to_y(self.promedio))
            painter.setPen(QPen(QColor("#16a34a"), 1.6, Qt.DashDotLine))
            painter.drawLine(rect.left(), y_prom, rect.right(), y_prom)
            painter.setPen(QPen(QColor("#15803d"), 1))
            texto_prom = f"Prom: {self.promedio:.1f} dBm"
            x_texto = max(rect.left() + 4, rect.right() - 96)
            y_texto = y_prom - 4 if y_prom > rect.top() + 14 else y_prom + 12
            painter.drawText(x_texto, y_texto, texto_prom)

        # Serie de potencia (azul)
        painter.setPen(QPen(QColor("#0284c7"), 1.8))
        n = len(self.datos)
        for i in range(n - 1):
            x1 = rect.left() + (rect.width() * i) / (n - 1)
            y1 = to_y(self.datos[i])
            x2 = rect.left() + (rect.width() * (i + 1)) / (n - 1)
            y2 = to_y(self.datos[i + 1])
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))


class GraficoBarrasOcupacion(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.canales = []
        self.valores = []
        self.seleccionado = "C01"
        self.setMinimumHeight(130)

    def actualizar(self, canales, valores, seleccionado):
        self.canales = list(canales)
        self.valores = list(valores)
        self.seleccionado = seleccionado
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect().adjusted(40, 14, -12, -22)
        if rect.width() <= 10 or rect.height() <= 10 or not self.valores:
            return

        font = painter.font()
        font.setPointSize(8)
        painter.setFont(font)

        for val in (0, 25, 50, 75, 100):
            y = int(rect.bottom() - (val / 100.0) * rect.height())
            painter.setPen(QPen(QColor("#e2e8f0"), 1))
            painter.drawLine(rect.left(), y, rect.right(), y)
            painter.setPen(QPen(QColor("#64748b"), 1))
            painter.drawText(6, y + 4, f"{val}")

        n = len(self.valores)
        slot_w = rect.width() / n
        bar_w = max(8, slot_w * 0.58)

        for i, (canal, val) in enumerate(zip(self.canales, self.valores)):
            bar_h = (max(0.0, min(100.0, val)) / 100.0) * rect.height()
            x = rect.left() + i * slot_w + (slot_w - bar_w) / 2
            y = rect.bottom() - bar_h

            color = QColor("#0369a1") if canal == self.seleccionado else QColor("#2563eb")
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(int(x), int(y), int(bar_w), int(bar_h), 3, 3)

            painter.setPen(QPen(QColor("#475569"), 1))
            painter.drawText(int(x - 2), rect.bottom() + 14, canal)

            if canal == self.seleccionado:
                painter.setPen(QPen(QColor("#0f172a"), 1))
                painter.drawText(int(x - 6), max(12, int(y - 4)), f"{val:.1f}%")


class TarjetaMetrica(QFrame):
    def __init__(self, icono, valor_inicial, subtitulo, color_icono="#0284c7", parent=None):
        super().__init__(parent)
        self.setObjectName("tarjetaMetrica")
        self.setStyleSheet("""
            QFrame#tarjetaMetrica {
                background-color: #f8fafc;
                border: 1.5px solid #cbd5e1;
                border-radius: 10px;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        lbl_ico = QLabel(icono)
        lbl_ico.setAlignment(Qt.AlignCenter)
        lbl_ico.setFixedSize(38, 38)
        lbl_ico.setStyleSheet(
            f"color: {color_icono}; font-size: 20px; font-weight: bold; "
            "background-color: #e0f2fe; border-radius: 8px;"
        )

        col = QVBoxLayout()
        col.setSpacing(1)
        self.lbl_valor = QLabel(valor_inicial)
        self.lbl_valor.setStyleSheet(
            "color: #0f172a; font-size: 18px; font-weight: bold; background: transparent;"
        )
        lbl_sub = QLabel(subtitulo)
        lbl_sub.setStyleSheet("color: #334155; font-size: 11px; background: transparent;")
        col.addWidget(self.lbl_valor)
        col.addWidget(lbl_sub)

        layout.addWidget(lbl_ico)
        layout.addLayout(col)
        layout.addStretch()

    def set_valor(self, texto):
        self.lbl_valor.setText(texto)


class MonitorEspectroHibrido(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PRGII-PRJ08 – Monitor de ocupación del espectro radioeléctrico")
        self.resize(1100, 740)
        self.setStyleSheet("""
            QMainWindow { background-color: #eef3f8; }
            QFrame.panelBlanco {
                background-color: #ffffff;
                border: 1.5px solid #cbd5e1;
                border-radius: 10px;
            }
            QLabel.tituloSeccion {
                color: #0f172a;
                font-size: 12px;
                font-weight: bold;
                background: transparent;
            }
        """)

        self.ruta_csv_actual: str | None = None
        self.canales = [f"C{i:02d}" for i in range(1, 13)]
        self.frecuencias = [round(433.100 + 0.100 * i, 3) for i in range(12)]
        self.series_potencia = self._generar_datos_demo()

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(14, 14, 14, 10)
        root.setSpacing(10)

        hero = QFrame()
        hero.setObjectName("heroFrame")
        hero.setStyleSheet("""
            QFrame#heroFrame {
                background-color: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #072a70, stop:1 #0b5ed7
                );
                border: 2px solid #062159;
                border-radius: 12px;
            }
        """)
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(16, 12, 16, 14)
        hero_layout.setSpacing(10)

        top_bar = QHBoxLayout()
        lbl_antena = QLabel("📡")
        lbl_antena.setStyleSheet("font-size: 26px; background: transparent;")
        lbl_titulo = QLabel("Monitor de ocupación del espectro radioeléctrico")
        lbl_titulo.setStyleSheet("color: #ffffff; font-size: 17px; font-weight: bold; background: transparent;")
        self.lbl_estado = QLabel("● Listo")
        self.lbl_estado.setStyleSheet("color: #22c55e; font-size: 13px; font-weight: bold; background: transparent;")

        top_bar.addWidget(lbl_antena)
        top_bar.addWidget(lbl_titulo)
        top_bar.addStretch()
        top_bar.addWidget(self.lbl_estado)
        hero_layout.addLayout(top_bar)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)
        self.card_canales = TarjetaMetrica("📶", "12", "Canales", "#0284c7")
        self.card_ocupacion = TarjetaMetrica("◔", "0.0 %", "Ocupación prom.", "#0369a1")
        self.card_anomalias = TarjetaMetrica("⚠", "0", "Anomalías", "#d97706")
        cards_row.addWidget(self.card_canales)
        cards_row.addWidget(self.card_ocupacion)
        cards_row.addWidget(self.card_anomalias)
        hero_layout.addLayout(cards_row)

        root.addWidget(hero)

        cuerpo = QHBoxLayout()
        cuerpo.setSpacing(12)

        col_izq = QVBoxLayout()
        col_izq.setSpacing(10)

        panel_params = QFrame()
        panel_params.setProperty("class", "panelBlanco")
        panel_params.setFixedWidth(250)
        p_layout = QVBoxLayout(panel_params)
        p_layout.setContentsMargins(12, 12, 12, 12)
        p_layout.setSpacing(8)

        lbl_arch = QLabel("Archivo")
        lbl_arch.setProperty("class", "tituloSeccion")
        p_layout.addWidget(lbl_arch)

        self.btn_cargar = QPushButton("📂  Cargar espectro.csv")
        self.btn_cargar.setStyleSheet("""
            QPushButton {
                background-color: #f8fafc;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 7px;
                color: #1e293b;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover { background-color: #e2e8f0; }
        """)
        self.btn_cargar.clicked.connect(self.cargar_csv)
        p_layout.addWidget(self.btn_cargar)

        self.lbl_archivo_actual = QLabel("Dataset simulado (12 canales)")
        self.lbl_archivo_actual.setStyleSheet("color: #64748b; font-size: 11px; background: transparent;")
        p_layout.addWidget(self.lbl_archivo_actual)

        lbl_param = QLabel("Parámetros")
        lbl_param.setProperty("class", "tituloSeccion")
        p_layout.addWidget(lbl_param)

        lbl_umb = QLabel("Umbral (dBm):")
        lbl_umb.setStyleSheet("color: #334155; font-size: 12px; background: transparent;")
        p_layout.addWidget(lbl_umb)

        self.spin_umbral = QDoubleSpinBox()
        self.spin_umbral.setRange(-140.0, 0.0)
        self.spin_umbral.setValue(-85.0)
        self.spin_umbral.setSingleStep(1.0)
        self.spin_umbral.setStyleSheet("padding: 5px; border: 1px solid #cbd5e1; border-radius: 6px; background: #fff;")
        p_layout.addWidget(self.spin_umbral)

        lbl_vent = QLabel("Ventana móvil:")
        lbl_vent.setStyleSheet("color: #334155; font-size: 12px; background: transparent;")
        p_layout.addWidget(lbl_vent)

        self.spin_ventana = QSpinBox()
        self.spin_ventana.setRange(1, 50)
        self.spin_ventana.setValue(5)
        self.spin_ventana.setStyleSheet("padding: 5px; border: 1px solid #cbd5e1; border-radius: 6px; background: #fff;")
        p_layout.addWidget(self.spin_ventana)

        self.btn_analizar = QPushButton("▶  Analizar")
        self.btn_analizar.setStyleSheet("""
            QPushButton {
                background-color: #1d4ed8;
                color: #ffffff;
                font-size: 13px;
                font-weight: bold;
                border-radius: 7px;
                padding: 9px;
                margin-top: 4px;
            }
            QPushButton:hover { background-color: #1e40af; }
        """)
        self.btn_analizar.clicked.connect(self.recalcular_todo)
        p_layout.addWidget(self.btn_analizar)

        col_izq.addWidget(panel_params)

        panel_resumen = QFrame()
        panel_resumen.setProperty("class", "panelBlanco")
        panel_resumen.setFixedWidth(250)
        r_layout = QVBoxLayout(panel_resumen)
        r_layout.setContentsMargins(12, 12, 12, 12)
        r_layout.setSpacing(8)

        lbl_sel = QLabel("Canal seleccionado")
        lbl_sel.setProperty("class", "tituloSeccion")
        r_layout.addWidget(lbl_sel)

        self.combo_canal = QComboBox()
        self.combo_canal.addItems(self.canales)
        self.combo_canal.setStyleSheet("padding: 5px; border: 1px solid #cbd5e1; border-radius: 6px; background: #fff;")
        self.combo_canal.currentIndexChanged.connect(self.recalcular_todo)
        r_layout.addWidget(self.combo_canal)

        lbl_res = QLabel("Resumen del canal")
        lbl_res.setProperty("class", "tituloSeccion")
        r_layout.addWidget(lbl_res)

        self.lbl_resumen_canal = QLabel("Ocupación C01:")
        self.lbl_resumen_canal.setStyleSheet("color: #334155; font-size: 12px; background: transparent;")
        r_layout.addWidget(self.lbl_resumen_canal)

        self.lbl_pct_canal = QLabel("0.0 %")
        self.lbl_pct_canal.setStyleSheet("color: #0f172a; font-size: 22px; font-weight: bold; background: transparent;")
        r_layout.addWidget(self.lbl_pct_canal)

        self.lbl_prom_canal = QLabel("Promedio: -- dBm")
        self.lbl_prom_canal.setStyleSheet("color: #475569; font-size: 12px; background: transparent;")
        r_layout.addWidget(self.lbl_prom_canal)

        self.barra_canal = QProgressBar()
        self.barra_canal.setRange(0, 100)
        self.barra_canal.setValue(0)
        self.barra_canal.setTextVisible(False)
        self.barra_canal.setFixedHeight(14)
        self.barra_canal.setStyleSheet("""
            QProgressBar {
                background-color: #e2e8f0;
                border-radius: 7px;
            }
            QProgressBar::chunk {
                background-color: #16a34a;
                border-radius: 7px;
            }
        """)
        r_layout.addWidget(self.barra_canal)
        r_layout.addStretch()

        col_izq.addWidget(panel_resumen)
        cuerpo.addLayout(col_izq)

        col_der = QVBoxLayout()
        col_der.setSpacing(10)

        panel_graf1 = QFrame()
        panel_graf1.setProperty("class", "panelBlanco")
        g1_layout = QVBoxLayout(panel_graf1)
        g1_layout.setContentsMargins(12, 8, 12, 8)
        g1_layout.setSpacing(4)

        top_g1 = QHBoxLayout()
        self.lbl_titulo_g1 = QLabel("Evolución de la potencia – Canal C01")
        self.lbl_titulo_g1.setProperty("class", "tituloSeccion")
        self.lbl_leyenda_g1 = QLabel("— Potencia    --- Umbral (-85.0 dBm)    -·- Promedio (-- dBm)")
        self.lbl_leyenda_g1.setStyleSheet("color: #475569; font-size: 11px; background: transparent;")
        top_g1.addWidget(self.lbl_titulo_g1)
        top_g1.addStretch()
        top_g1.addWidget(self.lbl_leyenda_g1)
        g1_layout.addLayout(top_g1)

        self.graf_potencia = GraficoPotencia()
        g1_layout.addWidget(self.graf_potencia)
        col_der.addWidget(panel_graf1)

        panel_graf2 = QFrame()
        panel_graf2.setProperty("class", "panelBlanco")
        g2_layout = QVBoxLayout(panel_graf2)
        g2_layout.setContentsMargins(12, 8, 12, 8)
        g2_layout.setSpacing(4)

        lbl_titulo_g2 = QLabel("Ocupación por canal (%)")
        lbl_titulo_g2.setProperty("class", "tituloSeccion")
        g2_layout.addWidget(lbl_titulo_g2)

        self.graf_barras = GraficoBarrasOcupacion()
        g2_layout.addWidget(self.graf_barras)
        col_der.addWidget(panel_graf2)

        fila_inf = QHBoxLayout()
        fila_inf.setSpacing(10)

        panel_tabla = QFrame()
        panel_tabla.setProperty("class", "panelBlanco")
        t_layout = QVBoxLayout(panel_tabla)
        t_layout.setContentsMargins(10, 8, 10, 8)
        t_layout.setSpacing(4)

        lbl_tabla = QLabel("Tabla de resultados")
        lbl_tabla.setProperty("class", "tituloSeccion")
        t_layout.addWidget(lbl_tabla)

        self.tabla = QTableWidget(12, 6)
        self.tabla.setHorizontalHeaderLabels(
            ["Canal", "Frecuencia (MHz)", "Válidas", "Promedio (dBm)", "Ocupación (%)", "Observación"]
        )
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla.setStyleSheet("QTableWidget { border: none; font-size: 11px; }")
        t_layout.addWidget(self.tabla)
        fila_inf.addWidget(panel_tabla, stretch=3)

        panel_anom = QFrame()
        panel_anom.setStyleSheet("""
            QFrame {
                background-color: #fef2f2;
                border: 1.5px solid #fecaca;
                border-radius: 10px;
            }
        """)
        a_layout = QVBoxLayout(panel_anom)
        a_layout.setContentsMargins(12, 10, 12, 10)
        a_layout.setSpacing(6)

        lbl_anom = QLabel("Anomalías detectadas")
        lbl_anom.setStyleSheet("color: #7f1d1d; font-size: 12px; font-weight: bold; border: none; background: transparent;")
        a_layout.addWidget(lbl_anom)

        self.lbl_lista_anomalias = QLabel("")
        self.lbl_lista_anomalias.setWordWrap(True)
        self.lbl_lista_anomalias.setAlignment(Qt.AlignTop)
        self.lbl_lista_anomalias.setStyleSheet("color: #991b1b; font-size: 11px; border: none; background: transparent;")
        a_layout.addWidget(self.lbl_lista_anomalias)
        a_layout.addStretch()

        fila_inf.addWidget(panel_anom, stretch=2)
        col_der.addLayout(fila_inf)

        cuerpo.addLayout(col_der)
        root.addLayout(cuerpo)

        self.lbl_footer = QLabel("🟢  Análisis finalizado correctamente – 12 canales procesados")
        self.lbl_footer.setStyleSheet("color: #166534; font-size: 11px; font-weight: bold;")
        root.addWidget(self.lbl_footer)

        if Path(RUTA_CSV_DEFAULT).exists():
            self._cargar_desde_ruta(RUTA_CSV_DEFAULT)
        else:
            self.recalcular_todo()

    def _generar_datos_demo(self):
        rng = np.random.default_rng(12)
        series = {}
        medias = [-78, -87, -91, -83, -86, -88, -82, -87, -85, -88, -86, -84]
        for idx, canal in enumerate(self.canales):
            base = rng.normal(medias[idx], 8.5, size=144)
            if canal == "C07":
                base[40:46] += 22.0
            series[canal] = np.clip(base, -104.0, -42.0)
        return series

    def _cargar_desde_ruta(self, ruta: str) -> None:
        umbral = self.spin_umbral.value()
        ventana = self.spin_ventana.value()
        res = analizar_csv(ruta, umbral_dbm=umbral, ventana=ventana)
        total = int(res["estadisticas_globales"]["muestras"])
        if total == 0:
            self.lbl_footer.setText("🔴 No se encontraron mediciones válidas en el CSV")
            return

        self.ruta_csv_actual = ruta
        self.canales = res["canales"]
        self.frecuencias = res["frecuencias"]
        self.series_potencia = res["series"]

        self.combo_canal.blockSignals(True)
        self.combo_canal.clear()
        self.combo_canal.addItems(self.canales)
        self.combo_canal.blockSignals(False)

        self.tabla.setRowCount(len(self.canales))
        nombre = Path(ruta).name
        self.lbl_archivo_actual.setText(f"{nombre} ({total} válidas)")
        self.recalcular_todo()

    def cargar_csv(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar espectro.csv", "", "Archivos CSV (*.csv);;Todos (*)"
        )
        if not ruta:
            return
        try:
            self._cargar_desde_ruta(ruta)
        except Exception as e:
            self.lbl_footer.setText(f"🔴 Error al leer CSV: {e}")

    def recalcular_todo(self):
        umbral = self.spin_umbral.value()
        ventana = self.spin_ventana.value()

        if self.ruta_csv_actual and Path(self.ruta_csv_actual).exists():
            try:
                res = analizar_csv(self.ruta_csv_actual, umbral_dbm=umbral, ventana=ventana)
                self.canales = res["canales"]
                self.frecuencias = res["frecuencias"]
                self.series_potencia = res["series"]
                anomalias_csv = res.get("anomalias", [])
            except Exception as e:
                self.lbl_footer.setText(f"🔴 Error al analizar CSV: {e}")
                return
        else:
            anomalias_csv = None

        canal_sel = self.combo_canal.currentText() or (self.canales[0] if self.canales else "C01")
        self.tabla.setRowCount(len(self.canales))

        ocupaciones = []
        promedios = []
        anomalias = list(anomalias_csv) if anomalias_csv is not None else []

        for row_idx, (canal, freq) in enumerate(zip(self.canales, self.frecuencias)):
            crudo = self.series_potencia.get(canal, np.array([], dtype=float))
            if len(crudo) == 0:
                ocupaciones.append(0.0)
                promedios.append(np.nan)
                continue

            prom_canal = float(np.mean(crudo))
            promedios.append(prom_canal)

            if ventana > 1 and len(crudo) >= ventana:
                kernel = np.ones(ventana) / ventana
                suavizado = np.convolve(crudo, kernel, mode="same")
            else:
                suavizado = crudo

            pct = float(np.mean(suavizado > umbral) * 100.0)
            ocupaciones.append(pct)

            if pct >= 50.0:
                estado = "Ocupación persistente"
                color_estado = QColor("#dc2626")
                if anomalias_csv is None:
                    anomalias.append(f"{canal}: ocupación persistente ({pct:.1f}%)")
            elif np.max(crudo) > umbral + 20.0 and pct < 20.0:
                estado = "Picos aislados"
                color_estado = QColor("#d97706")
                if anomalias_csv is None:
                    anomalias.append(f"{canal}: picos aislados (máx {np.max(crudo):.1f} dBm)")
            else:
                estado = "Normal"
                color_estado = QColor("#16a34a")

            self.tabla.setItem(row_idx, 0, QTableWidgetItem(canal))
            self.tabla.setItem(row_idx, 1, QTableWidgetItem(f"{freq:.3f}"))
            self.tabla.setItem(row_idx, 2, QTableWidgetItem(str(len(crudo))))
            self.tabla.setItem(row_idx, 3, QTableWidgetItem(f"{prom_canal:.1f}"))
            self.tabla.setItem(row_idx, 4, QTableWidgetItem(f"{pct:.1f}%"))

            item_est = QTableWidgetItem(estado)
            item_est.setForeground(QBrush(color_estado))
            self.tabla.setItem(row_idx, 5, item_est)

        prom_ocup = float(np.mean(ocupaciones)) if ocupaciones else 0.0
        prom_general_dbm = (
            float(np.nanmean(promedios))
            if promedios and not np.all(np.isnan(promedios))
            else 0.0
        )

        self.card_canales.set_valor(str(len(self.canales)))
        self.card_ocupacion.set_valor(f"{prom_ocup:.1f} %")
        self.card_anomalias.set_valor(str(len(anomalias)))

        idx_sel = self.canales.index(canal_sel) if canal_sel in self.canales else 0
        pct_sel = ocupaciones[idx_sel] if ocupaciones else 0.0
        prom_sel = promedios[idx_sel] if promedios else 0.0

        self.lbl_resumen_canal.setText(f"Ocupación {canal_sel}:")
        self.lbl_pct_canal.setText(f"{pct_sel:.1f} %")
        self.lbl_prom_canal.setText(f"Promedio: {prom_sel:.1f} dBm")
        self.barra_canal.setValue(int(round(pct_sel)))

        serie_cruda_sel = self.series_potencia.get(canal_sel, np.array([], dtype=float))
        prom_grafico_sel = float(np.mean(serie_cruda_sel)) if len(serie_cruda_sel) > 0 else None

        serie_sel = serie_cruda_sel
        if ventana > 1 and len(serie_sel) >= ventana:
            serie_sel = np.convolve(serie_sel, np.ones(ventana) / ventana, mode="same")

        freq_sel = self.frecuencias[idx_sel] if idx_sel < len(self.frecuencias) else 433.100
        self.lbl_titulo_g1.setText(f"Evolución de la potencia – {canal_sel} ({freq_sel:.3f} MHz)")
        if prom_grafico_sel is not None:
            self.lbl_leyenda_g1.setText(
                f"— Potencia    --- Umbral ({umbral:.1f} dBm)    -·- Promedio ({prom_grafico_sel:.1f} dBm)"
            )
        else:
            self.lbl_leyenda_g1.setText(f"— Potencia    --- Umbral ({umbral:.1f} dBm)")
        self.graf_potencia.actualizar(serie_sel, umbral, prom_grafico_sel)
        self.graf_barras.actualizar(self.canales, ocupaciones, canal_sel)

        if anomalias:
            self.lbl_lista_anomalias.setText("\n\n".join(f"• {a}" for a in anomalias))
        else:
            self.lbl_lista_anomalias.setText("✅ Sin anomalías para el umbral actual.")

        self.lbl_footer.setText(
            f"🟢  Análisis finalizado – {len(self.canales)} canales | Prom. general: {prom_general_dbm:.1f} dBm (Umbral: {umbral:.1f} dBm)"
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MonitorEspectroHibrido()
    win.show()
    sys.exit(app.exec())