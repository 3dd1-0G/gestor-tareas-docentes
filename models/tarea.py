from database.connection import Database


def obtener_tareas(grupo_id=None, tipo=None, prioridad=None, estado=None):
    db = Database()
    cursor = db.cursor()

    query = """
        SELECT t.*, g.nombre as grupo_nombre,
               COUNT(ta.id) as total_alumnos,
               SUM(CASE WHEN ta.estado = 'entregado' OR ta.estado = 'calificado' THEN 1 ELSE 0 END) as entregados
        FROM tareas t
        JOIN grupos g ON t.grupo_id = g.id
        LEFT JOIN tarea_alumno ta ON t.id = ta.tarea_id
        WHERE 1=1
    """
    params = []

    if grupo_id is not None:
        query += " AND t.grupo_id = ?"
        params.append(grupo_id)
    if tipo is not None:
        query += " AND t.tipo = ?"
        params.append(tipo)
    if prioridad is not None:
        query += " AND t.prioridad = ?"
        params.append(prioridad)
    if estado is not None:
        if estado == "pendiente":
            query += " AND t.fecha_entrega < date('now') AND ta.estado = 'pendiente'"
        elif estado == "proximo":
            query += " AND t.fecha_entrega >= date('now')"

    query += " GROUP BY t.id ORDER BY t.fecha_entrega DESC"
    cursor.execute(query, params)
    return cursor.fetchall()


def obtener_tarea(tarea_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "SELECT t.*, g.nombre as grupo_nombre FROM tareas t "
        "JOIN grupos g ON t.grupo_id = g.id "
        "WHERE t.id = ?",
        (tarea_id,)
    )
    return cursor.fetchone()


def crear_tarea(titulo, descripcion, tipo, fecha_entrega, prioridad, grupo_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO tareas (titulo, descripcion, tipo, fecha_entrega, prioridad, grupo_id) VALUES (?, ?, ?, ?, ?, ?)",
        (titulo, descripcion, tipo, fecha_entrega, prioridad, grupo_id)
    )
    tarea_id = cursor.lastrowid

    cursor.execute("SELECT id FROM alumnos WHERE grupo_id = ?", (grupo_id,))
    alumnos_ids = cursor.fetchall()
    for (alumno_id,) in alumnos_ids:
        cursor.execute(
            "INSERT OR IGNORE INTO tarea_alumno (tarea_id, alumno_id, estado) VALUES (?, ?, 'pendiente')",
            (tarea_id, alumno_id)
        )
    db.commit()
    return tarea_id


def actualizar_tarea(tarea_id, titulo, descripcion, tipo, fecha_entrega, prioridad, grupo_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE tareas SET titulo = ?, descripcion = ?, tipo = ?, fecha_entrega = ?, "
        "prioridad = ?, grupo_id = ? WHERE id = ?",
        (titulo, descripcion, tipo, fecha_entrega, prioridad, grupo_id, tarea_id)
    )

    cursor.execute("DELETE FROM tarea_alumno WHERE tarea_id = ?", (tarea_id,))
    cursor.execute("SELECT id FROM alumnos WHERE grupo_id = ?", (grupo_id,))
    alumnos_ids = cursor.fetchall()
    for (alumno_id,) in alumnos_ids:
        cursor.execute(
            "INSERT OR IGNORE INTO tarea_alumno (tarea_id, alumno_id, estado) VALUES (?, ?, 'pendiente')",
            (tarea_id, alumno_id)
        )
    db.commit()


