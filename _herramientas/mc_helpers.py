"""mc_helpers.py — Kit transversal para memorias de cálculo reactivas en Marimo.

Integra 5 módulos para el ecosistema Marimo + Obsidian (Zettelkasten) + FreeCAD:
  1. Bloques de ecuaciones estilo Mathcad + Semáforos de verificación ingenieril.
  2. Controles sincronizados (grueso / fino / exacto) pensados para modo Slides.
  3. Adopción comercial argentina trazable (Valor Teórico -> Estándar Comercial -> CAD).
  4. Primitivas de croquis técnicos SVG paramétricos en vivo (cortes, rayados, cotas IRAM).
  5. Exportación trazable: JSON puente para FreeCAD (2 pasos), Nota Espejo .md para Obsidian
     con [[wikilinks]], y exportación HTML (instantánea o interactiva WASM en 1 archivo).
"""

from __future__ import annotations

import base64 as _b64
import datetime as _dt
import html as _html
import io as _io
import json
import math
import os as _os
import pprint as _pprint
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable


# ==============================================================================
# 0. RESOLUCIÓN HÍBRIDA DE RUTAS (Desarrollo transversal vs Proyecto autónomo)
# ==============================================================================
def resolver_rutas_proyecto(archivo_memoria: str | Path) -> dict[str, Path]:
    """Descubre las carpetas del proyecto tanto en el repo global como en modo autocontenido."""
    ruta_mem = Path(archivo_memoria).resolve()
    dir_calculos = ruta_mem.parent
    dir_proyecto = dir_calculos.parent

    # Local-first: si el proyecto fue empaquetado de forma autónoma usa su propia _herramientas/
    herr_local = dir_proyecto / "_herramientas"
    herr_global = dir_proyecto.parent.parent / "_herramientas"
    dir_herramientas = herr_local if herr_local.is_dir() else herr_global

    dir_wiki = dir_proyecto / "wiki"
    if not dir_wiki.is_dir():
        cands_wiki = [d for d in sorted(dir_proyecto.glob("wiki*")) if d.is_dir()]
        if cands_wiki:
            dir_wiki = cands_wiki[0]

    return {
        "memoria": ruta_mem,
        "calculos": dir_calculos,
        "proyecto": dir_proyecto,
        "piezas": dir_proyecto / "piezas",
        "wiki": dir_wiki,
        "wiki_memorias": dir_wiki / "25_Memorias_Calculo",
        "wiki_assets": dir_wiki / "25_Memorias_Calculo" / "assets",
        "export_html": dir_calculos / "compartir_html",
        "herramientas": dir_herramientas,
        "json_calculados": dir_calculos / "parametros_calculados.json",
    }


def _formatear_wikilink(ref: str | None) -> str:
    if not ref:
        return ""
    r = ref.strip()
    if not r.startswith("[["):
        r = f"[[{r}]]"
    return r


def etiqueta_mermaid(texto: str) -> str:
    """Sanitiza texto para usar dentro de etiquetas Mermaid N["..."].

    Convierte comillas dobles ASCII (típicas de pulgadas como 3" o 1/8") en el
    símbolo tipográfico de pulgada ″ (U+2033), evitando que cierren prematuramente
    el delimitador del nodo y disparen errores de parseo con paréntesis posteriores.
    """
    return str(texto).replace('"', "″")


def _extraer_magnitud_unidad(val: Any, unidad_salida: str | None = None) -> tuple[float, str]:
    """Extrae (magnitud, unidad_str) desde una Quantity de pint o un número."""
    if hasattr(val, "to") and hasattr(val, "magnitude"):
        q = val.to(unidad_salida) if unidad_salida else val
        u_str = f"{q.units:~P}"
        return float(q.magnitude), u_str
    return float(val), (unidad_salida or "")


# ==============================================================================
# 0b. SISTEMA DE DISEÑO "FAMILIA OCÉANO" (4 PALETAS + GUÍA DE ACCESIBILIDAD)
# ==============================================================================
PALETAS_OCEANO: dict[str, dict[str, Any]] = {
    "oceano_oscuro": {
        "etiqueta": "Pantalla diaria — Océano Oscuro",
        "es_oscuro": True,
        "es_proyector": False,
        "es_impresion": False,
        "fondo": "#1e2127",
        "superficie": "#262a32",
        "superficie2": "#2c313c",
        "borde": "#353b45",
        "texto": "#abb2bf",
        "texto_fuerte": "#d7dce5",
        "titulo": "#61afef",
        "titulo_h2": "#56b6c2",
        "titulo_h3": "#e5c07b",
        "gris": "#5c6370",
        "azul": "#61afef",
        "verde": "#98c379",
        "lila": "#c678dd",
        "rojo": "#e06c75",
        "cian": "#56b6c2",
        "naranja": "#d19a66",
        "amarillo": "#e5c07b",
        "rosa": "#e08ca9",
        "callout_ok": "#222e27",
        "callout_warn": "#2f2a21",
        "callout_info": "#212b36",
        "callout_danger": "#322226",
        "grosor_linea": 2.0,
        "tam_marcador": 6.5,
        "escala_texto": "1.0em",
    },
    "oceano_proyector": {
        "etiqueta": "Proyector sala clara — Océano Proyector",
        "es_oscuro": False,
        "es_proyector": True,
        "es_impresion": False,
        "fondo": "#F1F4F8",       # Fondo Niebla
        "superficie": "#E6EBF2",  # Superficie Código
        "superficie2": "#DCE3EE",
        "borde": "#D0D9E4",
        "texto": "#0F1A2B",       # Texto Abisal
        "texto_fuerte": "#0B1320",
        "titulo": "#0B3A6E",      # Título Océano
        "titulo_h2": "#0F44A0",
        "titulo_h3": "#005B6B",
        "gris": "#3B4655",
        "azul": "#0F44A0",        # Azul Marino
        "verde": "#17612A",       # Verde Alga
        "lila": "#6A2096",        # Lila Profundo
        "rojo": "#A3141F",        # Rojo Coral Profundo
        "cian": "#005B6B",        # Cian Abisal
        "naranja": "#964000",     # Naranja Óxido
        "amarillo": "#7A4D00",    # Ámbar Oscuro
        "rosa": "#9E1558",        # Magenta Baya
        "callout_ok": "#E4F2E8",
        "callout_warn": "#F6EFE0",
        "callout_info": "#E3ECF7",
        "callout_danger": "#F7E4E6",
        "grosor_linea": 2.8,
        "tam_marcador": 7.5,
        "escala_texto": "1.15em",
    },
    "oceano_proyector_oscuro": {
        "etiqueta": "Proyector penumbra — Océano Proyector Oscuro",
        "es_oscuro": True,
        "es_proyector": True,
        "es_impresion": False,
        "fondo": "#0A1224",       # Fondo Abismo
        "superficie": "#13203A",  # Superficie Código
        "superficie2": "#1B2C4E",
        "borde": "#2E4066",
        "texto": "#F7FAFF",       # Texto Espuma
        "texto_fuerte": "#FFFFFF",
        "titulo": "#FFFFFF",      # Título Blanco
        "titulo_h2": "#8EC5FF",
        "titulo_h3": "#5CE1EE",
        "gris": "#B4C0D4",
        "azul": "#8EC5FF",        # Azul Cielo
        "verde": "#8BEFA0",       # Verde Menta
        "lila": "#D9A0FF",        # Lila Brillante
        "rojo": "#FF8F98",        # Rojo Coral
        "cian": "#5CE1EE",        # Cian Aqua
        "naranja": "#FFA766",     # Naranja Mandarina
        "amarillo": "#FFD866",    # Amarillo Sol
        "rosa": "#FF9CCB",        # Rosa Magenta
        "callout_ok": "#112920",
        "callout_warn": "#2A2414",
        "callout_info": "#11223A",
        "callout_danger": "#2E151B",
        "grosor_linea": 2.8,
        "tam_marcador": 7.5,
        "escala_texto": "1.15em",
    },
    "oceano_impresion": {
        "etiqueta": "Papel / PDF — Océano Impresión",
        "es_oscuro": False,
        "es_proyector": False,
        "es_impresion": True,
        "fondo": "#FFFFFF",       # Papel
        "superficie": "#EEF1F5",  # Tinte Suave
        "superficie2": "#EEF1F5",
        "borde": "#9CA3AF",
        "texto": "#0F1A2B",       # Texto Tinta
        "texto_fuerte": "#0F1A2B",
        "titulo": "#0E2F7B",      # Azul Tinta (gris ~21%)
        "titulo_h2": "#0E2F7B",
        "titulo_h3": "#15542A",
        "gris": "#4B5563",
        "azul": "#0E2F7B",        # gris ~21%
        "verde": "#15542A",       # gris ~29%
        "lila": "#852CB2",        # gris ~35%
        "rojo": "#CE261D",        # gris ~42%
        "cian": "#0487A2",        # gris ~48% (solo líneas/relleno/negrita grande)
        "naranja": "#E96106",     # gris ~55% (solo líneas/relleno/negrita grande)
        "amarillo": "#9A6700",
        "rosa": "#9E1558",
        "callout_ok": "#FFFFFF",
        "callout_warn": "#FFFFFF",
        "callout_info": "#FFFFFF",
        "callout_danger": "#FFFFFF",
        "grosor_linea": 1.8,
        "tam_marcador": 6.0,
        "escala_texto": "1.0em",
    },
}

# Alias retrocompatibles
PALETA_OCEANO_OSCURO = PALETAS_OCEANO["oceano_oscuro"]
PALETA_CLARO_TECNICO = PALETAS_OCEANO["oceano_impresion"]

# Orden de series accesible en B/N y daltonismo (Guía Océano §5 y §8)
_ORDEN_SERIES_OCEANO = [
    ("azul", "-", "o"),
    ("verde", ":", "s"),
    ("lila", "--", "^"),
    ("rojo", "-.", "D"),
    ("cian", "-", "*"),
    ("naranja", "--", "h"),
]


def normalizar_tema(tema: str | bool = "oceano_oscuro") -> str:
    """Normaliza nombre de tema o bool retrocompatible a una de las 4 paletas de la Familia Océano."""
    if isinstance(tema, bool):
        return "oceano_oscuro" if tema else "oceano_proyector"
    if tema == "claro":
        return "oceano_impresion"
    return tema if tema in PALETAS_OCEANO else "oceano_oscuro"


def estilo_serie(tema: str = "oceano_oscuro", indice: int = 0) -> dict[str, Any]:
    """Devuelve color + estilo de línea + marcador + grosor accesible en color y B/N (Guía §5)."""
    t = normalizar_tema(tema)
    p = PALETAS_OCEANO[t]
    clave_color, ls, mk = _ORDEN_SERIES_OCEANO[indice % len(_ORDEN_SERIES_OCEANO)]
    return {
        "color": p[clave_color],
        "linestyle": ls,
        "marker": mk,
        "linewidth": p["grosor_linea"],
        "markersize": p["tam_marcador"],
    }


