import json
import os
import socket
import sys
import sqlite3
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

from PySide6.QtCore import QThread, Signal

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "gestor_tareas.db"
)

sesiones = {}


def _query(sql, params=None):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(sql, params or ())
    result = cursor.fetchall()
    conn.close()
    return [dict(r) for r in result]


def _query_one(sql, params=None):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(sql, params or ())
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


class AccesoHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _enviar_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _servir_html(self, path):
        filepath = os.path.join(TEMPLATE_DIR, path.lstrip("/") or "index.html")
        if not os.path.isfile(filepath):
            self.send_error(404)
            return
        with open(filepath, "rb") as f:
            content = f.read()
        mime = "text/html" if filepath.endswith(".html") else "text/css"
        self.send_response(200)
        self.send_header("Content-Type", f"{mime}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            return self._servir_html("index.html")

        if path == "/docente":
            return self._servir_html("docente.html")

        if path == "/api/grupos":
            grupos = _query("SELECT id, nombre, materia FROM grupos ORDER BY nombre")
            return self._enviar_json(grupos)

        if path == "/api/alumnos":
            grupo_id = params.get("grupo_id", [None])[0]
            if grupo_id:
                grupo_id = int(grupo_id)
                alumnos = _query(
                    "SELECT id, nombre, apellido FROM alumnos WHERE grupo_id = ? ORDER BY apellido, nombre",
                    (grupo_id,)
                )
            else:
                alumnos = _query(
                    "SELECT id, nombre, apellido FROM alumnos ORDER BY apellido, nombre"
                )
            return self._enviar_json(alumnos)

        if path == "/api/tareas":
            alumno_id = params.get("alumno_id", [None])[0]
            if not alumno_id:
                return self._enviar_json({"error": "alumno_id requerido"}, 400)

            alumno_id = int(alumno_id)
            info = _query_one(
                "SELECT a.*, g.nombre as grupo_nombre FROM alumnos a "
                "JOIN grupos g ON a.grupo_id = g.id WHERE a.id = ?",
                (alumno_id,)
            )
            tareas = _query(
                "SELECT t.id, t.titulo, t.tipo, t.fecha_entrega, t.prioridad, ta.estado "
                "FROM tarea_alumno ta "
                "JOIN tareas t ON ta.tarea_id = t.id "
                "WHERE ta.alumno_id = ? AND ta.estado = 'pendiente' "
                "ORDER BY t.fecha_entrega ASC",
                (alumno_id,)
            )
            return self._enviar_json({"alumno": info, "tareas": tareas})

        if path == "/api/calificaciones":
            alumno_id = params.get("alumno_id", [None])[0]
            if not alumno_id:
                return self._enviar_json({"error": "alumno_id requerido"}, 400)

            alumno_id = int(alumno_id)
            calificaciones = _query(
                "SELECT t.titulo, t.tipo, t.fecha_entrega, "
                "ta.calificacion, ta.comentario "
                "FROM tarea_alumno ta "
                "JOIN tareas t ON ta.tarea_id = t.id "
                "WHERE ta.alumno_id = ? AND ta.estado = 'calificado' "
                "ORDER BY t.fecha_entrega DESC",
                (alumno_id,)
            )
            return self._enviar_json(calificaciones)

        if path == "/api/sesion":
            token = params.get("token", [None])[0]
            if not token or token not in sesiones:
                return self._enviar_json({"error": "Token de sesion invalido o expirado"}, 404)
            sesion = sesiones[token]
            tarea_info = _query_one(
                "SELECT t.*, g.nombre as grupo_nombre, g.materia FROM tareas t "
                "JOIN grupos g ON t.grupo_id = g.id WHERE t.id = ?",
                (sesion["tarea_id"],)
            )
            if not tarea_info:
                return self._enviar_json({"error": "Tarea no encontrada"}, 404)
            return self._enviar_json({
                "token": token,
                "tarea_id": tarea_info["id"],
                "tarea_titulo": tarea_info["titulo"],
                "grupo_id": tarea_info["grupo_id"],
                "grupo_nombre": tarea_info["grupo_nombre"],
                "materia": tarea_info["materia"],
            })

        self.send_error(404)

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/calificar_qr":
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(length).decode("utf-8")
                data = json.loads(body)
            except Exception:
                return self._enviar_json({"error": "JSON invalido"}, 400)

            token = data.get("session_token")
            alumno_id = data.get("alumno_id")
            calificacion = data.get("calificacion")
            comentario = data.get("comentario", "")

            if not token or token not in sesiones:
                return self._enviar_json({"error": "Sesion invalida"}, 403)
            if not alumno_id or calificacion is None:
                return self._enviar_json({"error": "Faltan campos requeridos"}, 400)

            try:
                alumno_id = int(alumno_id)
                calificacion = float(calificacion)
            except (ValueError, TypeError):
                return self._enviar_json({"error": "Tipos de datos invalidos"}, 400)

            tarea_id = sesiones[token]["tarea_id"]
            grupo_id = sesiones[token]["grupo_id"]

            alumno = _query_one(
                "SELECT id FROM alumnos WHERE id = ? AND grupo_id = ?",
                (alumno_id, grupo_id)
            )
            if not alumno:
                return self._enviar_json({"error": "El alumno no pertenece al grupo de esta tarea"}, 400)

            ya_calificado = _query_one(
                "SELECT id FROM tarea_alumno WHERE tarea_id = ? AND alumno_id = ? AND estado = 'calificado'",
                (tarea_id, alumno_id)
            )

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            if ya_calificado:
                cursor.execute(
                    "UPDATE tarea_alumno SET calificacion = ?, comentario = ? "
                    "WHERE tarea_id = ? AND alumno_id = ?",
                    (calificacion, comentario, tarea_id, alumno_id)
                )
            else:
                cursor.execute(
                    "UPDATE tarea_alumno SET estado = 'calificado', calificacion = ?, "
                    "comentario = ?, fecha_entrega_real = COALESCE(fecha_entrega_real, date('now')) "
                    "WHERE tarea_id = ? AND alumno_id = ?",
                    (calificacion, comentario, tarea_id, alumno_id)
                )
            conn.commit()
            conn.close()

            return self._enviar_json({"ok": True, "mensaje": "Calificacion guardada"})

        self.send_error(404)


class ServidorThread(QThread):
    iniciado = Signal(str)
    error = Signal(str)

    def __init__(self, puerto=8080):
        super().__init__()
        self.puerto = puerto
        self._server = None

    def run(self):
        try:
            self._server = ThreadingHTTPServer(("0.0.0.0", self.puerto), AccesoHandler)
            self._server.timeout = 1
            _abrir_firewall(self.puerto)
            ips = _obtener_ips_locales()
            lineas = [f"http://{ip}:{self.puerto}" for ip in ips]
            self.iniciado.emit("Activo en:\n  " + "\n  ".join(lineas))
            self._server.serve_forever()
        except OSError as e:
            self.error.emit(f"Error: {str(e)}")

    def detener(self):
        if self._server:
            self._server.shutdown()
            self._server.server_close()


def _abrir_firewall(puerto):
    if sys.platform != "win32":
        return
    try:
        import subprocess
        rule = f"GestorTareasDocentes_Puerto{puerto}"
        subprocess.run(
            f'netsh advfirewall firewall add rule name="{rule}" '
            f'dir=in action=allow protocol=TCP localport={puerto} profile=any',
            shell=True, capture_output=True, timeout=8
        )
    except Exception:
        pass


def _obtener_ips_locales():
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        if not ip.startswith("127."):
            ips.add(ip)
        s.close()
    except Exception:
        pass
    try:
        for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
            if not ip.startswith("127."):
                ips.add(ip)
    except Exception:
        pass
    return sorted(ips) if ips else ["127.0.0.1"]
