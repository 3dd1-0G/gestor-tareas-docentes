from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QLabel,
    QComboBox, QAbstractItemView
)
from PySide6.QtCore import Qt

from models.alumno import (
    obtener_alumnos, crear_alumno, actualizar_alumno,
    eliminar_alumno, obtener_progreso_alumno
)
from models.grupo import obtener_grupos
from ui.dialogs.alumno_dialog import AlumnoDialog


class AlumnosView(QWidget):
    def __init__(self):
        super().__init__()
        self._grupo_actual = None
        self._crear_ui()
        self._cargar_alumnos()

    def _crear_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        titulo = QLabel("Gestion de Alumnos")
        titulo.setObjectName("tituloSeccion")
        header.addWidget(titulo)
        header.addStretch()

        lbl_filtro = QLabel("Grupo:")
        header.addWidget(lbl_filtro)
        self.cmb_filtro = QComboBox()
        self.cmb_filtro.setMinimumWidth(200)
        self.cmb_filtro.currentIndexChanged.connect(self._al_cambiar_grupo)
        header.addWidget(self.cmb_filtro)

        btn_nuevo = QPushButton("+ Nuevo Alumno")
        btn_nuevo.clicked.connect(self._nuevo_alumno)
        header.addWidget(btn_nuevo)

        layout.addLayout(header)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(5)
        self.tabla.setHorizontalHeaderLabels(["Apellido", "Nombre", "Grupo", "Email", "Progreso"])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.doubleClicked.connect(self._editar_alumno)
        layout.addWidget(self.tabla, 1)

        footer = QHBoxLayout()
        footer.addStretch()
        btn_editar = QPushButton("Editar")
        btn_editar.clicked.connect(self._editar_alumno)
        footer.addWidget(btn_editar)

        btn_eliminar = QPushButton("Eliminar")
        btn_eliminar.setObjectName("btnEliminar")
        btn_eliminar.clicked.connect(self._eliminar_alumno)
        footer.addWidget(btn_eliminar)
        layout.addLayout(footer)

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
            self.tabla.item(fila, 0).setData(Qt.UserRole, alumno["id"])

    def _nuevo_alumno(self):
        dialog = AlumnoDialog(self)
        if dialog.exec():
            datos = dialog.obtener_datos()
            if not datos["nombre"] or not datos["apellido"]:
                QMessageBox.warning(self, "Error", "Nombre y Apellido son obligatorios.")
                return
            crear_alumno(**datos)
            self._cargar_alumnos()

    def _editar_alumno(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            return
        alumno_id = self.tabla.item(fila, 0).data(Qt.UserRole)

        from models.alumno import obtener_alumno
        alumno = obtener_alumno(alumno_id)
        if not alumno:
            return

        dialog = AlumnoDialog(self, alumno)
        if dialog.exec():
            datos = dialog.obtener_datos()
            if not datos["nombre"] or not datos["apellido"]:
                QMessageBox.warning(self, "Error", "Nombre y Apellido son obligatorios.")
                return
            actualizar_alumno(alumno_id, **datos)
            self._cargar_alumnos()

    def _eliminar_alumno(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            return
        alumno_id = self.tabla.item(fila, 0).data(Qt.UserRole)
        nombre = f"{self.tabla.item(fila, 0).text()}, {self.tabla.item(fila, 1).text()}"

        resp = QMessageBox.warning(
            self, "Confirmar",
            f"Eliminar al alumno '{nombre}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        if resp == QMessageBox.Yes:
            eliminar_alumno(alumno_id)
            self._cargar_alumnos()