def generar_css_tema(tema: str = "oceano_oscuro") -> str:
    """Genera el bloque <style> Tailwind v4 válido + reglas @media print de oceano_impresion."""
    t = normalizar_tema(tema)
    p = PALETAS_OCEANO[t]
    btn_fg = p["fondo"] if p["es_oscuro"] else "#FFFFFF"
    esquema_nativo = "dark" if p["es_oscuro"] else "light"
    zebra = p["fondo"] if p["es_impresion"] else p["superficie"]
    fw_proy = "font-weight: 500;" if p["es_proyector"] else ""
    fs_md = f"font-size: {p['escala_texto']}; line-height: 1.5;" if p["es_proyector"] else ""
    callout_border = f"border: 1px solid {p['borde']};" if p["es_impresion"] else ""

    return f"""
<style>
:root, html, body, .light, .dark, .dark-theme {{
  color-scheme: {esquema_nativo} !important;
  --oc-bg: {p['fondo']};
  --oc-surface: {p['superficie']};
  --oc-surface-2: {p['superficie2']};
  --oc-border: {p['borde']};
  --oc-fg: {p['texto']};
  --oc-muted: {p['gris']};
  --oc-blue: {p['azul']};
  --oc-green: {p['verde']};
  --oc-purple: {p['lila']};
  --oc-red: {p['rojo']};
  --oc-cyan: {p['cian']};
  --oc-orange: {p['naranja']};
  /* Variables CSS completas válidas para Marimo 0.26+ / Tailwind v4 */
  --background: {p['fondo']};
  --foreground: {p['texto']};
  --card: {p['superficie']};
  --card-foreground: {p['texto']};
  --popover: {p['superficie']};
  --popover-foreground: {p['texto_fuerte']};
  --primary: {p['azul']};
  --primary-foreground: {btn_fg};
  --secondary: {p['superficie2']};
  --secondary-foreground: {p['texto_fuerte']};
  --muted: {p['superficie']};
  --muted-foreground: {p['gris']};
  --accent: {p['superficie2']};
  --accent-foreground: {p['texto_fuerte']};
  --border: {p['borde']};
  --input: {p['borde']};
  --ring: {p['azul']};
}}
html, body, #root, #App, main, .App {{
  color-scheme: {esquema_nativo} !important;
  background-color: {p['fondo']} !important;
  color: {p['texto']} !important;
}}
marimo-dropdown, marimo-number, marimo-slider, marimo-checkbox, select, input, textarea, option {{
  color-scheme: {esquema_nativo} !important;
}}
select, input, textarea {{
  background-color: {p['superficie']} !important;
  color: {p['texto_fuerte']} !important;
  border-color: {p['borde']} !important;
}}
[role="menu"], [data-radix-popper-content-wrapper] > div {{
  background-color: {p['superficie']} !important;
  border-color: {p['borde']} !important;
  color: {p['texto_fuerte']} !important;
}}
marimo-callout-output {{
  display: block;
  background-color: {p['superficie']} !important;
  {callout_border}
  border-radius: 8px;
  padding: 0.2rem 0.55rem;
}}
marimo-callout-output[data-kind*="success"] {{ background-color: {p['callout_ok']} !important; }}
marimo-callout-output[data-kind*="warn"] {{ background-color: {p['callout_warn']} !important; }}
marimo-callout-output[data-kind*="info"] {{ background-color: {p['callout_info']} !important; }}
marimo-callout-output[data-kind*="danger"] {{ background-color: {p['callout_danger']} !important; }}
.markdown, .prose {{ {fs_md} }}
.markdown h1, .prose h1 {{ color: {p['titulo']} !important; font-weight: 700; border-bottom: 1.5px solid {p['borde']}; padding-bottom: 0.2em; }}
.markdown h2, .prose h2 {{ color: {p['titulo_h2']} !important; font-weight: 700; }}
.markdown h3, .prose h3 {{ color: {p['titulo_h3']} !important; font-weight: 700; }}
.markdown strong, .prose strong {{ color: {p['texto_fuerte']} !important; }}
.markdown a, .prose a {{ color: {p['azul']} !important; }}
.markdown code, .prose code, pre {{ background-color: {p['superficie']} !important; color: {p['naranja'] if not p['es_impresion'] else p['texto']} !important; {fw_proy} padding: 0.12em 0.35em; border-radius: 4px; }}
.markdown blockquote, .prose blockquote {{ border-left: 3px solid {p['lila']} !important; background-color: {p['superficie']} !important; color: {p['texto']} !important; padding: 0.5rem 0.9rem; border-radius: 0 6px 6px 0; }}
.markdown table, .prose table {{ background-color: {p['fondo']} !important; border-collapse: collapse; border: 1px solid {p['borde']} !important; }}
.markdown th, .prose th {{ background-color: {p['superficie']} !important; color: {p['texto_fuerte']} !important; border-bottom: 2px solid {p['texto']} !important; border-color: {p['borde']}; }}
.markdown td, .prose td {{ border: 1px solid {p['borde']} !important; color: {p['texto']} !important; }}
.markdown table tbody tr:nth-child(2n), .prose table tbody tr:nth-child(2n) {{ background-color: {zebra} !important; }}
.katex, .katex-display {{ color: {p['texto_fuerte']} !important; }}

/* Tabla editable de resumen final de parámetros por subgrupos (Módulo 5) */
.mc-subgrupos-wrap {{
  display: flex;
  flex-direction: column;
  gap: 8px;
}}
details.mc-subgrupo {{
  border: 1.5px solid {p['borde']};
  border-radius: 10px;
  background: {p['fondo']};
  overflow: hidden;
}}
details.mc-subgrupo[open] {{
  border-color: {p['azul']};
}}
details.mc-subgrupo > summary {{
  list-style: none;
  cursor: pointer;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  padding: 9px 13px;
  background: {p['superficie']} !important;
  color: {p['titulo_h3']} !important;
  font-weight: 700;
  font-size: 0.93em;
  user-select: none;
}}
details.mc-subgrupo > summary::-webkit-details-marker {{
  display: none;
}}
details.mc-subgrupo > summary::before {{
  content: "▸ ";
  display: inline-block;
  margin-right: 6px;
  color: {p['azul']};
  transition: transform 0.15s ease;
}}
details.mc-subgrupo[open] > summary::before {{
  content: "▾ ";
}}
.mc-subgrupo-body {{
  overflow-x: auto;
  border-top: 1px solid {p['borde']};
}}
.mc-param-table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.86em;
}}
.mc-param-table thead th {{
  background: {p['superficie2']} !important;
  color: {p['texto_fuerte']} !important;
  padding: 6px 8px;
  text-align: left;
  border-bottom: 2px solid {p['azul']} !important;
}}
.mc-param-table td {{
  padding: 5px 8px;
  border-bottom: 1px solid {p['borde']};
  vertical-align: middle;
  color: {p['texto']};
}}
.mc-param-table tr.mc-row-manual td {{
  background: {p['callout_warn']} !important;
}}
.mc-param-input {{
  display: inline-flex;
  align-items: center;
  gap: 5px;
}}
.mc-param-input marimo-text {{
  width: 104px;
  display: inline-block;
}}
.mc-param-input marimo-text input {{
  width: 100% !important;
  padding: 3px 6px !important;
  font-size: 0.92em !important;
  font-variant-numeric: tabular-nums;
  text-align: right;
  border-radius: 5px !important;
}}
.mc-param-unit {{
  font-size: 0.85em;
  color: {p['gris']};
  min-width: 34px;
  white-space: nowrap;
}}
.mc-param-desc {{
  font-size: 0.82em;
  color: {p['gris']};
  line-height: 1.25;
  margin-top: 2px;
}}
.mc-ctrl-card {{
  border: 1.2px solid {p['borde']};
  border-radius: 10px;
  background: {p['superficie']};
  padding: 10px 12px;
}}
.mc-fc-badge {{
  font-size: 0.81em;
  color: {p['gris']};
  line-height: 1.3;
}}
.mc-fc-badge strong {{
  color: {p['texto_fuerte']};
}}

/* Reglas automáticas de impresión (oceano_impresion — Guía Océano §9) */
@media print {{
  :root, html, body, .light, .dark {{
    --background: #FFFFFF;
    --foreground: #0F1A2B;
    --card: #FFFFFF;
    --popover: #FFFFFF;
    --primary: #0E2F7B;
    --muted-foreground: #4B5563;
    --border: #9CA3AF;
  }}
  * {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; box-shadow: none !important; }}
  html, body, #root, #App, main, .App {{ background: #FFFFFF !important; color: #0F1A2B !important; }}
  h1, h2, h3 {{ color: #0E2F7B !important; break-after: avoid; }}
  a {{ color: #0E2F7B !important; text-decoration: underline; }}
  pre, code {{ background: #EEF1F5 !important; color: #0F1A2B !important; border: 1px solid #9CA3AF; }}
  pre, table, img, svg, figure {{ break-inside: avoid; }}
  th {{ background: #EEF1F5 !important; color: #0F1A2B !important; border-bottom: 2px solid #0F1A2B !important; }}
  td {{ color: #0F1A2B !important; background: #FFFFFF !important; }}
  button, .no-print {{ display: none !important; }}
}}
</style>
"""


def selector_tema(mo: Any, tema_por_defecto: str = "oceano_oscuro") -> Any:
    """Crea el selector superior de la Familia Océano (4 paletas según destino de presentación)."""
    t_def = normalizar_tema(tema_por_defecto)
    opciones = {info["etiqueta"]: clave for clave, info in PALETAS_OCEANO.items()}
    etiqueta_def = PALETAS_OCEANO[t_def]["etiqueta"]
    return mo.ui.dropdown(options=opciones, value=etiqueta_def, label="Paleta Océano")


def aplicar_tema(
    mo: Any,
    tema: str | bool = "oceano_oscuro",
    plt: Any = None,
    oscuro: bool | None = None,
) -> tuple[Any, str, dict[str, Any]]:
    """Aplica cualquiera de las 4 paletas de la Familia Océano a CSS y Matplotlib.

    Devuelve `(css_html, nombre_tema, paleta_dict)`.
    """
    t = normalizar_tema(oscuro if oscuro is not None else tema)
    p = PALETAS_OCEANO[t]
    if plt is not None:
        fs_base = 11.5 if p["es_proyector"] else (9.5 if p["es_impresion"] else 10.0)
        plt.rcParams.update(
            {
                "figure.facecolor": p["fondo"],
                "axes.facecolor": p["fondo"],
                "axes.edgecolor": p["texto"],
                "axes.linewidth": 1.1 if p["es_proyector"] else 0.9,
                "axes.spines.top": False,
                "axes.spines.right": False,
                "axes.labelcolor": p["texto"],
                "text.color": p["texto"],
                "xtick.color": p["texto"],
                "ytick.color": p["texto"],
                "font.size": fs_base,
                "lines.linewidth": p["grosor_linea"],
                "lines.markersize": p["tam_marcador"],
                "grid.color": p["gris"],
                "grid.alpha": 0.25,
                "grid.linewidth": 0.7,
                "legend.facecolor": p["fondo"],
                "legend.edgecolor": p["borde"],
                "legend.labelcolor": p["texto"],
            }
        )
    return mo.Html(generar_css_tema(t)), t, p


def aplicar_tema_oceano_oscuro(mo: Any, plt: Any = None) -> Any:
    """Atajo retrocompatible que aplica directamente el tema Océano Oscuro."""
    css_html, _, _ = aplicar_tema(mo, tema="oceano_oscuro", plt=plt)
    return css_html


def estilo_mermaid_nodo(tema: str | bool = "oceano_oscuro", tipo: str = "normal") -> str:
    """Devuelve `fill:...,stroke:...,color:...` para un nodo Mermaid adaptado a las 4 paletas."""
    t = normalizar_tema(tema)
    p = PALETAS_OCEANO[t]
    fg = p["texto_fuerte"]
    sw = "2px" if p["es_proyector"] else "1.5px"
    mapa = {
        "normal": f"fill:{p['superficie']},stroke:{p['azul']},color:{fg},stroke-width:{sw}",
        "cian": f"fill:{p['superficie']},stroke:{p['cian']},color:{fg},stroke-width:{sw}",
        "ok": f"fill:{p['callout_ok']},stroke:{p['verde']},color:{fg},stroke-width:2px",
        "alerta": f"fill:{p['callout_warn']},stroke:{p['amarillo']},color:{fg},stroke-width:2px",
    }
    return mapa.get(tipo, mapa["normal"])


# ==============================================================================
# 1. MÓDULO 1: BLOQUES ESTILO MATHCAD Y SEMÁFOROS DE VERIFICACIÓN
# ==============================================================================
def ecuacion_mathcad(
    mo: Any,
    titulo: str,
    expr_simbolica: str,
    expr_sustitucion: str,
    resultado: Any,
    simbolo_lhs: str,
    unidad_salida: str | None = None,
    decimales: int = 2,
    ref_wiki: str | None = None,
    nota: str | None = None,
) -> Any:
    """Renderiza un bloque de cálculo paso a paso estilo Mathcad con cita atómica."""
    mag, u_str = _extraer_magnitud_unidad(resultado, unidad_salida)
    u_tex = rf"\ \text{{{u_str}}}" if u_str else ""
    ref_txt = f" — *Fundamento:* `{_formatear_wikilink(ref_wiki)}`" if ref_wiki else ""
    nota_txt = f"\n\n> {nota}" if nota else ""

    cuerpo = rf"""
**{titulo}**{ref_txt}

$${simbolo_lhs} = {expr_simbolica} = {expr_sustitucion} = \mathbf{{{mag:.{decimales}f}{u_tex}}}$$
{nota_txt}
"""
    return mo.md(cuerpo.strip())


def semaforo_verificacion(
    mo: Any,
    parametro: str,
    valor: Any,
    minimo: float | None = None,
    maximo: float | None = None,
    unidad: str = "",
    decimales: int = 2,
    ref_wiki: str | None = None,
    criterio_ok: str = "Dentro del rango operativo recomendado.",
    criterio_alerta: str = "Fuera del rango recomendado; revisar diseño o supuesto.",
) -> Any:
    """Evalúa un parámetro contra límites de diseño y devuelve un callout semafórico."""
    mag, u_det = _extraer_magnitud_unidad(valor, unidad if unidad else None)
    u_final = unidad or u_det

    cumple = True
    partes_rango = []
    if minimo is not None:
        if mag < minimo:
            cumple = False
        partes_rango.append(f"mín. {minimo:.{decimales}f} {u_final}".strip())
    if maximo is not None:
        if mag > maximo:
            cumple = False
        partes_rango.append(f"máx. {maximo:.{decimales}f} {u_final}".strip())

    rango_str = " | ".join(partes_rango) if partes_rango else "sin límites declarados"
    estado_lbl = "CUMPLE" if cumple else "ALERTA DE DISEÑO"
    kind = "success" if cumple else "warn"
    detalle = criterio_ok if cumple else criterio_alerta
    cita = f" · Fuente: `{_formatear_wikilink(ref_wiki)}`" if ref_wiki else ""

    md = mo.md(
        f"**[{estado_lbl}] {parametro}:** `{mag:.{decimales}f} {u_final}` "
        f"*(Rango: {rango_str})*{cita}  \n{detalle}"
    )
    return mo.callout(md, kind=kind)


# ==============================================================================
# 2. MÓDULO 2: CONTROLES SINCRONIZADOS PARA PRESENTACIÓN / SLIDES
# ==============================================================================
@dataclass
class GrupoControlesSincronizados:
    grueso: Any
    fino: Any
    exacto: Any
    panel_lateral: Any
    btn_volver_fc: Any = None


def cargar_valores_freecad(archivo_py: str | Path) -> dict[str, float]:
    """Lee el snapshot actual de `parametros_calculados.json` sincronizado con el ensamblaje FreeCAD."""
    try:
        rutas = resolver_rutas_proyecto(archivo_py)
        ruta_json = rutas["json_calculados"]
        if ruta_json.is_file():
            datos = json.loads(ruta_json.read_text(encoding="utf-8"))
            salida: dict[str, float] = {}
            for alias, meta in (datos.get("parametros") or {}).items():
                if isinstance(meta, dict) and meta.get("valor_adoptado") is not None:
                    try:
                        salida[alias] = float(meta["valor_adoptado"])
                    except (TypeError, ValueError):
                        pass
            return salida
    except Exception:
        pass
    return {}


def crear_estado_param(mo: Any, valor_inicial: float) -> tuple[Callable[[], float], Callable[[float], None]]:
    """Crea el estado reactivo compartido para vincular controles en múltiples slides."""
    get_v, set_v = mo.state(float(valor_inicial))

    def set_seguro(nuevo: float | int | None) -> None:
        if nuevo is None:
            return
        v_f = float(nuevo)
        if abs(v_f - float(get_v())) > 1e-9:
            set_v(v_f)

    return get_v, set_seguro


def controles_sincronizados(
    mo: Any,
    get_v: Callable[[], float],
    set_v: Callable[[float], None],
    nombre: str,
    minimo: float,
    maximo: float,
    paso_grueso: float,
    paso_fino: float,
    unidad: str = "",
    valor_freecad: float | None = None,
    decimales_fc: int | None = None,
) -> GrupoControlesSincronizados:
    """Genera slider grueso, slider fino, input numérico y botón de retorno al valor actual de FreeCAD."""
    sufijo = f" [{unidad}]" if unidad else ""
    val_actual = float(get_v())
    min_eff = min(float(minimo), val_actual)
    max_eff = max(float(maximo), val_actual)
    if valor_freecad is not None:
        min_eff = min(min_eff, float(valor_freecad))
        max_eff = max(max_eff, float(valor_freecad))

    sl_grueso = mo.ui.slider(
        start=min_eff,
        stop=max_eff,
        step=paso_grueso,
        value=val_actual,
        on_change=set_v,
        label=f"{nombre}{sufijo}",
    )
    sl_fino = mo.ui.slider(
        start=min_eff,
        stop=max_eff,
        step=paso_fino,
        value=val_actual,
        on_change=set_v,
        label=f"Ajuste fino — {nombre}{sufijo}",
    )
    num_exacto = mo.ui.number(
        start=min_eff,
        stop=max_eff,
        step=paso_fino,
        value=val_actual,
        on_change=set_v,
        label=f"Valor exacto{sufijo}",
    )

    items_panel: list[Any] = [
        mo.md(f"**Ajuste en vivo: {nombre}**"),
        sl_fino,
        num_exacto,
    ]
    btn_volver = None
    if valor_freecad is not None:
        val_fc = float(valor_freecad)
        if decimales_fc is not None:
            fmt_fc = f"{val_fc:.{decimales_fc}f}"
            fmt_delta = f"{val_actual - val_fc:+.{decimales_fc}f}"
        elif abs(val_fc - round(val_fc)) < 1e-6:
            fmt_fc = f"{int(round(val_fc))}"
            fmt_delta = f"{val_actual - val_fc:+.2f}".rstrip("0").rstrip(".")
        else:
            fmt_fc = f"{val_fc:.3f}".rstrip("0").rstrip(".")
            fmt_delta = f"{val_actual - val_fc:+.3f}".rstrip("0").rstrip(".")
        u_sp = f" {unidad}" if unidad else ""
        difiere = abs(val_actual - val_fc) > max(1e-6, paso_fino * 0.05)
        estado_fc = (
            f"*(modificado: Δ = {fmt_delta}{u_sp})*"
            if difiere
            else "*(coincide con el ensamblaje)*"
        )
        btn_volver = mo.ui.button(
            label=f"↺ Volver a FreeCAD ({fmt_fc}{u_sp})",
            kind="warn" if difiere else "neutral",
            disabled=(not difiere),
            on_click=lambda _ev, _vf=val_fc: set_v(_vf),
        )
        items_panel.append(
            mo.vstack(
                [
                    mo.md(f"📦 **Valor actual en FreeCAD:** `{fmt_fc}{u_sp}` {estado_fc}"),
                    btn_volver,
                ],
                gap=0.35,
            )
        )

    panel = mo.callout(
        mo.vstack(items_panel, gap=0.45),
        kind="neutral",
    )
    return GrupoControlesSincronizados(
        grueso=sl_grueso,
        fino=sl_fino,
        exacto=num_exacto,
        panel_lateral=panel,
        btn_volver_fc=btn_volver,
    )


