from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QHeaderView, QLabel,
    QComboBox, QAbstractItemView, QPushButton, QSpinBox,
    QFrame
)
from PySide6.QtCore import Qt

from models.alumno import obtener_alumnos, obtener_progreso_alumno
from models.grupo import obtener_grupos
from server.server import ServidorThread


class AccesoView(QWidget):
    def __init__(self):
        super().__init__()
        self._grupo_actual = None
        self._servidor_thread = None
        self._crear_ui()
        self._cargar_alumnos()

    def _crear_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        titulo = QLabel("Acceso a Alumnos")
        titulo.setObjectName("tituloSeccion")
        header.addWidget(titulo)
        header.addStretch()

        lbl_filtro = QLabel("Grupo:")
        header.addWidget(lbl_filtro)
        self.cmb_filtro = QComboBox()
        self.cmb_filtro.setMinimumWidth(200)
        self.cmb_filtro.currentIndexChanged.connect(self._al_cambiar_grupo)
        header.addWidget(self.cmb_filtro)

        layout.addLayout(header)

        subtitulo = QLabel("Lista de alumnos del grupo seleccionado")
        subtitulo.setObjectName("subtitulo")
        layout.addWidget(subtitulo)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(5)
        self.tabla.setHorizontalHeaderLabels([
            "Apellido", "Nombre", "Grupo", "Email", "Progreso"
        ])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.tabla, 1)

        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e8e3dc;
                border-radius: 10px;
                padding: 16px;
            }
        """)
        panel_layout = QHBoxLayout(panel)
        panel_layout.setContentsMargins(16, 12, 16, 12)

        lbl_servidor = QLabel("Servidor de Acceso")
        lbl_servidor.setStyleSheet("font-weight: 600; font-size: 13px; color: #000000; border: none;")
        panel_layout.addWidget(lbl_servidor)

        panel_layout.addSpacing(16)

        lbl_puerto = QLabel("Puerto:")
        lbl_puerto.setStyleSheet("border: none; color: #000000;")
        panel_layout.addWidget(lbl_puerto)

        self.spin_puerto = QSpinBox()
        self.spin_puerto.setRange(1024, 65535)
        self.spin_puerto.setValue(8080)
        self.spin_puerto.setFixedWidth(100)
        panel_layout.addWidget(self.spin_puerto)

        panel_layout.addSpacing(12)

        self.btn_servidor = QPushButton("Activar Servidor")
        self.btn_servidor.clicked.connect(self._toggle_servidor)
        panel_layout.addWidget(self.btn_servidor)

        self.lbl_url = QLabel("")
        self.lbl_url.setStyleSheet("border: none; color: #000000; font-weight: 500; padding-left: 12px;")
        self.lbl_url.setWordWrap(True)
        panel_layout.addWidget(self.lbl_url, 1)

        layout.addWidget(panel)

    def _toggle_servidor(self):
        if self._servidor_thread and self._servidor_thread.isRunning():
            self._detener_servidor()
        else:
            self._iniciar_servidor()

    def _iniciar_servidor(self):
        puerto = self.spin_puerto.value()
        self.spin_puerto.setEnabled(False)
        self.btn_servidor.setText("Detener Servidor")
        self.btn_servidor.setObjectName("btnEliminar")
        self.btn_servidor.style().unpolish(self.btn_servidor)
        self.btn_servidor.style().polish(self.btn_servidor)
        self.lbl_url.setText("Iniciando...")

        self._servidor_thread = ServidorThread(puerto)
        self._servidor_thread.iniciado.connect(self._servidor_iniciado)
        self._servidor_thread.error.connect(self._servidor_error)
        self._servidor_thread.start()

    def _detener_servidor(self):
        if self._servidor_thread:
            self._servidor_thread.detener()
            self._servidor_thread.quit()
            self._servidor_thread.wait(3000)
            self._servidor_thread = None

        self.spin_puerto.setEnabled(True)
        self.btn_servidor.setText("Activar Servidor")
        self.btn_servidor.setObjectName("")
        self.btn_servidor.style().unpolish(self.btn_servidor)
        self.btn_servidor.style().polish(self.btn_servidor)
        self.lbl_url.setText("Servidor detenido")

    def _servidor_iniciado(self, url):
        self.lbl_url.setText(url)

    def _servidor_error(self, mensaje):
        self.lbl_url.setText(mensaje)
        self._detener_servidor()

    def _cargar_filtro_grupos(self):
        self.cmb_filtro.blockSignals(True)
        self.cmb_filtro.clear()
        grupos = obtener_grupos()
        for g in grupos:
            self.cmb_filtro.addItem(f"{g['nombre']} ({g['materia']})", g["id"])
        self.cmb_filtro.blockSignals(False)

        if self._grupo_actual is not None:
            idx = self.cmb_filtro.findData(self._grupo_actual)
            if idx >= 0:
                self.cmb_filtro.setCurrentIndex(idx)
        elif self.cmb_filtro.count() > 0:
            self._grupo_actual = self.cmb_filtro.itemData(0)

    def _al_cambiar_grupo(self):
        nuevo_grupo = self.cmb_filtro.currentData()
        if nuevo_grupo is not None and nuevo_grupo != self._grupo_actual:
            self._grupo_actual = nuevo_grupo
            self._cargar_alumnos()

    def _cargar_alumnos(self):
        self._cargar_filtro_grupos()

        if self._grupo_actual is None:
            self.tabla.setRowCount(0)
            return

        alumnos = obtener_alumnos(self._grupo_actual)
        self.tabla.setRowCount(0)
        for alumno in alumnos:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)
            self.tabla.setItem(fila, 0, QTableWidgetItem(alumno["apellido"]))
            self.tabla.setItem(fila, 1, QTableWidgetItem(alumno["nombre"]))
            self.tabla.setItem(fila, 2, QTableWidgetItem(alumno["grupo_nombre"]))
            self.tabla.setItem(fila, 3, QTableWidgetItem(alumno["email"] or "-"))

            progreso = obtener_progreso_alumno(alumno["id"])
            texto_progreso = f"{progreso['porcentaje_completado']}% ({progreso['entregado'] + progreso['calificado']}/{progreso['total']})"
            self.tabla.setItem(fila, 4, QTableWidgetItem(texto_progreso))
