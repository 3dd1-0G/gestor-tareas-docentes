from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from database.connection import Database
from models.tarea import obtener_tareas
from models.alumno import obtener_alumnos
from models.grupo import obtener_grupos


ESTILOS = {
    "header_font": Font(bold=True, color="FFFFFF", size=12),
    "header_fill": PatternFill(start_color="2c3e50", end_color="2c3e50", fill_type="solid"),
    "border": Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin")
    ),
}


def exportar_tareas_excel(ruta, grupo_id=None):
    try:
        wb = Workbook()
        ws = wb.active
        ws.title = "Tareas"

        headers = ["Titulo", "Grupo", "Tipo", "Fecha Entrega", "Prioridad", "Entregados", "Total", "Progreso"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = ESTILOS["header_font"]
            cell.fill = ESTILOS["header_fill"]
            cell.alignment = Alignment(horizontal="center")
            cell.border = ESTILOS["border"]

        tareas = obtener_tareas(grupo_id)
        for i, tarea in enumerate(tareas, 2):
            valores = [
                tarea["titulo"], tarea["grupo_nombre"], tarea["tipo"].capitalize(),
                tarea["fecha_entrega"], tarea["prioridad"].capitalize(),
                tarea["entregados"] or 0, tarea["total_alumnos"] or 0,
                f"{round((tarea['entregados'] or 0) / (tarea['total_alumnos'] or 1) * 100, 1)}%"
            ]
            for col, val in enumerate(valores, 1):
                cell = ws.cell(row=i, column=col, value=val)
                cell.border = ESTILOS["border"]
                cell.alignment = Alignment(horizontal="center")

        ws.column_dimensions["A"].width = 40
        for col in "BCDEFGH":
            ws.column_dimensions[col].width = 16

        wb.save(ruta)
        return True
    except Exception:
        return False


def exportar_calificaciones_excel(ruta):
    try:
        wb = Workbook()
        ws = wb.active
        ws.title = "Calificaciones"

        db = Database()
        cursor = db.cursor()
        cursor.execute("""
            SELECT a.nombre, a.apellido, g.nombre as grupo_nombre,
                   t.titulo as tarea_titulo, t.tipo,
                   ta.estado, ta.calificacion, ta.comentario
            FROM tarea_alumno ta
            JOIN alumnos a ON ta.alumno_id = a.id
            JOIN tareas t ON ta.tarea_id = t.id
            JOIN grupos g ON t.grupo_id = g.id
            ORDER BY g.nombre, a.apellido, a.nombre, t.fecha_entrega
        """)
        filas = cursor.fetchall()

        headers = ["Apellido", "Nombre", "Grupo", "Tarea", "Tipo", "Estado", "Calificacion", "Comentario"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = ESTILOS["header_font"]
            cell.fill = ESTILOS["header_fill"]
            cell.alignment = Alignment(horizontal="center")
            cell.border = ESTILOS["border"]

        for i, fila in enumerate(filas, 2):
            valores = [
                fila["apellido"], fila["nombre"], fila["grupo_nombre"],
                fila["tarea_titulo"], fila["tipo"].capitalize(),
                fila["estado"].capitalize(),
                fila["calificacion"] if fila["calificacion"] is not None else "-",
                fila["comentario"] or "-"
            ]
            for col, val in enumerate(valores, 1):
                cell = ws.cell(row=i, column=col, value=val)
                cell.border = ESTILOS["border"]
                cell.alignment = Alignment(horizontal="center")

        ws.column_dimensions["A"].width = 18
        ws.column_dimensions["B"].width = 18
        ws.column_dimensions["C"].width = 20
        ws.column_dimensions["D"].width = 40
        ws.column_dimensions["E"].width = 14
        ws.column_dimensions["F"].width = 14
        ws.column_dimensions["G"].width = 14
        ws.column_dimensions["H"].width = 30

        wb.save(ruta)
        return True
    except Exception:
        return False


def exportar_reporte_pdf(ruta):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.platypus.flowables import HRFlowable

        doc = SimpleDocTemplate(ruta, pagesize=A4)
        elementos = []
        styles = getSampleStyleSheet()

        titulo = Paragraph("Informe de Gestion de Tareas Docentes", styles["Title"])
        elementos.append(titulo)
        elementos.append(Spacer(1, 12))

        grupos = obtener_grupos()
        total_tareas = len(obtener_tareas())
        total_alumnos = sum(len(obtener_alumnos(g["id"])) for g in grupos)

        tareas = obtener_tareas()
        pendientes_total = sum((t["total_alumnos"] or 0) - (t["entregados"] or 0) for t in tareas)
        entregados_total = sum(t["entregados"] or 0 for t in tareas)
        total_asig = pendientes_total + entregados_total
        porcentaje = round(entregados_total / total_asig * 100, 1) if total_asig > 0 else 0

        resumen_data = [
            ["Metodo", "Valor"],
            ["Total Grupos", str(len(grupos))],
            ["Total Alumnos", str(total_alumnos)],
            ["Total Tareas", str(total_tareas)],
            ["Entregas Completadas", f"{porcentaje}%"],
            ["Entregas Pendientes", str(pendientes_total)],
        ]

        resumen_tabla = Table(resumen_data, colWidths=[200, 200])
        resumen_tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#ecf0f1")),
        ]))
        elementos.append(resumen_tabla)
        elementos.append(Spacer(1, 24))

        for grupo in grupos:
            tareas_grupo = obtener_tareas(grupo["id"])
            if not tareas_grupo:
                continue

            elementos.append(Paragraph(f"Grupo: {grupo['nombre']} - {grupo['materia']}", styles["Heading2"]))
            elementos.append(Spacer(1, 6))

            tabla_data = [["Tarea", "Tipo", "Fecha Entrega", "Progreso", "Prioridad"]]
            for t in tareas_grupo:
                entregados = t["entregados"] or 0
                total = t["total_alumnos"] or 0
                progreso = f"{round(entregados / total * 100, 1) if total > 0 else 0}%"
                tabla_data.append([
                    t["titulo"], t["tipo"].capitalize(), t["fecha_entrega"],
                    f"{entregados}/{total} ({progreso})", t["prioridad"].capitalize()
                ])

            t = Table(tabla_data, colWidths=[180, 80, 90, 100, 70])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3498db")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f5f6fa")),
            ]))
            elementos.append(t)
            elementos.append(Spacer(1, 18))

        doc.build(elementos)
        return True
    except Exception:
        return False
