import sys
from PySide6.QtWidgets import QApplication
from database.models import crear_tablas, seed_datos_ejemplo
from database.connection import Database
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Gestor de Tareas Docentes")

    db = Database()
    crear_tablas(db)
    seed_datos_ejemplo(db)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
