---
name: memoria-calculo-marimo
description: >-
  Crea, edita y sincroniza memorias de cálculo reactivas en Marimo integradas
  con el Vault Zettelkasten de Obsidian y con FreeCAD en dos pasos. Úsala
  cuando haya que desarrollar cálculos de ingeniería, dimensionar componentes
  con estándares comerciales argentinos, generar croquis SVG paramétricos o
  exportar memorias HTML para terceros.
---

# Memorias de Cálculo Reactivas en Marimo (`mc_helpers.py`)

## Flujo de Trabajo

1. **Fundamento Atómico Previo (`wiki/10_Notas_Atomicas/`):**
   - Verifica o crea las notas atómicas en `proyectos/<proyecto>/wiki/10_Notas_Atomicas/` con frontmatter YAML (`id`, `tipo: nota-atomica`, `estado`, `fuentes` con cita, archivo y página exacta).

2. **Estructura Estándar del Script Marimo (`calculos/XX_<tema>.py`):**
   - Incluye cabecera PEP 723 (`marimo`, `pint`, `matplotlib`, `numpy`, `sympy`) para ejecución directa vía `uv` o `.venv_calculos`.
   - Resuelve `_herramientas` buscando primero `Path(__file__).resolve().parent.parent / "_herramientas"` y luego `../../_herramientas`.
   - Usa los bloques de `_herramientas/mc_helpers.py`:
     - `crear_estado_param` + `controles_sincronizados` para mantener sincronizados sliders gruesos (portada) y ajustes finos/exactos junto a gráficos en modo **Slides**.
     - `ecuacion_mathcad` + `semaforo_verificacion` vinculados con `ref_wiki="<slug-nota>"`.
     - `adoptar_comercial` + `tarjeta_adopcion_comercial` para pasar del valor teórico al estándar comercial argentino (`IRAM` / `LAC` / `DIN`).
     - `LienzoSVG` (o croquis específicos) y `mo.mermaid` para esquemas técnicos reactivos en tiempo real. **Importante en Mermaid:** pasa siempre textos con medidas en pulgadas (`3"`, `1/8"`) por `mch.etiqueta_mermaid(txt)` para convertir `"` a `″` (`\u2033`) y evitar que cierre prematuramente las comillas del nodo `N["..."]`.
     - `RegistroMemoria` para registrar los alias exportables hacia FreeCAD.

3. **Validación Técnica de la Memoria:**
   - Ejecuta `.venv_calculos/bin/marimo check <archivo.py>` y `.venv_calculos/bin/python <archivo.py>` asegurando cero errores de DAG o unidades `pint`.

4. **Exportación a Obsidian, HTML con Parámetros en Vivo, QR y Sincronización en 2 Pasos con FreeCAD:**
   - Define los valores por defecto de los controles entre `# INICIO_VALORES_VIVOS` y `# FIN_VALORES_VIVOS` (`VALORES_INICIALES = {...}`) para que `exportar_html_compartible(..., interactivo_wasm=True, valores_vivos=...)` congele en el `.html` recién creado los parámetros exactos que el usuario ajustó en vivo (y permita seguir moviéndolos en el navegador vía WebAssembly).
   - Cierra siempre la memoria con `mch.tarjeta_qr_y_enlaces(mo, ruta_archivo=..., interactivo_wasm=...)`, que genera el **código QR vectorial** hacia el archivo en el repositorio de GitHub (`blob/<rama>/...`), el botón para copiar el enlace interactivo directo (`raw.githack.com`) y el botón de descarga inmediata del `.html`.
   - Genera `parametros_calculados.json` y la nota espejo `.md` + `.svg` en `wiki/25_Memorias_Calculo/`.
   - **Paso 1 (Solo lectura):** ejecuta `PROYECTO=<proyecto> python3 _herramientas/sincronizar_calculos.py` y presenta la tabla de diferencias al usuario.
   - **Paso 2 (Tras confirmación del usuario):** ejecuta `--aplicar --regenerar-3d` y valida los `.FCStd` afectados con `validar_fcstd.py`.
