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

    return {
        "memoria": ruta_mem,
        "calculos": dir_calculos,
        "proyecto": dir_proyecto,
        "piezas": dir_proyecto / "piezas",
        "wiki": dir_proyecto / "wiki",
        "wiki_memorias": dir_proyecto / "wiki" / "25_Memorias_Calculo",
        "wiki_assets": dir_proyecto / "wiki" / "25_Memorias_Calculo" / "assets",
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
) -> GrupoControlesSincronizados:
    """Genera slider grueso, slider fino e input numérico sincronizados al mismo estado."""
    sufijo = f" [{unidad}]" if unidad else ""
    val_actual = float(get_v())

    sl_grueso = mo.ui.slider(
        start=minimo,
        stop=maximo,
        step=paso_grueso,
        value=val_actual,
        on_change=set_v,
        label=f"{nombre}{sufijo}",
    )
    sl_fino = mo.ui.slider(
        start=minimo,
        stop=maximo,
        step=paso_fino,
        value=val_actual,
        on_change=set_v,
        label=f"Ajuste fino — {nombre}{sufijo}",
    )
    num_exacto = mo.ui.number(
        start=minimo,
        stop=maximo,
        step=paso_fino,
        value=val_actual,
        on_change=set_v,
        label=f"Valor exacto{sufijo}",
    )
    panel = mo.vstack(
        [
            mo.md(f"**Ajuste en vivo: {nombre}**"),
            sl_fino,
            num_exacto,
        ],
        gap=0.5,
    )
    return GrupoControlesSincronizados(
        grueso=sl_grueso,
        fino=sl_fino,
        exacto=num_exacto,
        panel_lateral=panel,
    )


