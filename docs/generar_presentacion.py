import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, Image, KeepTogether
)
from reportlab.platypus.flowables import Flowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "presentacion-docentes.pdf")

PALETA = {
    "azul_oscuro": colors.HexColor("#3a5a7c"),
    "azul_medio": colors.HexColor("#8db8d8"),
    "azul_claro": colors.HexColor("#d8e3f0"),
    "azul_muy_claro": colors.HexColor("#f3f6fb"),
    "blanco": colors.white,
    "negro": colors.HexColor("#000000"),
    "texto": colors.HexColor("#1a1a1a"),
    "gris": colors.HexColor("#666666"),
    "rosa": colors.HexColor("#f0d8e0"),
    "ambar": colors.HexColor("#f0e8d0"),
    "menta": colors.HexColor("#d0e8d8"),
}


class ColorBar(Flowable):
    def __init__(self, width, height, color):
        super().__init__()
        self.width = width
        self.height = height
        self._color = color

    def draw(self):
        self.canv.setFillColor(self._color)
        self.canv.roundRect(0, 0, self.width, self.height, 3, fill=1, stroke=0)


def build_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "TituloPortada",
        parent=styles["Title"],
        fontSize=26,
        leading=32,
        textColor=PALETA["blanco"],
        alignment=TA_CENTER,
        spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        "SubtituloPortada",
        parent=styles["Normal"],
        fontSize=14,
        leading=20,
        textColor=PALETA["azul_claro"],
        alignment=TA_CENTER,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontSize=20,
        leading=26,
        textColor=PALETA["azul_oscuro"],
        spaceAfter=10,
        spaceBefore=6,
    ))
    styles.add(ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=15,
        leading=20,
        textColor=PALETA["azul_oscuro"],
        spaceAfter=8,
        spaceBefore=12,
    ))
    styles.add(ParagraphStyle(
        "H3",
        parent=styles["Heading3"],
        fontSize=13,
        leading=17,
        textColor=PALETA["azul_oscuro"],
        spaceAfter=6,
        spaceBefore=8,
    ))
    styles.add(ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=11,
        leading=16,
        textColor=PALETA["texto"],
        alignment=TA_JUSTIFY,
        spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        "BulletItem",
        parent=styles["BodyText"],
        fontSize=11,
        leading=16,
        textColor=PALETA["texto"],
        leftIndent=18,
        bulletIndent=6,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "Pie",
        parent=styles["Normal"],
        fontSize=9,
        textColor=PALETA["gris"],
        alignment=TA_CENTER,
    ))
    return styles


def make_table(data, col_widths=None, header=True):
    t = Table(data, colWidths=col_widths, repeatRows=1 if header else 0)
    style_cmds = [
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (0, 0), (-1, -1), PALETA["texto"]),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, PALETA["azul_claro"]),
    ]
    if header:
        style_cmds += [
            ("BACKGROUND", (0, 0), (-1, 0), PALETA["azul_oscuro"]),
            ("TEXTCOLOR", (0, 0), (-1, 0), PALETA["blanco"]),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
        ]
    else:
        for i in range(0, len(data), 2):
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), PALETA["azul_muy_claro"]))
    t.setStyle(TableStyle(style_cmds))
    return t


def make_card(styles, titulo, texto, color_borde):
    data = [
        [Paragraph(titulo, styles["H3"]), ColorBar(3, 36, color_borde)],
        [Paragraph(texto, styles["Body"]), ""],
    ]
    t = Table(data, colWidths=[None, 12])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALETA["blanco"]),
        ("VALIGN", (0, 0), (0, 1), "TOP"),
        ("SPAN", (1, 0), (1, 1)),
        ("LEFTPADDING", (0, 0), (0, 1), 14),
        ("RIGHTPADDING", (0, 0), (0, 1), 10),
        ("TOPPADDING", (0, 0), (0, 1), 10),
        ("BOTTOMPADDING", (0, 0), (0, 1), 10),
        ("LINEAFTER", (0, 0), (0, 1), 0.5, PALETA["azul_claro"]),
        ("ROUNDEDCORNERS", (0, 0), (-1, -1), 6),
    ]))
    return t


