# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'Grafico.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QComboBox, QDialog, QDoubleSpinBox,
    QFrame, QLabel, QLineEdit, QListView,
    QListWidget, QListWidgetItem, QPushButton, QSizePolicy,
    QSpinBox, QTabWidget, QVBoxLayout, QWidget)

class Ui_Dialog(object):
    def setupUi(self, Dialog):
        if not Dialog.objectName():
            Dialog.setObjectName(u"Dialog")
        Dialog.resize(801, 556)
        Dialog.setStyleSheet(u"color: qconicalgradient(cx:0.5, cy:0.5, angle:0, stop:0 rgba(179, 195, 226, 255), stop:1 rgba(255, 255, 255, 255));")
        self.listView = QListView(Dialog)
        self.listView.setObjectName(u"listView")
        self.listView.setGeometry(QRect(10, 0, 801, 171))
        self.listView.setStyleSheet(u"background-color: rgb(2,132,199); \n"
"border-radius: 16px;\n"
"border: none;")
        self.label = QLabel(Dialog)
        self.label.setObjectName(u"label")
        self.label.setGeometry(QRect(40, 20, 81, 71))
        self.label.setStyleSheet(u"border-image: url(/home/gaspar/Desktop/Proyectito/antenita.png)\n"
"")
        self.label_2 = QLabel(Dialog)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setGeometry(QRect(150, 10, 411, 31))
        self.label_2.setStyleSheet(u"color: rgb(255, 255, 255);\n"
"font: 700 italic 20pt \"Noto Sans\";")
        self.label_3 = QLabel(Dialog)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setGeometry(QRect(150, 40, 371, 31))
        self.label_3.setStyleSheet(u"color: rgb(255, 255, 255);\n"
"font: 700 20pt \"Noto Sans\";")
        self.frame = QFrame(Dialog)
        self.frame.setObjectName(u"frame")
        self.frame.setGeometry(QRect(130, 80, 181, 81))
        self.frame.setStyleSheet(u"QFrame#frame {\n"
"    background-color: #f8fafc;\n"
"    border: 1px solid #cbd5e1;\n"
"    border-radius: 10px;\n"
"}\n"
"\n"
"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}")
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.label_6 = QLabel(self.frame)
        self.label_6.setObjectName(u"label_6")
        self.label_6.setGeometry(QRect(10, 20, 54, 51))
        self.label_6.setStyleSheet(u"border-image: url(/home/gaspar/Desktop/Proyectito/barritas.png)")
        self.label_7 = QLabel(self.frame)
        self.label_7.setObjectName(u"label_7")
        self.label_7.setGeometry(QRect(90, 10, 54, 17))
        self.label_7.setStyleSheet(u"QLabel {\n"
"    font-family: \"Noto Sans\";\n"
"	font: 700 14pt \"Noto Sans\";\n"
"    font-size: 12px;\n"
"    color: #000000;\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}")
        self.label_8 = QLabel(self.frame)
        self.label_8.setObjectName(u"label_8")
        self.label_8.setGeometry(QRect(90, 50, 54, 17))
        self.lbl_catidad_canales_grafica = QLabel(self.frame)
        self.lbl_catidad_canales_grafica.setObjectName(u"lbl_catidad_canales_grafica")
        self.lbl_catidad_canales_grafica.setGeometry(QRect(90, 40, 54, 17))
        self.lbl_catidad_canales_grafica.setStyleSheet(u"QLabel {\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12px;\n"
"    color: #000000;\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}")
        self.frame_2 = QFrame(Dialog)
        self.frame_2.setObjectName(u"frame_2")
        self.frame_2.setGeometry(QRect(340, 80, 211, 80))
        self.frame_2.setStyleSheet(u"QFrame {\n"
"    background-color: #f8fafc;\n"
"    border: 1px solid #cbd5e1;\n"
"    border-radius: 10px;\n"
"}\n"
"\n"
"QFrame QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}\n"
"")
        self.frame_2.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_2.setFrameShadow(QFrame.Shadow.Raised)
        self.label_5 = QLabel(self.frame_2)
        self.label_5.setObjectName(u"label_5")
        self.label_5.setGeometry(QRect(10, 10, 61, 61))
        self.label_5.setStyleSheet(u"border-image: url(/home/gaspar/Desktop/Proyectito/torta.png)")
        self.label_9 = QLabel(self.frame_2)
        self.label_9.setObjectName(u"label_9")
        self.label_9.setGeometry(QRect(70, 10, 141, 17))
        self.label_9.setStyleSheet(u"QLabel {\n"
"	font: 700 9pt \"Noto Sans\";\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 14px;\n"
"    color: #000000;\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}")
        self.label_10 = QLabel(self.frame_2)
        self.label_10.setObjectName(u"label_10")
        self.label_10.setGeometry(QRect(160, 10, 54, 17))
        self.label_10.setStyleSheet(u"QLabel {\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 14px;\n"
"    color: #000000;\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}")
        self.lbl_promedio_grafica = QLabel(self.frame_2)
        self.lbl_promedio_grafica.setObjectName(u"lbl_promedio_grafica")
        self.lbl_promedio_grafica.setGeometry(QRect(100, 40, 54, 17))
        self.lbl_promedio_grafica.setStyleSheet(u"QLabel {\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12px;\n"
"    color: #000000;\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}")
        self.frame_3 = QFrame(Dialog)
        self.frame_3.setObjectName(u"frame_3")
        self.frame_3.setGeometry(QRect(580, 80, 201, 80))
        self.frame_3.setStyleSheet(u"QFrame {\n"
"    background-color: #f8fafc;\n"
"    border: 1px solid #cbd5e1;\n"
"    border-radius: 10px;\n"
"}\n"
"\n"
"QFrame QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}")
        self.frame_3.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_3.setFrameShadow(QFrame.Shadow.Raised)
        self.label_4 = QLabel(self.frame_3)
        self.label_4.setObjectName(u"label_4")
        self.label_4.setGeometry(QRect(0, 10, 54, 51))
        self.label_4.setStyleSheet(u"border-image: url(/home/gaspar/Desktop/Proyectito/cuidado.png)")
        self.label_11 = QLabel(self.frame_3)
        self.label_11.setObjectName(u"label_11")
        self.label_11.setGeometry(QRect(70, 10, 54, 17))
        self.label_11.setStyleSheet(u"QLabel {\n"
"	font: 700 9pt \"Noto Sans\";\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12px;\n"
"    color: #000000;\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}\n"
"font: 700 11pt \"Noto Sans\";")
        self.lbl_fallos_cantidad_grafica = QLabel(self.frame_3)
        self.lbl_fallos_cantidad_grafica.setObjectName(u"lbl_fallos_cantidad_grafica")
        self.lbl_fallos_cantidad_grafica.setGeometry(QRect(70, 40, 54, 17))
        self.lbl_fallos_cantidad_grafica.setStyleSheet(u"QLabel {\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12px;\n"
"    color: #000000;\n"
"    background-color: transparent;\n"
"    border: none;\n"
"}")
        self.listView_2 = QListView(Dialog)
        self.listView_2.setObjectName(u"listView_2")
        self.listView_2.setGeometry(QRect(10, 180, 281, 351))
        self.listView_2.setStyleSheet(u"background-color: rgb(2,132,199); \n"
"border-radius: 16px;\n"
"border: none;")
        self.listView_3 = QListView(Dialog)
        self.listView_3.setObjectName(u"listView_3")
        self.listView_3.setGeometry(QRect(300, 180, 501, 351))
        self.listView_3.setStyleSheet(u"background-color: rgb(2,132,199); \n"
"border-radius: 16px;\n"
"border: none;")
        self.comboBox = QComboBox(Dialog)
        self.comboBox.setObjectName(u"comboBox")
        self.comboBox.setGeometry(QRect(160, 370, 121, 25))
        self.listWidget = QListWidget(Dialog)
        self.listWidget.setObjectName(u"listWidget")
        self.listWidget.setGeometry(QRect(10, 230, 256, 192))
        self.listWidget.setStyleSheet(u"\n"
"border-left-color: rgb(220, 138, 221);\n"
"border-right-color: rgb(220, 138, 221);\n"
"alternate-background-color: rgb(220, 138, 221);\n"
"border-left-color: rgb(220, 138, 221);")
        self.listView_4 = QListView(Dialog)
        self.listView_4.setObjectName(u"listView_4")
        self.listView_4.setGeometry(QRect(20, 250, 256, 192))
        self.label_12 = QLabel(Dialog)
        self.label_12.setObjectName(u"label_12")
        self.label_12.setGeometry(QRect(10, 370, 151, 17))
        self.label_12.setStyleSheet(u"font: 700 12pt \"Noto Sans\";")
        self.Potencia = QTabWidget(Dialog)
        self.Potencia.setObjectName(u"Potencia")
        self.Potencia.setGeometry(QRect(310, 200, 481, 211))
        self.Potencia.setStyleSheet(u"QTabWidget#Potencia::pane {\n"
"    border: 4px solid #a855f7;\n"
"    border-radius: 10px;\n"
"    background-color: #ffffff;\n"
"    top: -1px;\n"
"}\n"
"\n"
"QTabWidget#Potencia > QWidget {\n"
"    background-color: #ffffff;\n"
"    border-radius: 10px;\n"
"}\n"
"\n"
"QTabWidget#Potencia QTabBar::tab {\n"
"    background-color: #e2e8f0;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12pt;\n"
"    padding: 6px 14px;\n"
"    border-top-left-radius: 8px;\n"
"    border-top-right-radius: 8px;\n"
"    margin-right: 4px;\n"
"}\n"
"\n"
"QTabWidget#Potencia QTabBar::tab:selected {\n"
"    background-color: #ffffff;\n"
"    color: #000000;\n"
"    border: 4px solid #a855f7;\n"
"    border-bottom-color: #ffffff;\n"
"    font-weight: bold;\n"
"}")
        self.tab = QWidget()
        self.tab.setObjectName(u"tab")
        self.verticalLayoutWidget = QWidget(self.tab)
        self.verticalLayoutWidget.setObjectName(u"verticalLayoutWidget")
        self.verticalLayoutWidget.setGeometry(QRect(0, 0, 481, 161))
        self.verticalLayout = QVBoxLayout(self.verticalLayoutWidget)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.Potencia.addTab(self.tab, "")
        self.tab_2 = QWidget()
        self.tab_2.setObjectName(u"tab_2")
        self.verticalLayoutWidget_2 = QWidget(self.tab_2)
        self.verticalLayoutWidget_2.setObjectName(u"verticalLayoutWidget_2")
        self.verticalLayoutWidget_2.setGeometry(QRect(-10, 0, 491, 161))
        self.verticalLayout_2 = QVBoxLayout(self.verticalLayoutWidget_2)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.Potencia.addTab(self.tab_2, "")
        self.frame_4 = QFrame(Dialog)
        self.frame_4.setObjectName(u"frame_4")
        self.frame_4.setGeometry(QRect(309, 419, 481, 101))
        self.frame_4.setStyleSheet(u"QFrame {\n"
"    background-color: #f8fafc;\n"
"    border: 4px solid #a855f7;\n"
"    border-radius: 10px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12pt;\n"
"}\n"
"\n"
"QFrame QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12pt;\n"
"}\n"
"\n"
"QFrame QListWidget {\n"
"    background-color: #ffffff;\n"
"    border: 4px solid #a855f7;\n"
"    border-radius: 10px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12pt;\n"
"    padding: 4px;\n"
"}\n"
"\n"
"QFrame QProgressBar {\n"
"    background-color: #e2e8f0;\n"
"    border: 4px solid #a855f7;\n"
"    border-radius: 10px;\n"
"    text-align: center;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12pt;\n"
"    min-height: 18px;\n"
"}\n"
"\n"
"QFrame QProgressBar::chunk {\n"
"    background-color: #a855f7;\n"
"    border-radius: 10px;\n"
"}")
        self.frame_4.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_4.setFrameShadow(QFrame.Shadow.Raised)
        self.widget = QWidget(Dialog)
        self.widget.setObjectName(u"widget")
        self.widget.setGeometry(QRect(10, 210, 281, 151))
        self.widget.setStyleSheet(u"QWidget {\n"
"    background-color: transparent;\n"
"    border: 4px solid #a855f7;\n"
"    border-radius: 10px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12pt;\n"
"}")
        self.label_13 = QLabel(self.widget)
        self.label_13.setObjectName(u"label_13")
        self.label_13.setGeometry(QRect(10, 10, 111, 31))
        self.label_13.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"    border-radius: 0px;\n"
