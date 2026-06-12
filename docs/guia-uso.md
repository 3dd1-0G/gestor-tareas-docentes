# Guia de Uso

## Inicio (Dashboard)

La pantalla principal muestra un resumen general:

- **Tarjetas de metricas:** Total Grupos, Total Tareas, % Cumplimiento, Tareas Pendientes
- **Tareas Vencidas:** tareas cuya fecha de entrega ya paso y tienen alumnos sin entregar
- **Proximas Entregas:** tareas con fecha de entrega en los proximos 7 dias

## Grupos

Gestion de grupos o clases.

| Accion | Como se hace |
|--------|-------------|
| Crear grupo | Click en "+ Nuevo Grupo" → ingresar Nombre, Materia, Descripcion, Periodo |
| Editar grupo | Doble click en la fila o seleccionar + "Editar" |
| Eliminar grupo | Seleccionar + "Eliminar" → confirma eliminacion (borra alumnos y tareas asociados) |

## Alumnos

Gestion de alumnos filtrados por grupo.

| Accion | Como se hace |
|--------|-------------|
| Ver alumnos | Seleccionar grupo en el combo superior. Solo muestra alumnos de ese grupo. |
| Crear alumno | Click en "+ Nuevo Alumno" → seleccionar grupo, ingresar Nombre, Apellido, Email |
| Editar alumno | Doble click en la fila o seleccionar + "Editar" |
| Eliminar alumno | Seleccionar + "Eliminar" |
| Ver progreso | Columna "Progreso" muestra % de tareas completadas |

## Tareas

La vista mas completa. Dividida en dos paneles:

### Panel Superior: Lista de Tareas

| Accion | Como se hace |
|--------|-------------|
| Filtrar | Combo "Grupo" (seleccion obligatoria) + combo "Tipo" (opcional) |
| Crear tarea | Click "+ Nueva Tarea" → titulo, tipo, fecha, prioridad, grupo |
| Editar tarea | Seleccionar + "Editar" |
| Eliminar tarea | Seleccionar + "Eliminar" |
| Calificar QR | Seleccionar + "Calificar QR" → abre dialogo con QR |

Columnas: Titulo, Grupo, Tipo, Fecha Entrega, Prioridad (badge de color), Entregados/Total, Progreso %

### Panel Inferior: Detalle de Alumnos

Al seleccionar una tarea en el panel superior, se muestra:

- Lista de alumnos del grupo con su estado (pendiente/entregado/calificado)
- Estadisticas: Total, Pendientes, Entregados, Calificados, % Completado
- Botones de accion:
  - **Marcar Entregado** — cambia estado a "entregado"
  - **Calificar** — abre dialogo para ingresar nota (0-10) y comentario
  - **Marcar Pendiente** — revierte estado a "pendiente"

## Calificar desde el Telefono (QR)

### Requisito previo

El servidor de acceso debe estar activo. Ir a la seccion **Acceso** y presionar "Activar Servidor".

### Flujo

1. En **Tareas**, seleccionar una tarea en el panel superior
2. Click en **"Calificar QR"**
3. Se abre un dialogo con:
   - **Columna izquierda:** Codigo QR para escanear
   - **Columna derecha:** URL y token para acceso manual
4. Escanear el QR con la camara del telefono del docente
5. El telefono abre la web de calificacion (docente.html)
6. La camara del telefono escanea el QR del alumno
7. Se muestra el nombre del alumno detectado
8. Ingresar nota (0-10) y comentario opcional
9. Presionar "Guardar Calificacion"
10. Cerrar el dialogo QR en la PC → la vista se actualiza

### Si la camara del telefono no funciona

La web movil incluye una lista desplegable con todos los alumnos del grupo como respaldo.

## Calendario

- Panel izquierdo: QCalendarWidget con navegacion mensual
- Las fechas con tareas se colorean segun prioridad:
  - Rosa pastel: prioridad alta
  - Ambar pastel: prioridad media
  - Menta pastel: prioridad baja
- Panel derecho: al hacer click en una fecha, muestra las tareas de ese dia
- Al cambiar de mes, se recargan las tareas automaticamente

## Reportes

Tres tipos de exportacion:

| Exportacion | Formato | Contenido |
|-------------|---------|-----------|
| Tareas a Excel | .xlsx | Lista de tareas con titulo, grupo, tipo, fecha, prioridad, progreso |
| Calificaciones a Excel | .xlsx | Todas las calificaciones por alumno, tarea, nota y comentario |
| Informe PDF | .pdf | Resumen general + desglose por grupo con estadisticas |

## Acceso (Servidor)

### Activar servidor

1. Seleccionar el puerto (por defecto 8080)
2. Presionar **"Activar Servidor"**
3. Se muestran las URLs disponibles:
   ```
   Activo en:
     http://192.168.1.5:8080        ← WiFi
     http://192.168.137.1:8080      ← Hotspot
   ```

### Web de alumnos (index.html)

Los alumnos acceden desde cualquier dispositivo en la misma red:

1. Abren `http://<IP>:8080` en su navegador
2. Seleccionan su grupo y su nombre
3. Ven sus tareas pendientes con prioridad y fecha
4. Ven sus calificaciones con nota y comentario
5. Pueden generar su codigo QR (boton "Generar QR")

### Web de docente QR (docente.html)

Se accede escaneando el QR generado en la seccion Tareas → Calificar QR.

## Backup y Restauracion

Menu **Archivo**:

| Opcion | Funcion |
|--------|---------|
| Realizar Backup | Guarda una copia de `data/gestor_tareas.db` en la ubicacion elegida |
| Restaurar Backup | Reemplaza la base de datos actual con un backup anterior |