# ==============================================================================
# 3. MÓDULO 3: ADOPCIÓN COMERCIAL ARGENTINA TRAZABLE (IRAM / DIN / MERCADO LOCAL)
# ==============================================================================
CATALOGOS_COMERCIALES_AR: dict[str, list[dict[str, Any]]] = {
    # Caños de conducción / estructurales IRAM 2502 / ASTM A53 Sch 40 (mercado argentino)
    "canos_acero_sch40": [
        {"designacion": 'Caño 3/4" Sch 40 (IRAM 2502)', "d_int_mm": 20.9, "d_ext_mm": 26.7, "esp_mm": 2.87},
        {"designacion": 'Caño 1" Sch 40 (IRAM 2502)', "d_int_mm": 26.6, "d_ext_mm": 33.4, "esp_mm": 3.38},
        {"designacion": 'Caño 1 1/4" Sch 40 (IRAM 2502)', "d_int_mm": 35.1, "d_ext_mm": 42.2, "esp_mm": 3.56},
        {"designacion": 'Caño 1 1/2" Sch 40 (IRAM 2502)', "d_int_mm": 40.9, "d_ext_mm": 48.3, "esp_mm": 3.68},
        {"designacion": 'Caño 2" Sch 40 (IRAM 2502)', "d_int_mm": 52.5, "d_ext_mm": 60.3, "esp_mm": 3.91},
        {"designacion": 'Caño 2 1/2" Sch 40 (IRAM 2502)', "d_int_mm": 62.7, "d_ext_mm": 73.0, "esp_mm": 5.16},
        {"designacion": 'Caño 3" Sch 40 (IRAM 2502)', "d_int_mm": 77.9, "d_ext_mm": 88.9, "esp_mm": 5.49},
    ],
    # Chapas de acero al carbono laminadas en caliente (LAC F-24) comerciales en Argentina
    "chapas_lac_f24": [
        {"designacion": "Chapa LAC Calibre 14 (2.00 mm)", "esp_mm": 2.00},
        {"designacion": "Chapa LAC Calibre 12 (2.50 mm)", "esp_mm": 2.50},
        {"designacion": 'Chapa LAC 1/8" (3.20 mm)', "esp_mm": 3.20},
        {"designacion": 'Chapa LAC 3/16" (4.75 mm)', "esp_mm": 4.75},
        {"designacion": 'Chapa LAC 1/4" (6.35 mm)', "esp_mm": 6.35},
        {"designacion": 'Chapa LAC 5/16" (7.94 mm)', "esp_mm": 7.94},
    ],
    # Espesores típicos de revestimiento refractario sílico-aluminoso (ladrillo / monolítico)
    "refractario_espesores": [
        {"designacion": "Monolítico apisonado liviano (50 mm)", "esp_mm": 50.0},
        {"designacion": "Ladrillo refractario de canto / 1/4 (64 mm)", "esp_mm": 64.0},
        {"designacion": "Monolítico refractario estándar (80 mm)", "esp_mm": 80.0},
        {"designacion": "Monolítico refractario reforzado (100 mm)", "esp_mm": 100.0},
        {"designacion": "Ladrillo refractario media soga (114 mm)", "esp_mm": 114.0},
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
    """Generador ligero de croquis técnicos paramétricos en SVG sin dependencias externas."""

    def __init__(self, ancho: int = 560, alto: int = 500, fondo: str = "#ffffff"):
        self.ancho = ancho
        self.alto = alto
        self.fondo = fondo
        self.elementos: list[str] = []

    def _defs(self) -> str:
        return """
        <defs>
          <pattern id="rayado_acero" width="8" height="8" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">
            <line x1="0" y1="0" x2="0" y2="8" stroke="#374151" stroke-width="1.2" />
          </pattern>
          <pattern id="trama_refractario" width="12" height="12" patternUnits="userSpaceOnUse">
            <rect width="12" height="12" fill="#fef3c7" />
            <path d="M 0 6 L 12 6 M 6 0 L 6 6" stroke="#d97706" stroke-width="0.9" opacity="0.65" />
            <circle cx="3" cy="9" r="0.8" fill="#b45309" opacity="0.6" />
            <circle cx="9" cy="3" r="0.8" fill="#b45309" opacity="0.6" />
          </pattern>
          <marker id="flecha_ini" markerWidth="8" markerHeight="6" refX="0" refY="3" orient="auto">
            <polygon points="8 0, 0 3, 8 6" fill="#1d4ed8" />
          </marker>
          <marker id="flecha_fin" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
            <polygon points="0 0, 8 3, 0 6" fill="#1d4ed8" />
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
        borde: str = "#111827",
        grosor: float = 1.5,
        tooltip: str = "",
        opacidad: float = 1.0,
    ) -> None:
        title = f"<title>{_html.escape(tooltip)}</title>" if tooltip else ""
        self.elementos.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'fill="{relleno}" stroke="{borde}" stroke-width="{grosor}" opacity="{opacidad}">{title}</rect>'
        )

    def linea_eje(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.elementos.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="#dc2626" stroke-width="1.1" stroke-dasharray="14,4,3,4" />'
        )

    def cota_horizontal(self, x1: float, x2: float, y_obj: float, y_cota: float, texto: str) -> None:
        self.elementos.append(
            f'<line x1="{x1:.1f}" y1="{y_obj:.1f}" x2="{x1:.1f}" y2="{y_cota:.1f}" stroke="#60a5fa" stroke-width="0.9" />'
            f'<line x1="{x2:.1f}" y1="{y_obj:.1f}" x2="{x2:.1f}" y2="{y_cota:.1f}" stroke="#60a5fa" stroke-width="0.9" />'
            f'<line x1="{x1:.1f}" y1="{y_cota:.1f}" x2="{x2:.1f}" y2="{y_cota:.1f}" '
            f'stroke="#1d4ed8" stroke-width="1.2" marker-start="url(#flecha_ini)" marker-end="url(#flecha_fin)" />'
            f'<text x="{(x1 + x2) / 2:.1f}" y="{y_cota - 5:.1f}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="11.5" font-weight="bold" fill="#1e3a8a">{texto}</text>'
        )

    def cota_vertical(self, x_obj: float, x_cota: float, y1: float, y2: float, texto: str) -> None:
        ym = (y1 + y2) / 2
        offset_txt = 14 if x_cota >= x_obj else -14
        self.elementos.append(
            f'<line x1="{x_obj:.1f}" y1="{y1:.1f}" x2="{x_cota:.1f}" y2="{y1:.1f}" stroke="#60a5fa" stroke-width="0.9" />'
            f'<line x1="{x_obj:.1f}" y1="{y2:.1f}" x2="{x_cota:.1f}" y2="{y2:.1f}" stroke="#60a5fa" stroke-width="0.9" />'
            f'<line x1="{x_cota:.1f}" y1="{y1:.1f}" x2="{x_cota:.1f}" y2="{y2:.1f}" '
            f'stroke="#1d4ed8" stroke-width="1.2" marker-start="url(#flecha_ini)" marker-end="url(#flecha_fin)" />'
            f'<text x="{x_cota + offset_txt:.1f}" y="{ym:.1f}" text-anchor="middle" '
            f'transform="rotate(-90 {x_cota + offset_txt:.1f} {ym:.1f})" '
            f'font-family="sans-serif" font-size="11.5" font-weight="bold" fill="#1e3a8a">{texto}</text>'
        )

    def texto(
        self,
        x: float,
        y: float,
        txt: str,
        size: float = 11.5,
        color: str = "#111827",
        anchor: str = "middle",
        bold: bool = False,
    ) -> None:
        fw = "bold" if bold else "normal"
        self.elementos.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
            f'font-family="sans-serif" font-size="{size}" font-weight="{fw}" fill="{color}">{_html.escape(txt)}</text>'
        )

    def to_svg(self) -> str:
        cuerpo = "\n  ".join(self.elementos)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.ancho} {self.alto}" '
            f'width="100%" style="max-width:{self.ancho}px; border:1px solid #e5e7eb; border-radius:8px; background:{self.fondo};">\n'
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
) -> LienzoSVG:
    """Dibuja un corte longitudinal paramétrico acotado del cubilote en tiempo real."""
    svg = LienzoSVG(ancho=540, alto=490)
    d_ext_mm = d_int_mm + 2.0 * (esp_refr_mm + esp_chapa_mm)
    h_total_mm = h_crisol_mm + h_util_mm

    # Escala automática para encajar siempre prolijo en el área de dibujo
    escala = min(230.0 / max(d_ext_mm, 1.0), 330.0 / max(h_total_mm, 1.0))
    cx = 250.0
    y_base = 415.0
    y_tope = y_base - h_total_mm * escala

    w_int = d_int_mm * escala
    w_refr = esp_refr_mm * escala
    w_chapa = max(esp_chapa_mm * escala, 3.0)  # espesor visual mínimo legible
    w_ext = w_int + 2 * (w_refr + w_chapa)

    x_int_izq = cx - w_int / 2
    x_int_der = cx + w_int / 2
    x_refr_izq = x_int_izq - w_refr
    x_chapa_izq = x_refr_izq - w_chapa
    x_chapa_der = x_int_der + w_refr + w_chapa

    svg.texto(270, 24, "Corte Esquemático Paramétrico — Horno de Cubilote", size=13, bold=True)

    # Zonas térmicas internas (colores didácticos suaves)
    y_toberas = y_base - h_crisol_mm * escala
    h_comb = min(0.28 * h_util_mm * escala, y_toberas - y_tope)
    svg.rect(x_int_izq, y_toberas, w_int, h_crisol_mm * escala, relleno="#fee2e2", borde="none", tooltip="Crisol (metal líquido + escoria)")
    svg.rect(x_int_izq, y_toberas - h_comb, w_int, h_comb, relleno="#ffedd5", borde="none", tooltip="Zona de combustión / fusión")
    svg.rect(x_int_izq, y_tope, w_int, (y_toberas - h_comb) - y_tope, relleno="#f3f4f6", borde="none", tooltip="Zona de precalentamiento y carga")

    # Paredes de refractario (izquierda, derecha y solera inferior)
    svg.rect(x_refr_izq, y_tope, w_refr, h_total_mm * escala, relleno="url(#trama_refractario)", tooltip=f"Refractario e={esp_refr_mm:.0f} mm")
    svg.rect(x_int_der, y_tope, w_refr, h_total_mm * escala, relleno="url(#trama_refractario)", tooltip=f"Refractario e={esp_refr_mm:.0f} mm")
    svg.rect(x_refr_izq, y_base, w_int + 2 * w_refr, 16, relleno="url(#trama_refractario)", tooltip="Solera refractaria")

    # Virola exterior de chapa de acero
    svg.rect(x_chapa_izq, y_tope, w_chapa, h_total_mm * escala + 16, relleno="url(#rayado_acero)", tooltip=f"Virola chapa e={esp_chapa_mm:.2f} mm")
    svg.rect(x_int_der + w_refr, y_tope, w_chapa, h_total_mm * escala + 16, relleno="url(#rayado_acero)", tooltip=f"Virola chapa e={esp_chapa_mm:.2f} mm")

    # Pasos de toberas a izquierda y derecha
    h_tob_px = max(d_tobera_mm * escala, 6.0)
    y_tob_sup = y_toberas - h_tob_px / 2
    svg.rect(x_chapa_izq - 14, y_tob_sup, w_chapa + w_refr + 14, h_tob_px, relleno="#dbeafe", borde="#1d4ed8", grosor=1.3, tooltip=f"Toberas: {n_toberas} x Ø{d_tobera_mm:.1f} mm")
    svg.rect(x_int_der, y_tob_sup, w_refr + w_chapa + 14, h_tob_px, relleno="#dbeafe", borde="#1d4ed8", grosor=1.3, tooltip=f"Toberas: {n_toberas} x Ø{d_tobera_mm:.1f} mm")

    # Eje de simetría (IRAM 4502 raya-punto)
    svg.linea_eje(cx, y_tope - 18, cx, y_base + 28)

    # Etiquetas de zonas
    svg.texto(cx, (y_tope + y_toberas - h_comb) / 2 + 4, "Carga / Precalentamiento", size=10, color="#4b5563")
    svg.texto(cx, y_toberas - h_comb / 2 + 4, "Zona Fusión", size=10, color="#9a3412", bold=True)
    svg.texto(cx, (y_toberas + y_base) / 2 + 4, "Crisol", size=10, color="#991b1b", bold=True)

    # Cotas dinámicas estilo IRAM
    svg.cota_horizontal(x_int_izq, x_int_der, y_tope, y_tope - 18, f"Ø int = {d_int_mm:.0f} mm")
    svg.cota_horizontal(x_chapa_izq, x_chapa_der, y_base + 16, y_base + 48, f"Ø ext = {d_ext_mm:.1f} mm")
    svg.cota_vertical(x_chapa_der + 14, x_chapa_der + 52, y_tope, y_toberas, f"H útil = {h_util_mm:.0f} mm")
    svg.cota_vertical(x_chapa_izq - 14, x_chapa_izq - 46, y_toberas, y_base, f"h crisol = {h_crisol_mm:.0f} mm")

    svg.texto(
        270,
        482,
        f"Toberas: {n_toberas} × Ø{d_tobera_mm:.1f} mm | Refractario: {esp_refr_mm:.0f} mm | Chapa: {esp_chapa_mm:.2f} mm",
        size=10.5,
        color="#374151",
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
                teo = f"{p.valor_teorico:.2f} {p.unidad}" if p.valor_teorico is not None else "—"
                filas_resumen.append(
                    f"| `{p.alias}` | {teo} | **{p.valor_adoptado:.2f} {p.unidad}** | {dest} | `{p.ref_wiki}` |"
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

    url_github_blob = f"https://github.com/{slug_repo}/blob/{rama}/{ruta_rel}"
    url_github_pages = f"https://{user_gh}.github.io/{repo_gh}/{nombre_proy}/{ruta_abs.name}"
    return {
        "repo": slug_repo,
        "rama": rama,
        "ruta_rel": ruta_rel,
        "url_github": url_github_blob,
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
    interactivo_wasm: bool = True,
    valores_vivos: dict[str, Any] | None = None,
) -> Path:
    """Exporta la memoria Marimo a .html inyectando los parámetros ajustados en vivo.

    - Si `valores_vivos` se provee y el notebook contiene el bloque `# INICIO_VALORES_VIVOS`
      .. `# FIN_VALORES_VIVOS`, el HTML generado arranca con esos valores exactos.
    - En modo `interactivo_wasm=True`, incrusta `mc_helpers` dentro del notebook temporal
      para que el archivo `.html` WebAssembly sea 100% autónomo en cualquier navegador/celular.
    """
    rutas = resolver_rutas_proyecto(archivo_py)
    dir_out = rutas["export_html"]
    dir_out.mkdir(parents=True, exist_ok=True)
    stem = rutas["memoria"].stem

    codigo_orig = rutas["memoria"].read_text(encoding="utf-8")
    codigo_mod = codigo_orig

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
    finally:
        if tmp_py.exists():
            tmp_py.unlink()

    return salida


def tarjeta_qr_y_enlaces(
    mo: Any,
    ruta_archivo: str | Path,
    interactivo_wasm: bool = True,
    incluir_descarga_directa: bool = True,
) -> Any:
    """Renderiza al pie dos QRs (Abrir HTML en Vivo + Ver en Repo GitHub) y botones de copiado."""
    ruta_p = Path(ruta_archivo)
    info = detectar_enlaces_github(ruta_p)
    qr_vivo_svg = generar_qr_svg(info["url_interactivo"], escala=3)
    qr_gh_svg = generar_qr_svg(info["url_github"], escala=3)

    url_gh_esc = _html.escape(info["url_github"], quote=True)
    url_vivo_esc = _html.escape(info["url_interactivo"], quote=True)
    ruta_rel_esc = _html.escape(info["ruta_rel"])
    repo_esc = _html.escape(info["repo"])
    rama_esc = _html.escape(info["rama"])

    est = info.get("estado_remoto", "desconocido")
    if est == "actualizado":
        badge_sync = (
            '<span style="background:#dcfce7; color:#166534; font-size:11px; font-weight:700; '
            'padding:2px 8px; border-radius:999px;">✓ Sincronizado en GitHub (QR activo)</span>'
        )
    elif est in ("no_subido", "desactualizado"):
        txt_b = "⚠ Pendiente de subir a GitHub (daría 404)" if est == "no_subido" else "⚠ Cambios locales sin subir a GitHub"
        badge_sync = (
            f'<span style="background:#fef3c7; color:#92400e; font-size:11px; font-weight:700; '
            f'padding:2px 8px; border-radius:999px;">{txt_b}</span>'
        )
    else:
        badge_sync = ""

    boton_descarga_html = ""
    if incluir_descarga_directa and ruta_p.exists() and ruta_p.stat().st_size < 12 * 1024 * 1024:
        b64_html = _b64.b64encode(ruta_p.read_bytes()).decode("ascii")
        nombre_dl = _html.escape(ruta_p.name, quote=True)
        tam_kb = ruta_p.stat().st_size / 1024.0
        boton_descarga_html = (
            f'<a download="{nombre_dl}" href="data:text/html;base64,{b64_html}" '
            f'style="display:inline-block; padding:7px 13px; background:#0f172a; color:#ffffff; '
            f'text-decoration:none; border-radius:6px; font-size:12.5px; font-weight:600;">'
            f'⬇ Descargar .html ({tam_kb:.0f} KB)</a>'
        )

    etiqueta_modo = (
        "HTML Interactivo (sliders vivos)"
        if interactivo_wasm
        else "HTML Estático (resultados fijos)"
    )

    js_copy_vivo = (
        f"navigator.clipboard.writeText('{url_vivo_esc}'); "
        "this.innerText='✓ Enlace copiado'; setTimeout(()=>this.innerText='Copiar enlace HTML en vivo', 1800);"
    )
    js_copy_gh = (
        f"navigator.clipboard.writeText('{url_gh_esc}'); "
        "this.innerText='✓ Enlace copiado'; setTimeout(()=>this.innerText='Copiar enlace Repo GitHub', 1800);"
    )

    html_card = f"""
    <div style="display:flex; flex-wrap:wrap; gap:18px; align-items:center; padding:18px 20px;
                border:1px solid #cbd5e1; border-radius:12px; background:linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
                font-family:system-ui,-apple-system,sans-serif; margin-top:10px;">
      <div style="display:flex; gap:12px; flex:0 0 auto; flex-wrap:wrap;">
        <div style="text-align:center; background:#ffffff; padding:9px; border-radius:10px;
                    border:2px solid #10b981; box-shadow:0 1px 3px rgba(0,0,0,0.06);">
          {qr_vivo_svg}
          <div style="font-size:10.5px; color:#047857; font-weight:700; margin-top:4px;">Abrir HTML en Vivo</div>
        </div>
        <div style="text-align:center; background:#ffffff; padding:9px; border-radius:10px;
                    border:1px solid #cbd5e1; box-shadow:0 1px 3px rgba(0,0,0,0.06);">
          {qr_gh_svg}
          <div style="font-size:10.5px; color:#1d4ed8; font-weight:700; margin-top:4px;">Ver en Repo GitHub</div>
        </div>
      </div>

      <div style="flex:1 1 300px; min-width:250px;">
        <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px; flex-wrap:wrap;">
          <span style="background:#dbeafe; color:#1e40af; font-size:11px; font-weight:700; padding:2px 8px; border-radius:999px;">
            {repo_esc} @ {rama_esc}
          </span>
          <span style="background:#e0e7ff; color:#3730a3; font-size:11px; font-weight:600; padding:2px 8px; border-radius:999px;">
            {etiqueta_modo}
          </span>
          {badge_sync}
        </div>

        <div style="font-size:12.5px; color:#0f172a; font-weight:600; margin-bottom:8px; word-break:break-all;">
          <code style="background:#e2e8f0; padding:2px 6px; border-radius:4px;">{ruta_rel_esc}</code>
        </div>

        <div style="margin-bottom:7px; font-size:12px;">
          <strong style="color:#047857;">1. Abrir HTML renderizado con parámetros en vivo (QR verde):</strong><br/>
          <a href="{url_vivo_esc}" target="_blank" rel="noopener" style="color:#059669; word-break:break-all;">{url_vivo_esc}</a>
        </div>

        <div style="margin-bottom:11px; font-size:12px;">
          <strong style="color:#1d4ed8;">2. Ver archivo en el repositorio de GitHub (QR azul):</strong><br/>
          <a href="{url_gh_esc}" target="_blank" rel="noopener" style="color:#2563eb; word-break:break-all;">{url_gh_esc}</a>
        </div>

        <div style="display:flex; flex-wrap:wrap; gap:8px; align-items:center;">
          <button onclick="{js_copy_vivo}"
                  style="cursor:pointer; padding:7px 12px; background:#059669; color:#ffffff; border:none;
                         border-radius:6px; font-size:12.5px; font-weight:600;">
            Copiar enlace HTML en vivo
          </button>
          <button onclick="{js_copy_gh}"
                  style="cursor:pointer; padding:7px 12px; background:#2563eb; color:#ffffff; border:none;
                         border-radius:6px; font-size:12.5px; font-weight:600;">
            Copiar enlace Repo GitHub
          </button>
          {boton_descarga_html}
        </div>
      </div>
    </div>
    """
    return mo.Html(html_card)
