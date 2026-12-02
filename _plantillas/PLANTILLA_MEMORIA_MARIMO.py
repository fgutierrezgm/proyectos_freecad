# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "marimo>=0.13.0",
#     "pint>=0.23",
#     "matplotlib>=3.8",
#     "numpy>=1.26",
#     "sympy>=1.12",
#     "segno>=1.6",
# ]
# ///

"""Plantilla estándar de Memoria de Cálculo Reactiva en Marimo.

Copiar a `proyectos/<proyecto>/calculos/XX_<tema>.py` y completar las secciones marcadas.
Incluye de fábrica:
  - Resolución híbrida de `_herramientas/mc_helpers.py` (local primero, raíz como respaldo)
  - Conmutador superior Modo Claro / Modo Oscuro (Océano Oscuro) sin transparencias rotas
  - Bloque `# INICIO_VALORES_VIVOS` para congelar parámetros al exportar HTML
  - Ecuaciones Mathcad + semáforos con citas `[[wikilink]]` a Obsidian
  - Adopción comercial argentina trazable + Puente en 2 pasos hacia FreeCAD
  - Exportación HTML (primero ligero, segundo WASM vertical móvil) + GitHub Pages + 2 QR simétricos
"""

import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium", app_title="MC-XX: Título de la Memoria")


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    import pint

    _dir_proy = Path(__file__).resolve().parent.parent
    _dir_herr = _dir_proy / "_herramientas"
    if not _dir_herr.is_dir():
        _dir_herr = _dir_proy.parent.parent / "_herramientas"
    if str(_dir_herr) not in sys.path:
        sys.path.insert(0, str(_dir_herr))

    import mc_helpers as mch

    ureg = pint.UnitRegistry()
    Q_ = ureg.Quantity
    return Path, Q_, mch, mo, np, plt, sys


@app.cell
def _(mch, mo):
    # INICIO_VALORES_VIVOS
    VALORES_INICIALES = {
        "modo_oscuro": True,
        "param_principal": 100.0,
    }
    # FIN_VALORES_VIVOS

    sw_tema = mch.selector_tema(mo, oscuro_por_defecto=bool(VALORES_INICIALES.get("modo_oscuro", True)))
    get_p1, set_p1 = mch.crear_estado_param(mo, VALORES_INICIALES["param_principal"])
    return VALORES_INICIALES, get_p1, set_p1, sw_tema


@app.cell
def _(get_p1, mch, mo, set_p1, sw_tema):
    # Portada + interruptor Claro/Oscuro + controles maestros
    ctrl_p1 = mch.controles_sincronizados(
        mo, get_p1, set_p1, "Parámetro principal", 10, 500, paso_grueso=10, paso_fino=1, unidad="mm"
    )
    mo.vstack(
        [
            mo.hstack([mo.md("# MC-XX: Título de la Memoria de Cálculo"), sw_tema], justify="space-between", align="center"),
            ctrl_p1.grueso,
        ]
    )
    return


@app.cell
def _(Q_, get_p1, mch, mo, plt, sw_tema):
    # Aplicar tema activo (CSS + Matplotlib) y ejecutar cálculos con unidades pint
    es_oscuro = bool(sw_tema.value)
    tema_css, nombre_tema, paleta = mch.aplicar_tema(mo, oscuro=es_oscuro, plt=plt)

    x_mm = Q_(get_p1(), "mm")
    area_cm2 = (x_mm**2).to("cm**2")
    tema_css
    return area_cm2, es_oscuro, nombre_tema, paleta, x_mm


@app.cell
def _(area_cm2, mch, mo, x_mm):
    # Bloques estilo Mathcad + Semáforo de verificación
    eq = mch.ecuacion_mathcad(
        mo,
        titulo="1. Ecuación de ejemplo",
        simbolo_lhs="A",
        expr_simbolica=r"x^2",
        expr_sustitucion=rf"({x_mm.magnitude:.1f}\text{{ mm}})^2",
        resultado=area_cm2,
        unidad_salida="cm**2",
        ref_wiki="slug-nota-atomica",
    )
    sem = mch.semaforo_verificacion(
        mo,
        parametro="Área calculada",
        valor=area_cm2,
        minimo=10.0,
        maximo=2000.0,
        unidad="cm²",
        ref_wiki="slug-nota-atomica",
    )
    mo.vstack([eq, sem])
    return


@app.cell
def _(Path, mch, mo, x_mm):
    # Registro trazable para FreeCAD (Paso 1) y Obsidian
    reg = mch.RegistroMemoria(
        nombre_memoria="MC_XX_Tema",
        titulo="MC-XX: Título de la Memoria de Cálculo",
        archivo_py=__file__,
        proyecto=Path(__file__).resolve().parent.parent.name if "__file__" in globals() else "proyecto",
    )
    reg.registrar(
        alias="param_principal",
        valor_adoptado=x_mm,
        unidad="mm",
        descripcion="Parámetro principal calculado",
        ref_wiki="slug-nota-atomica",
    )

    btn_sync = mo.ui.run_button(label="1) Guardar JSON (Paso 1 CAD) + Nota Espejo Obsidian", kind="success")
    dd_html = mo.ui.dropdown(
        options={
            "HTML ligero (instantánea estática rápida, ideal para compartir)": False,
            "HTML interactivo con sliders en vivo (WebAssembly en 1 archivo)": True,
        },
        value="HTML ligero (instantánea estática rápida, ideal para compartir)",
        label="Formato para compartir",
    )
    btn_html = mo.ui.run_button(label="2) Generar HTML (con parámetros actuales) + Actualizar QR", kind="info")
    chk_push = mo.ui.checkbox(value=True, label="Subir automáticamente a GitHub (git push) para activar los QR")

    mo.vstack([mo.md(reg.tabla_diferencias_markdown()), btn_sync, mo.hstack([dd_html, btn_html], align="end"), chk_push])
    return btn_html, btn_sync, chk_push, dd_html, reg


@app.cell
def _(Path, btn_html, btn_sync, chk_push, dd_html, es_oscuro, get_p1, mch, mo, nombre_tema, reg, sys):
    es_wasm = sys.platform == "emscripten"
    modo_wasm = bool(dd_html.value)
    valores_vivos = {"modo_oscuro": es_oscuro, "param_principal": float(get_p1())}

    stem = Path(__file__).stem if "__file__" in globals() else "memoria"
    nombre_html = f"{stem}_interactivo_wasm.html" if modo_wasm else f"{stem}_estado.html"
    ruta_html = (
        Path(f"/proyectos/{reg.proyecto}/calculos/compartir_html") / nombre_html
        if es_wasm
        else reg.rutas["export_html"] / nombre_html
    )

    bloques = [mo.md("## Compartir Memoria de Cálculo (QR GitHub Pages + Repositorio)")]
    if btn_sync.value and not es_wasm:
        reg.guardar_json_y_obsidian()
        bloques.append(mo.callout(mo.md("JSON puente y Nota Espejo de Obsidian actualizados."), kind="success"))
    if btn_html.value and not es_wasm:
        ruta_html = mch.exportar_html_compartible(__file__, interactivo_wasm=modo_wasm, valores_vivos=valores_vivos, oscuro=es_oscuro)
        if chk_push.value:
            mch.publicar_archivo_en_github(ruta_html)
    bloques.append(mch.tarjeta_qr_y_enlaces(mo, ruta_html, interactivo_wasm=modo_wasm, incluir_descarga_directa=(not es_wasm), tema=nombre_tema))
    mo.vstack(bloques)
    return


if __name__ == "__main__":
    app.run()