# ==============================================================================
# 3. MÓDULO 3: ADOPCIÓN COMERCIAL ARGENTINA TRAZABLE (IRAM / DIN / MERCADO LOCAL)
# ==============================================================================
CATALOGOS_COMERCIALES_AR: dict[str, list[dict[str, Any]]] = {
    # Caños de conducción / estructurales IRAM 2502 / ASTM A53 / ASME B36.10M Sch 40 (mercado argentino)
    "canos_acero_sch40": [
        {"designacion": 'Caño 3/4" Sch 40 (IRAM 2502)', "d_int_mm": 20.9, "d_ext_mm": 26.7, "esp_mm": 2.87},
        {"designacion": 'Caño 1" Sch 40 (IRAM 2502)', "d_int_mm": 26.6, "d_ext_mm": 33.4, "esp_mm": 3.38},
        {"designacion": 'Caño 1 1/4" Sch 40 (IRAM 2502)', "d_int_mm": 35.1, "d_ext_mm": 42.2, "esp_mm": 3.56},
        {"designacion": 'Caño 1 1/2" Sch 40 (IRAM 2502)', "d_int_mm": 40.9, "d_ext_mm": 48.3, "esp_mm": 3.68},
        {"designacion": 'Caño 2" Sch 40 (IRAM 2502)', "d_int_mm": 52.5, "d_ext_mm": 60.3, "esp_mm": 3.91},
        {"designacion": 'Caño 2 1/2" Sch 40 (IRAM 2502)', "d_int_mm": 62.7, "d_ext_mm": 73.0, "esp_mm": 5.16},
        {"designacion": 'Caño 3" Sch 40 (IRAM 2502)', "d_int_mm": 77.9, "d_ext_mm": 88.9, "esp_mm": 5.49},
        {"designacion": 'Caño 3 1/2" Sch 40 (ASTM A53)', "d_int_mm": 90.1, "d_ext_mm": 101.6, "esp_mm": 5.74},
        {"designacion": 'Caño 4" Sch 40 (IRAM 2502)', "d_int_mm": 102.3, "d_ext_mm": 114.3, "esp_mm": 6.02},
        {"designacion": 'Caño 5" Sch 40 (ASTM A53)', "d_int_mm": 128.2, "d_ext_mm": 141.3, "esp_mm": 6.55},
        {"designacion": 'Caño 6" Sch 40 (IRAM 2502)', "d_int_mm": 154.1, "d_ext_mm": 168.3, "esp_mm": 7.11},
        {"designacion": 'Caño 8" Sch 40 (ASTM A53)', "d_int_mm": 202.7, "d_ext_mm": 219.1, "esp_mm": 8.18},
        {"designacion": 'Caño 10" Sch 40 (ASTM A53)', "d_int_mm": 254.5, "d_ext_mm": 273.1, "esp_mm": 9.27},
        {"designacion": 'Caño 12" Sch 40 (ASTM A53)', "d_int_mm": 303.2, "d_ext_mm": 323.9, "esp_mm": 10.31},
        {"designacion": 'Caño 14" Sch 40 (ASTM A53)', "d_int_mm": 333.4, "d_ext_mm": 355.6, "esp_mm": 11.13},
        {"designacion": 'Caño 16" Sch 40 (ASTM A53)', "d_int_mm": 381.0, "d_ext_mm": 406.4, "esp_mm": 12.70},
    ],
    # Chapas de acero al carbono laminadas en caliente (LAC F-24) comerciales en Argentina
    "chapas_lac_f24": [
        {"designacion": "Chapa LAC Calibre 14 (2.00 mm)", "esp_mm": 2.00},
        {"designacion": "Chapa LAC Calibre 12 (2.50 mm)", "esp_mm": 2.50},
        {"designacion": 'Chapa LAC 1/8" (3.20 mm)', "esp_mm": 3.20},
        {"designacion": 'Chapa LAC 3/16" (4.75 mm)', "esp_mm": 4.75},
        {"designacion": 'Chapa LAC 1/4" (6.35 mm)', "esp_mm": 6.35},
        {"designacion": 'Chapa LAC 5/16" (7.94 mm)', "esp_mm": 7.94},
        {"designacion": 'Chapa LAC 3/8" (9.53 mm)', "esp_mm": 9.53},
        {"designacion": 'Chapa LAC 1/2" (12.70 mm)', "esp_mm": 12.70},
    ],
    # Espesores típicos de revestimiento refractario sílico-aluminoso (ladrillo / monolítico + Capello Tabla XIX)
    "refractario_espesores": [
        {"designacion": "Monolítico apisonado liviano (50 mm)", "esp_mm": 50.0},
        {"designacion": "Ladrillo refractario de canto / 1/4 (64 mm)", "esp_mm": 64.0},
        {"designacion": "Monolítico refractario estándar (80 mm)", "esp_mm": 80.0},
        {"designacion": "Monolítico refractario reforzado (100 mm)", "esp_mm": 100.0},
        {"designacion": "Ladrillo refractario media soga (114 mm)", "esp_mm": 114.0},
        {"designacion": "Revestimiento Capello pequeño (150 mm)", "esp_mm": 150.0},
        {"designacion": "Revestimiento Capello Ø500–550 (180 mm)", "esp_mm": 180.0},
        {"designacion": "Revestimiento Capello Ø600–700 (200 mm)", "esp_mm": 200.0},
        {"designacion": "Revestimiento Capello Ø800–1000 (220 mm)", "esp_mm": 220.0},
        {"designacion": "Revestimiento Capello Ø1100–1300 (250 mm)", "esp_mm": 250.0},
        {"designacion": "Revestimiento Capello Ø1400–1600 (300 mm)", "esp_mm": 300.0},
    ],
    # Variadores de frecuencia / potencia nominal de motor comercial en Argentina (WEG / Siemens / Schneider)
    "variadores_potencia_hp": [
        {"designacion": "1 HP (0,75 kW)", "hp": 1.0},
        {"designacion": "1,5 HP (1,1 kW)", "hp": 1.5},
        {"designacion": "2 HP (1,5 kW — disponible cátedra)", "hp": 2.0},
        {"designacion": "3 HP (2,2 kW)", "hp": 3.0},
        {"designacion": "5 HP (3,7 kW)", "hp": 5.0},
        {"designacion": "7,5 HP (5,5 kW)", "hp": 7.5},
        {"designacion": "10 HP (7,5 kW)", "hp": 10.0},
        {"designacion": "15 HP (11 kW)", "hp": 15.0},
        {"designacion": "20 HP (15 kW)", "hp": 20.0},
        {"designacion": "25 HP (18,5 kW)", "hp": 25.0},
        {"designacion": "30 HP (22 kW)", "hp": 30.0},
        {"designacion": "40 HP (30 kW)", "hp": 40.0},
        {"designacion": "50 HP (37 kW)", "hp": 50.0},
        {"designacion": "60 HP (45 kW)", "hp": 60.0},
        {"designacion": "75 HP (55 kW)", "hp": 75.0},
        {"designacion": "100 HP (75 kW)", "hp": 100.0},
        {"designacion": "125 HP (90 kW)", "hp": 125.0},
        {"designacion": "150 HP (110 kW)", "hp": 150.0},
    ],
}


def adoptar_comercial(
    valor_teorico: Any,
    catalogo: str | list[dict[str, Any]],
    clave: str,
    criterio: str = "cercano",
    indice_manual: int | None = None,
) -> dict[str, Any]:
    """Selecciona un ítem comercial a partir del valor teórico y calcula el desvío."""
    items = CATALOGOS_COMERCIALES_AR[catalogo] if isinstance(catalogo, str) else catalogo
    mag_teo, _ = _extraer_magnitud_unidad(valor_teorico, "mm")

    if indice_manual is not None and 0 <= indice_manual < len(items):
        elegido = items[indice_manual]
    elif criterio == "mayor_igual":
        mayores = [it for it in items if float(it[clave]) >= mag_teo - 1e-6]
        elegido = min(mayores, key=lambda it: float(it[clave])) if mayores else items[-1]
    else:
        elegido = min(items, key=lambda it: abs(float(it[clave]) - mag_teo))

    val_adop = float(elegido[clave])
    desvio_mm = val_adop - mag_teo
    desvio_pct = (desvio_mm / mag_teo * 100.0) if abs(mag_teo) > 1e-9 else 0.0
    return {
        "item": elegido,
        "designacion": elegido["designacion"],
        "valor_teorico_mm": mag_teo,
        "valor_adoptado_mm": val_adop,
        "desvio_mm": desvio_mm,
        "desvio_pct": desvio_pct,
    }


def tarjeta_adopcion_comercial(mo: Any, titulo: str, resultado_adop: dict[str, Any], ref_wiki: str | None = None) -> Any:
    """Muestra la trazabilidad entre el cálculo teórico y la medida comercial enviada al CAD."""
    signo = "+" if resultado_adop["desvio_mm"] >= 0 else ""
    cita = f" (`{_formatear_wikilink(ref_wiki)}`)" if ref_wiki else ""
    md = mo.md(
        f"**Adopción comercial — {titulo}**{cita}  \n"
        f"- **Cálculo teórico:** `{resultado_adop['valor_teorico_mm']:.2f} mm`  \n"
        f"- **Estándar adoptado (CAD):** **{resultado_adop['designacion']}** "
        f"→ **`{resultado_adop['valor_adoptado_mm']:.2f} mm`** "
        f"*(Δ = {signo}{resultado_adop['desvio_mm']:.2f} mm / {signo}{resultado_adop['desvio_pct']:.1f}%)*"
    )
    return mo.callout(md, kind="info")


