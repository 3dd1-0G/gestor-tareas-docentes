# Instalacion

## Requisitos

- **Sistema operativo:** Windows 10/11, Linux (Ubuntu 20.04+, Debian 11+), macOS
- **Python:** 3.11 o superior
- **Dependencias del sistema (Linux):** `libgl1-mesa-glx`, `libglib2.0-0`, `libxcb-*`, `libfontconfig1`, `libfreetype6`
- **Navegador web:** Chrome, Firefox, Safari o Edge (para la web de alumnos y docente)

> **Nota para Windows:** No se requieren dependencias adicionales del sistema. PySide6 incluye todo lo necesario.

## Opcion A: Entorno Virtual (venv)

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar
# Linux / macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

### Dependencias Python

| Paquete | Version | Uso |
|---------|---------|-----|
| PySide6 | >=6.7 | GUI de escritorio (Qt) |
| openpyxl | >=3.1 | Exportacion a Excel |
| reportlab | >=4.2 | Generacion de PDF |
| qrcode[pil] | >=7.4 | Generacion de codigos QR |

## Opcion B: Docker Compose

```bash
docker compose up --build
```

### Notas para Docker

- **Linux:** El contenedor usa `network_mode: host` y monta `/tmp/.X11-unix` para la GUI. Requiere un servidor X corriendo.
- **Windows:** Se necesita un servidor X como [VcXsrv](https://sourceforge.net/projects/vcxsrv/). Configurar `DISPLAY=host.docker.internal:0` en `docker-compose.yml`.

### Dockerfile

La imagen esta basada en `python:3.11-slim-bookworm` e incluye las librerias de sistema necesarias para Qt. El puerto del servidor HTTP se expone via `network_mode: host`.

## Ejecucion

```bash
# Entorno virtual
python main.py

# Docker
docker compose up --build
```

La aplicacion se abre en una ventana de escritorio de 1100x700 pixeles.

### Base de datos

La base de datos SQLite se crea automaticamente en `data/gestor_tareas.db` al iniciar la aplicacion por primera vez. Se incluyen datos de ejemplo (1 grupo, 5 alumnos, 3 tareas) para demostracion.

## Windows 11: Hotspot y Firewall

Al activar el servidor de acceso, la aplicacion:

1. Detecta automaticamente todas las IPs locales (WiFi, Ethernet, Hotspot)
2. Muestra todas las URLs disponibles en la seccion "Acceso"
3. Intenta abrir el puerto en el Firewall de Windows via `netsh advfirewall`

Si el firewall no se abre automaticamente (requiere permisos de administrador), se puede abrir manualmente:

```powershell
# PowerShell como Administrador
netsh advfirewall firewall add rule name="GestorTareas" dir=in action=allow protocol=TCP localport=8080 profile=any
```

Los dispositivos conectados al Hotspot usan la IP `192.168.137.1:8080` para acceder a las webs.

## Verificacion

Al iniciar correctamente, la ventana principal muestra 7 secciones en la barra lateral:

```
Inicio  |  Grupos  |  Alumnos  |  Tareas  |  Calendario  |  Reportes  |  Acceso
```
