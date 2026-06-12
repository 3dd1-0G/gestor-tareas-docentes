from database.connection import Database


def crear_tablas(db: Database | None = None):
    if db is None:
        db = Database()

    cursor = db.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS grupos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            materia TEXT NOT NULL,
            descripcion TEXT DEFAULT '',
            periodo TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS alumnos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grupo_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            email TEXT DEFAULT '',
            FOREIGN KEY (grupo_id) REFERENCES grupos(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descripcion TEXT DEFAULT '',
            tipo TEXT NOT NULL DEFAULT 'tarea',
            fecha_creacion TEXT NOT NULL DEFAULT (date('now')),
            fecha_entrega TEXT NOT NULL,
            prioridad TEXT NOT NULL DEFAULT 'media',
            grupo_id INTEGER NOT NULL,
            FOREIGN KEY (grupo_id) REFERENCES grupos(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS tarea_alumno (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tarea_id INTEGER NOT NULL,
            alumno_id INTEGER NOT NULL,
            estado TEXT NOT NULL DEFAULT 'pendiente',
            calificacion REAL DEFAULT NULL,
            comentario TEXT DEFAULT '',
            fecha_entrega_real TEXT DEFAULT NULL,
            FOREIGN KEY (tarea_id) REFERENCES tareas(id) ON DELETE CASCADE,
            FOREIGN KEY (alumno_id) REFERENCES alumnos(id) ON DELETE CASCADE,
            UNIQUE(tarea_id, alumno_id)
        );
    """)
    db.commit()


def seed_datos_ejemplo(db: Database | None = None):
    if db is None:
        db = Database()

    cursor = db.cursor()

    cursor.execute("SELECT COUNT(*) FROM grupos")
    if cursor.fetchone()[0] > 0:
        return

    cursor.execute(
        "INSERT INTO grupos (nombre, materia, descripcion, periodo) VALUES (?, ?, ?, ?)",
        ("Matematicas 3A", "Matematicas", "Grupo de matematicas tercer ano A", "2026-B")
    )
    grupo_id = cursor.lastrowid

    alumnos = [
        ("Ana", "Garcia", "ana.garcia@escuela.edu"),
        ("Luis", "Martinez", "luis.martinez@escuela.edu"),
        ("Maria", "Lopez", "maria.lopez@escuela.edu"),
        ("Carlos", "Hernandez", "carlos.hernandez@escuela.edu"),
        ("Sofia", "Ramirez", "sofia.ramirez@escuela.edu"),
    ]
    for nombre, apellido, email in alumnos:
        cursor.execute(
            "INSERT INTO alumnos (grupo_id, nombre, apellido, email) VALUES (?, ?, ?, ?)",
            (grupo_id, nombre, apellido, email)
        )

    tareas = [
        ("Ejercicios de algebra - Capitulo 5", "Resolver ejercicios 1 al 20 del capitulo 5 del libro", "tarea", "2026-06-15", "alta"),
        ("Proyecto: Graficas estadisticas", "Realizar una encuesta y presentar resultados en graficas", "proyecto", "2026-06-30", "media"),
        ("Examen parcial 2", "Examen sobre los temas vistos en la unidad 2", "examen", "2026-06-20", "alta"),
    ]
    for titulo, desc, tipo, fecha, prioridad in tareas:
        cursor.execute(
            "INSERT INTO tareas (titulo, descripcion, tipo, fecha_entrega, prioridad, grupo_id) VALUES (?, ?, ?, ?, ?, ?)",
            (titulo, desc, tipo, fecha, prioridad, grupo_id)
        )
        tarea_id = cursor.lastrowid

        cursor.execute("SELECT id FROM alumnos WHERE grupo_id = ?", (grupo_id,))
        alumno_ids = cursor.fetchall()
        for (alumno_id,) in alumno_ids:
            cursor.execute(
                "INSERT OR IGNORE INTO tarea_alumno (tarea_id, alumno_id, estado) VALUES (?, ?, 'pendiente')",
                (tarea_id, alumno_id)
            )

    db.commit()