# ==============================================================================
# 4. MÓDULO 4: CROQUIS TÉCNICOS SVG PARAMÉTRICOS EN VIVO (ESTILO PLANO IRAM)
# ==============================================================================
class LienzoSVG:
    """Generador ligero de croquis técnicos paramétricos en SVG adaptado a las 4 paletas Océano."""

    def __init__(self, ancho: int = 560, alto: int = 500, fondo: str | None = None, tema: str = "oceano_oscuro"):
        self.ancho = ancho
        self.alto = alto
        self.tema = normalizar_tema(tema)
        self.paleta = PALETAS_OCEANO[self.tema]
        self.oscuro = bool(self.paleta["es_oscuro"])
        self.fondo = fondo or self.paleta["fondo"]
        self.elementos: list[str] = []

    def _defs(self) -> str:
        p = self.paleta
        c_acero = p["texto"] if self.oscuro else p["gris"]
        c_refr_bg = p["callout_warn"] if not p["es_impresion"] else "#F8FAFC"
        c_refr_ln = p["naranja"]
        c_refr_dot = p["amarillo"]
        c_flecha = p["azul"]
        return f"""
        <defs>
          <pattern id="rayado_acero" width="8" height="8" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="8" stroke="{c_acero}" stroke-width="1.2" />
          </pattern>
          <pattern id="trama_refractario" width="12" height="12" patternUnits="userSpaceOnUse">
            <rect width="12" height="12" fill="{c_refr_bg}" />
            <path d="M 0 6 L 12 6 M 6 0 L 6 6" stroke="{c_refr_ln}" stroke-width="0.9" opacity="0.7" />
            <circle cx="3" cy="9" r="0.8" fill="{c_refr_dot}" opacity="0.65" />
            <circle cx="9" cy="3" r="0.8" fill="{c_refr_dot}" opacity="0.65" />
          </pattern>
          <marker id="flecha_ini" markerWidth="8" markerHeight="6" refX="0" refY="3" orient="auto">
            <polygon points="8 0, 0 3, 8 6" fill="{c_flecha}" />
          </marker>
          <marker id="flecha_fin" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
            <polygon points="0 0, 8 3, 0 6" fill="{c_flecha}" />
          </marker>
        </defs>
        """

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        relleno: str = "none",
        borde: str | None = None,
        grosor: float = 1.5,
        tooltip: str = "",
        opacidad: float = 1.0,
    ) -> None:
        borde_c = borde if borde is not None else self.paleta["texto"]
        title = f"<title>{_html.escape(tooltip)}</title>" if tooltip else ""
        self.elementos.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'fill="{relleno}" stroke="{borde_c}" stroke-width="{grosor}" opacity="{opacidad}">{title}</rect>'
        )

    def linea_eje(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.elementos.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{self.paleta["rojo"]}" stroke-width="1.2" stroke-dasharray="14,4,3,4" />'
        )

    def cota_horizontal(
        self,
        x1: float,
        x2: float,
        y_obj: float,
        y_cota: float,
        texto: str,
        posicion_texto: str = "arriba",
    ) -> None:
        c_aux = self.paleta["gris"]
        c_ln = self.paleta["azul"]
        xm = (x1 + x2) / 2
        y_txt = (y_cota - 6.0) if posicion_texto == "arriba" else (y_cota + 15.0)
        w_pill = max(len(texto) * 6.8 + 10.0, 44.0)
        y_pill = y_txt - 11.5
        self.elementos.append(
            f'<line x1="{x1:.1f}" y1="{y_obj:.1f}" x2="{x1:.1f}" y2="{y_cota:.1f}" stroke="{c_aux}" stroke-width="0.9" />'
            f'<line x1="{x2:.1f}" y1="{y_obj:.1f}" x2="{x2:.1f}" y2="{y_cota:.1f}" stroke="{c_aux}" stroke-width="0.9" />'
            f'<line x1="{x1:.1f}" y1="{y_cota:.1f}" x2="{x2:.1f}" y2="{y_cota:.1f}" '
            f'stroke="{c_ln}" stroke-width="1.3" marker-start="url(#flecha_ini)" marker-end="url(#flecha_fin)" />'
            f'<rect x="{xm - w_pill / 2:.1f}" y="{y_pill:.1f}" width="{w_pill:.1f}" height="15.0" rx="3" '
            f'fill="{self.fondo}" fill-opacity="0.92" stroke="none" />'
            f'<text x="{xm:.1f}" y="{y_txt:.1f}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="11.5" font-weight="bold" fill="{c_ln}">{_html.escape(texto)}</text>'
        )

    def etiqueta_con_lider(
        self,
        x_ancla: float,
        y_ancla: float,
        x_codo: float,
        y_codo: float,
        x_txt: float,
        txt: str,
        color: str,
        anchor: str = "end",
        size: float = 9.8,
        bold: bool = True,
    ) -> None:
        """Dibuja una llamada limpia con punto de anclaje, línea guía al borde y rótulo centrado en píldora."""
        factor_w = 0.56 if bold else 0.53
        w_est = max(len(txt) * (size * factor_w) + 16.0, 52.0)
        h_box = size + 9.0
        if anchor == "end":
            x_box = x_txt - w_est
            x_edge = x_txt
        else:
            x_box = x_txt
            x_edge = x_txt
        x_mid = x_box + w_est / 2.0
        y_box = y_codo - h_box / 2.0
        fw = "bold" if bold else "normal"
        bg_pill = self.fondo if self.paleta["es_impresion"] else self.paleta["superficie"]
        self.elementos.append(
            f'<polyline points="{x_ancla:.1f},{y_ancla:.1f} {x_codo:.1f},{y_codo:.1f} {x_edge:.1f},{y_codo:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="1.05" stroke-dasharray="3,2" />'
            f'<circle cx="{x_ancla:.1f}" cy="{y_ancla:.1f}" r="2.6" fill="{color}" />'
            f'<rect x="{x_box:.1f}" y="{y_box:.1f}" width="{w_est:.1f}" height="{h_box:.1f}" rx="4" '
            f'fill="{bg_pill}" fill-opacity="0.95" stroke="{color}" stroke-width="0.9" />'
            f'<text x="{x_mid:.1f}" y="{y_codo + size * 0.35:.1f}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="{size}" font-weight="{fw}" fill="{color}">{_html.escape(txt)}</text>'
        )

    def cota_vertical(self, x_obj: float, x_cota: float, y1: float, y2: float, texto: str) -> None:
        ym = (y1 + y2) / 2
        offset_txt = 14 if x_cota >= x_obj else -14
        c_aux = self.paleta["gris"]
        c_ln = self.paleta["azul"]
        self.elementos.append(
            f'<line x1="{x_obj:.1f}" y1="{y1:.1f}" x2="{x_cota:.1f}" y2="{y1:.1f}" stroke="{c_aux}" stroke-width="0.9" />'
            f'<line x1="{x_obj:.1f}" y1="{y2:.1f}" x2="{x_cota:.1f}" y2="{y2:.1f}" stroke="{c_aux}" stroke-width="0.9" />'
            f'<line x1="{x_cota:.1f}" y1="{y1:.1f}" x2="{x_cota:.1f}" y2="{y2:.1f}" '
            f'stroke="{c_ln}" stroke-width="1.3" marker-start="url(#flecha_ini)" marker-end="url(#flecha_fin)" />'
            f'<text x="{x_cota + offset_txt:.1f}" y="{ym:.1f}" text-anchor="middle" '
            f'transform="rotate(-90 {x_cota + offset_txt:.1f} {ym:.1f})" '
            f'font-family="sans-serif" font-size="11.5" font-weight="bold" fill="{c_ln}">{_html.escape(texto)}</text>'
        )

    def texto(
        self,
        x: float,
        y: float,
        txt: str,
        size: float = 11.5,
        color: str | None = None,
        anchor: str = "middle",
        bold: bool = False,
    ) -> None:
        fw = "bold" if bold else "normal"
        c_txt = color if color is not None else self.paleta["texto"]
        self.elementos.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
            f'font-family="sans-serif" font-size="{size}" font-weight="{fw}" fill="{c_txt}">{_html.escape(txt)}</text>'
        )

    def to_svg(self) -> str:
        cuerpo = "\n  ".join(self.elementos)
        borde_svg = self.paleta["borde"]
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.ancho} {self.alto}" '
            f'width="100%" style="max-width:{self.ancho}px; border:1px solid {borde_svg}; border-radius:8px; background:{self.fondo};">\n'
            f"{self._defs()}\n  {cuerpo}\n</svg>"
        )

    def to_html(self, mo: Any) -> Any:
        return mo.Html(self.to_svg())


def croquis_corte_cubilote_svg(
    d_int_mm: float,
    esp_refr_mm: float,
    esp_chapa_mm: float,
    h_crisol_mm: float,
    h_util_mm: float,
    d_tobera_mm: float,
    n_toberas: int,
    tema: str = "oceano_oscuro",
    esp_arena_mm: float = 0.0,
    angulo_toberas_deg: float = 0.0,
    ancho_brida_mm: float = 0.0,
    e_brida_mm: float = 0.0,
    cateto_sold_mm: float = 0.0,
) -> LienzoSVG:
    """Dibuja un corte longitudinal paramétrico acotado del cubilote con rótulos externos sin solapamiento."""
    svg = LienzoSVG(ancho=660, alto=520, tema=tema)
    p = svg.paleta
    d_ext_mm = d_int_mm + 2.0 * (esp_refr_mm + esp_arena_mm + esp_chapa_mm)
    h_total_mm = h_crisol_mm + h_util_mm

    escala = min(210.0 / max(d_ext_mm, 1.0), 295.0 / max(h_total_mm, 1.0))
    cx = 345.0
    y_base = 420.0
    y_tope = y_base - h_total_mm * escala

    w_int = d_int_mm * escala
    w_refr = esp_refr_mm * escala
    w_arena = esp_arena_mm * escala
    w_chapa = max(esp_chapa_mm * escala, 3.0)

    x_int_izq = cx - w_int / 2
    x_int_der = cx + w_int / 2
    x_refr_izq = x_int_izq - w_refr
    x_arena_izq = x_refr_izq - w_arena
    x_chapa_izq = x_arena_izq - w_chapa
    x_chapa_der = x_int_der + w_refr + w_arena + w_chapa

    svg.texto(330, 26, "Corte Esquemático Paramétrico — Horno de Cubilote", size=13.5, color=p["titulo"], bold=True)

    y_toberas = y_base - h_crisol_mm * escala
    h_comb = min(0.28 * h_util_mm * escala, y_toberas - y_tope)
    c_crisol = "#FFFFFF" if p["es_impresion"] else p["callout_danger"]
    c_fusion = "#FFFFFF" if p["es_impresion"] else p["callout_warn"]
    c_carga = "#FFFFFF" if p["es_impresion"] else p["superficie"]
    svg.rect(x_int_izq, y_toberas, w_int, h_crisol_mm * escala, relleno=c_crisol, borde="none", tooltip="Crisol (metal líquido + escoria)")
    svg.rect(x_int_izq, y_toberas - h_comb, w_int, h_comb, relleno=c_fusion, borde="none", tooltip="Zona de combustión / fusión")
    svg.rect(x_int_izq, y_tope, w_int, (y_toberas - h_comb) - y_tope, relleno=c_carga, borde="none", tooltip="Zona de precalentamiento y carga")

    svg.rect(x_refr_izq, y_tope, w_refr, h_total_mm * escala, relleno="url(#trama_refractario)", tooltip=f"Refractario e={esp_refr_mm:.0f} mm")
    svg.rect(x_int_der, y_tope, w_refr, h_total_mm * escala, relleno="url(#trama_refractario)", tooltip=f"Refractario e={esp_refr_mm:.0f} mm")
    if w_arena > 0.2:
        c_arena = "#F3E8D2" if not p["es_oscuro"] else "#3A3326"
        svg.rect(x_arena_izq, y_tope, w_arena, h_total_mm * escala, relleno=c_arena, borde=p["borde"], grosor=0.6, tooltip=f"Junta dilatación arena seca e={esp_arena_mm:.0f} mm")
        svg.rect(x_int_der + w_refr, y_tope, w_arena, h_total_mm * escala, relleno=c_arena, borde=p["borde"], grosor=0.6, tooltip=f"Junta dilatación arena seca e={esp_arena_mm:.0f} mm")
    svg.rect(x_arena_izq, y_base, w_int + 2 * (w_refr + w_arena), 16, relleno="url(#trama_refractario)", tooltip="Solera refractaria")

    svg.rect(x_chapa_izq, y_tope, w_chapa, h_total_mm * escala + 16, relleno="url(#rayado_acero)", tooltip=f"Virola chapa e={esp_chapa_mm:.2f} mm")
    svg.rect(x_int_der + w_refr + w_arena, y_tope, w_chapa, h_total_mm * escala + 16, relleno="url(#rayado_acero)", tooltip=f"Virola chapa e={esp_chapa_mm:.2f} mm")

    # Par de bridas abulonadas soldadas en el tope superior (virola <-> campana)
    w_br = 0.0
    if ancho_brida_mm > 0.0 and e_brida_mm > 0.0:
        w_br = max(ancho_brida_mm * escala, 12.0)
        h_br = max(e_brida_mm * escala, 4.5)
        z_px = max(cateto_sold_mm * escala, 4.0) if cateto_sold_mm > 0 else 4.0
        c_br = p["superficie2"] if p["es_oscuro"] else "#CBD5E1"
        c_sold = p["naranja"]
        tt_br = (
            f"Par de bridas planas slip-on soldadas ({ancho_brida_mm:.0f}×{e_brida_mm:.2f} mm) — "
            f"filete perimetral z={cateto_sold_mm:.0f} mm (IRAM 4536) + bulonería IRAM-ISO"
        )
        for bx in (x_chapa_izq - w_br, x_chapa_der):
            svg.rect(bx, y_tope, w_br, h_br, relleno=c_br, borde=p["texto"], grosor=1.2, tooltip=tt_br)
            svg.rect(bx, y_tope - h_br, w_br, h_br, relleno=c_br, borde=p["texto"], grosor=1.2, tooltip=tt_br)
            x_bul = bx + w_br * 0.5
            svg.elementos.append(
                f'<line x1="{x_bul:.1f}" y1="{y_tope - h_br - 4:.1f}" x2="{x_bul:.1f}" y2="{y_tope + h_br + 4:.1f}" '
                f'stroke="{p["rojo"]}" stroke-width="1.0" stroke-dasharray="4,2" />'
            )
        svg.elementos.append(
            f'<polygon points="{x_chapa_izq:.1f},{y_tope + h_br:.1f} {x_chapa_izq - z_px:.1f},{y_tope + h_br:.1f} {x_chapa_izq:.1f},{y_tope + h_br + z_px:.1f}" '
            f'fill="{c_sold}" stroke="{c_sold}" stroke-width="0.6"><title>{_html.escape(tt_br)}</title></polygon>'
            f'<polygon points="{x_chapa_der:.1f},{y_tope + h_br:.1f} {x_chapa_der + z_px:.1f},{y_tope + h_br:.1f} {x_chapa_der:.1f},{y_tope + h_br + z_px:.1f}" '
            f'fill="{c_sold}" stroke="{c_sold}" stroke-width="0.6"><title>{_html.escape(tt_br)}</title></polygon>'
            f'<polygon points="{x_chapa_izq:.1f},{y_tope - h_br:.1f} {x_chapa_izq - z_px:.1f},{y_tope - h_br:.1f} {x_chapa_izq:.1f},{y_tope - h_br - z_px:.1f}" '
            f'fill="{c_sold}" stroke="{c_sold}" stroke-width="0.6"><title>{_html.escape(tt_br)}</title></polygon>'
            f'<polygon points="{x_chapa_der:.1f},{y_tope - h_br:.1f} {x_chapa_der + z_px:.1f},{y_tope - h_br:.1f} {x_chapa_der:.1f},{y_tope - h_br - z_px:.1f}" '
            f'fill="{c_sold}" stroke="{c_sold}" stroke-width="0.6"><title>{_html.escape(tt_br)}</title></polygon>'
        )
        # Llamada de bridas soldadas en el cuadrante superior izquierdo (despeja completamente H útil a la derecha)
        x_br_txt = min(x_chapa_izq - w_br - 34.0, 215.0)
        svg.etiqueta_con_lider(
            x_ancla=x_chapa_izq - w_br - 1.0,
            y_ancla=y_tope,
            x_codo=x_br_txt + 12.0,
            y_codo=y_tope - 14.0,
            x_txt=x_br_txt,
            txt=f"Bridas soldadas (z={cateto_sold_mm:.0f})",
            color=c_sold,
            anchor="end",
            size=9.5,
            bold=True,
        )

    h_tob_px = max(d_tobera_mm * escala, 6.0)
    y_tob_sup = y_toberas - h_tob_px / 2
    l_tob_px = w_chapa + w_arena + w_refr + 14.0
    ang_t = float(angulo_toberas_deg)
    tt_tob = (
        f"Toberas: {n_toberas} x Ø{d_tobera_mm:.1f} mm"
        + (f" (inclinadas {ang_t:.1f}° hacia abajo)" if abs(ang_t) > 1e-3 else " (horizontales)")
    )
    if abs(ang_t) > 1e-3:
        svg.elementos.append(
            f'<g transform="rotate({ang_t:.1f} {x_int_izq:.1f} {y_toberas:.1f})">'
            f'<rect x="{x_chapa_izq - 14:.1f}" y="{y_tob_sup:.1f}" width="{l_tob_px:.1f}" height="{h_tob_px:.1f}" '
            f'fill="{p["callout_info"]}" stroke="{p["cian"]}" stroke-width="1.4"><title>{_html.escape(tt_tob)}</title></rect></g>'
        )
        svg.elementos.append(
            f'<g transform="rotate({-ang_t:.1f} {x_int_der:.1f} {y_toberas:.1f})">'
            f'<rect x="{x_int_der:.1f}" y="{y_tob_sup:.1f}" width="{l_tob_px:.1f}" height="{h_tob_px:.1f}" '
            f'fill="{p["callout_info"]}" stroke="{p["cian"]}" stroke-width="1.4"><title>{_html.escape(tt_tob)}</title></rect></g>'
        )
    else:
        svg.rect(x_chapa_izq - 14, y_tob_sup, l_tob_px, h_tob_px, relleno=p["callout_info"], borde=p["cian"], grosor=1.4, tooltip=tt_tob)
        svg.rect(x_int_der, y_tob_sup, l_tob_px, h_tob_px, relleno=p["callout_info"], borde=p["cian"], grosor=1.4, tooltip=tt_tob)

    # Línea de eje contenida entre las cotas de Ø int y Ø ext (nunca atraviesa textos)
    svg.linea_eje(cx, y_tope - 8, cx, y_base + 22)

    # Llamadas de zonas internas en columnas laterales limpias (cero solapamiento con paredes, eje ni cotas)
    x_col_izq = min(x_chapa_izq - max(w_br, 14.0) - 34.0, 215.0)
    y_carga = (y_tope + y_toberas - h_comb) / 2.0
    y_fus_real = y_toberas - h_comb / 2.0
    # Garantizar que Zona de Fusión quede siempre bien arriba del rótulo rotado "h crisol = ..."
    y_fus_lbl = min(y_fus_real, y_base - 116.0)
    if y_fus_lbl - y_carga < 26.0:
        y_carga = max(y_tope + 22.0, y_fus_lbl - 28.0)

    svg.etiqueta_con_lider(
        x_ancla=x_int_izq + min(10.0, w_int * 0.28),
        y_ancla=y_carga,
        x_codo=x_col_izq + 10.0,
        y_codo=y_carga,
        x_txt=x_col_izq,
        txt="Carga / Precalentamiento",
        color=p["texto"],
        anchor="end",
        size=9.5,
        bold=False,
    )
    svg.etiqueta_con_lider(
        x_ancla=x_int_izq + min(10.0, w_int * 0.28),
        y_ancla=y_fus_real,
        x_codo=x_col_izq + 10.0,
        y_codo=y_fus_lbl,
        x_txt=x_col_izq,
        txt="Zona de Fusión",
        color=p["amarillo"],
        anchor="end",
        size=9.6,
        bold=True,
    )

    # Crisol en el cuadrante inferior derecho (libre debajo de H útil y tobera derecha)
    x_col_der = max(x_chapa_der + max(w_br, 14.0) + 42.0, 462.0)
    y_cris = (y_toberas + y_base) / 2.0
    svg.etiqueta_con_lider(
        x_ancla=x_int_der - min(10.0, w_int * 0.28),
        y_ancla=y_cris,
        x_codo=x_col_der - 10.0,
        y_codo=max(y_cris, y_toberas + 20.0),
        x_txt=x_col_der,
        txt="Crisol (metal + escoria)",
        color=p["rojo"],
        anchor="start",
        size=9.6,
        bold=True,
    )

    # Cotas principales completamente despejadas de bridas, toberas y llamadas
    svg.cota_horizontal(x_int_izq, x_int_der, y_tope, y_tope - 30, f"Ø int = {d_int_mm:.0f} mm", posicion_texto="arriba")
    svg.cota_horizontal(x_chapa_izq, x_chapa_der, y_base + 16, y_base + 38, f"Ø ext = {d_ext_mm:.1f} mm", posicion_texto="abajo")
    x_ext_der = x_chapa_der + max(w_br, 14.0) + 10.0
    svg.cota_vertical(x_ext_der, x_ext_der + 38.0, y_tope, y_toberas, f"H útil = {h_util_mm:.0f} mm")
    svg.cota_vertical(x_chapa_izq - 18.0, x_chapa_izq - 54.0, y_toberas, y_base, f"h crisol = {h_crisol_mm:.0f} mm")

    txt_arena = f" | Arena: {esp_arena_mm:.0f} mm" if esp_arena_mm > 0 else ""
    txt_inc = f" ({ang_t:.1f}°↓)" if abs(ang_t) > 1e-3 else ""
    svg.texto(
        330,
        506,
        f"Toberas: {n_toberas} × Ø{d_tobera_mm:.1f} mm{txt_inc} | Refract.: {esp_refr_mm:.0f} mm{txt_arena} | Chapa: {esp_chapa_mm:.2f} mm",
        size=9.7,
        color=p["texto"],
    )
    return svg


