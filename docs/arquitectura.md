# Arquitectura

## Capas

```
┌──────────────────────────────────────────────┐
│  main.py          Punto de entrada           │
├──────────────────────────────────────────────┤
│  ui/              Interfaz de usuario (Qt)   │
│  ├── main_window.py    Ventana principal     │
│  ├── views/            7 vistas (QWidget)    │
│  └── dialogs/          4 dialogos (QDialog)  │
├──────────────────────────────────────────────┤
│  models/          Logica de negocio (CRUD)   │
│  ├── grupo.py          Grupos               │
│  ├── alumno.py         Alumnos              │
│  └── tarea.py          Tareas y asignaciones│
├──────────────────────────────────────────────┤
│  database/        Capa de datos (SQLite)     │
│  ├── connection.py     Singleton DB         │
│  └── models.py         Schema + seed        │
├──────────────────────────────────────────────┤
│  server/          Servidor HTTP (QThread)    │
│  ├── server.py         Endpoints API        │
│  └── templates/        HTML (SPA)           │
├──────────────────────────────────────────────┤
│  utils/           Utilidades                 │
│  ├── export.py         Excel / PDF          │
│  └── backup.py         Backup / Restore     │
└──────────────────────────────────────────────┘
```

## Estructura de Directorios

```
ProyectoM/
├── main.py                     # Entry point
├── requirements.txt            # Dependencias Python
├── Dockerfile                  # Imagen de produccion
├── docker-compose.yml          # Orquestacion
├── .dockerignore
├── README.md
├── docs/                       # Documentacion
├── data/                       # SQLite DB (runtime)
├── database/
│   ├── connection.py           # Singleton de conexion SQLite
│   └── models.py               # Creacion de tablas + seed
├── models/
│   ├── grupo.py                # CRUD de grupos
│   ├── alumno.py               # CRUD de alumnos + progreso
│   └── tarea.py                # CRUD de tareas + asignaciones + estadisticas
├── ui/
│   ├── main_window.py          # QMainWindow + sidebar + stylesheet
│   ├── views/
│   │   ├── dashboard.py        # Vista inicio
│   │   ├── grupos.py           # ABM de grupos
│   │   ├── alumnos.py          # ABM de alumnos
│   │   ├── tareas.py           # Gestion de tareas + calificar
│   │   ├── calendario.py       # Calendario de entregas
│   │   ├── reportes.py         # Exportacion
│   │   └── acceso.py           # Servidor de acceso
│   └── dialogs/
│       ├── grupo_dialog.py     # Dialogo grupo
│       ├── alumno_dialog.py    # Dialogo alumno
│       ├── tarea_dialog.py     # Dialogo tarea
│       └── calificar_qr_dialog.py  # Dialogo QR (docente)
├── server/
│   ├── server.py               # HTTP server + QThread + API
│   └── templates/
│       ├── index.html          # Web de alumnos (SPA)
│       └── docente.html        # Web de calificacion QR (movil)
└── utils/
    ├── export.py               # Excel + PDF
    └── backup.py               # Backup / Restore
```

## Base de Datos

Base de datos SQLite local: `data/gestor_tareas.db`

### Tablas

#### grupos
| Columna | Tipo | Descripcion |
|---------|------|-------------|
| id | INTEGER PK | Auto-incremental |
| nombre | TEXT | Nombre del grupo (ej. "Matematicas 3A") |
| materia | TEXT | Materia (ej. "Matematicas") |
| descripcion | TEXT | Descripcion opcional |
| periodo | TEXT | Periodo academico (ej. "2026-B") |

#### alumnos
| Columna | Tipo | Descripcion |
|---------|------|-------------|
| id | INTEGER PK | Auto-incremental |
| grupo_id | INTEGER FK | Referencia a grupos(id) |
| nombre | TEXT | Nombre del alumno |
| apellido | TEXT | Apellido del alumno |
| email | TEXT | Email opcional |

#### tareas
| Columna | Tipo | Descripcion |
|---------|------|-------------|
| id | INTEGER PK | Auto-incremental |
| titulo | TEXT | Titulo de la tarea |
| descripcion | TEXT | Descripcion detallada |
| tipo | TEXT | tarea / proyecto / examen / practica |
| fecha_creacion | TEXT | Fecha de creacion (default: hoy) |
| fecha_entrega | TEXT | Fecha limite de entrega |
| prioridad | TEXT | alta / media / baja |
| grupo_id | INTEGER FK | Referencia a grupos(id) |

#### tarea_alumno (relacion muchos-a-muchos)
| Columna | Tipo | Descripcion |
|---------|------|-------------|
| id | INTEGER PK | Auto-incremental |
| tarea_id | INTEGER FK | Referencia a tareas(id) |
| alumno_id | INTEGER FK | Referencia a alumnos(id) |
| estado | TEXT | pendiente / entregado / calificado |
| calificacion | REAL | Nota de 0 a 10 |
| comentario | TEXT | Feedback del docente |
| fecha_entrega_real | TEXT | Fecha en que el alumno entrego |

**Restriccion UNIQUE:** (tarea_id, alumno_id)

## Flujo de Datos

### GUI → Base de Datos
```
Usuario → Vista (QWidget) → Dialogo (QDialog) → Modelo (funcion CRUD) → Database (singleton) → SQLite
```

### Servidor HTTP
```
Cliente web → HTTP Request → AccesoHandler → _query() (sqlite3 directo) → JSON Response
```

El servidor usa conexiones SQLite independientes por hilo (no el singleton) para ser thread-safe.

### Calificacion QR
```
1. Docente en TareasView → click "Calificar QR"
2. CalificarQRDialog genera QR con URL: http://IP/docente?token=UUID
3. Docente escanea QR con su telefono
4. docente.html valida sesion via GET /api/sesion?token=UUID
5. Camara del telefono escanea QR del alumno
6. docente.html busca alumno via GET /api/alumnos?grupo_id=X
7. Docente ingresa nota y comentario
8. POST /api/calificar_qr → guarda en tarea_alumno
```

## Componentes Clave

### Database (singleton)
```python
class Database:
    _instance = None
    def __new__(cls):
        # Conexion unica a data/gestor_tareas.db
        # PRAGMA foreign_keys = ON
```

### AccesoHandler (HTTP)
```python
class AccesoHandler(BaseHTTPRequestHandler):
    def do_GET(self):   # 6 endpoints GET
    def do_POST(self):  # 1 endpoint POST
```

### ServidorThread (QThread)
```python
class ServidorThread(QThread):
    iniciado = Signal(str)   # Emite URLs al iniciar
    error = Signal(str)      # Emite errores
    def run(self):           # Inicia ThreadingHTTPServer
    def detener(self):       # shutdown + server_close
```

### Sesiones (en memoria)
```python
sesiones = {}  # {token: {tarea_id, grupo_id}}
```
Las sesiones se crean al abrir el dialogo "Calificar QR" y se consumen desde la web movil del docente.
