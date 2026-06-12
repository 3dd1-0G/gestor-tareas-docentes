from database.connection import Database


def obtener_alumnos(grupo_id=None):
    db = Database()
    cursor = db.cursor()
    if grupo_id is not None:
        cursor.execute(
            "SELECT a.*, g.nombre as grupo_nombre FROM alumnos a "
            "JOIN grupos g ON a.grupo_id = g.id "
            "WHERE a.grupo_id = ? ORDER BY a.apellido, a.nombre",
            (grupo_id,)
        )
    else:
        cursor.execute(
            "SELECT a.*, g.nombre as grupo_nombre FROM alumnos a "
            "JOIN grupos g ON a.grupo_id = g.id "
            "ORDER BY g.nombre, a.apellido, a.nombre"
        )
    return cursor.fetchall()


def obtener_alumno(alumno_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "SELECT a.*, g.nombre as grupo_nombre FROM alumnos a "
        "JOIN grupos g ON a.grupo_id = g.id "
        "WHERE a.id = ?",
        (alumno_id,)
    )
    return cursor.fetchone()


def crear_alumno(grupo_id, nombre, apellido, email=""):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO alumnos (grupo_id, nombre, apellido, email) VALUES (?, ?, ?, ?)",
        (grupo_id, nombre, apellido, email)
    )
    db.commit()
    return cursor.lastrowid


def actualizar_alumno(alumno_id, grupo_id, nombre, apellido, email):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE alumnos SET grupo_id = ?, nombre = ?, apellido = ?, email = ? WHERE id = ?",
        (grupo_id, nombre, apellido, email, alumno_id)
    )
    db.commit()


def eliminar_alumno(alumno_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute("DELETE FROM alumnos WHERE id = ?", (alumno_id,))
    db.commit()


def obtener_progreso_alumno(alumno_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "SELECT estado, COUNT(*) as cantidad FROM tarea_alumno "
        "WHERE alumno_id = ? GROUP BY estado",
        (alumno_id,)
    )
    filas = cursor.fetchall()
    total = sum(r["cantidad"] for r in filas)
    estados = {r["estado"]: r["cantidad"] for r in filas}
    return {
        "total": total,
        "pendiente": estados.get("pendiente", 0),
        "entregado": estados.get("entregado", 0),
        "calificado": estados.get("calificado", 0),
        "porcentaje_completado": round((estados.get("entregado", 0) + estados.get("calificado", 0)) / total * 100, 1) if total > 0 else 0
    }
