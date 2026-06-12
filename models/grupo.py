from database.connection import Database


def obtener_grupos():
    db = Database()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM grupos ORDER BY nombre")
    return cursor.fetchall()


def obtener_grupo(grupo_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM grupos WHERE id = ?", (grupo_id,))
    return cursor.fetchone()


def crear_grupo(nombre, materia, descripcion="", periodo=""):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO grupos (nombre, materia, descripcion, periodo) VALUES (?, ?, ?, ?)",
        (nombre, materia, descripcion, periodo)
    )
    db.commit()
    return cursor.lastrowid


def actualizar_grupo(grupo_id, nombre, materia, descripcion, periodo):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE grupos SET nombre = ?, materia = ?, descripcion = ?, periodo = ? WHERE id = ?",
        (nombre, materia, descripcion, periodo, grupo_id)
    )
    db.commit()


def eliminar_grupo(grupo_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute("DELETE FROM grupos WHERE id = ?", (grupo_id,))
    db.commit()
