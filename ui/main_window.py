from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QListWidget,
    QListWidgetItem, QStackedWidget, QLabel, QMenuBar, QStatusBar,
    QMessageBox, QFileDialog
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction

from ui.views.dashboard import DashboardView
from ui.views.grupos import GruposView
from ui.views.alumnos import AlumnosView
from ui.views.tareas import TareasView
from ui.views.calendario import CalendarioView
from ui.views.reportes import ReportesView
from ui.views.acceso import AccesoView
from utils.backup import backup_bd, restaurar_bd


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestor de Tareas Docentes")
        self.resize(1100, 700)
        self.setMinimumSize(900, 600)

        self._crear_menu()
        self._crear_sidebar()
        self._crear_stacked_widget()
        self._crear_status_bar()

        self._aplicar_estilo()
        self.sidebar.setCurrentRow(0)

    def _crear_menu(self):
        menubar = self.menuBar()

        archivo_menu = menubar.addMenu("&Archivo")
        backup_action = QAction("Realizar Backup...", self)
        backup_action.triggered.connect(self._backup)
        archivo_menu.addAction(backup_action)

        restaurar_action = QAction("Restaurar Backup...", self)
        restaurar_action.triggered.connect(self._restaurar)
        archivo_menu.addAction(restaurar_action)

        archivo_menu.addSeparator()
        salir_action = QAction("Salir", self)
        salir_action.triggered.connect(self.close)
        archivo_menu.addAction(salir_action)

        ayuda_menu = menubar.addMenu("&Ayuda")
        acerca_action = QAction("Acerca de...", self)
        acerca_action.triggered.connect(self._mostrar_acerca)
        ayuda_menu.addAction(acerca_action)

    def _crear_sidebar(self):
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(180)
        self.sidebar.setIconSize(QSize(24, 24))

        items = [
            ("Inicio", "📊"),
            ("Grupos", "👥"),
            ("Alumnos", "🎓"),
            ("Tareas", "📝"),
            ("Calendario", "📅"),
            ("Reportes", "📈"),
            ("Acceso", "🔍"),
        ]
        for texto, icono in items:
            item = QListWidgetItem(f"{icono}  {texto}")
            item.setSizeHint(QSize(0, 40))
            self.sidebar.addItem(item)

        self.sidebar.currentRowChanged.connect(self._cambiar_vista)

    def _crear_stacked_widget(self):
        self.stacked = QStackedWidget()
        self.stacked.addWidget(DashboardView(self._refrescar_dashboard))
        self.stacked.addWidget(GruposView())
        self.stacked.addWidget(AlumnosView())
        self.stacked.addWidget(TareasView())
        self.stacked.addWidget(CalendarioView())
        self.stacked.addWidget(ReportesView())
        self.stacked.addWidget(AccesoView())

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.sidebar)
        layout.addWidget(self.stacked, 1)
        self.setCentralWidget(central)

    def _crear_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Listo")

    def _cambiar_vista(self, index):
        self.stacked.setCurrentIndex(index)
        if index == 0:
            self._refrescar_dashboard()

    def _refrescar_dashboard(self):
        dashboard = self.stacked.widget(0)
        dashboard.cargar_datos()

    def _backup(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar Backup", "backup_gestor.db", "SQLite (*.db)")
        if ruta:
            if backup_bd(ruta):
                QMessageBox.information(self, "Backup", "Backup realizado exitosamente.")
            else:
                QMessageBox.critical(self, "Error", "No se pudo realizar el backup.")

    def _restaurar(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Restaurar Backup", "", "SQLite (*.db)")
        if ruta:
            resp = QMessageBox.warning(
                self, "Confirmar",
                "Se reemplazaran todos los datos actuales. Desea continuar?",
                QMessageBox.Yes | QMessageBox.No
            )
            if resp == QMessageBox.Yes:
                if restaurar_bd(ruta):
                    QMessageBox.information(self, "Restauracion", "Backup restaurado. Reinicie la aplicacion.")
                else:
                    QMessageBox.critical(self, "Error", "No se pudo restaurar el backup.")

    def _mostrar_acerca(self):
        QMessageBox.about(
            self, "Acerca de",
            "Gestor de Tareas Docentes v1.0\n\n"
            "Software de escritorio para ayudar a docentes\n"
            "a gestionar las tareas asignadas a sus alumnos.\n\n"
            "Desarrollado con Python + PySide6 + SQLite"
        )

    def _aplicar_estilo(self):
        self.setStyleSheet("""
            /* ============================================================
               PALETA AZUL PASTEL — MINIMALISTA Y MODERNO
               Texto: #000000 en todos los elementos
               ============================================================ */

            /* === VENTANA PRINCIPAL === */
            QMainWindow {
                background-color: #f3f6fb;
            }

            /* === SIDEBAR === */
            QListWidget {
                background-color: #d8e3f0;
                color: #000000;
                border: none;
                border-right: 1px solid #c0cddb;
                font-size: 13px;
                font-weight: 500;
                padding: 10px 0;
            }
            QListWidget::item {
                padding: 10px 18px;
                margin: 2px 10px;
                border-radius: 8px;
                color: #000000;
            }
            QListWidget::item:selected {
                background-color: #b8cce0;
                font-weight: 600;
            }
            QListWidget::item:hover:!selected {
                background-color: #c8d8e8;
            }

            /* === BARRA DE MENU === */
            QMenuBar {
                background-color: #ffffff;
                color: #000000;
                border-bottom: 1px solid #cdd5df;
                padding: 3px 8px;
                font-size: 13px;
            }
            QMenuBar::item:selected {
                background-color: #e8eef5;
                border-radius: 6px;
            }
            QMenu {
                background-color: #ffffff;
                color: #000000;
                border: 1px solid #cdd5df;
                border-radius: 10px;
                padding: 8px 4px;
            }
            QMenu::item {
                padding: 8px 30px 8px 18px;
                color: #000000;
                font-size: 13px;
            }
            QMenu::item:selected {
                background-color: #e8eef5;
                border-radius: 4px;
            }
            QMenu::separator {
                height: 1px;
                background-color: #cdd5df;
                margin: 4px 14px;
            }

            /* === BARRA DE ESTADO === */
            QStatusBar {
                background-color: #ffffff;
                color: #000000;
                border-top: 1px solid #e5e9f0;
                font-size: 11px;
                padding: 4px 12px;
            }

            /* === BOTONES — PRIMARIOS === */
            QPushButton {
                background-color: #8db8d8;
                color: #000000;
                border: none;
                border-radius: 8px;
                padding: 8px 22px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #7aa3ca;
            }
            QPushButton:pressed {
                background-color: #6a9ab8;
            }

            QPushButton#btnEliminar {
                background-color: #e0b8c0;
            }
            QPushButton#btnEliminar:hover {
                background-color: #d4a4b0;
            }
            QPushButton#btnEliminar:pressed {
                background-color: #c894a0;
            }

            QPushButton#btnSecundario {
                background-color: #d4d8dc;
                color: #000000;
            }
            QPushButton#btnSecundario:hover {
                background-color: #c4cad0;
            }
            QPushButton#btnSecundario:pressed {
                background-color: #b4bcc4;
            }

            /* === TABLAS === */
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #cdd5df;
                border-radius: 10px;
                gridline-color: #e8edf2;
                font-size: 13px;
                color: #000000;
            }
            QTableWidget::item {
                padding: 8px 14px;
                color: #000000;
            }
            QTableWidget::item:selected {
                background-color: #d8e3f0;
                color: #000000;
            }
            QHeaderView::section {
                background-color: #e8eef5;
                color: #000000;
                border: none;
                border-bottom: 2px solid #cdd5df;
                padding: 9px 14px;
                font-weight: 600;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }

            /* === INPUTS === */
            QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox {
                border: 1px solid #c0cad4;
                border-radius: 8px;
                padding: 8px 14px;
                font-size: 13px;
                background-color: #ffffff;
                color: #000000;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus,
            QDateEdit:focus, QSpinBox:focus {
                border-color: #8db8d8;
                background-color: #f8fafd;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                border: 1px solid #cdd5df;
                border-radius: 8px;
                selection-background-color: #e8eef5;
                color: #000000;
                font-size: 13px;
            }

            /* === GROUP BOX === */
            QGroupBox {
                font-weight: 600;
                font-size: 14px;
                border: 1px solid #cdd5df;
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px 16px 16px 16px;
                color: #000000;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #000000;
            }

            /* === CALENDARIO === */
            QCalendarWidget {
                background-color: #ffffff;
                border: 1px solid #cdd5df;
                border-radius: 12px;
                color: #000000;
                font-size: 13px;
            }
            QCalendarWidget QToolButton {
                color: #000000;
                background-color: transparent;
                border: none;
                border-radius: 8px;
                padding: 6px 14px;
                font-weight: 600;
                font-size: 14px;
            }
            QCalendarWidget QToolButton:hover {
                background-color: #e8eef5;
            }
            QCalendarWidget QMenu {
                background-color: #ffffff;
                color: #000000;
            }
            QCalendarWidget QSpinBox {
                color: #000000;
            }

            /* === SCROLLBARS === */
            QScrollBar:vertical {
                background-color: transparent;
                width: 8px;
                border-radius: 4px;
                margin: 0;
            }
            QScrollBar::handle:vertical {
                background-color: #cdd5df;
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #b0bcc8;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
            QScrollBar:horizontal {
                background-color: transparent;
                height: 8px;
                border-radius: 4px;
                margin: 0;
            }
            QScrollBar::handle:horizontal {
                background-color: #cdd5df;
                border-radius: 4px;
                min-width: 30px;
            }
            QScrollBar::handle:horizontal:hover {
                background-color: #b0bcc8;
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                width: 0;
            }

            /* === TITULOS — JERARQUIZADOS === */
            QLabel#tituloSeccion {
                font-size: 22px;
                font-weight: 700;
                color: #000000;
                padding: 0;
            }
            QLabel#subtitulo {
                font-size: 14px;
                font-weight: 400;
                color: #000000;
                padding: 0;
            }

            /* === SPLITTER === */
            QSplitter::handle {
                background-color: #cdd5df;
                height: 1px;
            }

            /* === DIALOGS === */
            QDialog {
                background-color: #f3f6fb;
            }
        """)
