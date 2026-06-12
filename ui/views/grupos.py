from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QLabel, QAbstractItemView
)
from PySide6.QtCore import Qt

from models.grupo import obtener_grupos, crear_grupo, actualizar_grupo, eliminar_grupo
from ui.dialogs.grupo_dialog import GrupoDialog


class GruposView(QWidget):
    def __init__(self):
        super().__init__()
        self._crear_ui()
        self._cargar_grupos()

    def _crear_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        titulo = QLabel("Gestion de Grupos")
        titulo.setObjectName("tituloSeccion")
        header.addWidget(titulo)
        header.addStretch()

        btn_nuevo = QPushButton("+ Nuevo Grupo")
        btn_nuevo.clicked.connect(self._nuevo_grupo)
        header.addWidget(btn_nuevo)

        layout.addLayout(header)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["Nombre", "Materia", "Periodo", "Descripcion"])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.doubleClicked.connect(self._editar_grupo)
        layout.addWidget(self.tabla, 1)

        footer = QHBoxLayout()
        footer.addStretch()
        btn_editar = QPushButton("Editar")
        btn_editar.clicked.connect(self._editar_grupo)
        footer.addWidget(btn_editar)

        btn_eliminar = QPushButton("Eliminar")
        btn_eliminar.setObjectName("btnEliminar")
        btn_eliminar.clicked.connect(self._eliminar_grupo)
        footer.addWidget(btn_eliminar)
        layout.addLayout(footer)

    def _cargar_grupos(self):
        self.tabla.setRowCount(0)
        grupos = obtener_grupos()
        for grupo in grupos:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)
            self.tabla.setItem(fila, 0, QTableWidgetItem(grupo["nombre"]))
            self.tabla.setItem(fila, 1, QTableWidgetItem(grupo["materia"]))
            self.tabla.setItem(fila, 2, QTableWidgetItem(grupo["periodo"] or "-"))
            self.tabla.setItem(fila, 3, QTableWidgetItem(grupo["descripcion"] or "-"))
            self.tabla.item(fila, 0).setData(Qt.UserRole, grupo["id"])

    def _nuevo_grupo(self):
        dialog = GrupoDialog(self)
        if dialog.exec():
            datos = dialog.obtener_datos()
            if not datos["nombre"] or not datos["materia"]:
                QMessageBox.warning(self, "Error", "Nombre y Materia son obligatorios.")
                return
            crear_grupo(**datos)
            self._cargar_grupos()

    def _editar_grupo(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            return
        grupo_id = self.tabla.item(fila, 0).data(Qt.UserRole)
        grupo = {"id": grupo_id}
        for col, campo in enumerate(["nombre", "materia", "periodo", "descripcion"]):
            item = self.tabla.item(fila, col)
            grupo[campo] = item.text() if item and item.text() != "-" else ""

        dialog = GrupoDialog(self, grupo)
        if dialog.exec():
            datos = dialog.obtener_datos()
            if not datos["nombre"] or not datos["materia"]:
                QMessageBox.warning(self, "Error", "Nombre y Materia son obligatorios.")
                return
            actualizar_grupo(grupo_id, **datos)
            self._cargar_grupos()

    def _eliminar_grupo(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            return
        grupo_id = self.tabla.item(fila, 0).data(Qt.UserRole)
        nombre = self.tabla.item(fila, 0).text()

        resp = QMessageBox.warning(
            self, "Confirmar",
            f"Eliminar el grupo '{nombre}'?\nSe eliminaran tambien todos los alumnos y tareas asociados.",
            QMessageBox.Yes | QMessageBox.No
        )
        if resp == QMessageBox.Yes:
            eliminar_grupo(grupo_id)
            self._cargar_grupos()
