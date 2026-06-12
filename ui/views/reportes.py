from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QComboBox, QMessageBox, QGroupBox, QFileDialog
)
from models.grupo import obtener_grupos
from utils.export import exportar_tareas_excel, exportar_calificaciones_excel, exportar_reporte_pdf


class ReportesView(QWidget):
    def __init__(self):
        super().__init__()
        self._crear_ui()

    def _crear_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        titulo = QLabel("Reportes")
        titulo.setObjectName("tituloSeccion")
        layout.addWidget(titulo)

        subtitulo = QLabel("Exporte datos en diferentes formatos")
        subtitulo.setObjectName("subtitulo")
        layout.addWidget(subtitulo)

        self.cmb_grupo = QComboBox()
        self.cmb_grupo.addItem("Todos los grupos", None)
        for g in obtener_grupos():
            self.cmb_grupo.addItem(f"{g['nombre']} ({g['materia']})", g["id"])
        self.cmb_grupo.setMinimumWidth(300)

        grupo_tareas = QGroupBox("Exportar Tareas")
        tareas_layout = QVBoxLayout(grupo_tareas)
        tareas_layout.addWidget(QLabel("Exporta la lista de tareas a Excel con su progreso de entrega."))
        tareas_layout.addWidget(self.cmb_grupo)
        btn_tareas = QPushButton("Exportar Tareas a Excel")
        btn_tareas.clicked.connect(self._exportar_tareas)
        tareas_layout.addWidget(btn_tareas)
        layout.addWidget(grupo_tareas)

        grupo_calif = QGroupBox("Exportar Calificaciones")
        calif_layout = QVBoxLayout(grupo_calif)
        calif_layout.addWidget(QLabel("Exporta las calificaciones por alumno y tarea a Excel."))
        btn_calif = QPushButton("Exportar Calificaciones a Excel")
        btn_calif.clicked.connect(self._exportar_calificaciones)
        calif_layout.addWidget(btn_calif)
        layout.addWidget(grupo_calif)

        grupo_pdf = QGroupBox("Exportar Informe PDF")
        pdf_layout = QVBoxLayout(grupo_pdf)
        pdf_layout.addWidget(QLabel("Genera un informe resumido en PDF con estadisticas generales."))
        btn_pdf = QPushButton("Generar Informe PDF")
        btn_pdf.clicked.connect(self._exportar_pdf)
        pdf_layout.addWidget(btn_pdf)
        layout.addWidget(grupo_pdf)

        layout.addStretch()

    def _exportar_tareas(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar Excel", "tareas.xlsx", "Excel (*.xlsx)"
        )
        if ruta:
            grupo_id = self.cmb_grupo.currentData()
            if exportar_tareas_excel(ruta, grupo_id):
                QMessageBox.information(self, "Exportacion", "Tareas exportadas exitosamente.")
            else:
                QMessageBox.critical(self, "Error", "No se pudo exportar las tareas.")

    def _exportar_calificaciones(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar Excel", "calificaciones.xlsx", "Excel (*.xlsx)"
        )
        if ruta:
            if exportar_calificaciones_excel(ruta):
                QMessageBox.information(self, "Exportacion", "Calificaciones exportadas exitosamente.")
            else:
                QMessageBox.critical(self, "Error", "No se pudo exportar las calificaciones.")

    def _exportar_pdf(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar PDF", "informe.pdf", "PDF (*.pdf)"
        )
        if ruta:
            if exportar_reporte_pdf(ruta):
                QMessageBox.information(self, "Exportacion", "Informe PDF generado exitosamente.")
            else:
                QMessageBox.critical(self, "Error", "No se pudo generar el informe PDF.")
