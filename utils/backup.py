import shutil
from database.connection import DB_PATH


def backup_bd(ruta_destino):
    try:
        shutil.copy2(DB_PATH, ruta_destino)
        return True
    except Exception:
        return False


def restaurar_bd(ruta_origen):
    try:
        shutil.copy2(ruta_origen, DB_PATH)
        return True
    except Exception:
        return False
