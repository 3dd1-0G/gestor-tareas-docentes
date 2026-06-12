# API del Servidor de Acceso

El servidor HTTP se ejecuta en un hilo separado (QThread) dentro de la aplicacion de escritorio. Todos los endpoints retornan JSON, excepto `/` y `/docente` que sirven HTML.

## URL Base

```
http://<IP-DOCENTE>:<PUERTO>
```

Ejemplo: `http://192.168.137.1:8080`

## Endpoints

### GET / o /index.html

Sirve la interfaz web para alumnos.

**Respuesta:** HTML (text/html)

**Uso:** El alumno abre esta URL en su navegador, selecciona grupo y nombre, y ve sus tareas pendientes y calificaciones.

---

### GET /docente

Sirve la interfaz web movil para que el docente califique escaneando QR de alumnos.

**Respuesta:** HTML (text/html)

**Query params:** `?token=UUID` (requerido, se obtiene del dialogo "Calificar QR")

**Uso:** El docente escanea el QR generado en el dialogo "Calificar QR" con su telefono.

---

### GET /api/grupos

Retorna todos los grupos registrados.

**Respuesta:**
```json
[
  {"id": 1, "nombre": "Matematicas 3A", "materia": "Matematicas"},
  {"id": 2, "nombre": "Fisica 2B", "materia": "Fisica"}
]
```

---

### GET /api/alumnos

Retorna alumnos, opcionalmente filtrados por grupo.

**Query params:** `grupo_id` (opcional)

**Respuesta:**
```json
[
  {"id": 1, "nombre": "Ana", "apellido": "Garcia"},
  {"id": 2, "nombre": "Luis", "apellido": "Martinez"}
]
```

**Sin grupo_id:** retorna todos los alumnos.

**Con grupo_id:** retorna solo los alumnos de ese grupo.

---

### GET /api/tareas

Retorna las tareas pendientes de un alumno y su informacion personal.

**Query params:** `alumno_id` (requerido)

**Respuesta:**
```json
{
  "alumno": {
    "id": 1,
    "grupo_id": 1,
    "nombre": "Ana",
    "apellido": "Garcia",
    "email": "ana@escuela.edu",
    "grupo_nombre": "Matematicas 3A"
  },
  "tareas": [
    {
      "id": 1,
      "titulo": "Ejercicios de algebra",
      "tipo": "tarea",
      "fecha_entrega": "2026-06-15",
      "prioridad": "alta",
      "estado": "pendiente"
    }
  ]
}
```

**Nota:** Solo retorna tareas con estado `pendiente`.

---

### GET /api/calificaciones

Retorna las tareas calificadas de un alumno.

**Query params:** `alumno_id` (requerido)

**Respuesta:**
```json
[
  {
    "titulo": "Examen parcial 1",
    "tipo": "examen",
    "fecha_entrega": "2026-06-20",
    "calificacion": 8.5,
    "comentario": "Buen trabajo, revisa el ejercicio 3"
  }
]
```

**Nota:** Solo retorna tareas con estado `calificado`.

---

### GET /api/sesion

Valida un token de sesion de calificacion QR y retorna la informacion de la tarea asociada.

**Query params:** `token` (requerido)

**Respuesta exitosa (200):**
```json
{
  "token": "abc12345",
  "tarea_id": 1,
  "tarea_titulo": "Ejercicios de algebra",
  "grupo_id": 1,
  "grupo_nombre": "Matematicas 3A",
  "materia": "Matematicas"
}
```

**Respuesta error (404):**
```json
{"error": "Token de sesion invalido o expirado"}
```

---

### POST /api/calificar_qr

Guarda una calificacion enviada desde la web movil del docente.

**Headers:** `Content-Type: application/json`

**Body:**
```json
{
  "session_token": "abc12345",
  "alumno_id": 1,
  "calificacion": 8.5,
  "comentario": "Excelente trabajo"
}
```

**Respuesta exitosa (200):**
```json
{"ok": true, "mensaje": "Calificacion guardada"}
```

**Respuestas de error (400/403):**
```json
{"error": "Sesion invalida"}
{"error": "Faltan campos requeridos"}
{"error": "El alumno no pertenece al grupo de esta tarea"}
```

**Nota:** Si el alumno ya fue calificado en esta tarea, el endpoint actualiza la calificacion existente en lugar de crear una nueva.

---

## Codigos de Error HTTP

| Codigo | Significado |
|--------|-------------|
| 200 | Exito |
| 400 | Parametros invalidos o faltantes |
| 403 | Token de sesion invalido |
| 404 | Endpoint no encontrado o recurso inexistente |

## Formato del QR del Alumno

El QR del alumno (generado desde `index.html`) contiene el siguiente texto plano:

```
Nombre: Ana Garcia | Grupo: Matematicas 3A
```

**Parseo:** La web movil del docente (`docente.html`) y el dialogo de escritorio (`calificar_qr_dialog.py`) usan la siguiente expresion regular para extraer los datos:

```python
r"Nombre:\s*(.+?)\s*\|\s*Grupo:\s*(.+)"
```

## Sesiones

- Las sesiones se almacenan en un diccionario en memoria: `sesiones = {token: {tarea_id, grupo_id}}`
- Se crean al abrir el dialogo "Calificar QR" desde la vista Tareas
- El token es un UUID4 truncado a 8 caracteres (ej. `a1b2c3d4`)
- No tienen expiracion automatica. Se limpian al cerrar la aplicacion.
- Son de un solo uso por sesion, pero permiten multiples calificaciones (una por alumno)

## Seguridad

- El servidor escucha en `0.0.0.0` (todas las interfaces de red)
- No requiere autenticacion para los endpoints GET (disenado para red local de confianza)
- El endpoint POST `/api/calificar_qr` requiere un token de sesion valido
- CORS habilitado (`Access-Control-Allow-Origin: *`) para facilitar el acceso desde cualquier dispositivo
