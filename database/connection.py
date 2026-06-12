import sqlite3
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "gestor_tareas.db")


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connection = sqlite3.connect(DB_PATH)
            cls._instance._connection.row_factory = sqlite3.Row
            cls._instance._connection.execute("PRAGMA foreign_keys = ON")
        return cls._instance

    @property
    def connection(self):
        return self._connection

    def cursor(self):
        return self._connection.cursor()

    def commit(self):
        self._connection.commit()

    def close(self):
        if self._connection:
            self._connection.close()
            self._instance = None
