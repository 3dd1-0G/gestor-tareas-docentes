from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QTextEdit,
    QComboBox, QDateEdit, QDialogButtonBox, QLabel
)
from PySide6.QtCore import QDate
from models.grupo import obtener_grupos


class TareaDialog(QDialog):
    def __init__(self, parent=None, tarea=None):
        super().__init__(parent)
        self.tarea = tarea
        self.setWindowTitle("Editar Tarea" if tarea else "Nueva Tarea")
        self.setMinimumWidth(450)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.cmb_grupo = QComboBox()
        grupos = obtener_grupos()
        for g in grupos:
            self.cmb_grupo.addItem(f"{g['nombre']} ({g['materia']})", g["id"])

        self.txt_titulo = QLineEdit()

        self.txt_descripcion = QTextEdit()
        self.txt_descripcion.setMaximumHeight(100)

        self.cmb_tipo = QComboBox()
        self.cmb_tipo.addItems(["tarea", "proyecto", "examen", "practica"])

        self.date_entrega = QDateEdit()
        self.date_entrega.setCalendarPopup(True)
        self.date_entrega.setDate(QDate.currentDate().addDays(7))

        self.cmb_prioridad = QComboBox()
        self.cmb_prioridad.addItems(["alta", "media", "baja"])

        form.addRow("Grupo:", self.cmb_grupo)
        form.addRow("Titulo:", self.txt_titulo)
        form.addRow("Descripcion:", self.txt_descripcion)
        form.addRow("Tipo:", self.cmb_tipo)
        form.addRow("Fecha de entrega:", self.date_entrega)
        form.addRow("Prioridad:", self.cmb_prioridad)

        layout.addLayout(form)

        botones = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        botones.accepted.connect(self.accept)
        botones.rejected.connect(self.reject)
        layout.addWidget(botones)

        if tarea:
            idx = self.cmb_grupo.findData(tarea["grupo_id"])
            if idx >= 0:
                self.cmb_grupo.setCurrentIndex(idx)
            self.txt_titulo.setText(tarea["titulo"])
            self.txt_descripcion.setPlainText(tarea["descripcion"] or "")
            idx_tipo = self.cmb_tipo.findText(tarea["tipo"])
            if idx_tipo >= 0:
                self.cmb_tipo.setCurrentIndex(idx_tipo)
            self.date_entrega.setDate(QDate.fromString(tarea["fecha_entrega"], "yyyy-MM-dd"))
            idx_pri = self.cmb_prioridad.findText(tarea["prioridad"])
            if idx_pri >= 0:
                self.cmb_prioridad.setCurrentIndex(idx_pri)

    def obtener_datos(self):
        return {
            "grupo_id": self.cmb_grupo.currentData(),
            "titulo": self.txt_titulo.text().strip(),
            "descripcion": self.txt_descripcion.toPlainText().strip(),
            "tipo": self.cmb_tipo.currentText(),
            "fecha_entrega": self.date_entrega.date().toString("yyyy-MM-dd"),
            "prioridad": self.cmb_prioridad.currentText(),
        }
