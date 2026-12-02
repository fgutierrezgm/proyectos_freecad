import marimo

__generated_with = "0.26.0"
app = marimo.App(width="medium")


@app.cell
def _():
    import json
    from pathlib import Path

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    import pint

    ureg = pint.UnitRegistry()
    Q_ = ureg.Quantity
    return Path, Q_, json, mo, np, plt


@app.cell
def _(mo):
    mo.md(r"""
    # Tutorial Interactivo de Marimo — Predimensionamiento de Cubilote Didáctico

    Este archivo (`.py`) es una **memoria de cálculo reactiva** estilo Mathcad hecha en **Marimo**.
    Cada vez que movés un control (*slider*) abajo, **todas las ecuaciones, unidades y gráficos se recalculan automáticamente**.

    ### Conceptos clave que vas a ver acá
    1. **Celdas reactivas (DAG):** no importa el orden visual de las celdas; Marimo detecta qué variable depende de cuál y actualiza solo lo necesario.
    2. **Controles interactivos (`mo.ui`):** sliders y campos numéricos para variar datos de entrada.
    3. **Unidades físicas (`pint`):** verifica dimensiones automáticamente (`mm`, `cm^2`, `m/s`, `m^3/min`).
    4. **Fórmulas tipo Mathcad (`mo.md` + LaTeX):** muestra ecuación simbólica, sustitución y resultado.
    5. **Exportación a Markdown (Obsidian) y JSON (FreeCAD):** botón al final para guardar los resultados.
    """)


@app.cell
def _(mo):
    mo.md("""
    ## 1. Parámetros de entrada (mové los controles)
    """)


@app.cell
def _(mo):
    sl_diametro = mo.ui.slider(
        start=150, stop=450, step=10, value=250, label="Diámetro interno del crisol $D_{int}$ [mm]"
    )
    sl_rel_toberas = mo.ui.slider(
        start=0.10, stop=0.30, step=0.01, value=0.20, label="Relación de área de toberas ($A_{tob}/A_{horno}$)"
    )
    sl_n_toberas = mo.ui.slider(
        start=2, stop=8, step=1, value=4, label="Cantidad de toberas $n$"
    )
    sl_caudal_esp = mo.ui.slider(
        start=60, stop=150, step=5, value=100, label="Caudal específico de aire [$m^3/(min \cdot m^2)$]"
    )

    mo.vstack([sl_diametro, sl_rel_toberas, sl_n_toberas, sl_caudal_esp])
    return sl_caudal_esp, sl_diametro, sl_n_toberas, sl_rel_toberas


@app.cell
def _(Q_, np, sl_caudal_esp, sl_diametro, sl_n_toberas, sl_rel_toberas):
    # Asignación con unidades físicas reales (pint)
    D_int = Q_(sl_diametro.value, "mm")
    rel_tob = sl_rel_toberas.value
    n_tob = sl_n_toberas.value
    q_esp = Q_(sl_caudal_esp.value, "m**3 / (min * m**2)")

    # Cálculos geométricos y aerodinámicos
    A_horno = (np.pi * (D_int / 2) ** 2).to("cm**2")
    A_tob_total = (rel_tob * A_horno).to("cm**2")
    A_tob_ind = (A_tob_total / n_tob).to("cm**2")
    d_tob = (2 * np.sqrt(A_tob_ind / np.pi)).to("mm")

    # Caudal de aire y velocidad de salida en toberas
    Q_aire = (q_esp * A_horno.to("m**2")).to("m**3 / min")
    v_tob = (Q_aire / A_tob_total.to("m**2")).to("m / s")

    # Relación altura útil estimada (típica 4 a 6 diámetros en cubilotes pequeños)
    H_util_min = (4.0 * D_int).to("mm")
    H_util_max = (6.0 * D_int).to("mm")
    return (
        A_horno,
        A_tob_ind,
        A_tob_total,
        D_int,
        H_util_max,
        H_util_min,
        Q_aire,
        d_tob,
        n_tob,
        q_esp,
        rel_tob,
        v_tob,
    )


