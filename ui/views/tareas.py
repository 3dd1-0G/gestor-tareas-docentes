from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QLabel,
    QComboBox, QAbstractItemView, QGroupBox, QDialog, QFormLayout,
    QSpinBox, QTextEdit, QDialogButtonBox, QSplitter, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from models.tarea import (
    obtener_tareas, crear_tarea, actualizar_tarea, eliminar_tarea,
    obtener_alumnos_tarea, actualizar_estado_alumno, obtener_estadisticas_tarea,
    obtener_tarea
)
from models.grupo import obtener_grupos
from ui.dialogs.tarea_dialog import TareaDialog
from ui.dialogs.calificar_qr_dialog import CalificarQRDialog, iniciar
from database.connection import DB_PATH


class TareasView(QWidget):
    def __init__(self):
        super().__init__()
        self.tarea_actual = None
        self._grupo_actual = None
        self._crear_ui()
        self._cargar_tareas()

    def _crear_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        titulo = QLabel("Gestion de Tareas")
        titulo.setObjectName("tituloSeccion")
        header.addWidget(titulo)
        header.addStretch()

        self.cmb_filtro_grupo = QComboBox()
        self.cmb_filtro_grupo.setMinimumWidth(200)
        self.cmb_filtro_grupo.currentIndexChanged.connect(self._al_cambiar_grupo)
        header.addWidget(QLabel("Grupo:"))
        header.addWidget(self.cmb_filtro_grupo)

        self.cmb_filtro_tipo = QComboBox()
        self.cmb_filtro_tipo.addItem("Todos los tipos", None)
        self.cmb_filtro_tipo.addItems(["tarea", "proyecto", "examen", "practica"])
        self.cmb_filtro_tipo.currentIndexChanged.connect(self._cargar_tareas)
        header.addWidget(QLabel("Tipo:"))
        header.addWidget(self.cmb_filtro_tipo)

        btn_nuevo = QPushButton("+ Nueva Tarea")
        btn_nuevo.clicked.connect(self._nueva_tarea)
        header.addWidget(btn_nuevo)
        layout.addLayout(header)

        splitter = QSplitter(Qt.Vertical)

        tabla_widget = QWidget()
        tabla_layout = QVBoxLayout(tabla_widget)
        tabla_layout.setContentsMargins(0, 0, 0, 0)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(7)
        self.tabla.setHorizontalHeaderLabels([
            "Titulo", "Grupo", "Tipo", "Fecha Entrega", "Prioridad",
            "Entregados", "Progreso"
        ])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.itemSelectionChanged.connect(self._cargar_detalle)
        tabla_layout.addWidget(self.tabla)

        footer = QHBoxLayout()
        footer.addStretch()
        btn_qr = QPushButton("Calificar QR")
        btn_qr.clicked.connect(self._calificar_qr)
        footer.addWidget(btn_qr)
        btn_editar = QPushButton("Editar")
        btn_editar.clicked.connect(self._editar_tarea)
        footer.addWidget(btn_editar)
        btn_eliminar = QPushButton("Eliminar")
        btn_eliminar.setObjectName("btnEliminar")
        btn_eliminar.clicked.connect(self._eliminar_tarea)
        footer.addWidget(btn_eliminar)
        tabla_layout.addLayout(footer)

        splitter.addWidget(tabla_widget)

        detalle_widget = QWidget()
        detalle_layout = QVBoxLayout(detalle_widget)
        detalle_layout.setContentsMargins(0, 10, 0, 0)

        self.lbl_detalle = QLabel("Seleccione una tarea para ver el detalle de alumnos")
        self.lbl_detalle.setObjectName("subtitulo")
        detalle_layout.addWidget(self.lbl_detalle)

        self.lbl_estadisticas = QLabel("")
        detalle_layout.addWidget(self.lbl_estadisticas)

        self.tabla_alumnos = QTableWidget()
        self.tabla_alumnos.setColumnCount(5)
        self.tabla_alumnos.setHorizontalHeaderLabels([
            "Apellido", "Nombre", "Estado", "Calificacion", "Comentario"
        ])
        self.tabla_alumnos.horizontalHeader().setStretchLastSection(True)
        self.tabla_alumnos.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_alumnos.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla_alumnos.setEditTriggers(QAbstractItemView.NoEditTriggers)
        detalle_layout.addWidget(self.tabla_alumnos, 1)

        acciones_detalle = QHBoxLayout()
        self.btn_entregado = QPushButton("Marcar Entregado")
        self.btn_entregado.clicked.connect(lambda: self._cambiar_estado("entregado"))
        acciones_detalle.addWidget(self.btn_entregado)

        self.btn_calificar = QPushButton("Calificar")
        self.btn_calificar.clicked.connect(self._calificar_alumno)
        acciones_detalle.addWidget(self.btn_calificar)

        self.btn_pendiente = QPushButton("Marcar Pendiente")
        self.btn_pendiente.setObjectName("btnSecundario")
        self.btn_pendiente.clicked.connect(lambda: self._cambiar_estado("pendiente"))
        acciones_detalle.addWidget(self.btn_pendiente)

        acciones_detalle.addStretch()
        detalle_layout.addLayout(acciones_detalle)

        splitter.addWidget(detalle_widget)
        splitter.setSizes([350, 300])
        layout.addWidget(splitter, 1)

    def _cargar_filtros(self):
        self.cmb_filtro_grupo.blockSignals(True)
        self.cmb_filtro_grupo.clear()
        grupos = obtener_grupos()
        for g in grupos:
            self.cmb_filtro_grupo.addItem(f"{g['nombre']} ({g['materia']})", g["id"])
        self.cmb_filtro_grupo.blockSignals(False)

        if self._grupo_actual is not None:
            idx = self.cmb_filtro_grupo.findData(self._grupo_actual)
            if idx >= 0:
                self.cmb_filtro_grupo.setCurrentIndex(idx)
        elif self.cmb_filtro_grupo.count() > 0:
            self._grupo_actual = self.cmb_filtro_grupo.itemData(0)

    def _al_cambiar_grupo(self):
        nuevo_grupo = self.cmb_filtro_grupo.currentData()
        if nuevo_grupo is not None and nuevo_grupo != self._grupo_actual:
            self._grupo_actual = nuevo_grupo
            self._cargar_tareas()

    def _cargar_tareas(self):
        self._cargar_filtros()

        if self._grupo_actual is None:
            self.tabla.setRowCount(0)
            self.tabla_alumnos.setRowCount(0)
            self.lbl_detalle.setText("No hay grupos disponibles")
            self.lbl_estadisticas.setText("")
            self.tarea_actual = None
            return

        tipo = self.cmb_filtro_tipo.currentText()
        tareas = obtener_tareas(self._grupo_actual, tipo if tipo != "Todos los tipos" else None)

        self.tabla.setRowCount(0)
        for tarea in tareas:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)
            self.tabla.setItem(fila, 0, QTableWidgetItem(tarea["titulo"]))
            self.tabla.setItem(fila, 1, QTableWidgetItem(tarea["grupo_nombre"]))
            self.tabla.setItem(fila, 2, QTableWidgetItem(tarea["tipo"].capitalize()))
            self.tabla.setItem(fila, 3, QTableWidgetItem(tarea["fecha_entrega"]))
            prioridad = tarea["prioridad"]
            item_prioridad = QTableWidgetItem(prioridad.capitalize())
            item_prioridad.setForeground(QColor("#000000"))
            if prioridad == "alta":
                item_prioridad.setBackground(QColor("#f0d8e0"))
            elif prioridad == "media":
                item_prioridad.setBackground(QColor("#f0e8d0"))
            else:
                item_prioridad.setBackground(QColor("#d0e8d8"))
            self.tabla.setItem(fila, 4, item_prioridad)

            total = tarea["total_alumnos"] or 0
            entregados = tarea["entregados"] or 0
            self.tabla.setItem(fila, 5, QTableWidgetItem(f"{entregados}/{total}"))

            porcentaje = round(entregados / total * 100, 1) if total > 0 else 0
            self.tabla.setItem(fila, 6, QTableWidgetItem(f"{porcentaje}%"))
            self.tabla.item(fila, 0).setData(Qt.UserRole, tarea["id"])

        self.tabla_alumnos.setRowCount(0)
        self.lbl_detalle.setText("Seleccione una tarea para ver el detalle de alumnos")
        self.lbl_estadisticas.setText("")
        self.tarea_actual = None

    def _cargar_detalle(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            return

        tarea_id = self.tabla.item(fila, 0).data(Qt.UserRole)
        self.tarea_actual = tarea_id

        tarea = obtener_tarea(tarea_id)
        if tarea:
            self.lbl_detalle.setText(f"Alumnos - {tarea['titulo']} ({tarea['grupo_nombre']})")

        estadisticas = obtener_estadisticas_tarea(tarea_id)
        self.lbl_estadisticas.setText(
            f"Total: {estadisticas['total']} | "
            f"Pendientes: {estadisticas['pendiente']} | "
            f"Entregados: {estadisticas['entregado']} | "
            f"Calificados: {estadisticas['calificado']} | "
            f"Completado: {estadisticas['porcentaje']}%"
        )

        alumnos = obtener_alumnos_tarea(tarea_id)
        self.tabla_alumnos.setRowCount(0)
        for alumno in alumnos:
            fila_a = self.tabla_alumnos.rowCount()
            self.tabla_alumnos.insertRow(fila_a)
            item_apellido = QTableWidgetItem(alumno["apellido"])
            item_nombre = QTableWidgetItem(alumno["nombre"])
            item_estado = QTableWidgetItem(alumno["estado"].capitalize())

            if alumno["estado"] == "pendiente":
                item_estado.setBackground(QColor("#f0d8e0"))
                item_estado.setForeground(QColor("#000000"))
            elif alumno["estado"] == "entregado":
                item_estado.setBackground(QColor("#f0e8d0"))
                item_estado.setForeground(QColor("#000000"))
            else:
                item_estado.setBackground(QColor("#d0e8d8"))
                item_estado.setForeground(QColor("#000000"))

            calif = str(alumno["calificacion"]) if alumno["calificacion"] is not None else "-"
            self.tabla_alumnos.setItem(fila_a, 0, item_apellido)
            self.tabla_alumnos.setItem(fila_a, 1, item_nombre)
            self.tabla_alumnos.setItem(fila_a, 2, item_estado)
            self.tabla_alumnos.setItem(fila_a, 3, QTableWidgetItem(calif))
            self.tabla_alumnos.setItem(fila_a, 4, QTableWidgetItem(alumno["comentario"] or "-"))
            self.tabla_alumnos.item(fila_a, 0).setData(Qt.UserRole, alumno["alumno_id"])

    def _nueva_tarea(self):
        dialog = TareaDialog(self)
        if dialog.exec():
            datos = dialog.obtener_datos()
            if not datos["titulo"]:
                QMessageBox.warning(self, "Error", "El titulo es obligatorio.")
                return
            crear_tarea(**datos)
            self._cargar_tareas()

    def _editar_tarea(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            return
        tarea_id = self.tabla.item(fila, 0).data(Qt.UserRole)
        tarea = obtener_tarea(tarea_id)
        if not tarea:
            return

        dialog = TareaDialog(self, tarea)
        if dialog.exec():
            datos = dialog.obtener_datos()
            if not datos["titulo"]:
                QMessageBox.warning(self, "Error", "El titulo es obligatorio.")
                return
            actualizar_tarea(tarea_id, **datos)
            self._cargar_tareas()

    def _eliminar_tarea(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            return
        tarea_id = self.tabla.item(fila, 0).data(Qt.UserRole)
        titulo = self.tabla.item(fila, 0).text()

        resp = QMessageBox.warning(
            self, "Confirmar",
            f"Eliminar la tarea '{titulo}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        if resp == QMessageBox.Yes:
            eliminar_tarea(tarea_id)
            self._cargar_tareas()

    def _calificar_qr(self):
        if not self.tarea_actual:
            QMessageBox.warning(self, "Error", "Seleccione una tarea primero.")
            return
        tarea = obtener_tarea(self.tarea_actual)
        if not tarea:
            return

        main_window = self.window()
        acceso_view = main_window.stacked.widget(6)
        raw = acceso_view.lbl_url.text()
        url_base = None
        for line in raw.split("\n"):
            stripped = line.strip()
            if stripped.startswith("http"):
                url_base = stripped
                break
        if not url_base:
            QMessageBox.warning(self, "Servidor no activo",
                "Debe activar el servidor en la seccion 'Acceso' antes de usar esta funcion.")
            return

        iniciar(self.tarea_actual, tarea["grupo_id"], DB_PATH, url_base)
        dialog = CalificarQRDialog(self, self.tarea_actual, tarea["grupo_id"])
        dialog.exec()
        self._cargar_detalle()
        self._cargar_tareas()
        if not self.tarea_actual:
            return
        fila_a = self.tabla_alumnos.currentRow()
        if fila_a < 0:
            return
        alumno_id = self.tabla_alumnos.item(fila_a, 0).data(Qt.UserRole)
        actualizar_estado_alumno(self.tarea_actual, alumno_id, estado)
        self._cargar_detalle()
        self._cargar_tareas()

    def _calificar_alumno(self):
        if not self.tarea_actual:
            return
        fila_a = self.tabla_alumnos.currentRow()
        if fila_a < 0:
            return
        alumno_id = self.tabla_alumnos.item(fila_a, 0).data(Qt.UserRole)
        nombre = f"{self.tabla_alumnos.item(fila_a, 1).text()} {self.tabla_alumnos.item(fila_a, 0).text()}"

        dialog = CalificarDialog(self, nombre)
        if dialog.exec():
            datos = dialog.obtener_datos()
            actualizar_estado_alumno(
                self.tarea_actual, alumno_id, "calificado",
                datos["calificacion"], datos["comentario"]
            )
            self._cargar_detalle()
            self._cargar_tareas()


class CalificarDialog(QDialog):
    def __init__(self, parent=None, nombre_alumno=""):
        super().__init__(parent)
        self.setWindowTitle(f"Calificar - {nombre_alumno}")
        self.setMinimumWidth(350)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.spin_calificacion = QSpinBox()
        self.spin_calificacion.setRange(0, 10)
        self.spin_calificacion.setValue(7)
        form.addRow("Calificacion (0-10):", self.spin_calificacion)

        self.txt_comentario = QTextEdit()
        self.txt_comentario.setMaximumHeight(100)
        form.addRow("Comentario:", self.txt_comentario)

        layout.addLayout(form)

        botones = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        botones.accepted.connect(self.accept)
        botones.rejected.connect(self.reject)
        layout.addWidget(botones)

    def obtener_datos(self):
        return {
            "calificacion": self.spin_calificacion.value(),
            "comentario": self.txt_comentario.toPlainText().strip(),
        }
