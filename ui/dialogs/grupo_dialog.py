from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QTextEdit,
    QDialogButtonBox, QLabel
)


class GrupoDialog(QDialog):
    def __init__(self, parent=None, grupo=None):
        super().__init__(parent)
        self.grupo = grupo
        self.setWindowTitle("Editar Grupo" if grupo else "Nuevo Grupo")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.txt_nombre = QLineEdit()
        self.txt_materia = QLineEdit()
        self.txt_descripcion = QTextEdit()
        self.txt_descripcion.setMaximumHeight(80)
        self.txt_periodo = QLineEdit()

        form.addRow("Nombre:", self.txt_nombre)
        form.addRow("Materia:", self.txt_materia)
        form.addRow("Descripcion:", self.txt_descripcion)
        form.addRow("Periodo:", self.txt_periodo)

        layout.addLayout(form)

        botones = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        botones.accepted.connect(self.accept)
        botones.rejected.connect(self.reject)
        layout.addWidget(botones)

        if grupo:
            self.txt_nombre.setText(grupo["nombre"])
            self.txt_materia.setText(grupo["materia"])
            self.txt_descripcion.setPlainText(grupo["descripcion"] or "")
            self.txt_periodo.setText(grupo["periodo"] or "")

    def obtener_datos(self):
        return {
            "nombre": self.txt_nombre.text().strip(),
            "materia": self.txt_materia.text().strip(),
            "descripcion": self.txt_descripcion.toPlainText().strip(),
            "periodo": self.txt_periodo.text().strip(),
        }