@app.cell
def _(
    A_horno,
    A_tob_ind,
    A_tob_total,
    D_int,
    H_util_max,
    H_util_min,
    Q_aire,
    d_tob,
    mo,
    n_tob,
    q_esp,
    rel_tob,
    v_tob,
):
    mo.md(
        rf"""
        ## 2. Memoria de cálculo (estilo Mathcad)

        ### Sección transversal del horno
        $$A_{{horno}} = \frac{{\pi \cdot D_{{int}}^2}}{{4}} = \frac{{\pi \cdot ({D_int.magnitude:.0f}\text{{ mm}})^2}}{{4}} = \mathbf{{{A_horno.magnitude:.1f}\text{{ cm}}^2}}$$

        ### Dimensionamiento de toberas
        $$A_{{tob,total}} = r_{{tob}} \cdot A_{{horno}} = {rel_tob:.2f} \cdot {A_horno.magnitude:.1f}\text{{ cm}}^2 = \mathbf{{{A_tob_total.magnitude:.1f}\text{{ cm}}^2}}$$

        $$d_{{tobera}} = \sqrt{{\frac{{4 \cdot A_{{tob,total}}}}{{\pi \cdot n}}}} = \sqrt{{\frac{{4 \cdot {A_tob_total.magnitude:.1f}\text{{ cm}}^2}}{{\pi \cdot {n_tob}}}}} = \mathbf{{{d_tob.magnitude:.1f}\text{{ mm}}}} \quad (A_{{ind}} = {A_tob_ind.magnitude:.1f}\text{{ cm}}^2)$$

        ### Caudal de soplado y velocidad en toberas
        $$Q_{{aire}} = q_{{esp}} \cdot A_{{horno}} = {q_esp.magnitude:.0f} \cdot {A_horno.to('m**2').magnitude:.4f}\text{{ m}}^2 = \mathbf{{{Q_aire.magnitude:.2f}\text{{ m}}^3/\text{{min}}}}$$

        $$v_{{tobera}} = \frac{{Q_{{aire}}}}{{A_{{tob,total}}}} = \mathbf{{{v_tob.magnitude:.1f}\text{{ m/s}}}}$$

        ### Altura útil orientativa ($4\,D$ a $6\,D$)
        $$H_{{util}} \in [\mathbf{{{H_util_min.magnitude:.0f}\text{{ mm}}}},\ \mathbf{{{H_util_max.magnitude:.0f}\text{{ mm}}}}]$$
        """
    )


@app.cell
def _(D_int, d_tob, n_tob, np, plt, rel_tob):
    # Gráfico paramétrico reactivo: diámetro de tobera vs diámetro del horno
    D_rango = np.linspace(150, 450, 100)
    A_rango = np.pi * (D_rango / 2) ** 2
    d_tob_rango = 2 * np.sqrt((rel_tob * A_rango / n_tob) / np.pi)

    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.plot(D_rango, d_tob_rango, label=f"n = {n_tob} toberas, relación = {rel_tob:.2f}", linewidth=2)
    ax.scatter([D_int.magnitude], [d_tob.magnitude], color="crimson", zorder=5, s=60, label="Diseño actual")
    ax.annotate(
        f"({D_int.magnitude:.0f} mm, Ø{d_tob.magnitude:.1f} mm)",
        xy=(D_int.magnitude, d_tob.magnitude),
        xytext=(10, -18),
        textcoords="offset points",
        color="crimson",
        fontweight="bold",
    )
    ax.set_xlabel("Diámetro interno del cubilote $D_{int}$ [mm]")
    ax.set_ylabel("Diámetro de cada tobera $d_{tob}$ [mm]")
    ax.set_title("Sensibilidad del diámetro de toberas")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    plt.tight_layout()
    fig


@app.cell
def _(mo):
    btn_exportar = mo.ui.run_button(label="Exportar resultados a JSON (FreeCAD) y resumen .md")
    btn_exportar
    return (btn_exportar,)


@app.cell
def _(
    A_horno,
    A_tob_total,
    D_int,
    Path,
    Q_aire,
    btn_exportar,
    d_tob,
    json,
    mo,
    n_tob,
    rel_tob,
    v_tob,
):
    if btn_exportar.value:
        carpeta = Path(__file__).parent
        datos = {
            "D_int_mm": round(float(D_int.magnitude), 2),
            "n_toberas": int(n_tob),
            "rel_area_toberas": round(float(rel_tob), 3),
            "d_tobera_mm": round(float(d_tob.magnitude), 2),
            "A_horno_cm2": round(float(A_horno.magnitude), 2),
            "A_tob_total_cm2": round(float(A_tob_total.magnitude), 2),
            "Q_aire_m3_min": round(float(Q_aire.magnitude), 3),
            "v_tobera_m_s": round(float(v_tob.magnitude), 2),
        }
        ruta_json = carpeta / "parametros_calculados_demo.json"
        ruta_json.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
        mensaje = mo.md(f"**Exportado correctamente** a `{ruta_json.name}`:\n```json\n{json.dumps(datos, indent=2)}\n```")
    else:
        mensaje = mo.md("_Hacé clic en el botón de arriba cuando quieras volcar los resultados a JSON._")
    mensaje


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    """)


if __name__ == "__main__":
    app.run()
