---
name: memoria-calculo-marimo
description: >-
  Crea, edita y sincroniza memorias de cálculo reactivas en Marimo integradas
  con el Vault Zettelkasten de Obsidian y con FreeCAD en dos pasos. Úsala
  cuando haya que desarrollar cálculos de ingeniería, dimensionar componentes
  con estándares comerciales argentinos, generar croquis SVG paramétricos o
  exportar memorias HTML para terceros con QR y GitHub Pages.
---

# Memorias de Cálculo Reactivas en Marimo (`mc_helpers.py`)

## Flujo de Trabajo Estándar

1. **Partir siempre de la plantilla condensada:**
   - Copia `_plantillas/PLANTILLA_MEMORIA_MARIMO.py` hacia `proyectos/<proyecto>/calculos/XX_<tema>.py`.
   - Conserva la cabecera PEP 723 (`marimo`, `pint`, `matplotlib`, `numpy`, `sympy`, `segno`) y la resolución híbrida de `_herramientas/` (local del proyecto primero, raíz del repo como respaldo).

2. **Fundamento Atómico Previo (`wiki/10_Notas_Atomicas/`):**
   - Verifica o crea las notas atómicas en `proyectos/<proyecto>/wiki/10_Notas_Atomicas/` con frontmatter YAML (`id`, `tipo: nota-atomica`, `estado`, `fuentes` con cita, archivo y página exacta).

3. **Reglas Visuales y de UX Obligatorias (`_herramientas/mc_helpers.py`):**
   - **Alternador Modo Claro / Modo Oscuro al inicio:** incluye `sw_tema = mch.selector_tema(mo, ...)` en el encabezado de la portada y aplica `tema_css, nombre_tema, paleta = mch.aplicar_tema(mo, oscuro=bool(sw_tema.value), plt=plt)` en la celda de cálculo (para no resetear sliders al cambiar de tema).
   - **CSS compatible con Marimo 0.26+ (Tailwind v4):** define siempre variables `--background`, `--popover`, `--card`, `--border`, etc. como **colores hexadecimales completos** (nunca tripletas HSL sueltas de Tailwind v3, que producen transparencias `rgba(0,0,0,0)` en menús y bordes claros rotos).
   - **Botones con `kind="success"` / `kind="info"`:** evita `mo.ui.run_button` con `kind="neutral"` (se renderiza blanco en Shadow DOM).
   - **Bloques técnicos reutilizables:**
     - `crear_estado_param` + `controles_sincronizados` para controles grueso/fino/exacto sincronizados en **Slides**.
     - `ecuacion_mathcad` + `semaforo_verificacion` con `ref_wiki="<slug-nota>"`.
     - `adoptar_comercial` + `tarjeta_adopcion_comercial` para pasar de valor teórico a estándar comercial argentino (`IRAM 2502`, `LAC`, `DIN`).
     - `LienzoSVG(..., tema=nombre_tema)` y `mo.mermaid` sanitizando siempre pulgadas (`3"`, `1/8"`) con `mch.etiqueta_mermaid(txt)` y estilos vía `mch.estilo_mermaid_nodo(es_oscuro, ...)`.

4. **Validación, Exportación HTML + QR y Sincronización en 2 Pasos con FreeCAD:**
   - Valida con `.venv_calculos/bin/marimo check <archivo.py>` y `.venv_calculos/bin/python <archivo.py>`.
   - Define `VALORES_INICIALES` entre `# INICIO_VALORES_VIVOS` y `# FIN_VALORES_VIVOS`.
   - En el selector de exportación, ofrece primero **`HTML ligero`** (`interactivo_wasm=False`, apertura instantánea en celular) y segundo **`HTML interactivo (WASM)`** (`interactivo_wasm=True`), pasando `valores_vivos`, `oscuro=es_oscuro` y `formato_vertical_movil=True` (quita `layout_file` para que en celular abra vertical).
   - Cierra con `mch.tarjeta_qr_y_enlaces(mo, ..., tema=nombre_tema)` (2 paneles simétricos: izquierda = **HTML en GitHub Pages**, derecha = **carpeta principal del proyecto en GitHub**) y `mch.publicar_archivo_en_github(ruta_html)` para actualizar `origin/<rama>` y `gh-pages` sin cambiar de rama local.
   - **Sincronización en 2 pasos hacia FreeCAD:** ejecuta primero `PROYECTO=<proyecto> python3 _herramientas/sincronizar_calculos.py` (Paso 1) y espera confirmación explícita del usuario antes de `--aplicar --regenerar-3d` (Paso 2).