"    color: #ffffff;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 11pt;\n"
"}")
        self.label_15 = QLabel(self.widget)
        self.label_15.setObjectName(u"label_15")
        self.label_15.setGeometry(QRect(10, 40, 221, 31))
        self.label_15.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"    border-radius: 0px;\n"
"    color: #ffffff;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 11pt;\n"
"}")
        self.label_16 = QLabel(self.widget)
        self.label_16.setObjectName(u"label_16")
        self.label_16.setGeometry(QRect(10, 70, 181, 31))
        self.label_16.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"    border-radius: 0px;\n"
"    color: #ffffff;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 11pt;\n"
"}")
        self.pushButton = QPushButton(self.widget)
        self.pushButton.setObjectName(u"pushButton")
        self.pushButton.setGeometry(QRect(0, 110, 281, 31))
        self.pushButton.setStyleSheet(u"alternate-background-color: rgb(220, 138, 221);\n"
"font: 700 italic 11pt \"Noto Sans\";\n"
"background-color: rgb(220, 138, 221);")
        self.lineEdit = QLineEdit(self.widget)
        self.lineEdit.setObjectName(u"lineEdit")
        self.lineEdit.setGeometry(QRect(100, 10, 113, 25))
        self.lineEdit.setStyleSheet(u"QLineEdit {\n"
"    background-color: #f8fafc;\n"
"    border: 1px solid #cbd5e1;\n"
"    border-radius: 3px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 11pt;\n"
"    padding: 2px 4px;\n"
"}")
        self.pushButton_2 = QPushButton(self.widget)
        self.pushButton_2.setObjectName(u"pushButton_2")
        self.pushButton_2.setGeometry(QRect(220, 10, 51, 21))
        self.pushButton_2.setStyleSheet(u"QPushButton {\n"
"    background-color: #f8fafc;\n"
"    border: 1px solid #94a3b8;\n"
"    border-radius: 3px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 11pt;\n"
"    padding: 2px 6px;\n"
"}\n"
"\n"
"QPushButton:hover {\n"
"    background-color: #e2e8f0;\n"
"}\n"
"\n"
"QPushButton:pressed {\n"
"    background-color: #cbd5e1;\n"
"}")
        self.doubleSpinBox = QDoubleSpinBox(self.widget)
        self.doubleSpinBox.setObjectName(u"doubleSpinBox")
        self.doubleSpinBox.setGeometry(QRect(210, 40, 62, 26))
        self.doubleSpinBox.setStyleSheet(u"QDoubleSpinBox {\n"
"    background-color: #f8fafc;\n"
"    border: 1px solid #cbd5e1;\n"
"    border-radius: 3px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 11pt;\n"
"    padding: 2px 4px;\n"
"}")
        self.spinBox = QSpinBox(self.widget)
        self.spinBox.setObjectName(u"spinBox")
        self.spinBox.setGeometry(QRect(200, 70, 42, 26))
        self.spinBox.setStyleSheet(u"QSpinBox {\n"
"    background-color: #f8fafc;\n"
"    border: 1px solid #cbd5e1;\n"
"    border-radius: 3px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 11pt;\n"
"    padding: 2px 4px;\n"
"}")
        self.label_14 = QLabel(Dialog)
        self.label_14.setObjectName(u"label_14")
        self.label_14.setGeometry(QRect(30, 190, 231, 17))
        self.label_14.setStyleSheet(u"QLabel {\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 14pt;\n"
"    font-weight: bold;\n"
"    background-color: transparent;\n"
"}")
        self.frame_informe = QFrame(Dialog)
        self.frame_informe.setObjectName(u"frame_informe")
        self.frame_informe.setGeometry(QRect(10, 410, 281, 111))
        self.frame_informe.setStyleSheet(u"QFrame#frame_informe {\n"
"    background-color: #f8fafc;\n"
"    border: 4px solid #a855f7;\n"
"    border-radius: 10px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 12pt;\n"
"    padding: 4px;\n"
"}\n"
"\n"
"QFrame#frame_informe QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"    border-radius: 0px;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 11pt;\n"
"}")
        self.frame_informe.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_informe.setFrameShadow(QFrame.Shadow.Raised)
        self.label_17 = QLabel(self.frame_informe)
        self.label_17.setObjectName(u"label_17")
        self.label_17.setGeometry(QRect(10, 10, 261, 91))
        self.label_17.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"    color: #000000;\n"
