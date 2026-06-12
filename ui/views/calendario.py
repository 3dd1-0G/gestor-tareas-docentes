from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QCalendarWidget, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QComboBox
)
from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QTextCharFormat, QColor

from models.tarea import obtener_tareas_por_mes
from models.grupo import obtener_grupos


class CalendarioView(QWidget):
    def __init__(self):
        super().__init__()
        self.tareas_mes = {}
        self._crear_ui()

    def _crear_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        panel_izq = QVBoxLayout()
        titulo = QLabel("Calendario de Tareas")
        titulo.setObjectName("tituloSeccion")
        panel_izq.addWidget(titulo)

        self.calendario = QCalendarWidget()
        self.calendario.setGridVisible(True)
        self.calendario.clicked.connect(self._fecha_seleccionada)
        self.calendario.currentPageChanged.connect(self._cargar_mes)
        panel_izq.addWidget(self.calendario)
        layout.addLayout(panel_izq, 1)

        panel_der = QVBoxLayout()
        self.lbl_fecha = QLabel("Seleccione una fecha")
        self.lbl_fecha.setObjectName("tituloSeccion")
        self.lbl_fecha.setStyleSheet("font-size: 16px; font-weight: 600; color: #000000;")
        panel_der.addWidget(self.lbl_fecha)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["Titulo", "Grupo", "Tipo", "Prioridad"])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        panel_der.addWidget(self.tabla, 1)

        layout.addLayout(panel_der, 2)

        self._cargar_mes()

    def _cargar_mes(self):
        fecha = self.calendario.selectedDate()
        self.tareas_mes = {}
        tareas = obtener_tareas_por_mes(fecha.year(), fecha.month())

        fmt_default = QTextCharFormat()
        fmt_default.setForeground(QColor("#000000"))
        fmt_alta = QTextCharFormat()
        fmt_alta.setBackground(QColor("#f0d8e0"))
        fmt_alta.setForeground(QColor("#000000"))
        fmt_media = QTextCharFormat()
        fmt_media.setBackground(QColor("#f0e8d0"))
        fmt_media.setForeground(QColor("#000000"))
        fmt_baja = QTextCharFormat()
        fmt_baja.setBackground(QColor("#d0e8d8"))
        fmt_baja.setForeground(QColor("#000000"))

        self.calendario.setDateTextFormat(QDate(), fmt_default)

        for tarea in tareas:
            fecha_tarea = QDate.fromString(tarea["fecha_entrega"], "yyyy-MM-dd")
            if tarea["prioridad"] == "alta":
                self.calendario.setDateTextFormat(fecha_tarea, fmt_alta)
            elif tarea["prioridad"] == "media":
                self.calendario.setDateTextFormat(fecha_tarea, fmt_media)
            else:
                self.calendario.setDateTextFormat(fecha_tarea, fmt_baja)

            key = tarea["fecha_entrega"]
            if key not in self.tareas_mes:
                self.tareas_mes[key] = []
            self.tareas_mes[key].append(tarea)

        self._fecha_seleccionada(self.calendario.selectedDate())

    def _fecha_seleccionada(self, fecha):
        self.lbl_fecha.setText(f"Tareas para {fecha.toString('dd/MM/yyyy')}")
        self.tabla.setRowCount(0)

        key = fecha.toString("yyyy-MM-dd")
        tareas = self.tareas_mes.get(key, [])
        for tarea in tareas:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)
            self.tabla.setItem(fila, 0, QTableWidgetItem(tarea["titulo"]))
            self.tabla.setItem(fila, 1, QTableWidgetItem(tarea["grupo_nombre"]))
            self.tabla.setItem(fila, 2, QTableWidgetItem(tarea["tipo"].capitalize()))
            prioridad = tarea["prioridad"]
            item_pri = QTableWidgetItem(prioridad.capitalize())
            item_pri.setForeground(QColor("#000000"))
            if prioridad == "alta":
                item_pri.setBackground(QColor("#f0d8e0"))
            elif prioridad == "media":
                item_pri.setBackground(QColor("#f0e8d0"))
            else:
                item_pri.setBackground(QColor("#d0e8d8"))
            self.tabla.setItem(fila, 3, item_pri)
