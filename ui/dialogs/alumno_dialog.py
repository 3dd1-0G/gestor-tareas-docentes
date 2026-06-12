from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QComboBox,
    QDialogButtonBox, QLabel
)
from models.grupo import obtener_grupos


class AlumnoDialog(QDialog):
    def __init__(self, parent=None, alumno=None):
        super().__init__(parent)
        self.alumno = alumno
        self.setWindowTitle("Editar Alumno" if alumno else "Nuevo Alumno")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.cmb_grupo = QComboBox()
        grupos = obtener_grupos()
        for g in grupos:
            self.cmb_grupo.addItem(f"{g['nombre']} ({g['materia']})", g["id"])

        self.txt_nombre = QLineEdit()
        self.txt_apellido = QLineEdit()
        self.txt_email = QLineEdit()

        form.addRow("Grupo:", self.cmb_grupo)
        form.addRow("Nombre:", self.txt_nombre)
        form.addRow("Apellido:", self.txt_apellido)
        form.addRow("Email:", self.txt_email)

        layout.addLayout(form)

        botones = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        botones.accepted.connect(self.accept)
        botones.rejected.connect(self.reject)
        layout.addWidget(botones)

        if alumno:
            idx = self.cmb_grupo.findData(alumno["grupo_id"])
            if idx >= 0:
                self.cmb_grupo.setCurrentIndex(idx)
            self.txt_nombre.setText(alumno["nombre"])
            self.txt_apellido.setText(alumno["apellido"])
            self.txt_email.setText(alumno["email"] or "")

    def obtener_datos(self):
        return {
            "grupo_id": self.cmb_grupo.currentData(),
            "nombre": self.txt_nombre.text().strip(),
            "apellido": self.txt_apellido.text().strip(),
            "email": self.txt_email.text().strip(),
        }