# ==============================================================================
# 5. MÓDULO 5: REGISTRO TRAZABLE, PUENTE DE 2 PASOS A FREECAD Y EXPORTACIÓN HTML
# ==============================================================================
@dataclass
class ParametroExportable:
    alias: str
    valor_adoptado: float
    unidad: str
    descripcion: str
    ref_wiki: str
    valor_teorico: float | None = None
    designacion_comercial: str | None = None
    piezas_destino: list[str] = field(default_factory=list)


class RegistroMemoria:
    """Acumula los parámetros de una memoria Marimo y gestiona su exportación trazable."""

    def __init__(self, nombre_memoria: str, titulo: str, archivo_py: str | Path, proyecto: str):
        self.nombre_memoria = nombre_memoria
        self.titulo = titulo
        self.proyecto = proyecto
        self.rutas = resolver_rutas_proyecto(archivo_py)
        self.parametros: dict[str, ParametroExportable] = {}

    def registrar(
        self,
        alias: str,
        valor_adoptado: Any,
        unidad: str,
        descripcion: str,
        ref_wiki: str,
        valor_teorico: Any = None,
        designacion_comercial: str | None = None,
        piezas_destino: list[str] | None = None,
    ) -> None:
        mag_adop, u_adop = _extraer_magnitud_unidad(valor_adoptado, unidad if unidad else None)
        mag_teo = None
        if valor_teorico is not None:
            mag_teo, _ = _extraer_magnitud_unidad(valor_teorico, unidad if unidad else None)

        self.parametros[alias] = ParametroExportable(
            alias=alias,
            valor_adoptado=round(mag_adop, 4),
            unidad=unidad or u_adop,
            descripcion=descripcion,
            ref_wiki=_formatear_wikilink(ref_wiki),
            valor_teorico=round(mag_teo, 4) if mag_teo is not None else None,
            designacion_comercial=designacion_comercial,
            piezas_destino=list(piezas_destino or []),
        )

    def _leer_dims_piezas(self) -> list[dict[str, Any]]:
        """Inspecciona las listas DIMS en proyectos/<proyecto>/piezas/generar_*.py sin alterar nada."""
        dir_piezas = self.rutas["piezas"]
        hallazgos: list[dict[str, Any]] = []
        if not dir_piezas.is_dir():
            return hallazgos

        patron_tupla = re.compile(
            r'\(\s*"([^"]+)"\s*,\s*"([^"]*)"\s*,\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*(None|"[^"]*")\s*,\s*"([^"]+)"(?:\s*,\s*"([^"]*)")?\s*\)'
        )
        for py_file in sorted(dir_piezas.glob("generar_*.py")):
            texto = py_file.read_text(encoding="utf-8")
            for m in patron_tupla.finditer(texto):
                alias, _desc, nom_cad, _tipo, _mecha, origen_cad, fuente_cad = m.groups()
                if alias in self.parametros:
                    p = self.parametros[alias]
                    num_m = re.search(r"[-+]?\d*\.?\d+", nom_cad)
                    val_cad = float(num_m.group(0)) if num_m else None
                    delta = (p.valor_adoptado - val_cad) if val_cad is not None else None
                    hallazgos.append(
                        {
                            "alias": alias,
                            "script": py_file.name,
                            "cad_actual": nom_cad,
                            "origen_cad": origen_cad,
                            "nuevo_marimo": f"{p.valor_adoptado:.2f} {p.unidad}".strip(),
                            "delta": delta,
                            "fuente": f"{self.nombre_memoria} | {p.ref_wiki}".strip(" |"),
                        }
                    )
        return hallazgos

    def tabla_diferencias_markdown(self) -> str:
        """Genera la vista previa del Paso 1 (comparativa Marimo vs FreeCAD antes de tocar el 3D)."""
        diffs = self._leer_dims_piezas()
        if not diffs:
            filas_resumen = []
            for p in self.parametros.values():
                dest = ", ".join(p.piezas_destino) if p.piezas_destino else "*(pendiente de crear script CAD)*"
                teo = f"{p.valor_teorico:.2f} {p.unidad}".strip() if p.valor_teorico is not None else "—"
                adop_txt = f"{p.valor_adoptado:.2f} {p.unidad}".strip()
                filas_resumen.append(
                    f"| `{p.alias}` | {teo} | **{adop_txt}** | {dest} | `{p.ref_wiki}` |"
                )
            tabla = "\n".join(filas_resumen)
            return (
                "**Paso 1 (Previsualización antes de actualizar FreeCAD):**  \n"
                "Todavía no hay scripts `generar_*.py` con estos alias en `piezas/`. "
                "Estos son los valores listos para vincularse apenas creemos las piezas:\n\n"
                "| Alias CAD | Teórico | Adoptado (a exportar) | Pieza destino prevista | Nota Atómica |\n"
                "| :--- | :---: | :---: | :--- | :--- |\n"
                f"{tabla}"
            )

        lineas = [
            "**Paso 1 — Tabla de diferencias detectadas (Marimo vs FreeCAD):**",
            "",
            "| Alias | Script Pieza | Valor actual CAD | Origen CAD | Nuevo valor Marimo | Δ | Estado |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :--- |",
        ]
        for d in diffs:
            delta_str = f"{d['delta']:+.2f}" if d["delta"] is not None else "—"
            if d["origen_cad"] == "usuario":
                estado = "⚠️ Retocado por usuario en CAD"
            elif d["delta"] is not None and abs(d["delta"]) > 1e-3:
                estado = "🔄 Pendiente de aplicar"
            else:
                estado = "✅ Sincronizado"
            lineas.append(
                f"| `{d['alias']}` | `{d['script']}` | `{d['cad_actual']}` | `{d['origen_cad']}` | "
                f"**`{d['nuevo_marimo']}`** | `{delta_str}` | {estado} |"
            )
        lineas.append(
            "\n*Paso 2 (Confirmación): para volcar estos cambios al 3D ejecutá:*  \n"
            f"`PROYECTO={self.proyecto} python3 _herramientas/sincronizar_calculos.py --aplicar`"
        )
        return "\n".join(lineas)

    def tabla_editable_parametros(
        self,
        mo: Any,
        setters_maestros: dict[str, Callable[[float], None]],
        get_overrides: Callable[[], dict[str, float]],
        set_overrides: Callable[[dict[str, float]], None],
        tema: str = "oceano_oscuro",
        grupos: list[tuple[str, list[str]]] | None = None,
        expandir_todos: bool = False,
        on_reset_freecad: Callable[[Any], None] | None = None,
    ) -> Any:
        """Renderiza el resumen final interactivo como tablas agrupadas por subgrupos desplegables.

        - Cada subgrupo (p. ej. Bisagras, Bridas, Bulonería IRAM-ISO, etc.) tiene su propia tabla
          desplegable con encabezados claros y contador de estado.
        - Presionar Enter o salir del cuadro aplica el nuevo número (acepta punto o coma decimal).
        - Vaciar el cuadro de un parámetro editado manualmente restaura su valor de fórmula.
        """
        t = normalizar_tema(tema)
        p_col = PALETAS_OCEANO[t]
        overrides = dict(get_overrides() or {})

        # Agrupar hallazgos de scripts CAD por alias + snapshot JSON actual en FreeCAD como respaldo
        cad_por_alias: dict[str, list[dict[str, Any]]] = {}
        for d in self._leer_dims_piezas():
            cad_por_alias.setdefault(d["alias"], []).append(d)

        json_fc_actual: dict[str, float] = {}
        ruta_json = self.rutas.get("json_calculados")
        if ruta_json is not None and Path(ruta_json).is_file():
            try:
                datos_j = json.loads(Path(ruta_json).read_text(encoding="utf-8"))
                for al_j, meta_j in (datos_j.get("parametros") or {}).items():
                    if isinstance(meta_j, dict) and meta_j.get("valor_adoptado") is not None:
                        json_fc_actual[al_j] = float(meta_j["valor_adoptado"])
            except Exception:
                pass

        def _parsear_num(raw: Any) -> float | None:
            s = str(raw if raw is not None else "").strip()
            if not s:
                return None
            m = re.search(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", s.replace(",", "."))
            if not m:
                return None
            try:
                return float(m.group(0))
            except ValueError:
                return None

        def _fmt_val(v: float) -> str:
            if abs(v - round(v)) < 1e-6:
                return f"{int(round(v))}"
            return f"{v:.4f}".rstrip("0").rstrip(".")

        def _make_handler(alias_k: str, val_actual: float) -> Callable[[str], None]:
            def _on_change(nuevo_txt: str) -> None:
                s = str(nuevo_txt if nuevo_txt is not None else "").strip()
                if not s:
                    cur = dict(get_overrides() or {})
                    if alias_k in cur:
                        cur.pop(alias_k, None)
                        set_overrides(cur)
                    return
                val = _parsear_num(s)
                if val is None or abs(val - float(val_actual)) <= 1e-6:
                    return
                if alias_k in setters_maestros:
                    cur = dict(get_overrides() or {})
                    if alias_k in cur:
                        cur.pop(alias_k, None)
                        set_overrides(cur)
                    setters_maestros[alias_k](val)
                else:
                    cur = dict(get_overrides() or {})
                    cur[alias_k] = val
                    set_overrides(cur)

            return _on_change

        # Construir orden agrupado garantizando que TODOS los parámetros registrados aparezcan
        secciones: list[tuple[str, list[str]]] = []
        vistos: set[str] = set()
        for titulo_g, aliases_g in (grupos or []):
            presentes = [a for a in aliases_g if a in self.parametros and a not in vistos]
            if presentes:
                secciones.append((titulo_g, presentes))
                vistos.update(presentes)
        restantes = [a for a in self.parametros if a not in vistos]
        if restantes:
            secciones.append(("Otros parámetros registrados" if secciones else "Parámetros de la memoria", restantes))

        widgets: dict[str, Any] = {}
        bloques_subgrupos: list[str] = []

        def _esc(txt: Any) -> str:
            return _html.escape(str(txt)).replace("{", "&#123;").replace("}", "&#125;")

        for idx_sec, (titulo_sec, lista_aliases) in enumerate(secciones):
            filas_sec: list[str] = []
            n_man_sec = 0
            n_pend_sec = 0

            for alias in lista_aliases:
                par = self.parametros[alias]
                es_manual = alias in overrides
                es_maestro = alias in setters_maestros
                if es_manual:
                    n_man_sec += 1
                val_str = _fmt_val(par.valor_adoptado)
                widgets[alias] = mo.ui.text(
                    value=val_str,
                    placeholder=val_str,
                    debounce=True,
                    on_change=_make_handler(alias, par.valor_adoptado),
                )

                info_cad = cad_por_alias.get(alias, [])
                if info_cad:
                    scripts_txt = ", ".join(
                        sorted({it["script"].replace("generar_", "").replace(".py", "") for it in info_cad})
                    )
                    cad_vals = sorted({it["cad_actual"] for it in info_cad})
                    cad_actual_str = cad_vals[0] if len(cad_vals) == 1 else " / ".join(cad_vals[:2])
                    max_delta = max(
                        (abs(it["delta"]) for it in info_cad if it["delta"] is not None),
                        default=0.0,
                    )
                    delta_rep = next(
                        (it["delta"] for it in info_cad if it["delta"] is not None and abs(it["delta"]) == max_delta),
                        None,
                    )
                    delta_txt = f"{delta_rep:+.2f}" if delta_rep is not None else "—"
                    retocado_cad = any(it["origen_cad"] == "usuario" for it in info_cad)
                    if retocado_cad:
                        est_cad = "⚠️ Retocado en CAD"
                    elif max_delta > 1e-3:
                        est_cad = "🔄 Pendiente CAD"
                        n_pend_sec += 1
                    else:
                        est_cad = "✅ Sincronizado"
                    col_cad = (
                        f'<code>{_esc(cad_actual_str)}</code>'
                        f'<div class="mc-param-desc">{_esc(scripts_txt)}</div>'
                    )
                elif alias in json_fc_actual:
                    v_j = json_fc_actual[alias]
                    d_j = par.valor_adoptado - v_j
                    delta_txt = f"{d_j:+.2f}" if abs(d_j) > 1e-3 else "0.00"
                    u_j = f" {par.unidad}" if par.unidad else ""
                    dest_txt = ", ".join(par.piezas_destino) if par.piezas_destino else "Ensamblaje FreeCAD"
                    if abs(d_j) > 1e-3:
                        est_cad = "🔄 Pendiente CAD"
                        n_pend_sec += 1
                    else:
                        est_cad = "✅ En JSON FreeCAD"
                    col_cad = (
                        f'<code>{_esc(_fmt_val(v_j) + u_j)}</code>'
                        f'<div class="mc-param-desc">{_esc(dest_txt)}</div>'
                    )
                else:
                    dest_txt = ", ".join(par.piezas_destino) if par.piezas_destino else "Cálculo / verificación"
                    delta_txt = "—"
                    est_cad = "📐 Memoria"
                    col_cad = f'<div class="mc-param-desc">{_esc(dest_txt)}</div>'

                if es_manual:
                    badge_src = (
                        f'<span style="display:inline-block; padding:1px 6px; border-radius:999px; '
                        f'font-size:0.8em; font-weight:700; color:{p_col["amarillo"]}; '
                        f'border:1px solid {p_col["amarillo"]};">✏️ Manual</span>'
                    )
                elif es_maestro:
                    badge_src = (
                        f'<span style="display:inline-block; padding:1px 6px; border-radius:999px; '
                        f'font-size:0.8em; font-weight:600; color:{p_col["cian"]}; '
                        f'border:1px solid {p_col["cian"]};">⚙️ Maestro</span>'
                    )
                else:
                    badge_src = (
                        f'<span style="display:inline-block; padding:1px 6px; border-radius:999px; '
                        f'font-size:0.8em; color:{p_col["gris"]}; '
                        f'border:1px solid {p_col["borde"]};">ƒ Calculado</span>'
                    )

                cls_tr = ' class="mc-row-manual"' if es_manual else ""
                unidad_disp = _esc(par.unidad) if par.unidad else ""
                filas_sec.append(
                    f"<tr{cls_tr}>"
                    f"<td><code>{_esc(alias)}</code>"
                    f'<div class="mc-param-desc">{_esc(par.descripcion)}</div></td>'
                    f'<td><div class="mc-param-input">{{{alias}}}'
                    f'<span class="mc-param-unit">{unidad_disp}</span></div></td>'
                    f"<td>{col_cad}</td>"
                    f'<td style="text-align:right; font-variant-numeric:tabular-nums;"><code>{_esc(delta_txt)}</code></td>'
                    f"<td>{badge_src}<div class=\"mc-param-desc\">{_esc(est_cad)}</div></td>"
                    f"</tr>"
                )

            # Insignia resumen del subgrupo en el encabezado desplegable
            badges_sec = [
                f'<span style="font-size:0.8em; font-weight:600; color:{p_col["gris"]}; '
                f'background:{p_col["fondo"]}; border:1px solid {p_col["borde"]}; '
                f'padding:2px 8px; border-radius:999px;">{len(lista_aliases)} parámetros</span>'
            ]
            if n_man_sec > 0:
                badges_sec.append(
                    f'<span style="font-size:0.8em; font-weight:700; color:{p_col["amarillo"]}; '
                    f'background:{p_col["callout_warn"]}; border:1px solid {p_col["amarillo"]}; '
                    f'padding:2px 8px; border-radius:999px;">✏️ {n_man_sec} manual</span>'
                )
            if n_pend_sec > 0:
                badges_sec.append(
                    f'<span style="font-size:0.8em; font-weight:700; color:{p_col["cian"]}; '
                    f'background:{p_col["callout_info"]}; border:1px solid {p_col["cian"]}; '
                    f'padding:2px 8px; border-radius:999px;">🔄 {n_pend_sec} dif. CAD</span>'
                )
            elif n_man_sec == 0:
                badges_sec.append(
                    f'<span style="font-size:0.8em; font-weight:600; color:{p_col["verde"]}; '
                    f'background:{p_col["callout_ok"]}; border:1px solid {p_col["verde"]}; '
                    f'padding:2px 8px; border-radius:999px;">✅ Sincronizado</span>'
                )

            abierto = expandir_todos or idx_sec == 0 or n_man_sec > 0
            open_attr = " open" if abierto else ""
            bloques_subgrupos.append(
                f'<details class="mc-subgrupo"{open_attr}>'
                f"<summary>"
                f"<span>{_esc(titulo_sec)}</span>"
                f'<span style="display:inline-flex; gap:6px; align-items:center; flex-wrap:wrap;">{"".join(badges_sec)}</span>'
                f"</summary>"
                f'<div class="mc-subgrupo-body">'
                f'<table class="mc-param-table">'
                f"<thead><tr>"
                f'<th style="width:36%;">Parámetro (alias y descripción)</th>'
                f'<th style="width:20%;">Valor editable</th>'
                f'<th style="width:21%;">Valor en FreeCAD / destino</th>'
                f'<th style="width:9%; text-align:right;">Δ</th>'
                f'<th style="width:14%;">Origen / Estado</th>'
                f"</tr></thead>"
                f"<tbody>{''.join(filas_sec)}</tbody>"
                f"</table></div></details>"
            )

        html_str = '<div class="mc-subgrupos-wrap">' + "".join(bloques_subgrupos) + "</div>"
        tabla_batch = mo.ui.batch(mo.Html(html_str), widgets)
        n_manuales = len(overrides)
        n_tot = len(self.parametros)

        btn_reset = mo.ui.button(
            label=(
                f"Restaurar fórmulas ({n_manuales} edición manual)"
                if n_manuales == 1
                else f"Restaurar fórmulas ({n_manuales} ediciones manuales)"
            ),
            kind="warn" if n_manuales > 0 else "neutral",
            disabled=(n_manuales == 0),
            on_click=lambda _: set_overrides({}),
        )
        botones_top = [btn_reset]
        if on_reset_freecad is not None:
            botones_top.append(
                mo.ui.button(
                    label="↺ Volver todo al valor actual de FreeCAD",
                    kind="neutral",
                    on_click=on_reset_freecad,
                )
            )

        encabezado = mo.hstack(
            [
                mo.md(
                    f"**Resumen final editable ({n_tot} parámetros SSOT en {len(secciones)} subgrupos):** "
                    "hacé clic en cualquier subgrupo para desplegar su tabla, escribí un valor nuevo y presioná **Enter** "
                    "(o dejalo vacío para volver a la fórmula)."
                ),
                mo.hstack(botones_top, gap=0.6),
            ],
            justify="space-between",
            align="center",
            gap=1,
        )
        return mo.vstack([encabezado, tabla_batch], gap=0.7)

    def guardar_json_y_obsidian(
        self,
        resumen_md_extra: str = "",
        diagrama_mermaid: str = "",
        croquis_svg: LienzoSVG | None = None,
    ) -> dict[str, Path]:
        """Guarda parametros_calculados.json (con merge por alias) y la nota espejo .md en Obsidian."""
        ruta_json = self.rutas["json_calculados"]
        ruta_json.parent.mkdir(parents=True, exist_ok=True)

        existente: dict[str, Any] = {"proyecto": self.proyecto, "parametros": {}}
        if ruta_json.exists():
            try:
                existente = json.loads(ruta_json.read_text(encoding="utf-8"))
            except Exception:
                pass

        ahora = _dt.datetime.now().isoformat(timespec="seconds")
        existente["proyecto"] = self.proyecto
        existente["ultima_actualizacion"] = ahora
        existente.setdefault("parametros", {})

        for alias, p in self.parametros.items():
            nominal_fcstd = (
                f"{p.valor_adoptado:.2f} mm"
                if p.unidad == "mm"
                else (f"{p.valor_adoptado:g} deg" if p.unidad in ("deg", "°") else f"{p.valor_adoptado:g}")
            )
            existente["parametros"][alias] = {
                "valor_adoptado": p.valor_adoptado,
                "unidad": p.unidad,
                "nominal_freecad": nominal_fcstd,
                "valor_teorico": p.valor_teorico,
                "designacion_comercial": p.designacion_comercial,
                "descripcion": p.descripcion,
                "memoria_origen": self.nombre_memoria,
                "ref_wiki": p.ref_wiki,
                "fuente_columna_g": f"{self.nombre_memoria} {p.ref_wiki}".strip(),
                "piezas_destino": p.piezas_destino,
                "actualizado": ahora,
            }

        ruta_json.write_text(json.dumps(existente, indent=2, ensure_ascii=False), encoding="utf-8")

        # Generar Nota Espejo automática en el Vault de Obsidian
        dir_wiki_mem = self.rutas["wiki_memorias"]
        dir_assets = self.rutas["wiki_assets"]
        dir_wiki_mem.mkdir(parents=True, exist_ok=True)
        dir_assets.mkdir(parents=True, exist_ok=True)

        bloque_svg_md = ""
        salidas: dict[str, Path] = {"json": ruta_json}

        if croquis_svg is not None:
            nombre_svg = f"{self.nombre_memoria}_croquis.svg"
            ruta_svg = dir_assets / nombre_svg
            ruta_svg.write_text(croquis_svg.to_svg(), encoding="utf-8")
            salidas["svg"] = ruta_svg
            bloque_svg_md = f"\n## Croquis Técnico Paramétrico\n![[{nombre_svg}]]\n"

        wikilinks_unicos = sorted({p.ref_wiki for p in self.parametros.values() if p.ref_wiki})
        filas_tabla = []
        for p in self.parametros.values():
            teo = f"{p.valor_teorico:.2f} {p.unidad}" if p.valor_teorico is not None else "—"
            com = p.designacion_comercial or "Directo de cálculo"
            filas_tabla.append(
                f"| `{p.alias}` | {p.descripcion} | {teo} | **{p.valor_adoptado:.2f} {p.unidad}** | {com} | {p.ref_wiki} |"
            )

        bloque_mermaid = f"\n## Flujo y Verificación\n```mermaid\n{diagrama_mermaid.strip()}\n```\n" if diagrama_mermaid else ""

        nota_md = f"""---
id: {self.nombre_memoria}
tipo: memoria-calculo-espejo
proyecto: {self.proyecto}
script_marimo: "calculos/{self.rutas['memoria'].name}"
actualizado: "{ahora}"
estado: calculado
---

# {self.titulo}

> [!NOTE] Nota generada automáticamente desde Marimo
> Fuente ejecutable: `proyectos/{self.proyecto}/calculos/{self.rutas['memoria'].name}`.
> Fundamentos vinculados: {", ".join(wikilinks_unicos) if wikilinks_unicos else "—"}

## Parámetros Exportados hacia FreeCAD

| Alias CAD | Descripción | Valor Teórico | Valor Adoptado | Criterio / Estándar Comercial | Fundamento Atómico |
| :--- | :--- | :---: | :---: | :--- | :--- |
{chr(10).join(filas_tabla)}
{bloque_svg_md}{bloque_mermaid}
{resumen_md_extra}
"""
        ruta_md = dir_wiki_mem / f"{self.nombre_memoria}.md"
        ruta_md.write_text(nota_md.strip() + "\n", encoding="utf-8")
        salidas["obsidian_md"] = ruta_md
        return salidas


def _actualizar_rama_gh_pages(raiz_git: Path, nombre_proy: str, ruta_html: Path) -> None:
    """Publica o actualiza `<proyecto>/<archivo.html>` en la rama `gh-pages` sin cambiar de rama."""
    subprocess.run(
        ["git", "-C", str(raiz_git), "fetch", "origin", "gh-pages"],
        capture_output=True,
        text=True,
    )
    tiene_remoto = (
        subprocess.run(
            ["git", "-C", str(raiz_git), "rev-parse", "--verify", "FETCH_HEAD"],
            capture_output=True,
        ).returncode
        == 0
    )

    blob_html = subprocess.check_output(
        ["git", "-C", str(raiz_git), "hash-object", "-w", str(ruta_html)],
        text=True,
    ).strip()
    blob_nojek = subprocess.check_output(
        ["git", "-C", str(raiz_git), "hash-object", "-w", "--stdin"],
        input="",
        text=True,
    ).strip()

    entradas_raiz: dict[str, str] = {".nojekyll": f"100644 blob {blob_nojek}\t.nojekyll"}
    entradas_proy: dict[str, str] = {}

    if tiene_remoto:
        ls_root = subprocess.check_output(
            ["git", "-C", str(raiz_git), "ls-tree", "FETCH_HEAD"],
            text=True,
        ).splitlines()
        for linea in ls_root:
            if not linea.strip():
                continue
            meta, nombre = linea.split("\t", 1)
            entradas_raiz[nombre] = linea
            if nombre == nombre_proy and meta.startswith("040000 tree "):
                ls_sub = subprocess.check_output(
                    ["git", "-C", str(raiz_git), "ls-tree", f"FETCH_HEAD:{nombre_proy}"],
                    text=True,
                ).splitlines()
                for sub_l in ls_sub:
                    if sub_l.strip():
                        _, sub_n = sub_l.split("\t", 1)
                        entradas_proy[sub_n] = sub_l

    entradas_proy[ruta_html.name] = f"100644 blob {blob_html}\t{ruta_html.name}"
    tree_proy = subprocess.check_output(
        ["git", "-C", str(raiz_git), "mktree"],
        input="\n".join(entradas_proy.values()) + "\n",
        text=True,
    ).strip()
    entradas_raiz[nombre_proy] = f"040000 tree {tree_proy}\t{nombre_proy}"

    tree_raiz = subprocess.check_output(
        ["git", "-C", str(raiz_git), "mktree"],
        input="\n".join(entradas_raiz.values()) + "\n",
        text=True,
    ).strip()

    cmd_commit = ["git", "-C", str(raiz_git), "commit-tree", tree_raiz]
    if tiene_remoto:
        parent_sha = subprocess.check_output(
            ["git", "-C", str(raiz_git), "rev-parse", "FETCH_HEAD"],
            text=True,
        ).strip()
        cmd_commit += ["-p", parent_sha]
    cmd_commit += ["-m", f"GitHub Pages: actualizar {nombre_proy}/{ruta_html.name}"]

    commit_ghp = subprocess.check_output(cmd_commit, text=True).strip()
    subprocess.run(
        ["git", "-C", str(raiz_git), "push", "origin", f"{commit_ghp}:refs/heads/gh-pages"],
        check=True,
        capture_output=True,
        text=True,
    )


def publicar_archivo_en_github(ruta_archivo: str | Path) -> dict[str, Any]:
    """Sube el HTML a `origin/<rama>` y a GitHub Pages (`gh-pages`) para activar los QR."""
    ruta_abs = Path(ruta_archivo).resolve()
    if not ruta_abs.exists():
        return {"ok": False, "detalle": f"No existe el archivo {ruta_abs}"}

    try:
        top = subprocess.run(
            ["git", "-C", str(ruta_abs.parent), "rev-parse", "--show-toplevel"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        raiz_git = Path(top).resolve()
        rama = subprocess.run(
            ["git", "-C", str(raiz_git), "rev-parse", "--abbrev-ref", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

        subprocess.run(
            ["git", "-C", str(raiz_git), "add", "--", str(ruta_abs)],
            check=True,
            capture_output=True,
            text=True,
        )
        diff_cached = subprocess.run(
            ["git", "-C", str(raiz_git), "diff", "--cached", "--quiet", "--", str(ruta_abs)],
            capture_output=True,
        )
        if diff_cached.returncode != 0:
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(raiz_git),
                    "commit",
                    "--only",
                    "-m",
                    f"Actualizar memoria HTML compartible: {ruta_abs.name}",
                    "--",
                    str(ruta_abs),
                ],
                check=True,
                capture_output=True,
                text=True,
            )

        subprocess.run(
            ["git", "-C", str(raiz_git), "push", "origin", rama],
            check=True,
            capture_output=True,
            text=True,
        )

        # Determinar carpeta de proyecto y publicar también en GitHub Pages (gh-pages)
        posix_rel = ruta_abs.relative_to(raiz_git).as_posix()
        partes = posix_rel.split("/")
        nombre_proy = partes[1] if len(partes) >= 2 and partes[0] == "proyectos" else "memorias"
        _actualizar_rama_gh_pages(raiz_git, nombre_proy, ruta_abs)

        sha = subprocess.run(
            ["git", "-C", str(raiz_git), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        return {
            "ok": True,
            "rama": rama,
            "sha": sha,
            "detalle": f"Publicado en origin/{rama} y GitHub Pages ({sha[:7]})",
        }
    except subprocess.CalledProcessError as exc:
        err = (exc.stderr or exc.stdout or str(exc)).strip()
        return {"ok": False, "detalle": err}


def detectar_enlaces_github(
    ruta_archivo: str | Path,
    repo_fallback: str = "fgutierrezgm/proyectos_freecad",
    rama_fallback: str = "horno_cubilote",
) -> dict[str, str]:
    """Detecta usuario/repo, rama, estado en remoto y construye URLs de GitHub Pages y Repo."""
    ruta_abs = Path(ruta_archivo).resolve()
    carpeta_ref = ruta_abs.parent if ruta_abs.exists() or ruta_abs.parent.exists() else Path.cwd()

    user_gh, repo_gh = repo_fallback.split("/", 1)
    rama = rama_fallback
    posix_full = ruta_abs.as_posix()
    ruta_rel = ("proyectos/" + posix_full.split("/proyectos/", 1)[1]) if "/proyectos/" in posix_full else ruta_abs.name
    publicado_remoto = "desconocido"

    try:
        top = subprocess.run(
            ["git", "-C", str(carpeta_ref), "rev-parse", "--show-toplevel"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        raiz_git = Path(top).resolve()
        ruta_rel = ruta_abs.relative_to(raiz_git).as_posix()

        remoto = subprocess.run(
            ["git", "-C", str(raiz_git), "remote", "get-url", "origin"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        m = re.search(r"github\.com[:/](?P<user>[^/]+)/(?P<repo>[^/.]+)(?:\.git)?$", remoto)
        if m:
            user_gh = m.group("user")
            repo_gh = m.group("repo")

        rama_git = subprocess.run(
            ["git", "-C", str(raiz_git), "rev-parse", "--abbrev-ref", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if rama_git and rama_git != "HEAD":
            rama = rama_git

        ls_rem = subprocess.run(
            ["git", "-C", str(raiz_git), "cat-file", "-e", f"origin/{rama}:{ruta_rel}"],
            capture_output=True,
        )
        if ls_rem.returncode == 0:
            diff_rem = subprocess.run(
                ["git", "-C", str(raiz_git), "diff", "--quiet", f"origin/{rama}", "--", str(ruta_abs)],
                capture_output=True,
            )
            publicado_remoto = "actualizado" if diff_rem.returncode == 0 else "desactualizado"
        else:
            publicado_remoto = "no_subido"
    except Exception:
        pass

    slug_repo = f"{user_gh}/{repo_gh}"
    partes_rel = ruta_rel.split("/")
    nombre_proy = partes_rel[1] if len(partes_rel) >= 2 and partes_rel[0] == "proyectos" else "memorias"

    url_github_proyecto = (
        f"https://github.com/{slug_repo}/tree/{rama}/proyectos/{nombre_proy}"
        if len(partes_rel) >= 2 and partes_rel[0] == "proyectos"
        else f"https://github.com/{slug_repo}/tree/{rama}"
    )
    url_github_blob = f"https://github.com/{slug_repo}/blob/{rama}/{ruta_rel}"
    url_github_pages = f"https://{user_gh}.github.io/{repo_gh}/{nombre_proy}/{ruta_abs.name}"
    return {
        "repo": slug_repo,
        "proyecto": nombre_proy,
        "rama": rama,
        "ruta_rel": ruta_rel,
        "url_github": url_github_proyecto,
        "url_github_archivo": url_github_blob,
        "url_interactivo": url_github_pages,
        "ruta_local": str(ruta_abs),
        "estado_remoto": publicado_remoto,
    }


def generar_qr_svg(url: str, escala: int = 4) -> str:
    """Genera un código QR vectorial en SVG puro (sin dependencias binarias)."""
    try:
        import segno

        buf = _io.BytesIO()
        qr = segno.make(url, error="m")
        qr.save(buf, kind="svg", xmldecl=False, scale=escala, border=2, dark="#0f172a", light="#ffffff")
        return buf.getvalue().decode("utf-8")
    except Exception:
        url_esc = _html.escape(url)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="140" height="140">'
            f'<rect width="140" height="140" fill="#f8fafc" stroke="#cbd5e1"/>'
            f'<text x="70" y="70" text-anchor="middle" font-size="10">QR: {url_esc[:22]}...</text></svg>'
        )


def exportar_html_compartible(
    archivo_py: str | Path,
    interactivo_wasm: bool = False,
    valores_vivos: dict[str, Any] | None = None,
    formato_vertical_movil: bool = True,
    tema: str = "oceano_oscuro",
    oscuro: bool | None = None,
) -> Path:
    """Exporta la memoria Marimo a .html inyectando los parámetros ajustados en vivo.

    - `formato_vertical_movil=True` (por defecto): quita `layout_file` de la copia exportada
      para que al abrirse en un teléfono o navegador use formato vertical desplazable,
      manteniendo intacto el modo Slides en la PC local.
    """
    rutas = resolver_rutas_proyecto(archivo_py)
    dir_out = rutas["export_html"]
    dir_out.mkdir(parents=True, exist_ok=True)
    stem = rutas["memoria"].stem

    codigo_orig = rutas["memoria"].read_text(encoding="utf-8")
    codigo_mod = codigo_orig

    # 0. Forzar formato vertical desplazable en el HTML exportado (cómodo para celular)
    if formato_vertical_movil:
        codigo_mod = re.sub(r',?\s*layout_file\s*=\s*["\'][^"\']+["\']\s*,?', "\n", codigo_mod)

    # 1. Inyectar valores actuales de los sliders/controles modificados en vivo
    if valores_vivos is not None:
        patron_vivos = re.compile(
            r"(# INICIO_VALORES_VIVOS\s*\n)(.*?)(\n\s*# FIN_VALORES_VIVOS)",
            flags=re.DOTALL,
        )
        lineas_dict = _pprint.pformat(valores_vivos, width=88, sort_dicts=False)
        bloque_nuevo = "    VALORES_INICIALES = " + lineas_dict.replace("\n", "\n    ")
        codigo_mod = patron_vivos.sub(rf"\g<1>{bloque_nuevo}\g<3>", codigo_mod, count=1)

    # 2. En modo WASM, embeber mc_helpers en memoria para no requerir archivos locales externos
    if interactivo_wasm:
        ruta_mch = Path(__file__).resolve()
        b64_mch = _b64.b64encode(ruta_mch.read_bytes()).decode("ascii")
        inyector_wasm = (
            "    import base64 as _b64_mch, types as _types_mch\n"
            "    if 'mc_helpers' not in sys.modules:\n"
            "        _mod_mch = _types_mch.ModuleType('mc_helpers')\n"
            "        _mod_mch.__file__ = 'mc_helpers.py'\n"
            f"        exec(_b64_mch.b64decode('{b64_mch}').decode('utf-8'), _mod_mch.__dict__)\n"
            "        sys.modules['mc_helpers'] = _mod_mch\n"
            "    import mc_helpers as mch"
        )
        codigo_mod = codigo_mod.replace("    import mc_helpers as mch", inyector_wasm, 1)

    tmp_py = rutas["calculos"] / f"_tmp_export_{stem}.py"
    tmp_py.write_text(codigo_mod, encoding="utf-8")

    bin_dir = str(Path(sys.executable).parent)
    env = dict(_os.environ)
    env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"

    bin_marimo = Path(sys.executable).parent / "marimo"
    cmd_base = [str(bin_marimo)] if bin_marimo.exists() else [sys.executable, "-m", "marimo"]

    try:
        if interactivo_wasm:
            salida = dir_out / f"{stem}_interactivo_wasm.html"
            cmd = cmd_base + [
                "export",
                "html-wasm",
                str(tmp_py),
                "-o",
                str(salida),
                "--mode",
                "run",
                "--single-file",
                "--no-sandbox",
                "-f",
            ]
        else:
            salida = dir_out / f"{stem}_estado.html"
            cmd = cmd_base + [
                "export",
                "html",
                str(tmp_py),
                "-o",
                str(salida),
                "--no-include-code",
                "--no-sandbox",
                "-f",
            ]
        subprocess.run(cmd, check=True, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
        # Inyectar CSS del tema activo de la Familia Océano y desclavar wheels CPython en WASM (Pyodide)
        if salida.exists():
            html_out = salida.read_text(encoding="utf-8")
            if interactivo_wasm and "<marimo-code" in html_out:
                import urllib.parse as _up

                def _limpiar_deps_pyodide(match_obj: re.Match[str]) -> str:
                    tag_open, body_enc, tag_close = match_obj.group(1), match_obj.group(2), match_obj.group(3)
                    codigo_dec = _up.unquote(body_enc)
                    # Pyodide no tiene wheels para numpy==2.4.x / matplotlib==3.10+: usar paquetes nativos de Pyodide
                    codigo_dec = re.sub(
                        r'# dependencies = \[[^\]]*\]',
                        '# dependencies = ["pint", "matplotlib", "numpy", "sympy", "segno"]',
                        codigo_dec,
                        count=1,
                    )
                    codigo_dec = re.sub(r'# \[tool\.marimo\.export\]\n# lock_kind = "observed"\n', "", codigo_dec)
                    return f"{tag_open}{_up.quote(codigo_dec, safe='')}{tag_close}"

                html_out = re.sub(
                    r"(<marimo-code[^>]*>)(.*?)(</marimo-code>)",
                    _limpiar_deps_pyodide,
                    html_out,
                    count=1,
                    flags=re.DOTALL,
                )
            tema_eff = normalizar_tema(oscuro if oscuro is not None else tema)
            css_head = generar_css_tema(tema_eff)
            if "</head>" in html_out and "--oc-bg:" not in html_out:
                html_out = html_out.replace("</head>", f"{css_head}\n</head>", 1)
            salida.write_text(html_out, encoding="utf-8")
    finally:
        if tmp_py.exists():
            tmp_py.unlink()

    return salida


def tarjeta_qr_y_enlaces(
    mo: Any,
    ruta_archivo: str | Path,
    interactivo_wasm: bool = False,
    incluir_descarga_directa: bool = True,
    tema: str = "oceano_oscuro",
) -> Any:
    """Renderiza dos paneles simétricos (izquierda: App HTML | derecha: Proyecto GitHub)
    adaptados a cualquiera de las 4 paletas Océano, con botones marcados `no-print`."""
    t = normalizar_tema(tema)
    p = PALETAS_OCEANO[t]
    c_card = p["fondo"] if p["es_impresion"] else p["superficie"]
    c_txt = p["texto"]
    c_cian = p["cian"]
    c_verde = p["verde"]
    c_azul = p["azul"]
    c_btn_fg = p["fondo"] if p["es_oscuro"] else "#FFFFFF"
    c_code_bg = p["superficie"]
    c_code_fg = p["texto"] if p["es_impresion"] else p["naranja"]
    c_sombra = "none" if p["es_impresion"] else ("0 4px 14px rgba(0,0,0,0.28)" if p["es_oscuro"] else "0 2px 10px rgba(15,26,43,0.08)")
    c_dl_bg = p["superficie2"] if p["es_oscuro"] else "#FFFFFF"
    c_dl_fg = p["amarillo"]

    ruta_p = Path(ruta_archivo)
    info = detectar_enlaces_github(ruta_p)
    qr_vivo_svg = generar_qr_svg(info["url_interactivo"], escala=4)
    qr_gh_svg = generar_qr_svg(info["url_github"], escala=4)

    url_gh_esc = _html.escape(info["url_github"], quote=True)
    url_vivo_esc = _html.escape(info["url_interactivo"], quote=True)
    repo_esc = _html.escape(info["repo"])
    rama_esc = _html.escape(info["rama"])
    archivo_esc = _html.escape(ruta_p.name)

    est = info.get("estado_remoto", "desconocido")
    if est == "actualizado":
        badge_sync = (
            f'<span style="background:{p["callout_ok"]}; color:{c_verde}; border:1px solid {c_verde}; '
            'font-size:11px; font-weight:700; padding:2px 9px; border-radius:999px;">'
            '✓ Sincronizado en GitHub Pages</span>'
        )
    elif est in ("no_subido", "desactualizado"):
        txt_b = "⚠ Pendiente de subir a GitHub" if est == "no_subido" else "⚠ Cambios locales sin subir"
        badge_sync = (
            f'<span style="background:{p["callout_warn"]}; color:{p["amarillo"]}; border:1px solid {p["amarillo"]}; '
            f'font-size:11px; font-weight:700; padding:2px 9px; border-radius:999px;">{txt_b}</span>'
        )
    else:
        badge_sync = ""

    boton_descarga_html = ""
    if incluir_descarga_directa and ruta_p.exists() and ruta_p.stat().st_size < 12 * 1024 * 1024:
        b64_html = _b64.b64encode(ruta_p.read_bytes()).decode("ascii")
        nombre_dl = _html.escape(ruta_p.name, quote=True)
        tam_kb = ruta_p.stat().st_size / 1024.0
        boton_descarga_html = (
            f'<a class="no-print" download="{nombre_dl}" href="data:text/html;base64,{b64_html}" '
            f'style="display:inline-block; padding:8px 13px; background:{c_dl_bg}; color:{c_dl_fg}; '
            f'border:1px solid {c_dl_fg}; text-decoration:none; border-radius:7px; font-size:12px; font-weight:600;">'
            f'⬇ Descargar .html ({tam_kb:.0f} KB)</a>'
        )

    leyenda_izq = (
        "Abre la memoria interactiva en el navegador (formato vertical para celular) con los parámetros actuales listos para mover en vivo."
        if interactivo_wasm
        else "Abre la versión HTML ligera de la memoria de cálculo directamente en el navegador (carga instantánea, ideal para celular)."
    )

    js_copy_vivo = (
        f"navigator.clipboard.writeText('{url_vivo_esc}'); "
        "this.innerText='✓ Enlace copiado'; setTimeout(()=>this.innerText='Copiar enlace HTML', 1800);"
    )
    js_copy_gh = (
        f"navigator.clipboard.writeText('{url_gh_esc}'); "
        "this.innerText='✓ Enlace copiado'; setTimeout(()=>this.innerText='Copiar enlace proyecto GitHub', 1800);"
    )

    html_card = f"""
    <div style="font-family:system-ui,-apple-system,sans-serif; margin-top:10px; color:{c_txt};">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
        <span style="font-size:12px; color:{c_cian}; font-weight:700;">
          {repo_esc} · rama <code style="background:{c_code_bg}; color:{c_code_fg}; padding:2px 6px; border-radius:4px;">{rama_esc}</code> · {archivo_esc}
        </span>
        {badge_sync}
      </div>

      <div style="display:flex; flex-wrap:wrap; justify-content:space-between; gap:20px; align-items:stretch;">
        <!-- PANEL IZQUIERDO: HTML EN GITHUB PAGES -->
        <div style="flex:1 1 300px; display:flex; flex-direction:column; align-items:center; text-align:center;
                    padding:20px 18px; border-radius:12px; background:{c_card}; border:1.5px solid {c_verde};
                    box-shadow:{c_sombra};">
          <div style="font-size:15px; font-weight:700; color:{c_verde}; margin-bottom:12px;">
            Abrir Memoria HTML (GitHub Pages)
          </div>
          <div style="background:#ffffff; padding:10px; border-radius:10px; border:1px solid {p['borde']}; margin-bottom:12px; display:inline-block;">
            {qr_vivo_svg}
          </div>
          <p style="font-size:12.5px; color:{c_txt}; margin:0 0 10px 0; line-height:1.45; max-width:340px;">
            {leyenda_izq}
          </p>
          <a href="{url_vivo_esc}" target="_blank" rel="noopener"
             style="font-size:11.5px; color:{c_azul}; word-break:break-all; margin-bottom:14px;">
            {url_vivo_esc}
          </a>
          <div class="no-print" style="margin-top:auto; display:flex; flex-wrap:wrap; justify-content:center; gap:8px;">
            <button onclick="{js_copy_vivo}"
                    style="cursor:pointer; padding:8px 14px; background:{c_verde}; color:{c_btn_fg}; border:none;
                           border-radius:7px; font-size:12.5px; font-weight:700;">
              Copiar enlace HTML
            </button>
            {boton_descarga_html}
          </div>
        </div>

        <!-- PANEL DERECHO: REPOSITORIO PRINCIPAL DEL PROYECTO EN GITHUB -->
        <div style="flex:1 1 300px; display:flex; flex-direction:column; align-items:center; text-align:center;
                    padding:20px 18px; border-radius:12px; background:{c_card}; border:1.5px solid {c_azul};
                    box-shadow:{c_sombra};">
          <div style="font-size:15px; font-weight:700; color:{c_azul}; margin-bottom:12px;">
            Repositorio del Proyecto ({_html.escape(info.get("proyecto", "proyecto"))})
          </div>
          <div style="background:#ffffff; padding:10px; border-radius:10px; border:1px solid {p['borde']}; margin-bottom:12px; display:inline-block;">
            {qr_gh_svg}
          </div>
          <p style="font-size:12.5px; color:{c_txt}; margin:0 0 10px 0; line-height:1.45; max-width:340px;">
            Accedé a la carpeta principal del proyecto <strong>{_html.escape(info.get("proyecto", ""))}</strong> en GitHub (wiki, cálculos Marimo, piezas FreeCAD y planos).
          </p>
          <a href="{url_gh_esc}" target="_blank" rel="noopener"
             style="font-size:11.5px; color:{c_azul}; word-break:break-all; margin-bottom:14px;">
            {url_gh_esc}
          </a>
          <div class="no-print" style="margin-top:auto; display:flex; flex-wrap:wrap; justify-content:center; gap:8px;">
            <button onclick="{js_copy_gh}"
                    style="cursor:pointer; padding:8px 14px; background:{c_azul}; color:{c_btn_fg}; border:none;
                           border-radius:7px; font-size:12.5px; font-weight:700;">
              Copiar enlace proyecto GitHub
            </button>
          </div>
        </div>
      </div>
    </div>
    """
    return mo.Html(html_card)


# ==============================================================================
# 6. PUENTE RÁPIDO MARIMO -> FREECAD (ACTUALIZAR Y MOSTRAR ENSAMBLAJE EN 1 CLIC)
# ==============================================================================
def _llamar_freecad_bridge(codigo_py: str, puerto: int = 39280, timeout_s: int = 120) -> tuple[bool, str]:
    """Envía Python a una instancia abierta de FreeCAD con MCP Bridge activo (solo stdlib)."""
    import socket
    import urllib.error
    import urllib.request

    # Sonda TCP instantánea (<0.25 s) para no demorar si FreeCAD está cerrado
    try:
        with socket.create_connection(("127.0.0.1", puerto), timeout=0.25):
            pass
    except OSError:
        return False, "FreeCAD MCP Bridge no detectado"

    proto = "2026-07-28"
    url = f"http://127.0.0.1:{puerto}/mcp"

    def _rpc(method: str, params: dict, req_id: int) -> dict:
        full_params = {
            "_meta": {
                "io.modelcontextprotocol/protocolVersion": proto,
                "io.modelcontextprotocol/clientInfo": {"name": "marimo_cad_bridge", "version": "1.0"},
                "io.modelcontextprotocol/clientCapabilities": {},
            },
            **params,
        }
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": proto,
            "Mcp-Method": method,
        }
        if method == "tools/call":
            headers["Mcp-Name"] = params["name"]
        req = urllib.request.Request(
            url,
            data=json.dumps({"jsonrpc": "2.0", "id": req_id, "method": method, "params": full_params}).encode("utf-8"),
            headers=headers,
        )
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            ctype = resp.headers.get("Content-Type", "")
            body = resp.read().decode("utf-8")
        if "text/event-stream" in ctype:
            for line in body.splitlines():
                if line.startswith("data:"):
                    body = line[len("data:"):].strip()
                    break
        return json.loads(body)

    try:
        resp = _rpc("tools/call", {"name": "execute_python", "arguments": {"code": codigo_py}}, 1)
        if "error" in resp:
            return False, str(resp["error"])
        page = json.loads(resp["result"]["content"][0]["text"])
        chunks = [c.get("text", "") for c in page.get("page", [])]
        req_id = 2
        while page.get("has_more"):
            next_no = 0 if page.get("page_no") is None else int(page["page_no"]) + 1
            r2 = _rpc(
                "tools/call",
                {"name": "get_output_page", "arguments": {"job_token": page["job_token"], "page_no": next_no}},
                req_id,
            )
            page = json.loads(r2["result"]["content"][0]["text"])
            chunks.extend(c.get("text", "") for c in page.get("page", []))
            req_id += 1
        if page.get("error"):
            return False, str(page["error"])
        return True, "".join(chunks)
    except Exception as exc:
        return False, str(exc)


def _buscar_binario_freecad(cli: bool = False) -> str | None:
    """Localiza FreeCAD GUI o FreeCADCmd de forma multiplataforma (Linux/Snap/Windows)."""
    import shutil

    if cli:
        cands = ["/snap/bin/freecad.cmd", shutil.which("freecadcmd"), shutil.which("freecad.cmd"), "FreeCADCmd.exe"]
    else:
        cands = ["/snap/bin/freecad", shutil.which("freecad"), shutil.which("FreeCAD"), "FreeCAD.exe"]
    for c in cands:
        if c and (Path(c).exists() or shutil.which(c)):
            return str(c)
    return None


def actualizar_y_mostrar_ensamblaje(
    reg: RegistroMemoria,
    regenerar_planos: bool = False,
    abrir_subensamblaje: bool = False,
    diagrama_mermaid: str = "",
    croquis_svg: LienzoSVG | None = None,
) -> dict[str, Any]:
    """Guarda JSON + actualiza piezas/ensamblajes en 1 clic + abre/refresca FreeCAD y captura vista 3D."""
    # 1. Siempre persistir primero el estado actual de los sliders en JSON + Obsidian
    reg.guardar_json_y_obsidian(diagrama_mermaid=diagrama_mermaid, croquis_svg=croquis_svg)

    dir_proy = reg.rutas["proyecto"]
    dir_herr = reg.rutas["herramientas"]
    ruta_script = dir_herr / "actualizar_cad_rapido.py"
    ruta_png = reg.rutas["export_html"] / "preview_ensamblaje.png"

    # 2. Vía ultrarrápida: si FreeCAD GUI ya está abierto con MCP Bridge, actualizar en vivo + capturar PNG
    codigo_gui = (
        f"import importlib, sys\n"
        f"if {str(dir_herr)!r} not in sys.path: sys.path.insert(0, {str(dir_herr)!r})\n"
        f"import actualizar_cad_rapido as _acr\n"
        f"importlib.reload(_acr)\n"
        f"_acr.actualizar_proyecto_cad(\n"
        f"    {str(dir_proy)!r},\n"
        f"    regenerar_planos={bool(regenerar_planos)!r},\n"
        f"    capturar_preview_png={str(ruta_png)!r},\n"
        f"    abrir_en_gui=True,\n"
        f"    abrir_subensamblaje={bool(abrir_subensamblaje)!r},\n"
        f")\n"
    )
    ok_gui, salida_gui = _llamar_freecad_bridge(codigo_gui, timeout_s=240 if regenerar_planos else 90)
    if ok_gui:
        res = {"ok": True, "canal": "FreeCAD GUI en vivo (MCP Bridge)", "salida": salida_gui}
        for line in salida_gui.splitlines():
            if line.startswith("ACTUALIZAR_CAD_RESUMEN:"):
                res.update(json.loads(line.split("ACTUALIZAR_CAD_RESUMEN:", 1)[1]))
        return res

    # 3. Vía autónoma sin IA ni puente (cualquier PC con FreeCAD instalado): CLI rápido + abrir GUI
    fc_cmd = _buscar_binario_freecad(cli=True)
    if not fc_cmd:
        return {"ok": False, "error": "No se encontró FreeCAD CLI (/snap/bin/freecad.cmd o freecadcmd) ni FreeCAD abierto."}

    env = dict(_os.environ)
    env["PROYECTO"] = reg.proyecto
    env["REGENERAR_PLANOS"] = "1" if regenerar_planos else "0"
    env["ABRIR_SUBENSAMBLAJE"] = "1" if abrir_subensamblaje else "0"
    proc = subprocess.run([fc_cmd, str(ruta_script)], cwd=str(dir_proy.parent.parent), env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        return {"ok": False, "error": (proc.stderr or proc.stdout)[-800:]}

    res: dict[str, Any] = {"ok": True, "canal": "FreeCAD CLI + lanzamiento GUI", "salida": proc.stdout}
    for line in proc.stdout.splitlines():
        if line.startswith("ACTUALIZAR_CAD_RESUMEN:"):
            res.update(json.loads(line.split("ACTUALIZAR_CAD_RESUMEN:", 1)[1]))

    # Abrir FreeCAD GUI apuntando al ensamblaje recién actualizado
    fc_gui = _buscar_binario_freecad(cli=False)
    ens_path = res.get("ensamblaje") or str(dir_proy / "ensamblajes" / "Ensamblaje_Horno_Cubilote.FCStd")
    if fc_gui and Path(ens_path).is_file():
        args_gui = [fc_gui, ens_path]
        sub_path = dir_proy / "ensamblajes" / "Subensamblaje_Bisagra_Comercial_06.FCStd"
        if abrir_subensamblaje and sub_path.is_file():
            args_gui.append(str(sub_path))
        try:
            subprocess.Popen(args_gui, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            res["gui_lanzada"] = True
        except Exception as exc:
            res["gui_aviso"] = str(exc)
    return res


def tarjeta_preview_ensamblaje(
    mo: Any,
    reg: RegistroMemoria,
    tema: str = "oceano_oscuro",
    max_height_px: int = 560,
) -> Any:
    """Muestra dentro de Marimo la última captura 3D del ensamblaje actualizado (si existe)."""
    p = PALETAS_OCEANO.get(tema, PALETAS_OCEANO["oceano_oscuro"])
    ruta_png = reg.rutas["export_html"] / "preview_ensamblaje.png"
    if not ruta_png.is_file():
        return mo.callout(
            mo.md(
                "Todavía no hay una vista previa 3D capturada. Presioná **3) Actualizar y Mostrar Ensamblaje en FreeCAD** "
                "en la diapositiva anterior *(con FreeCAD abierto y MCP Bridge activo)* para refrescar el 3D aquí y en la ventana de FreeCAD."
            ),
            kind="neutral",
        )
    b64 = _b64.b64encode(ruta_png.read_bytes()).decode("ascii")
    ts = _dt.datetime.fromtimestamp(ruta_png.stat().st_mtime).strftime("%d/%m/%Y %H:%M:%S")
    return mo.Html(
        f"""
        <div style="margin:8px 0; padding:14px 16px; border-radius:12px;
                    background:{p['superficie']}; border:1.5px solid {p['borde']}; text-align:center;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;
                      font-size:13px; color:{p['titulo_h2']}; font-weight:700;">
            <span>Vista Previa 3D — Ensamblaje Actualizado (FreeCAD)</span>
            <span style="font-weight:500; color:{p['gris']};">Última captura: {ts}</span>
          </div>
          <img src="data:image/png;base64,{b64}"
               alt="Vista 3D del Ensamblaje del Horno de Cubilote"
               style="max-width:100%; max-height:{int(max_height_px)}px; border-radius:8px; border:1px solid {p['borde']};" />
        </div>
        """
    )
