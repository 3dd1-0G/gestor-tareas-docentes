# Diseno UX/UI

La aplicacion usa un estilo **minimalista y moderno** con una **paleta azul pastel**. Todo el texto es negro (#000000) para maxima legibilidad. Los tamanos de fuente siguen una jerarquia clara.

## Paleta de Colores

### Colores Principales

| Rol | Hex | Muestra |
|-----|-----|---------|
| Fondo de ventana | `#f3f6fb` | Blanco azulado muy claro |
| Sidebar (fondo) | `#d8e3f0` | Azul pastel |
| Sidebar (seleccionado) | `#b8cce0` | Azul pastel medio |
| Sidebar (hover) | `#c8d8e8` | Azul pastel claro |
| Boton primario | `#8db8d8` | Azul medio |
| Boton primario hover | `#7aa3ca` | Azul medio oscuro |
| Boton eliminar | `#e0b8c0` | Rosa pastel (complemento) |
| Boton eliminar hover | `#d4a4b0` | Rosa pastel oscuro |
| Boton secundario | `#d4d8dc` | Gris azulado |
| Boton secundario hover | `#c4cad0` | Gris azulado oscuro |

### Superficies

| Rol | Hex | Descripcion |
|-----|-----|-------------|
| Fondo de tarjetas | `#ffffff` | Blanco puro |
| Header de tabla | `#e8eef5` | Azul muy claro |
| Lineas de tabla | `#e8edf2` | Azul casi blanco |
| Bordes | `#cdd5df` | Gris azulado |
| Inputs (borde) | `#c0cad4` | Gris azulado medio |
| Inputs (focus) | `#8db8d8` | Azul medio |
| Menu bar | `#ffffff` | Blanco |
| Menu hover | `#e8eef5` | Azul muy claro |
| Status bar | `#ffffff` | Blanco |

### Estados y Prioridades

| Estado | Hex | Uso |
|--------|-----|-----|
| Alta / Pendiente | `#f0d8e0` | Rosa pastel |
| Media / Entregado | `#f0e8d0` | Ambar pastel |
| Baja / Calificado | `#d0e8d8` | Menta pastel |

### Dashboard - Bordes de Tarjetas

| Metrica | Hex |
|---------|-----|
| Total Grupos | `#8db8d8` |
| Total Tareas | `#a8c4d8` |
| Cumplimiento | `#98c8b0` |
| Pendientes | `#e8d4a0` |

## Jerarquia Tipografica

| Nivel | Tamano | Peso | Uso |
|-------|--------|------|-----|
| H1 | 22px | 700 | Titulo de seccion (`#tituloSeccion`) |
| H2 | 16px | 600 | Subtitulos de tabla |
| H3 | 15px | 600 | Titulos de tarjeta |
| Body | 13-14px | 400 | Texto general, tablas, inputs |
| Small | 11px | 400 | Status bar |
| Header tabla | 11px | 600 | UPPERCASE + letter-spacing |
| Caption | 10px | 400 | Badges, contadores |

## Componentes

### Sidebar

- Ancho fijo: 180px
- Items con icono emoji + texto
- Padding: 10px 18px, margen: 2px 10px
- Borde derecho: 1px solid #c0cddb
- Item seleccionado: fondo #b8cce0, peso 600
- Item hover: fondo #c8d8e8

### Botones

- Sin borde, border-radius: 8px
- Padding: 8px 22px
- Peso: 500
- Transicion de color en hover/pressed

### Tablas

- Fondo blanco, border-radius: 10px
- Borde: 1px solid #cdd5df
- Gridlines: #e8edf2
- Header: fondo #e8eef5, texto UPPERCASE 11px 600
- Celdas: padding 8px 14px
- Seleccion: fondo #d8e3f0

### Inputs

- Borde: 1px solid #c0cad4
- Border-radius: 8px
- Padding: 8px 14px
- Focus: borde #8db8d8, fondo #f8fafd

### Calendario

- Fondo blanco, border-radius: 12px
- Fechas coloreadas segun prioridad (rosa/ambar/menta pastel)
- Navegacion con botones redondeados, hover #e8eef5

### Scrollbars

- Ancho: 8px
- Handle: #cdd5df (normal), #b0bcc8 (hover)
- Sin flechas

### Dialogos

- Fondo: #f3f6fb
- Sin bordes ni sombras adicionales

## Consistencia Web

Las paginas HTML (`index.html` y `docente.html`) usan la misma paleta de colores y jerarquia tipografica que la aplicacion de escritorio, garantizando una experiencia visual coherente en todos los dispositivos.

### Web - Colores equivalentes

| Elemento | CSS |
|----------|-----|
| Fondo | `background: #f3f6fb` |
| Tarjetas | `background: #ffffff; border: 1px solid #cdd5df` |
| Header tabla | `background: #e8eef5; border-bottom: 2px solid #cdd5df` |
| Badge alta | `background: #f0d8e0` |
| Badge media | `background: #f0e8d0` |
| Badge baja | `background: #d0e8d8` |
| Boton primario | `background: #8db8d8` |
| Input focus | `border-color: #8db8d8` |
