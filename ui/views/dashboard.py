from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PySide6.QtCore import Qt

from models.tarea import obtener_tareas_vencidas, obtener_tareas_proximas, obtener_tareas
from models.grupo import obtener_grupos


class DashboardView(QWidget):
    def __init__(self, refrescar_callback=None):
        super().__init__()
        self.refrescar_callback = refrescar_callback
        self._crear_ui()

    def cargar_datos(self):
        self._cargar_resumen()
        self._cargar_tareas_vencidas()
        self._cargar_tareas_proximas()

    def _crear_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        titulo = QLabel("Inicio")
        titulo.setObjectName("tituloSeccion")
        layout.addWidget(titulo)

        subtitulo = QLabel("Resumen general del estado de tareas")
        subtitulo.setObjectName("subtitulo")
        layout.addWidget(subtitulo)

        self.grid_resumen = QGridLayout()
        layout.addLayout(self.grid_resumen)

        vencidas_label = QLabel("Tareas Vencidas (sin entregar)")
        vencidas_label.setObjectName("tituloSeccion")
        vencidas_label.setStyleSheet("font-size: 16px; font-weight: 600; color: #000000; padding-top: 10px;")
        layout.addWidget(vencidas_label)

        self.tabla_vencidas = QTableWidget()
        self.tabla_vencidas.setColumnCount(4)
        self.tabla_vencidas.setHorizontalHeaderLabels(["Tarea", "Grupo", "Fecha Entrega", "Pendientes"])
        self.tabla_vencidas.horizontalHeader().setStretchLastSection(True)
        self.tabla_vencidas.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tabla_vencidas.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla_vencidas.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla_vencidas.setMaximumHeight(200)
        layout.addWidget(self.tabla_vencidas)

        proximas_label = QLabel("Proximas Entregas (7 dias)")
        proximas_label.setObjectName("tituloSeccion")
        proximas_label.setStyleSheet("font-size: 16px; font-weight: 600; color: #000000; padding-top: 8px;")
        layout.addWidget(proximas_label)

        self.tabla_proximas = QTableWidget()
        self.tabla_proximas.setColumnCount(5)
        self.tabla_proximas.setHorizontalHeaderLabels(["Tarea", "Grupo", "Tipo", "Fecha Entrega", "Pendientes"])
        self.tabla_proximas.horizontalHeader().setStretchLastSection(True)
        self.tabla_proximas.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tabla_proximas.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla_proximas.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.tabla_proximas, 1)

    def _crear_tarjeta(self, titulo, valor, color):
        frame = QFrame()
        frame.setFrameStyle(QFrame.StyledPanel)
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: #ffffff;
                border: 1px solid #cdd5df;
                border-left: 4px solid {color};
                border-radius: 10px;
                padding: 18px;
            }}
        """)
        frame_layout = QVBoxLayout(frame)
        frame_layout.setSpacing(4)
        lbl_valor = QLabel(str(valor))
        lbl_valor.setStyleSheet(f"font-size: 26px; font-weight: 700; color: #000000;")
        lbl_titulo = QLabel(titulo)
        lbl_titulo.setStyleSheet("font-size: 11px; font-weight: 500; color: #000000; text-transform: uppercase; letter-spacing: 0.5px;")
        frame_layout.addWidget(lbl_valor)
        frame_layout.addWidget(lbl_titulo)
        return frame

    def _cargar_resumen(self):
        while self.grid_resumen.count():
            item = self.grid_resumen.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        tareas = obtener_tareas()
        total_tareas = len(tareas)

        pendientes_total = 0
        entregados_total = 0
        grupos = obtener_grupos()
        for tarea in tareas:
            pendientes_total += (tarea["total_alumnos"] or 0) - (tarea["entregados"] or 0)
            entregados_total += (tarea["entregados"] or 0)

        total_asignaciones = pendientes_total + entregados_total
        porcentaje = round(entregados_total / total_asignaciones * 100, 1) if total_asignaciones > 0 else 0

        self.grid_resumen.addWidget(self._crear_tarjeta("Total Grupos", len(grupos), "#8db8d8"), 0, 0)
        self.grid_resumen.addWidget(self._crear_tarjeta("Total Tareas", total_tareas, "#a8c4d8"), 0, 1)
        self.grid_resumen.addWidget(self._crear_tarjeta("Cumplimiento", f"{porcentaje}%", "#98c8b0"), 0, 2)
        self.grid_resumen.addWidget(self._crear_tarjeta("Pendientes", pendientes_total, "#e8d4a0"), 0, 3)

    def _cargar_tareas_vencidas(self):
        vencidas = obtener_tareas_vencidas()
        self.tabla_vencidas.setRowCount(0)
        for tarea in vencidas:
            fila = self.tabla_vencidas.rowCount()
            self.tabla_vencidas.insertRow(fila)
            self.tabla_vencidas.setItem(fila, 0, QTableWidgetItem(tarea["titulo"]))
            self.tabla_vencidas.setItem(fila, 1, QTableWidgetItem(tarea["grupo_nombre"]))
            self.tabla_vencidas.setItem(fila, 2, QTableWidgetItem(tarea["fecha_entrega"]))
            self.tabla_vencidas.setItem(fila, 3, QTableWidgetItem(f"{tarea['pendientes']}/{tarea['total']}"))

    def _cargar_tareas_proximas(self):
        proximas = obtener_tareas_proximas()
        self.tabla_proximas.setRowCount(0)
        for tarea in proximas:
            fila = self.tabla_proximas.rowCount()
            self.tabla_proximas.insertRow(fila)
            self.tabla_proximas.setItem(fila, 0, QTableWidgetItem(tarea["titulo"]))
            self.tabla_proximas.setItem(fila, 1, QTableWidgetItem(tarea["grupo_nombre"]))
            self.tabla_proximas.setItem(fila, 2, QTableWidgetItem(tarea["tipo"].capitalize()))
            self.tabla_proximas.setItem(fila, 3, QTableWidgetItem(tarea["fecha_entrega"]))
            self.tabla_proximas.setItem(fila, 4, QTableWidgetItem(f"{tarea['pendientes']}/{tarea['total']}"))