"    font-family: \"Noto Sans\";\n"
"    font-size: 13pt;\n"
"    font-weight: bold;\n"
"}")
        self.listView_4.raise_()
        self.listWidget.raise_()
        self.listView.raise_()
        self.label.raise_()
        self.label_2.raise_()
        self.label_3.raise_()
        self.frame.raise_()
        self.frame_2.raise_()
        self.frame_3.raise_()
        self.listView_2.raise_()
        self.listView_3.raise_()
        self.comboBox.raise_()
        self.label_12.raise_()
        self.Potencia.raise_()
        self.frame_4.raise_()
        self.label_14.raise_()
        self.widget.raise_()
        self.frame_informe.raise_()

        self.retranslateUi(Dialog)

        self.Potencia.setCurrentIndex(1)


        QMetaObject.connectSlotsByName(Dialog)
    # setupUi

    def retranslateUi(self, Dialog):
        Dialog.setWindowTitle(QCoreApplication.translate("Dialog", u"Dialog", None))
        self.label.setText(QCoreApplication.translate("Dialog", u"l", None))
        self.label_2.setText(QCoreApplication.translate("Dialog", u"Monitor de ocupacion", None))
        self.label_3.setText(QCoreApplication.translate("Dialog", u"del espectro radioelectrico.", None))
        self.label_6.setText("")
        self.label_7.setText(QCoreApplication.translate("Dialog", u"Canales", None))
        self.label_8.setText(QCoreApplication.translate("Dialog", u"TextLabel", None))
        self.lbl_catidad_canales_grafica.setText("")
        self.label_5.setText("")
        self.label_9.setText(QCoreApplication.translate("Dialog", u"Ocupacion de canal", None))
        self.label_10.setText("")
        self.lbl_promedio_grafica.setText("")
        self.label_4.setText("")
        self.label_11.setText(QCoreApplication.translate("Dialog", u"Fallas", None))
        self.lbl_fallos_cantidad_grafica.setText("")
        self.label_12.setText(QCoreApplication.translate("Dialog", u"Canal Selecionado", None))
        self.Potencia.setTabText(self.Potencia.indexOf(self.tab), QCoreApplication.translate("Dialog", u"Tab 1", None))
        self.Potencia.setTabText(self.Potencia.indexOf(self.tab_2), QCoreApplication.translate("Dialog", u"Tab 2", None))
        self.label_13.setText(QCoreApplication.translate("Dialog", u"Archivo CSV", None))
        self.label_15.setText(QCoreApplication.translate("Dialog", u"Umbral de potencia (dBm)", None))
        self.label_16.setText(QCoreApplication.translate("Dialog", u"Ventana prom. Movil", None))
        self.pushButton.setText(QCoreApplication.translate("Dialog", u"Analizar", None))
        self.pushButton_2.setText(QCoreApplication.translate("Dialog", u"...", None))
        self.label_14.setText(QCoreApplication.translate("Dialog", u"Paremetros de analisis", None))
        self.label_17.setText("")
    # retranslateUi

