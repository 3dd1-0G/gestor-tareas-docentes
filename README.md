# Gestor de Tareas Docentes

Software de escritorio para ayudar a docentes a gestionar las tareas asignadas a sus alumnos. Permite crear grupos, registrar alumnos, asignar tareas, hacer seguimiento de entregas, calificar y generar reportes. Incluye un servidor web local para que los alumnos consulten sus tareas pendientes y calificaciones desde cualquier dispositivo conectado a la red del docente.

## Stack

| Componente | Tecnologia |
|------------|------------|
| Lenguaje | Python 3.11+ |
| GUI | PySide6 (Qt for Python) |
| Base de datos | SQLite3 (local, sin servidor) |
| Servidor web | http.server + QThread |
| Exportacion | openpyxl (Excel), reportlab (PDF) |
| QR | qrcode (Python) + html5-qrcode (JS) |
| Contenerizacion | Docker + Docker Compose |

## Quick Start

```bash
# 1. Clonar e instalar
git clone <repo-url> && cd ProyectoM
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Ejecutar
python main.py
```

```bash
# Alternativa con Docker
docker compose up --build
```

## Caracteristicas Principales

- Grupos y Alumnos — CRUD con filtros por grupo, progreso individual (% completado)
- Tareas — asignacion por grupo, tipos (tarea/proyecto/examen/practica), prioridades (alta/media/baja)
- Seguimiento — estados por alumno (pendiente/entregado/calificado), calificaciones (0-10) + comentarios
- Dashboard — tarjetas resumen, tareas vencidas, proximas entregas (7 dias)
- Calendario — vista mensual con fechas coloreadas por prioridad
- Reportes — exportacion a Excel (tareas y calificaciones) y PDF (informe resumido)
- Backup/Restore — copia y restauracion de la base de datos SQLite
- Servidor de Acceso — HTTP local para consulta de alumnos y calificacion QR desde el telefono
- QR del alumno — cada alumno puede generar su codigo QR con nombre y grupo
- Calificar desde el telefono — el docente escanea un QR en su PC, abre la web en su telefono, escanea el QR del alumno y califica

## Documentacion

| Documento | Contenido |
|-----------|-----------|
| [Instalacion](docs/instalacion.md) | Requisitos, instalacion con venv, instalacion con Docker, ejecucion |
| [Arquitectura](docs/arquitectura.md) | Capas, estructura de directorios, base de datos, flujo de datos |
| [Guia de Uso](docs/guia-uso.md) | Manual de usuario: todas las vistas y funcionalidades |
| [API](docs/api.md) | Endpoints HTTP del servidor de acceso, formato QR, sesiones |
| [Diseno](docs/diseno.md) | Paleta de colores, tipografia, estilos de componentes |

## Licencia

MIT — Libre uso, modificacion y distribucion.