def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="Gestor de Tareas Docentes — Presentacion",
        author="ProyectoM",
    )
    styles = build_styles()
    story = []
    ancho = A4[0] - 4 * cm

    # ═══════════════ PORTADA ═══════════════
    story.append(Spacer(1, 80))
    portada_bg = Table(
        [[Paragraph("Gestor de Tareas Docentes", styles["TituloPortada"])]],
        colWidths=[ancho],
        rowHeights=[220],
    )
    portada_bg.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALETA["azul_oscuro"]),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROUNDEDCORNERS", (0, 0), (-1, -1), 12),
        ("LEFTPADDING", (0, 0), (-1, -1), 30),
        ("RIGHTPADDING", (0, 0), (-1, -1), 30),
    ]))
    story.append(portada_bg)
    story.append(Spacer(1, 16))

    subtitulos = [
        "Software de Escritorio para la Gestion de Tareas Escolares",
        "Calificacion agil con Codigos QR desde el Telefono",
        "Acceso web para Alumnos — Sin instalar nada",
    ]
    for s in subtitulos:
        story.append(Paragraph(s, styles["SubtituloPortada"]))
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 40))
    story.append(HRFlowable(width="60%", thickness=1, color=PALETA["azul_medio"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Documento de Presentacion para Docentes", styles["Pie"]))
    story.append(Paragraph("Junio 2026", styles["Pie"]))
    story.append(PageBreak())

    # ═══════════════ INTRODUCCION ═══════════════
    story.append(Paragraph("1. Introduccion", styles["H1"]))
    story.append(Paragraph(
        "El <b>Gestor de Tareas Docentes</b> es una aplicacion de escritorio disenada especificamente "
        "para profesores que necesitan administrar las tareas, proyectos y examenes que asignan a sus "
        "grupos de alumnos. Combina la potencia de una aplicacion nativa de escritorio con la "
        "comodidad de un servidor web local para que los alumnos consulten sus pendientes y "
        "calificaciones desde cualquier dispositivo.",
        styles["Body"],
    ))
    story.append(Paragraph(
        "A diferencia de plataformas en linea como Google Classroom o Moodle, este software no depende "
        "de Internet. Todo funciona en la red local del docente, incluso usando el punto de acceso movil "
        "(Hotspot) de su laptop. Los datos se almacenan localmente en una base de datos SQLite, "
        "garantizando privacidad y control total sobre la informacion.",
        styles["Body"],
    ))

    # ═══════════════ PROBLEMAS QUE RESUELVE ═══════════════
    story.append(Spacer(1, 6))
    story.append(Paragraph("2. Problemas que Resuelve", styles["H1"]))

    problemas = [
        ("Perdida de tiempo en tareas administrativas",
         "Buscar listas en papel, registrar notas a mano y hacer seguimiento individual "
         "de cada alumno consume horas que el docente podria dedicar a la ensenanza. "
         "El Gestor automatiza todo el proceso."),
        ("Desorganizacion de calificaciones",
         "Las notas dispersas en cuadernos, hojas sueltas o archivos Excel dificultan "
         "el seguimiento. Con este software, cada tarea y calificacion queda registrada "
         "de forma estructurada y consultable."),
        ("Falta de visibilidad para los alumnos",
         "Los alumnos frecuentemente olvidan sus tareas pendientes o desconocen sus "
         "calificaciones. La web de acceso les permite consultar en tiempo real desde "
         "su telefono que tareas les faltan y que notas han obtenido."),
        ("Proceso de calificacion lento",
         "Corregir trabajos y registrar notas alumno por alumno en una lista es lento. "
         "El sistema de QR permite que el docente califique desde su telefono apuntando "
         "la camara al codigo QR del alumno, reduciendo el tiempo drasticamente."),
        ("Dependencia de Internet",
         "Muchas escuelas no tienen conexion estable a Internet. Este software funciona "
         "completamente offline en la red local, sin requerir acceso a la nube."),
    ]
    for titulo, desc in problemas:
        story.append(Paragraph(f"<b>{titulo}</b>", styles["H3"]))
        story.append(Paragraph(desc, styles["Body"]))

    # ═══════════════ VENTAJAS ═══════════════
    story.append(Spacer(1, 6))
    story.append(Paragraph("3. Ventajas del Proyecto", styles["H1"]))

    ventajas_data = [
        ["Ventaja", "Descripcion"],
        ["100% Offline", "No requiere Internet. Funciona en la red WiFi local o el Hotspot de la laptop."],
        ["Sin costo", "Software libre y gratuito. Sin suscripciones ni licencias."],
        ["Datos seguros", "Base de datos local SQLite. La informacion nunca sale de la computadora del docente."],
        ["Multiplataforma", "Funciona en Windows, Linux y macOS."],
        ["Web para alumnos", "Los alumnos acceden desde su navegador sin instalar aplicaciones."],
        ["QR para calificar", "El docente califica escaneando QR desde su telefono. Rapido y sin errores."],
        ["Reportes automaticos", "Exporta calificaciones y tareas a Excel y PDF con un solo click."],
        ["Backup sencillo", "Copia de seguridad de la base de datos desde el menu de la aplicacion."],
        ["Interfaz moderna", "Diseno minimalista con paleta de colores pastel, texto negro de alta legibilidad."],
    ]
    story.append(make_table(ventajas_data, col_widths=[ancho * 0.3, ancho * 0.7]))
    story.append(Spacer(1, 4))

    # ═══════════════ CARACTERISTICAS ═══════════════
    story.append(Paragraph("4. Funcionalidades Principales", styles["H1"]))

    cards = [
        ("Gestion de Grupos",
         "Cree y administre multiples grupos o clases. Cada grupo tiene su materia, "
         "descripcion y periodo academico. Organice sus alumnos por grupo para una "
         "gestion ordenada.", PALETA["azul_medio"]),
        ("Gestion de Alumnos",
         "Registre alumnos con nombre, apellido y email. Visualice el progreso "
         "individual de cada alumno: porcentaje de tareas completadas, entregadas y "
         "calificadas en tiempo real.", PALETA["azul_medio"]),
        ("Tareas y Asignaciones",
         "Cree tareas con titulo, descripcion, tipo (tarea, proyecto, examen, practica), "
         "fecha de entrega y prioridad (alta, media, baja). Al asignar a un grupo, "
         "automaticamente se asigna a todos los alumnos.", PALETA["azul_medio"]),
        ("Seguimiento por Alumno",
         "Para cada tarea, vea el estado de cada alumno: pendiente, entregado o "
         "calificado. Marque entregas, asigne notas de 0 a 10 y agregue comentarios "
         "personalizados.", PALETA["azul_medio"]),
        ("Dashboard Inteligente",
         "Panel de inicio con tarjetas de resumen: total de grupos, tareas, porcentaje "
         "de cumplimiento y pendientes. Alertas de tareas vencidas y proximas entregas "
         "en los siguientes 7 dias.", PALETA["azul_medio"]),
        ("Calendario Visual",
         "Vista de calendario mensual con las fechas de entrega coloreadas por prioridad "
         "(rosa = alta, ambar = media, menta = baja). Haga click en cualquier fecha para "
         "ver las tareas de ese dia.", PALETA["azul_medio"]),
        ("Reportes Profesionales",
         "Exporte la lista de tareas a Excel, las calificaciones completas a Excel, y "
         "genere un informe resumido en PDF. Ideal para entregar a coordinacion o padres "
         "de familia.", PALETA["azul_medio"]),
        ("Acceso Web para Alumnos",
         "Active el servidor local con un click. Los alumnos acceden desde su navegador "
         "a una pagina web donde seleccionan su grupo y nombre, y ven sus tareas "
         "pendientes con fechas, prioridades y calificaciones.", PALETA["azul_medio"]),
    ]
    for titulo, texto, color in cards:
        story.append(Spacer(1, 4))
        story.append(make_card(styles, titulo, texto, color))

    # ═══════════════ FLUJO QR ═══════════════
    story.append(PageBreak())
    story.append(Paragraph("5. Calificacion con QR: El Corazon de la Eficiencia", styles["H1"]))
    story.append(Paragraph(
        "El sistema de calificacion mediante codigos QR es la caracteristica mas innovadora del proyecto. "
        "Elimina la necesidad de buscar manualmente al alumno en una lista y reduce el tiempo de "
        "calificacion a segundos por alumno.",
        styles["Body"],
    ))

    story.append(Paragraph("Como Funciona", styles["H2"]))

    pasos_qr = [
        ["Paso", "Accion del Docente", "Resultado"],
        ["1", "Activa el servidor en la seccion \"Acceso\" con un click",
         "El servidor web local se inicia en segundos"],
        ["2", "Selecciona una tarea y presiona \"Calificar QR\"",
         "Se genera un codigo QR unico en la pantalla de su PC"],
        ["3", "Escanea el QR de la PC con la camara de su telefono",
         "Se abre la web de calificacion en el telefono"],
        ["4", "Apunta la camara del telefono al QR del alumno",
         "El sistema identifica automaticamente al alumno"],
        ["5", "Ingresa la nota (0-10) y un comentario opcional",
         "La calificacion se guarda instantaneamente en la BD"],
        ["6", "Repite desde el paso 4 con el siguiente alumno",
         "Todos los alumnos se califican en minutos"],
    ]
    story.append(make_table(pasos_qr, col_widths=[ancho * 0.08, ancho * 0.44, ancho * 0.48]))

    story.append(Spacer(1, 10))
    story.append(Paragraph("Beneficios del Sistema QR", styles["H2"]))

    beneficios_qr = [
        "<b>Velocidad:</b> Calificar un alumno toma menos de 10 segundos. Un grupo de 40 alumnos se califica en minutos.",
        "<b>Sin errores:</b> El QR identifica automaticamente al alumno. No hay confusion de nombres ni busquedas manuales.",
        "<b>Movilidad:</b> El docente puede caminar por el salon con su telefono calificando a cada alumno en su lugar.",
        "<b>Sin instalar apps:</b> El telefono del docente usa el navegador. No requiere instalar ninguna aplicacion adicional.",
        "<b>Feedback inmediato:</b> El alumno puede ver su calificacion y comentario al instante desde la web de acceso.",
    ]
    for b in beneficios_qr:
        story.append(Paragraph(f"• {b}", styles["BulletItem"]))

    # ═══════════════ FACILIDAD DE USO ═══════════════
    story.append(Spacer(1, 10))
    story.append(Paragraph("6. Facilidad de Uso", styles["H1"]))
    story.append(Paragraph(
        "El software fue disenado pensando en docentes que no necesariamente tienen experiencia "
        "tecnica. La interfaz es intuitiva, con botones claros, formularios simples y una curva "
        "de aprendizaje minima.",
        styles["Body"],
    ))

    facilidad = [
        ("Instalacion simple",
         "Solo se requiere Python 3.11+. Con dos comandos se instala y ejecuta. "
         "Alternativamente, use Docker para un despliegue aun mas sencillo."),
        ("Interfaz familiar",
         "Ventanas, tablas, combos y botones estandar de Windows. Cualquier persona "
         "que haya usado Excel o Word se sentira comoda inmediatamente."),
        ("Flujo de trabajo natural",
         "Las secciones siguen el orden logico: crear grupos → agregar alumnos → "
         "asignar tareas → hacer seguimiento → calificar → exportar reportes."),
        ("Datos de ejemplo incluidos",
         "Al iniciar por primera vez, la aplicacion incluye datos de demostracion "
         "(1 grupo, 5 alumnos, 3 tareas) para que el docente pueda explorar todas "
         "las funcionalidades sin tener que crear datos manualmente."),
        ("Mensajes de ayuda contextuales",
         "Si falta informacion obligatoria o hay un error, la aplicacion muestra "
         "mensajes claros explicando que se necesita corregir."),
        ("Backup sencillo",
         "El menu Archivo permite hacer copias de seguridad de toda la base de datos "
         "con dos clicks. Ideal para respaldar antes de cada periodo academico."),
    ]
    for titulo, desc in facilidad:
        story.append(Paragraph(f"<b>{titulo}</b>", styles["H3"]))
        story.append(Paragraph(desc, styles["Body"]))

    # ═══════════════ REQUISITOS ═══════════════
    story.append(Spacer(1, 10))
    story.append(Paragraph("7. Requisitos Tecnicos", styles["H1"]))
    story.append(Paragraph(
        "Los requisitos son minimos. Cualquier laptop moderna —incluso equipos de gama baja— "
        "puede ejecutar el software sin problemas.",
        styles["Body"],
    ))

    requisitos_data = [
        ["Componente", "Requisito"],
        ["Sistema Operativo", "Windows 10/11, Linux, macOS"],
        ["Procesador", "Cualquier procesador de los ultimos 10 anios"],
        ["Memoria RAM", "2 GB minimo (4 GB recomendado)"],
        ["Espacio en disco", "200 MB (incluye Python y dependencias)"],
        ["Camara (docente)", "Camara del telefono para escanear QR (no requiere app)"],
        ["Red", "WiFi local o Punto de Acceso Movil (Hotspot)"],
        ["Software adicional", "Navegador web en el telefono de los alumnos"],
    ]
    story.append(make_table(requisitos_data, col_widths=[ancho * 0.35, ancho * 0.65]))

    # ═══════════════ COMPARATIVA ═══════════════
    story.append(Spacer(1, 14))
    story.append(Paragraph("8. Comparacion con Alternativas", styles["H1"]))
    story.append(Paragraph(
        "A continuacion se presenta una comparacion entre el Gestor de Tareas Docentes "
        "y las alternativas mas comunes utilizadas por profesores:",
        styles["Body"],
    ))

    comparativa = [
        ["Caracteristica", "Gestor de Tareas", "Google Classroom", "Excel / Papel"],
        ["Requiere Internet", "No", "Si", "No"],
        ["Costo", "Gratis", "Gratis", "Bajo / Gratis"],
        ["Calificacion QR", "Si", "No", "No"],
        ["Web para alumnos", "Si (local)", "Si (nube)", "No"],
        ["Datos locales", "Si (SQLite)", "No (nube)", "Si"],
        ["Reportes automaticos", "Excel + PDF", "Limitado", "Manual"],
        ["Curva de aprendizaje", "Baja", "Media", "Baja"],
        ["Personalizable", "Si (codigo abierto)", "No", "Si"],
    ]
    story.append(make_table(comparativa, col_widths=[ancho * 0.28, ancho * 0.24, ancho * 0.24, ancho * 0.24]))

    # ═══════════════ CONCLUSION ═══════════════
    story.append(Spacer(1, 20))
    story.append(Paragraph("9. Conclusion", styles["H1"]))
    story.append(Paragraph(
        "El <b>Gestor de Tareas Docentes</b> representa una solucion integral, moderna y eficiente "
        "para la gestion academica diaria. Combina lo mejor de una aplicacion de escritorio robusta "
        "con la agilidad de la tecnologia QR y la accesibilidad de una interfaz web para alumnos.",
        styles["Body"],
    ))
    story.append(Paragraph(
        "Al ser completamente offline y gratuito, elimina las barreras de conectividad y costo que "
        "limitan a muchas instituciones educativas. Su diseno centrado en el docente asegura que "
        "cada funcionalidad resuelva un problema real del aula, sin complejidad innecesaria.",
        styles["Body"],
    ))
    story.append(Paragraph(
        "Invitamos a los docentes a probar el software, explorar sus funcionalidades con los datos "
        "de ejemplo incluidos, y experimentar la diferencia que un sistema de gestion de tareas "
        "bien disenado puede hacer en su trabajo diario.",
        styles["Body"],
    ))

    story.append(Spacer(1, 30))
    story.append(HRFlowable(width="40%", thickness=1, color=PALETA["azul_medio"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Gestor de Tareas Docentes — Junio 2026", styles["Pie"]))
    story.append(Paragraph("Software libre y gratuito para la comunidad educativa", styles["Pie"]))

    doc.build(story)


if __name__ == "__main__":
    build_pdf()
    print(f"PDF generado: {OUTPUT}")
