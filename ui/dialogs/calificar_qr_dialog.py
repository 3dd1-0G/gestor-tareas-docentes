import uuid
import sqlite3
from io import BytesIO

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QMessageBox, QLineEdit
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

import qrcode
from qrcode.image.pil import PilImage

DB_PATH = None
_servidor_url = None


class CalificarQRDialog(QDialog):
    def __init__(self, parent=None, tarea_id=None, grupo_id=None):
        super().__init__(parent)
        self.tarea_id = tarea_id
        self.grupo_id = grupo_id
        self._token = str(uuid.uuid4())[:8]

        self.setWindowTitle("Calificar desde el Telefono")
        self.setMinimumSize(820, 540)
        self.setStyleSheet("QDialog { background-color: #f3f6fb; }")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        titulo = QLabel("Calificar desde el Telefono")
        titulo.setStyleSheet("font-size: 20px; font-weight: 700; color: #000000;")
        layout.addWidget(titulo)

        instruccion = QLabel("Escanea este codigo QR con la camara de tu telefono\npara abrir el calificador de alumnos.")
        instruccion.setAlignment(Qt.AlignCenter)
        instruccion.setWordWrap(True)
        instruccion.setStyleSheet("font-size: 14px; color: #000000; padding: 4px 0;")
        layout.addWidget(instruccion)

        columnas = QHBoxLayout()
        columnas.setSpacing(16)

        qr_frame = QFrame()
        qr_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 2px solid #cdd5df;
                border-radius: 12px;
                padding: 20px;
            }
        """)
        qr_layout = QVBoxLayout(qr_frame)
        qr_layout.setAlignment(Qt.AlignCenter)

        url = f"{_servidor_url}/docente?token={self._token}"
        qr_img = qrcode.make(url, image_factory=PilImage, box_size=7, border=4)
        buf = BytesIO()
        qr_img.save(buf, format="PNG")
        buf.seek(0)

        pixmap = QPixmap()
        pixmap.loadFromData(buf.read())
        pixmap = pixmap.scaled(300, 300, Qt.KeepAspectRatio, Qt.FastTransformation)

        qr_label = QLabel()
        qr_label.setPixmap(pixmap)
        qr_label.setAlignment(Qt.AlignCenter)
        qr_label.setFixedSize(300, 300)
        qr_layout.addWidget(qr_label)

        token_label = QLabel(f"Token: {self._token}")
        token_label.setAlignment(Qt.AlignCenter)
        token_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #000000; margin-top: 10px;")
        qr_layout.addWidget(token_label)

        columnas.addWidget(qr_frame)

        acceso_frame = QFrame()
        acceso_frame.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #cdd5df;
                border-radius: 8px;
                padding: 14px 18px;
            }
        """)
        acceso_layout = QVBoxLayout(acceso_frame)
        acceso_layout.setContentsMargins(14, 12, 14, 12)
        acceso_layout.setSpacing(8)

        lbl_acceso = QLabel("Acceso Manual")
        lbl_acceso.setStyleSheet("font-size: 15px; font-weight: 600; color: #000000;")
        acceso_layout.addWidget(lbl_acceso)

        lbl_ayuda = QLabel("Si no puedes escanear el QR, abre esta URL en tu telefono:")
        lbl_ayuda.setWordWrap(True)
        lbl_ayuda.setStyleSheet("font-size: 13px; color: #000000;")
        acceso_layout.addWidget(lbl_ayuda)

        self.txt_url = QLineEdit(url)
        self.txt_url.setReadOnly(True)
        self.txt_url.setCursorPosition(0)
        self.txt_url.setMinimumHeight(34)
        self.txt_url.setStyleSheet("""
            QLineEdit {
                font-size: 14px; color: #000000; background: #f3f6fb;
                border: 1px solid #cdd5df; border-radius: 6px; padding: 6px 12px;
                min-height: 34px;
            }
        """)
        acceso_layout.addWidget(self.txt_url)

        lbl_token_label = QLabel("Token:")
        lbl_token_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #000000; margin-top: 4px;")
        acceso_layout.addWidget(lbl_token_label)

        self.txt_token = QLineEdit(self._token)
        self.txt_token.setReadOnly(True)
        self.txt_token.setCursorPosition(0)
        self.txt_token.setMaximumWidth(140)
        self.txt_token.setMinimumHeight(34)
        self.txt_token.setStyleSheet("""
            QLineEdit {
                font-size: 15px; color: #000000; background: #f3f6fb;
                border: 1px solid #cdd5df; border-radius: 6px; padding: 6px 12px;
                font-family: monospace; min-height: 34px;
            }
        """)
        acceso_layout.addWidget(self.txt_token)

        columnas.addWidget(acceso_frame, 1)

        layout.addLayout(columnas)

        tarea_info = _obtener_info_tarea(tarea_id)
        if tarea_info:
            info_frame = QFrame()
            info_frame.setStyleSheet("""
                QFrame {
                    background-color: #ffffff;
                    border: 1px solid #cdd5df;
                    border-radius: 8px;
                    padding: 12px 16px;
                }
            """)
            info_layout = QVBoxLayout(info_frame)
            info_layout.setContentsMargins(14, 10, 14, 10)

            lbl_tarea = QLabel(f"Tarea: {tarea_info['titulo']}")
            lbl_tarea.setStyleSheet("font-size: 15px; font-weight: 600; color: #000000;")
            info_layout.addWidget(lbl_tarea)
            lbl_grupo = QLabel(f"Grupo: {tarea_info['grupo_nombre']}")
            lbl_grupo.setStyleSheet("font-size: 14px; color: #000000;")
            info_layout.addWidget(lbl_grupo)
            layout.addWidget(info_frame)

        estado = QLabel("Esperando calificacion desde el telefono...")
        estado.setAlignment(Qt.AlignCenter)
        estado.setStyleSheet("font-size: 13px; color: #000000;")
        layout.addWidget(estado)

        botones = QHBoxLayout()
        botones.addStretch()
        self.btn_cerrar = QPushButton("Cerrar")
        self.btn_cerrar.clicked.connect(self.accept)
        botones.addWidget(self.btn_cerrar)
        layout.addLayout(botones)

        _guardar_sesion(self._token, tarea_id, grupo_id)


def _obtener_info_tarea(tarea_id):
    global DB_PATH
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT t.*, g.nombre as grupo_nombre, g.materia FROM tareas t "
            "JOIN grupos g ON t.grupo_id = g.id WHERE t.id = ?",
            (tarea_id,)
        )
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    except Exception:
        return None


def _guardar_sesion(token, tarea_id, grupo_id):
    try:
        from server.server import sesiones
        sesiones[token] = {"tarea_id": tarea_id, "grupo_id": grupo_id}
    except Exception:
        pass


def iniciar(tarea_id, grupo_id, db_path, servidor_url):
    global DB_PATH, _servidor_url
    DB_PATH = db_path
    _servidor_url = servidor_url