def eliminar_tarea(tarea_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
    db.commit()


def obtener_alumnos_tarea(tarea_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "SELECT ta.*, a.nombre, a.apellido FROM tarea_alumno ta "
        "JOIN alumnos a ON ta.alumno_id = a.id "
        "WHERE ta.tarea_id = ? ORDER BY a.apellido, a.nombre",
        (tarea_id,)
    )
    return cursor.fetchall()


def actualizar_estado_alumno(tarea_id, alumno_id, estado, calificacion=None, comentario=None):
    db = Database()
    cursor = db.cursor()
    if estado == "entregado":
        cursor.execute(
            "UPDATE tarea_alumno SET estado = ?, fecha_entrega_real = date('now') "
            "WHERE tarea_id = ? AND alumno_id = ?",
            (estado, tarea_id, alumno_id)
        )
    elif estado == "calificado":
        cursor.execute(
            "UPDATE tarea_alumno SET estado = ?, calificacion = ?, comentario = ?, "
            "fecha_entrega_real = COALESCE(fecha_entrega_real, date('now')) "
            "WHERE tarea_id = ? AND alumno_id = ?",
            (estado, calificacion, comentario or "", tarea_id, alumno_id)
        )
    else:
        cursor.execute(
            "UPDATE tarea_alumno SET estado = ? WHERE tarea_id = ? AND alumno_id = ?",
            (estado, tarea_id, alumno_id)
        )
    db.commit()


def obtener_estadisticas_tarea(tarea_id):
    db = Database()
    cursor = db.cursor()
    cursor.execute(
        "SELECT estado, COUNT(*) as cantidad FROM tarea_alumno "
        "WHERE tarea_id = ? GROUP BY estado",
        (tarea_id,)
    )
    filas = cursor.fetchall()
    total = sum(r["cantidad"] for r in filas)
    estados = {r["estado"]: r["cantidad"] for r in filas}
    return {
        "total": total,
        "pendiente": estados.get("pendiente", 0),
        "entregado": estados.get("entregado", 0),
        "calificado": estados.get("calificado", 0),
        "porcentaje": round((estados.get("entregado", 0) + estados.get("calificado", 0)) / total * 100, 1) if total > 0 else 0
    }


def obtener_tareas_vencidas():
    db = Database()
    cursor = db.cursor()
    cursor.execute("""
        SELECT t.id, t.titulo, t.fecha_entrega, t.prioridad, g.nombre as grupo_nombre,
               COUNT(ta.id) as total,
               SUM(CASE WHEN ta.estado = 'pendiente' THEN 1 ELSE 0 END) as pendientes
        FROM tareas t
        JOIN grupos g ON t.grupo_id = g.id
        JOIN tarea_alumno ta ON t.id = ta.tarea_id
        WHERE t.fecha_entrega < date('now') AND ta.estado = 'pendiente'
        GROUP BY t.id
        ORDER BY t.fecha_entrega
    """)
    return cursor.fetchall()


def obtener_tareas_proximas(dias=7):
    db = Database()
    cursor = db.cursor()
    cursor.execute("""
        SELECT t.id, t.titulo, t.fecha_entrega, t.prioridad, t.tipo, g.nombre as grupo_nombre,
               COUNT(ta.id) as total,
               SUM(CASE WHEN ta.estado = 'pendiente' THEN 1 ELSE 0 END) as pendientes
        FROM tareas t
        JOIN grupos g ON t.grupo_id = g.id
        JOIN tarea_alumno ta ON t.id = ta.tarea_id
        WHERE t.fecha_entrega BETWEEN date('now') AND date('now', '+{0} days')
        AND ta.estado = 'pendiente'
        GROUP BY t.id
        ORDER BY t.fecha_entrega
    """.format(dias))
    return cursor.fetchall()


def obtener_tareas_por_mes(anio, mes):
    db = Database()
    cursor = db.cursor()
    mes_str = f"{mes:02d}"
    cursor.execute("""
        SELECT t.*, g.nombre as grupo_nombre FROM tareas t
        JOIN grupos g ON t.grupo_id = g.id
        WHERE strftime('%Y-%m', t.fecha_entrega) = ?
        ORDER BY t.fecha_entrega
    """, (f"{anio}-{mes_str}",))
    return cursor.fetchall()
