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

3. **Reglas Visuales y Guía de Diseño — Familia Océano (`_herramientas/mc_helpers.py`):**
   - **Selector de 4 paletas al inicio:** incluye `sw_tema = mch.selector_tema(mo, tema_por_defecto=...)` en el encabezado de la portada y aplica `tema_css, nombre_tema, paleta = mch.aplicar_tema(mo, tema=sw_tema.value, plt=plt)` en la celda de cálculo:
     - `oceano_oscuro`: pantalla diaria.
     - `oceano_proyector`: proyector con luz natural / sala clara (tipografía `1.15em`, líneas `2.8 pt`).
     - `oceano_proyector_oscuro`: proyector en penumbra / persianas (fondo `#0A1224`, tipografía `1.15em`, líneas `2.8 pt`).
     - `oceano_impresion`: papel / PDF (fondo blanco, sin rellenos pesados, `@media print` integrado en todos los temas).
   - **Gráficas accesibles en B/N y proyector:** usa `mch.estilo_serie(nombre_tema, i)` para combinar siempre **color + estilo de línea + marcador** en orden de luminosidad (`azul` continua/círculo, `verde` punteada/cuadrado, `lila` rayada/triángulo, `rojo` punto-raya/rombo, `cian`, `naranja`), fondo igual al documento y sin marcos pesados.
   - **CSS compatible con Marimo 0.26+ (Tailwind v4):** variables siempre en hex completos (nunca tripletas HSL sueltas); botones con `kind="success"` / `kind="info"` (evitar `neutral`).
   - **Bloques técnicos reutilizables:** `crear_estado_param` + `controles_sincronizados`, `ecuacion_mathcad` + `semaforo_verificacion`, `adoptar_comercial` + `tarjeta_adopcion_comercial`, `LienzoSVG(..., tema=nombre_tema)`, `mch.etiqueta_mermaid(txt)` + `mch.estilo_mermaid_nodo(nombre_tema, ...)`.

4. **Validación, Exportación HTML + QR y Sincronización en 2 Pasos con FreeCAD:**
   - Valida con `.venv_calculos/bin/marimo check <archivo.py>` y `.venv_calculos/bin/python <archivo.py>`.
   - Define `VALORES_INICIALES` entre `# INICIO_VALORES_VIVOS` y `# FIN_VALORES_VIVOS`.
   - En el selector de exportación, ofrece primero **`HTML ligero`** (`interactivo_wasm=False`, apertura instantánea en celular) y segundo **`HTML interactivo (WASM)`** (`interactivo_wasm=True`), pasando `valores_vivos`, `oscuro=es_oscuro` y `formato_vertical_movil=True` (quita `layout_file` para que en celular abra vertical).
   - Cierra con `mch.tarjeta_qr_y_enlaces(mo, ..., tema=nombre_tema)` (2 paneles simétricos: izquierda = **HTML en GitHub Pages**, derecha = **carpeta principal del proyecto en GitHub**) y `mch.publicar_archivo_en_github(ruta_html)` para actualizar `origin/<rama>` y `gh-pages` sin cambiar de rama local.
   - **Sincronización en 2 pasos hacia FreeCAD:** ejecuta primero `PROYECTO=<proyecto> python3 _herramientas/sincronizar_calculos.py` (Paso 1) y espera confirmación explícita del usuario antes de `--aplicar --regenerar-3d` (Paso 2).
