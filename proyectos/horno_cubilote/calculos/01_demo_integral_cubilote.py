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

import marimo

__generated_with = "0.26.0"
app = marimo.App(
    width="medium",
    app_title="Demo Integral Cubilote — Marimo + Obsidian + FreeCAD",
    layout_file="layouts/01_demo_integral_cubilote.slides.json",
)


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo
    import matplotlib.pyplot as plt
    import numpy as np
    import pint

    # Resolución híbrida: usa _herramientas local del proyecto si existe, o la raíz del repositorio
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
        "tema": "oceano_oscuro",
        "d_int": 290.0,
        "r_tob": 0.20,
        "q_esp": 146.0,
        "esbeltez": 5.0,
        "n_toberas": 4,
        "h_crisol": 280,
        "e_arena": 15,
        "refractario": "Ladrillo refractario de canto / 1/4 (64 mm)",
        "chapa": 'Chapa LAC 1/8" (3.20 mm)',
        "modo_cano": "Automático (caño Sch 40 más cercano)",
        "p_variador_hp": 2.0,
        "dp_soplado_mmca": 400.0,
        "d_salida_ventilador": 80.0,
        "angulo_toberas": 5.0,
        "overrides": {},
    }
    # FIN_VALORES_VIVOS

    # Snapshot de valores actualmente guardados en el ensamblaje de FreeCAD (parametros_calculados.json)
    _fc_json = mch.cargar_valores_freecad(__file__)
    VALORES_FREECAD = {
        "d_int_crisol": float(_fc_json.get("d_int_crisol", VALORES_INICIALES["d_int"])),
        "r_tob_objetivo": float(_fc_json.get("r_tob_objetivo", VALORES_INICIALES["r_tob"])),
        "q_esp_aire": float(_fc_json.get("q_esp_aire", VALORES_INICIALES["q_esp"])),
        "esbeltez_cuba": float(_fc_json.get("esbeltez_cuba", VALORES_INICIALES["esbeltez"])),
        "n_toberas": float(_fc_json.get("n_toberas", VALORES_INICIALES["n_toberas"])),
        "h_crisol": float(_fc_json.get("h_crisol", VALORES_INICIALES["h_crisol"])),
        "esp_arena_dilatacion": float(_fc_json.get("esp_arena_dilatacion", VALORES_INICIALES["e_arena"])),
        "p_variador_hp": float(_fc_json.get("p_variador_hp", VALORES_INICIALES["p_variador_hp"])),
        "dp_soplado_mmca": float(_fc_json.get("dp_soplado_mmca", VALORES_INICIALES["dp_soplado_mmca"])),
        "d_salida_ventilador": float(_fc_json.get("d_salida_ventilador", VALORES_INICIALES["d_salida_ventilador"])),
        "angulo_toberas": float(_fc_json.get("angulo_toberas", VALORES_INICIALES["angulo_toberas"])),
        "esp_refractario": float(_fc_json.get("esp_refractario", 64.0)),
        "esp_chapa_virola": float(_fc_json.get("esp_chapa_virola", 3.2)),
    }

    sw_tema = mch.selector_tema(mo, tema_por_defecto=str(VALORES_INICIALES.get("tema", "oceano_oscuro")))

    # Diccionario central de ediciones manuales desde el resumen final de parámetros (Módulo 5)
    get_overrides, set_overrides = mo.state(dict(VALORES_INICIALES.get("overrides", {})))
    get_exp_subgrupos, set_exp_subgrupos = mo.state(False)

    def _limpiar_override(*claves):
        cur = dict(get_overrides() or {})
        cambio = False
        for c in claves:
            if c in cur:
                cur.pop(c, None)
                cambio = True
        if cambio:
            set_overrides(cur)

    # Estados reactivos compartidos (sincronizan Slide 1, slides de gráficos y tabla editable final)
    get_d_int, _set_d_int_raw = mch.crear_estado_param(mo, VALORES_INICIALES["d_int"])
    get_r_tob, _set_r_tob_raw = mch.crear_estado_param(mo, VALORES_INICIALES["r_tob"])
    get_q_esp, _set_q_esp_raw = mch.crear_estado_param(mo, VALORES_INICIALES["q_esp"])
    get_esbeltez, _set_esbeltez_raw = mch.crear_estado_param(mo, VALORES_INICIALES["esbeltez"])
    get_n_tob, _set_n_tob_raw = mch.crear_estado_param(mo, float(VALORES_INICIALES["n_toberas"]))
    get_h_crisol, _set_h_crisol_raw = mch.crear_estado_param(mo, float(VALORES_INICIALES["h_crisol"]))
    get_e_arena, _set_e_arena_raw = mch.crear_estado_param(mo, float(VALORES_INICIALES.get("e_arena", 15)))
    get_p_var, _set_p_var_raw = mch.crear_estado_param(mo, float(VALORES_INICIALES.get("p_variador_hp", 2.0)))
    get_dp_sop, _set_dp_sop_raw = mch.crear_estado_param(mo, float(VALORES_INICIALES.get("dp_soplado_mmca", 400.0)))
    get_d_sal_vent, _set_d_sal_vent_raw = mch.crear_estado_param(mo, float(VALORES_INICIALES.get("d_salida_ventilador", 80.0)))
    get_ang_tob, _set_ang_tob_raw = mch.crear_estado_param(mo, float(VALORES_INICIALES.get("angulo_toberas", 5.0)))

    def set_d_int(v):
        if v is not None and float(v) >= 50.0:
            _set_d_int_raw(float(v))

    def set_r_tob(v):
        if v is not None and 0.02 <= float(v) <= 0.80:
            _set_r_tob_raw(float(v))

    def set_q_esp(v):
        if v is not None and float(v) >= 10.0:
            _set_q_esp_raw(float(v))

    def set_esbeltez(v):
        if v is not None and float(v) >= 1.0:
            _limpiar_override("h_util_cuba")
            _set_esbeltez_raw(float(v))

    def set_n_tob(v):
        if v is not None and int(round(float(v))) >= 1:
            _set_n_tob_raw(float(int(round(float(v)))))

    def set_h_crisol(v):
        if v is not None and float(v) >= 50.0:
            _set_h_crisol_raw(float(v))

    def set_e_arena(v):
        if v is not None and float(v) >= 0.0:
            _set_e_arena_raw(float(v))

    def set_p_var(v):
        if v is not None and float(v) > 0.0:
            _set_p_var_raw(float(v))

    def set_dp_sop(v):
        if v is not None and float(v) >= 50.0:
            _set_dp_sop_raw(float(v))

    def set_d_sal_vent(v):
        if v is not None and float(v) >= 10.0:
            _set_d_sal_vent_raw(float(v))

    def set_ang_tob(v):
        if v is not None:
            _set_ang_tob_raw(max(0.0, min(45.0, float(v))))

    # Estados de selectores comerciales (evitan reinicio de dropdowns al re-ejecutarse Slide 1)
    _map_refr = {it["designacion"]: float(it["esp_mm"]) for it in mch.CATALOGOS_COMERCIALES_AR["refractario_espesores"]}
    _map_chapa = {it["designacion"]: float(it["esp_mm"]) for it in mch.CATALOGOS_COMERCIALES_AR["chapas_lac_f24"]}
    _map_cano = {"Automático (caño Sch 40 más cercano)": -1} | {
        it["designacion"]: idx for idx, it in enumerate(mch.CATALOGOS_COMERCIALES_AR["canos_acero_sch40"])
    }
    get_refr_key, set_refr_key = mo.state(str(VALORES_INICIALES["refractario"]))
    get_chapa_key, set_chapa_key = mo.state(str(VALORES_INICIALES["chapa"]))
    get_cano_key, set_cano_key = mo.state(str(VALORES_INICIALES["modo_cano"]))

    def on_change_refr(val_mm):
        k = next((nm for nm, v in _map_refr.items() if abs(v - float(val_mm)) < 1e-6), None)
        if k:
            set_refr_key(k)
        _limpiar_override("esp_refractario")

    def on_change_chapa(val_mm):
        k = next((nm for nm, v in _map_chapa.items() if abs(v - float(val_mm)) < 1e-6), None)
        if k:
            set_chapa_key(k)
        _limpiar_override("esp_chapa_virola")

    def on_change_cano(val_idx):
        k = next((nm for nm, v in _map_cano.items() if int(v) == int(val_idx)), None)
        if k:
            set_cano_key(k)
        _limpiar_override("d_int_tobera", "d_ext_tobera")

    def restaurar_todos_a_freecad(_ev=None):
        """Devuelve todos los controles maestros y overrides al valor guardado actualmente en FreeCAD."""
        set_overrides({})
        set_d_int(VALORES_FREECAD["d_int_crisol"])
        set_r_tob(VALORES_FREECAD["r_tob_objetivo"])
        set_q_esp(VALORES_FREECAD["q_esp_aire"])
        set_esbeltez(VALORES_FREECAD["esbeltez_cuba"])
        set_n_tob(VALORES_FREECAD["n_toberas"])
        set_h_crisol(VALORES_FREECAD["h_crisol"])
        set_e_arena(VALORES_FREECAD["esp_arena_dilatacion"])
        set_p_var(VALORES_FREECAD["p_variador_hp"])
        set_dp_sop(VALORES_FREECAD["dp_soplado_mmca"])
        set_d_sal_vent(VALORES_FREECAD["d_salida_ventilador"])
        set_ang_tob(VALORES_FREECAD["angulo_toberas"])
        on_change_refr(VALORES_FREECAD["esp_refractario"])
        on_change_chapa(VALORES_FREECAD["esp_chapa_virola"])
        set_cano_key("Automático (caño Sch 40 más cercano)")

    return (
        VALORES_FREECAD,
        VALORES_INICIALES,
        get_ang_tob,
        get_cano_key,
        get_chapa_key,
        get_d_int,
        get_d_sal_vent,
        get_dp_sop,
        get_e_arena,
        get_esbeltez,
        get_exp_subgrupos,
        get_h_crisol,
        get_n_tob,
        get_overrides,
        get_p_var,
        get_q_esp,
        get_r_tob,
        get_refr_key,
        on_change_cano,
        on_change_chapa,
        on_change_refr,
        restaurar_todos_a_freecad,
        set_ang_tob,
        set_d_int,
        set_d_sal_vent,
        set_dp_sop,
        set_e_arena,
        set_esbeltez,
        set_exp_subgrupos,
        set_h_crisol,
        set_n_tob,
        set_overrides,
        set_p_var,
        set_q_esp,
        set_r_tob,
        sw_tema,
    )


@app.cell
def _(
    VALORES_FREECAD,
    get_ang_tob,
    get_cano_key,
    get_chapa_key,
    get_d_int,
    get_d_sal_vent,
    get_dp_sop,
    get_e_arena,
    get_esbeltez,
    get_h_crisol,
    get_n_tob,
    get_p_var,
    get_q_esp,
    get_r_tob,
    get_refr_key,
    mch,
    mo,
    on_change_cano,
    on_change_chapa,
    on_change_refr,
    restaurar_todos_a_freecad,
    set_ang_tob,
    set_d_int,
    set_d_sal_vent,
    set_dp_sop,
    set_e_arena,
    set_esbeltez,
    set_h_crisol,
    set_n_tob,
    set_p_var,
    set_q_esp,
    set_r_tob,
    sw_tema,
):
    # Slide 1: Portada y Controles Maestros (rango completo Capello Tabla XIX hasta D_int = 1600 mm)
    ctrl_d_s1 = mch.controles_sincronizados(
        mo,
        get_d_int,
        set_d_int,
        "Diámetro interno crisol D_int (Capello T. XIX)",
        160,
        1600,
        paso_grueso=10,
        paso_fino=1,
        unidad="mm",
        valor_freecad=VALORES_FREECAD["d_int_crisol"],
        decimales_fc=0,
    )
    ctrl_r_s1 = mch.controles_sincronizados(
        mo,
        get_r_tob,
        set_r_tob,
        "Relación área toberas (A_tob / A_horno)",
        0.10,
        0.32,
        paso_grueso=0.02,
        paso_fino=0.005,
        valor_freecad=VALORES_FREECAD["r_tob_objetivo"],
        decimales_fc=3,
    )
    ctrl_q_s1 = mch.controles_sincronizados(
        mo,
        get_q_esp,
        set_q_esp,
        "Caudal específico aire q_esp",
        50,
        180,
        paso_grueso=5,
        paso_fino=1,
        unidad="m³/(min·m²)",
        valor_freecad=VALORES_FREECAD["q_esp_aire"],
        decimales_fc=0,
    )
    ctrl_esb_s1 = mch.controles_sincronizados(
        mo,
        get_esbeltez,
        set_esbeltez,
        "Esbeltez altura útil (H_util / D_int)",
        3.0,
        7.5,
        paso_grueso=0.2,
        paso_fino=0.05,
        valor_freecad=VALORES_FREECAD["esbeltez_cuba"],
        decimales_fc=2,
    )
    btn_reset_fc_s1 = mo.ui.button(
        label="↺ Volver todo al ensamblaje FreeCAD",
        kind="neutral",
        on_click=restaurar_todos_a_freecad,
    )

    _n_cur = int(round(get_n_tob()))
    sl_n_toberas = mo.ui.slider(
        start=min(2, _n_cur),
        stop=max(12, _n_cur),
        step=1,
        value=_n_cur,
        on_change=set_n_tob,
        label="Cantidad de toberas n (2–12, Capello p. 204)",
    )
    _hc_cur = float(get_h_crisol())
    sl_h_crisol = mo.ui.slider(
        start=min(150.0, _hc_cur),
        stop=max(1300.0, _hc_cur),
        step=10.0,
        value=_hc_cur,
        on_change=set_h_crisol,
        label="Altura de crisol bajo toberas h_crisol [mm]",
    )
    _ea_cur = float(get_e_arena())
    sl_e_arena = mo.ui.slider(
        start=min(0.0, _ea_cur),
        stop=max(40.0, _ea_cur),
        step=5.0,
        value=_ea_cur,
        on_change=set_e_arena,
        label="Junta dilatación arena seca e_arena [mm]",
    )
    _dp_cur = float(get_dp_sop())
    sl_dp_soplado = mo.ui.slider(
        start=min(150.0, _dp_cur),
        stop=max(1200.0, _dp_cur),
        step=25.0,
        value=_dp_cur,
        on_change=set_dp_sop,
        label="Presión estática de soplado ΔP [mmCA]",
    )
    _dsv_cur = float(get_d_sal_vent())
    sl_d_sal_vent = mo.ui.slider(
        start=min(40.0, _dsv_cur),
        stop=max(600.0, _dsv_cur),
        step=5.0,
        value=_dsv_cur,
        on_change=set_d_sal_vent,
        label="Ø boca expelente ventilador (Capello p. 206) [mm]",
    )
    _ang_cur = float(get_ang_tob())
    sl_ang_tob = mo.ui.slider(
        start=min(0.0, _ang_cur),
        stop=max(15.0, _ang_cur),
        step=0.5,
        value=_ang_cur,
        on_change=set_ang_tob,
        label="Inclinación descendente toberas (Capello p. 206) [°]",
    )

    _pvar_cur = float(get_p_var())
    _opts_var = {it["designacion"]: float(it["hp"]) for it in mch.CATALOGOS_COMERCIALES_AR["variadores_potencia_hp"]}
    _etq_var = next((k for k, v in _opts_var.items() if abs(v - _pvar_cur) < 1e-6), None)
    if _etq_var is None:
        _etq_var = f"{_pvar_cur:g} HP (personalizado)"
        _opts_var = {_etq_var: _pvar_cur} | _opts_var
    dd_variador = mo.ui.dropdown(
        options=_opts_var,
        value=_etq_var,
        on_change=set_p_var,
        label="Variador de velocidad disponible [HP]",
    )

    dd_refractario = mo.ui.dropdown(
        options={it["designacion"]: it["esp_mm"] for it in mch.CATALOGOS_COMERCIALES_AR["refractario_espesores"]},
        value=str(get_refr_key()),
        on_change=on_change_refr,
        label="Revestimiento refractario",
    )
    dd_chapa = mo.ui.dropdown(
        options={it["designacion"]: it["esp_mm"] for it in mch.CATALOGOS_COMERCIALES_AR["chapas_lac_f24"]},
        value=str(get_chapa_key()),
        on_change=on_change_chapa,
        label="Chapa virola exterior (mercado AR)",
    )
    dd_modo_cano = mo.ui.dropdown(
        options={"Automático (caño Sch 40 más cercano)": -1}
        | {it["designacion"]: idx for idx, it in enumerate(mch.CATALOGOS_COMERCIALES_AR["canos_acero_sch40"])},
        value=str(get_cano_key()),
        on_change=on_change_cano,
        label="Criterio caño comercial para toberas (3/4\" a 16\" Sch 40)",
    )

    mo.vstack(
        [
            mo.hstack(
                [
                    mo.md("# Demo Integral: Horno de Cubilote Didáctico"),
                    mo.hstack([btn_reset_fc_s1, sw_tema], align="center", gap=0.8),
                ],
                justify="space-between",
                align="center",
            ),
            mo.md(
                """
                **Ecosistema Marimo + Obsidian (Zettelkasten) + FreeCAD**

                > **Tip de presentación:** presioná `Ctrl + .` para ver como aplicación limpia y probá cambiar el diseño arriba a la derecha a **Slides**. Los controles de ajuste fino en las diapositivas de gráficos y los cuadros editables del resumen final están **sincronizados bidireccionalmente** con estos controles maestros.
                """
            ),
            mo.hstack(
                [
                    mo.vstack(
                        [
                            mo.md("### Parámetros térmicos, geométricos y soplado"),
                            ctrl_d_s1.grueso,
                            ctrl_esb_s1.grueso,
                            ctrl_r_s1.grueso,
                            ctrl_q_s1.grueso,
                            sl_dp_soplado,
                            sl_d_sal_vent,
                            sl_ang_tob,
                        ]
                    ),
                    mo.vstack(
                        [
                            mo.md("### Configuración constructiva, variador y comercial"),
                            sl_n_toberas,
                            sl_h_crisol,
                            sl_e_arena,
                            dd_variador,
                            dd_refractario,
                            dd_chapa,
                            dd_modo_cano,
                        ]
                    ),
                ],
                gap=2,
            ),
        ]
    )
    return dd_chapa, dd_modo_cano, dd_refractario, dd_variador


@app.cell
def _(
    Q_,
    dd_chapa,
    dd_modo_cano,
    dd_refractario,
    get_ang_tob,
    get_d_int,
    get_d_sal_vent,
    get_dp_sop,
    get_e_arena,
    get_esbeltez,
    get_h_crisol,
    get_n_tob,
    get_overrides,
    get_p_var,
    get_q_esp,
    get_r_tob,
    mch,
    mo,
    np,
    plt,
    sw_tema,
):
    # Tema activo de la Familia Océano (4 paletas) aplicado a CSS y Matplotlib
    tema_css, nombre_tema, paleta = mch.aplicar_tema(mo, tema=sw_tema.value, plt=plt)
    es_oscuro = bool(paleta["es_oscuro"])

    # Ediciones manuales desde el resumen final de parámetros (Slide 6)
    _ovr = dict(get_overrides() or {})

    def _ov(alias, valor_calc):
        return float(_ovr[alias]) if alias in _ovr else float(valor_calc)

    # Núcleo de cálculo con unidades físicas verificadas (pint) + adopción comercial
    D_int = Q_(float(get_d_int()), "mm")
    r_tob = float(get_r_tob())
    q_esp = Q_(float(get_q_esp()), "m**3 / (min * m**2)")
    esbeltez = float(get_esbeltez())
    n_tob = max(1, int(round(float(get_n_tob()))))
    h_crisol = Q_(float(get_h_crisol()), "mm")
    esp_arena = Q_(float(get_e_arena()), "mm")
    P_variador_hp = float(get_p_var())
    dP_soplado_mmca = float(get_dp_sop())
    d_salida_vent = Q_(float(get_d_sal_vent()), "mm")
    angulo_toberas = float(get_ang_tob())

    esp_refr = Q_(_ov("esp_refractario", dd_refractario.value), "mm")
    esp_chapa = Q_(_ov("esp_chapa_virola", dd_chapa.value), "mm")

    # 1. Sección del horno, altura útil y capas radiales (Refractario + Junta Arena + Chapa)
    A_horno = (np.pi * (D_int / 2) ** 2).to("cm**2")
    H_util = Q_(_ov("h_util_cuba", (esbeltez * D_int).to("mm").magnitude), "mm")
    esbeltez_real = float((H_util / D_int).to("dimensionless").magnitude)
    D_int_virola = Q_(_ov("d_int_virola", (D_int + 2 * (esp_refr + esp_arena)).to("mm").magnitude), "mm")
    D_ext_virola = Q_(_ov("d_ext_virola", (D_int_virola + 2 * esp_chapa).to("mm").magnitude), "mm")

    # 2. Dimensionamiento teórico de toberas
    A_tob_teo = (r_tob * A_horno).to("cm**2")
    d_tob_teo = (2 * np.sqrt((A_tob_teo / n_tob) / np.pi)).to("mm")

    # 3. Adopción comercial argentina (Caño IRAM 2502 / ASTM A53 Sch 40, 3/4" a 16")
    idx_manual = None if dd_modo_cano.value == -1 else int(dd_modo_cano.value)
    adop_cano = mch.adoptar_comercial(
        d_tob_teo,
        catalogo="canos_acero_sch40",
        clave="d_int_mm",
        criterio="cercano",
        indice_manual=idx_manual,
    )
    d_tob_adop = Q_(_ov("d_int_tobera", adop_cano["valor_adoptado_mm"]), "mm")
    d_tob_ext_adop = Q_(_ov("d_ext_tobera", adop_cano["item"]["d_ext_mm"]), "mm")

    # 4. Verificación aerodinámica con el caño comercial realmente adoptado
    A_tob_real = (n_tob * np.pi * (d_tob_adop / 2) ** 2).to("cm**2")
    r_tob_real = float((A_tob_real / A_horno).to("dimensionless").magnitude)
    Q_aire = (q_esp * A_horno.to("m**2")).to("m**3 / min")
    Q_aire_m3h = Q_aire.to("m**3 / hour")
    v_tob_real = (Q_aire / A_tob_real.to("m**2")).to("m / s")

    # 5. Verificaciones Capello p. 206, Tabla XIX, EPN (2009), UNAM (1992) y Chicago Blower
    rel_h_crisol = float((h_crisol / D_int).to("dimensionless").magnitude)
    A_salida_vent = (np.pi * (d_salida_vent / 2) ** 2).to("cm**2")
    rel_tob_salida_vent = float((A_tob_real / A_salida_vent).to("dimensionless").magnitude)
    d_salida_vent_max = (2 * np.sqrt((A_tob_real / 2.0) / np.pi)).to("mm")

    A_caja_viento = Q_(_ov("a_caja_viento", (2.15 * A_tob_real).to("cm**2").magnitude), "cm**2")  # UNAM p.63: A_cv = (2.0..2.5) * A_tt
    A_conducto = (1.15 * A_tob_real).to("cm**2")  # EPN p.50: A_c = 1.15 * S_1
    d_conducto = Q_(_ov("d_conducto_aire", (2 * np.sqrt(A_conducto / np.pi)).to("mm").magnitude), "mm")
    W_fusion_kgh = float(0.75 * A_horno.magnitude)  # Capello / Hilly & Chaussin: ~0.75 kg/(h·cm²)
    eta_vent = 0.60  # Rendimiento global ventilador centrífugo + transmisión
    P_soplador_kw = float((Q_aire.to("m**3 / s").magnitude) * (dP_soplado_mmca * 9.80665) / (eta_vent * 1000.0))
    P_soplador_hp = _ov("p_soplador_hp", P_soplador_kw / 0.7457)

    # Tabla XIX de Capello (p. 206 libro) para referencia dinámica de 400 a 1600 mm
    _TABLA_CAPELLO_XIX = (
        {"d_i": 400, "s_rev": 150, "d_e": 730, "H": 2800, "C": 7.0, "prod": 700, "p_cm": "20–25", "Q": 12, "pot_cv": 3},
        {"d_i": 450, "s_rev": 150, "d_e": 780, "H": 3200, "C": 7.0, "prod": 900, "p_cm": "25–30", "Q": 15, "pot_cv": 4},
        {"d_i": 500, "s_rev": 180, "d_e": 900, "H": 3500, "C": 6.8, "prod": 1200, "p_cm": "25–30", "Q": 20, "pot_cv": 5},
        {"d_i": 550, "s_rev": 180, "d_e": 950, "H": 3800, "C": 6.8, "prod": 1600, "p_cm": "30–40", "Q": 27, "pot_cv": 6},
        {"d_i": 600, "s_rev": 200, "d_e": 1040, "H": 4000, "C": 6.6, "prod": 2000, "p_cm": "30–45", "Q": 35, "pot_cv": 7},
        {"d_i": 650, "s_rev": 200, "d_e": 1100, "H": 4200, "C": 6.4, "prod": 2400, "p_cm": "35–50", "Q": 42, "pot_cv": 9},
        {"d_i": 700, "s_rev": 200, "d_e": 1150, "H": 4400, "C": 6.2, "prod": 3000, "p_cm": "40–60", "Q": 53, "pot_cv": 11},
        {"d_i": 800, "s_rev": 220, "d_e": 1280, "H": 4800, "C": 6.0, "prod": 3800, "p_cm": "50–65", "Q": 65, "pot_cv": 15},
        {"d_i": 900, "s_rev": 220, "d_e": 1380, "H": 5400, "C": 6.0, "prod": 4800, "p_cm": "60–70", "Q": 85, "pot_cv": 22},
        {"d_i": 1000, "s_rev": 220, "d_e": 1480, "H": 5800, "C": 5.8, "prod": 6000, "p_cm": "65–80", "Q": 105, "pot_cv": 29},
        {"d_i": 1100, "s_rev": 250, "d_e": 1650, "H": 6200, "C": 5.6, "prod": 7200, "p_cm": "70–90", "Q": 125, "pot_cv": 38},
        {"d_i": 1200, "s_rev": 250, "d_e": 1750, "H": 6500, "C": 5.4, "prod": 8500, "p_cm": "75–95", "Q": 150, "pot_cv": 47},
        {"d_i": 1300, "s_rev": 250, "d_e": 1850, "H": 7000, "C": 5.4, "prod": 9900, "p_cm": "80–100", "Q": 165, "pot_cv": 55},
        {"d_i": 1400, "s_rev": 300, "d_e": 2050, "H": 7200, "C": 5.2, "prod": 11400, "p_cm": "80–105", "Q": 200, "pot_cv": 65},
        {"d_i": 1500, "s_rev": 300, "d_e": 2150, "H": 7500, "C": 5.0, "prod": 13100, "p_cm": "85–110", "Q": 220, "pot_cv": 80},
        {"d_i": 1600, "s_rev": 300, "d_e": 2250, "H": 8000, "C": 5.0, "prod": 15000, "p_cm": "90–110", "Q": 250, "pot_cv": 100},
    )
    ref_capello = min(_TABLA_CAPELLO_XIX, key=lambda r: abs(r["d_i"] - float(D_int.magnitude)))

    # 6. Dimensionamiento constructivo completo para las 17 piezas CAD (Fuente Única de Verdad)
    _d_int_v = float(D_int.magnitude)
    _d_ext_v = float(D_ext_virola.magnitude)
    _h_cris_v = float(h_crisol.magnitude)
    _h_util_v = float(H_util.magnitude)

    a_boca_carga = Q_(_ov("a_boca_carga", _h_cris_v + _h_util_v), "mm")
    # Boca de carga cuadrada: ~0.75*D_int redondeado a 10 mm, acotada <= 0.50*D_ext para curvatura limpia
    l_boca_carga = Q_(
        _ov("l_boca_carga", max(160.0, min(round((0.75 * _d_int_v) / 10.0) * 10.0, round((0.50 * _d_ext_v) / 10.0) * 10.0))),
        "mm",
    )

    # Compuerta de boca de carga y guías verticales (se calculan antes de l_cubilote para asegurar despeje bajo brida)
    e_tapa_carga = Q_(_ov("e_tapa_carga", 6.35 if _d_ext_v <= 550.0 else 10.0), "mm")
    dx_agarre_carga = Q_(_ov("dx_agarre_carga", round((0.30 * l_boca_carga.magnitude) / 5.0) * 5.0), "mm")
    luz_guia_carga = Q_(_ov("luz_guia_carga", round((e_tapa_carga.magnitude + 3.65) * 2.0) / 2.0), "mm")
    l_guia_carga = Q_(_ov("l_guia_carga", 2.0 * l_boca_carga.magnitude), "mm")

    # Bridas planas deslizantes (slip-on) mecanizadas y SOLDADAS perimetralmente (IRAM 4536 / ISO 2553)
    holgura_calce_brida = Q_(_ov("holgura_calce_brida", 0.25), "mm")
    e_brida_virola = Q_(_ov("e_brida_virola", 9.53 if _d_ext_v <= 550.0 else 12.70), "mm")  # Chapa LAC 3/8" / 1/2"
    ancho_brida_virola = Q_(_ov("ancho_brida_virola", 50.0 if _d_ext_v <= 550.0 else 65.0), "mm")
    d_int_brida_virola = Q_(_ov("d_int_brida_virola", round(_d_ext_v + 2.0 * holgura_calce_brida.magnitude, 2)), "mm")
    d_ext_brida_virola = Q_(_ov("d_ext_brida_virola", round(_d_ext_v + 2.0 * ancho_brida_virola.magnitude, 2)), "mm")
    dbc_brida_virola = Q_(_ov("dbc_brida_virola", round(_d_ext_v + ancho_brida_virola.magnitude, 2)), "mm")
    n_bulones_brida_virola = max(4, int(round(_ov("n_bulones_brida_virola", 12 if _d_ext_v <= 550.0 else 16))))
    d_bulon_brida_virola = Q_(_ov("d_bulon_brida_virola", 10.0 if _d_ext_v <= 550.0 else 12.0), "mm")
    d_agujero_brida_virola = Q_(
        _ov("d_agujero_brida_virola", 11.0 if d_bulon_brida_virola.magnitude <= 10.5 else 13.5), "mm"
    )
    ang_desfase_bulones_virola = _ov("ang_desfase_bulones_virola", round(180.0 / max(1, n_bulones_brida_virola), 2))
    cateto_soldadura_brida = Q_(_ov("cateto_soldadura_brida", 5.0 if _d_ext_v <= 550.0 else 6.0), "mm")
    cateto_soldadura_brida_sec = Q_(_ov("cateto_soldadura_brida_sec", 4.0), "mm")

    # Bulonería normalizada IRAM-ISO para Brida_Virola_12 (ISO 4017/IRAM 5094, ISO 4032/IRAM 5095, ISO 7089/IRAM 5106)
    _es_m10_vir = d_bulon_brida_virola.magnitude <= 10.5
    paso_bulon_virola = Q_(_ov("paso_bulon_virola", 1.50 if _es_m10_vir else 1.75), "mm")
    s_hex_bulon_virola = Q_(_ov("s_hex_bulon_virola", 16.0 if _es_m10_vir else 18.0), "mm")       # Entrecaras ISO 4017 / ISO 4032
    k_cabeza_bulon_virola = Q_(_ov("k_cabeza_bulon_virola", 6.4 if _es_m10_vir else 7.5), "mm")  # Altura cabeza ISO 4017
    m_tuerca_virola = Q_(_ov("m_tuerca_virola", 8.4 if _es_m10_vir else 10.8), "mm")             # Altura tuerca ISO 4032
    d_nucleo_tuerca_virola = Q_(_ov("d_nucleo_tuerca_virola", 8.38 if _es_m10_vir else 10.11), "mm")  # Núcleo ISO 724
    d_ext_arandela_virola = Q_(_ov("d_ext_arandela_virola", 20.0 if _es_m10_vir else 24.0), "mm")     # Øext ISO 7089
    d_int_arandela_virola = Q_(_ov("d_int_arandela_virola", 10.5 if _es_m10_vir else 13.0), "mm")     # Øint ISO 7089
    h_arandela_virola = Q_(_ov("h_arandela_virola", 2.0 if _es_m10_vir else 2.5), "mm")               # Espesor ISO 7089
    _l_apilado_vir = 2.0 * e_brida_virola.magnitude + 2.0 * h_arandela_virola.magnitude + m_tuerca_virola.magnitude
    _l_bul_com = float(np.ceil((_l_apilado_vir + 2.0 * paso_bulon_virola.magnitude) / 5.0) * 5.0)
    l_bulon_brida_virola = Q_(_ov("l_bulon_brida_virola", _l_bul_com), "mm")  # M10×35 / M12×45 ISO 4017
    # Cotas axiales precalculadas respecto a LCS_Plano_Junta (Z=0 entre ambas Brida_Virola_12)
    r_dbc_brida_virola = Q_(_ov("r_dbc_brida_virola", round(dbc_brida_virola.magnitude / 2.0, 3)), "mm")
    z_arandela_sup_virola = Q_(_ov("z_arandela_sup_virola", round(e_brida_virola.magnitude, 3)), "mm")
    z_asiento_cabeza_bulon = Q_(
        _ov("z_asiento_cabeza_bulon", round(e_brida_virola.magnitude + h_arandela_virola.magnitude, 3)), "mm"
    )
    z_arandela_inf_virola = Q_(
        _ov("z_arandela_inf_virola", round(-(e_brida_virola.magnitude + h_arandela_virola.magnitude), 3)), "mm"
    )
    z_asiento_tuerca_virola = Q_(
        _ov(
            "z_asiento_tuerca_virola",
            round(-(e_brida_virola.magnitude + h_arandela_virola.magnitude + m_tuerca_virola.magnitude), 3),
        ),
        "mm",
    )

    # Altura total virola: asegura margen >= 60 mm bajo cara inferior de Brida_Virola_12 sobre guías y compuerta abierta
    l_cubilote = Q_(
        _ov(
            "l_cubilote",
            max(
                a_boca_carga.magnitude + l_boca_carga.magnitude + 300.0,
                float(np.ceil((a_boca_carga.magnitude + l_guia_carga.magnitude + e_brida_virola.magnitude + 60.0) / 10.0) * 10.0),
            ),
        ),
        "mm",
    )

    # Abertura cuadrada inferior del aro (inscrita en D_int: lado <= D_int/sqrt(2), múltiplo de 10 mm -> 100% apoyo refractario)
    lado_abertura_fondo = Q_(
        _ov("lado_abertura_fondo", max(120.0, float(int((_d_int_v / np.sqrt(2.0)) // 10.0) * 10))),
        "mm",
    )
    e_tapa_fondo = Q_(_ov("e_tapa_fondo", 12.0 if _d_ext_v <= 550.0 else 20.0), "mm")
    d_oreja_fondo = Q_(_ov("d_oreja_fondo", round((0.30 * (lado_abertura_fondo.magnitude / 2.0)) / 5.0) * 5.0), "mm")

    # Bisagras comerciales munición de ala soldable (catálogo AR: 75×75×3 mm para fondo <=250, 100×75×3 mm para >250)
    l_bisagra_fondo = Q_(_ov("l_bisagra_fondo", 75.0 if lado_abertura_fondo.magnitude <= 250.0 else 100.0), "mm")
    l_planchuela_bisagra = Q_(_ov("l_planchuela_bisagra", 37.5), "mm")  # ala comercial 75/2 = 37.5 mm (catálogo TBM / herrero)
    e_planchuela_bisagra = Q_(_ov("e_planchuela_bisagra", 3.0), "mm")   # chapa comercial 3.0 mm reforzada
    r_vastago_bisagra = Q_(_ov("r_vastago_bisagra", 7.0), "mm")         # nudo exterior Ø14 mm (perno Ø8 mm + arandelas bronce)
    d_perno_bisagra = Q_(_ov("d_perno_bisagra", 8.0), "mm")
    e_arandela_bisagra = Q_(_ov("e_arandela_bisagra", 1.0), "mm")

    # Patas de soporte inclinadas (4 unidades a 45°/135°/225°/315° con Caño 1 1/2" Sch 40 = Ø48.3 mm)
    h_patas = Q_(_ov("h_patas", 500.0), "mm")
    d_patas = Q_(_ov("d_patas", 48.3), "mm")
    d_base_patas = Q_(_ov("d_base_patas", _d_ext_v - d_patas.magnitude), "mm")
    d_piso_patas = Q_(_ov("d_piso_patas", d_base_patas.magnitude + 200.0), "mm")

    # Piquera de colada (-Y) y escoriadero (+X, ~135 mm bajo eje de toberas)
    d_colada = Q_(_ov("d_colada", 30.0 if _d_int_v <= 350.0 else 40.0), "mm")
    l_canal_colada = Q_(_ov("l_canal_colada", 150.0), "mm")
    angulo_colada = _ov("angulo_colada", 10.0)
    e_canal = Q_(_ov("e_canal", 4.0), "mm")
    d_escoriadero = Q_(_ov("d_escoriadero", 45.0 if _d_int_v <= 350.0 else 80.0), "mm")
    a_escoriadero = Q_(_ov("a_escoriadero", max(90.0, round((_h_cris_v - 160.0) / 10.0) * 10.0)), "mm")
    l_canal_escoriadero = Q_(_ov("l_canal_escoriadero", 150.0), "mm")
    angulo_escoriadero = _ov("angulo_escoriadero", 10.0)

    # Campana superior (pollera cilíndrica inferior + cono transición + cuello cilíndrico superior para soldar bridas)
    d_chimenea = Q_(_ov("d_chimenea", max(120.0, round((0.55 * _d_int_v) / 10.0) * 10.0)), "mm")
    l_campana = Q_(_ov("l_campana", max(250.0, round((0.80 * _d_ext_v) / 50.0) * 50.0)), "mm")
    e_campana = Q_(_ov("e_campana", float(esp_chapa.magnitude)), "mm")
    h_pollera_campana = Q_(
        _ov("h_pollera_campana", max(25.0, float(np.ceil((e_brida_virola.magnitude + 15.0) / 5.0) * 5.0))), "mm"
    )
    h_cuello_chimenea = Q_(_ov("h_cuello_chimenea", 60.0), "mm")
    h_total_campana = Q_(
        _ov("h_total_campana", h_pollera_campana.magnitude + l_campana.magnitude + h_cuello_chimenea.magnitude), "mm"
    )
    h_total_estructura = Q_(
        _ov("h_total_estructura", h_patas.magnitude + l_cubilote.magnitude + h_total_campana.magnitude), "mm"
    )

    # Brida superior salida de chimenea (Pieza 13 — soldada al cuello superior de Campana_Chimenea_02)
    _d_ext_cuello = float(d_chimenea.magnitude) + 2.0 * float(e_campana.magnitude)
    e_brida_chimenea = Q_(_ov("e_brida_chimenea", 6.35), "mm")  # Chapa LAC 1/4"
    ancho_brida_chimenea = Q_(_ov("ancho_brida_chimenea", 40.0), "mm")
    d_int_brida_chimenea = Q_(
        _ov("d_int_brida_chimenea", round(_d_ext_cuello + 2.0 * holgura_calce_brida.magnitude, 2)), "mm"
    )
    d_ext_brida_chimenea = Q_(
        _ov("d_ext_brida_chimenea", round(_d_ext_cuello + 2.0 * ancho_brida_chimenea.magnitude, 2)), "mm"
    )
    dbc_brida_chimenea = Q_(
        _ov("dbc_brida_chimenea", round(_d_ext_cuello + ancho_brida_chimenea.magnitude, 2)), "mm"
    )
    n_bulones_brida_chimenea = max(4, int(round(_ov("n_bulones_brida_chimenea", 8))))
    d_bulon_brida_chimenea = Q_(_ov("d_bulon_brida_chimenea", 8.0), "mm")
    d_agujero_brida_chimenea = Q_(_ov("d_agujero_brida_chimenea", 9.0), "mm")
    ang_desfase_bulones_chimenea = _ov(
        "ang_desfase_bulones_chimenea", round(180.0 / max(1, n_bulones_brida_chimenea), 2)
    )

    # Caja de viento, caños de tobera y brida tangencial de entrada de aire (Pieza 14 — soldada a Caja_Viento_09)
    l_tobera = Q_(_ov("l_tobera", 120.0 if _d_ext_v <= 550.0 else 200.0), "mm")
    e_caja_viento = Q_(_ov("e_caja_viento", float(esp_chapa.magnitude)), "mm")
    _d_ext_cond = float(d_conducto.magnitude) + 2.0 * float(e_caja_viento.magnitude)
    e_brida_aire = Q_(_ov("e_brida_aire", 6.35), "mm")  # Chapa LAC 1/4"
    ancho_brida_aire = Q_(_ov("ancho_brida_aire", 40.0), "mm")
    d_int_brida_aire = Q_(_ov("d_int_brida_aire", round(_d_ext_cond + 2.0 * holgura_calce_brida.magnitude, 2)), "mm")
    d_ext_brida_aire = Q_(_ov("d_ext_brida_aire", round(_d_ext_cond + 2.0 * ancho_brida_aire.magnitude, 2)), "mm")
    dbc_brida_aire = Q_(_ov("dbc_brida_aire", round(_d_ext_cond + ancho_brida_aire.magnitude, 2)), "mm")
    n_bulones_brida_aire = max(4, int(round(_ov("n_bulones_brida_aire", 8))))
    d_bulon_brida_aire = Q_(_ov("d_bulon_brida_aire", 8.0), "mm")
    d_agujero_brida_aire = Q_(_ov("d_agujero_brida_aire", 9.0), "mm")
    ang_desfase_bulones_aire = _ov("ang_desfase_bulones_aire", round(180.0 / max(1, n_bulones_brida_aire), 2))

    # 7. Parámetros secundarios de piezas + TODA la geometría/trigonometría de montaje de ensamblajes
    #    (CERO cálculos en los scripts de FreeCAD: todo nace, se verifica y se exporta desde aquí)
    _r_ext_v = _d_ext_v / 2.0
    _r_int_tapa = max(1.0, _r_ext_v - float(e_tapa_carga.magnitude))
    _x_borde_carga = float(l_boca_carga.magnitude) / 2.0
    _ang_borde_rad = float(np.arcsin(min(0.95, _x_borde_carga / max(1.0, _r_ext_v))))
    _ang_borde_deg = _ov("ang_borde_boca_carga", round(float(np.degrees(_ang_borde_rad)), 3))
    _y_ext_b = float(np.sqrt(max(1.0, _r_ext_v**2 - _x_borde_carga**2)))
    _y_int_b = float(np.sqrt(max(1.0, _r_int_tapa**2 - _x_borde_carga**2)))
    _ala_guia = _ov("ala_guia", 15.0)
    _e_guia = _ov("e_guia", 3.0)
    _e_tope = _ov("e_tope", 5.0)
    _dy_tapa = _ov(
        "dy_tapa_carga",
        float(np.ceil((float(e_tapa_carga.magnitude) + 0.5 * float(luz_guia_carga.magnitude) + _e_guia + 4.0) / max(0.5, float(np.cos(_ang_borde_rad))))),
    )
    _pen_canal = _ov("pen_canal_guia", 5.0)
    _y_mid_rel = 0.5 * (_y_ext_b + _y_int_b) + _dy_tapa - _r_ext_v
    _gx_guia = _ov("gx_guia_carga", round(_x_borde_carga - _pen_canal * float(np.cos(_ang_borde_rad)), 3))
    _gy_guia = _ov("gy_guia_carga", round(_y_mid_rel + _pen_canal * float(np.sin(_ang_borde_rad)), 3))

    _holg_axial = _ov("holgura_axial", 0.25)
    _holg_perno = _ov("holgura_perno", 0.20)
    _gap_ar = _ov("gap_arandela_bisagra", round(float(e_arandela_bisagra.magnitude) + 2.0 * _holg_axial, 2))
    _l_bis = float(l_bisagra_fondo.magnitude)
    _l_nud = _ov("l_nudillo_bisagra", round((_l_bis - 4.0 * _gap_ar) / 5.0, 2))
    _h_lado = _ov("x_eje_bisagra_fondo", round(float(lado_abertura_fondo.magnitude) / 2.0, 2))
    _y_bis = _ov(
        "y_montaje_bisagra_fondo",
        round(min(_h_lado - 0.5 * _l_bis - 6.0, max(0.55 * _h_lado, 0.5 * _l_bis + 18.0)), 2),
    )

    _r2_cv = _ov("r2_toro_caja_viento", round(float(np.sqrt(max(0.1, float(A_caja_viento.magnitude)) * 100.0 / np.pi)), 2))
    _r1_cv = _ov("r1_toro_caja_viento", round(_r_ext_v + float(l_tobera.magnitude) + _r2_cv - 10.0, 2))
    _r_base_patas = _ov("r_base_patas", round(float(d_base_patas.magnitude) / 2.0, 2))
    _xy_pata_diag = _ov("xy_pata_diag", round(_r_base_patas * float(np.sin(np.radians(45.0))), 2))

    # Longitud tramo tangencial de entrada de aire: garantiza >= 30 mm libres tras Brida_Entrada_Aire_14 respecto al toroide
    _r_br_aire = float(d_ext_brida_aire.magnitude) / 2.0
    _y_min_br_aire = float(
        np.sqrt(max(1.0, (_r1_cv + _r2_cv + 30.0) ** 2 - max(0.0, _r1_cv - _r_br_aire) ** 2))
    ) + float(e_brida_aire.magnitude)
    _l_boca_aire = _ov("l_boca_aire", max(220.0, float(np.ceil(_y_min_br_aire / 10.0) * 10.0)))

    # Verificaciones geométricas, de soldadura de bridas y de despeje en ensamblaje (100% en Marimo)
    _margen_apoyo_refr = (_d_int_v - float(lado_abertura_fondo.magnitude) * float(np.sqrt(2.0))) / 2.0
    _luz_piso_puerta = float(h_patas.magnitude) - (_h_lado + float(r_vastago_bisagra.magnitude))
    _z_min_cv = _h_cris_v - _r2_cv
    _z_max_esc = float(a_escoriadero.magnitude) + float(d_escoriadero.magnitude) + float(e_canal.magnitude)
    _despeje_cv_esc = _z_min_cv - _z_max_esc
    _margen_guia_virola = (
        float(l_cubilote.magnitude)
        - float(e_brida_virola.magnitude)
        - (float(a_boca_carga.magnitude) + float(l_guia_carga.magnitude))
    )
    _y_tras_br_aire = _l_boca_aire - float(e_brida_aire.magnitude)
    _despeje_brida_aire_cv = float(np.hypot(max(0.0, _r1_cv - _r_br_aire), _y_tras_br_aire)) - (_r1_cv + _r2_cv)
    _dist_borde_brida = (float(d_ext_brida_virola.magnitude) - float(dbc_brida_virola.magnitude)) / 2.0
    _despeje_llave_brida = (
        (float(dbc_brida_virola.magnitude) - _d_ext_v) / 2.0
        - float(cateto_soldadura_brida.magnitude)
        - 0.5 * float(d_ext_arandela_virola.magnitude)
    )
    _sobrante_rosca_bulon = float(l_bulon_brida_virola.magnitude) - (
        2.0 * float(e_brida_virola.magnitude) + 2.0 * float(h_arandela_virola.magnitude) + float(m_tuerca_virola.magnitude)
    )
    _despeje_punta_bulon_guia = (
        float(l_cubilote.magnitude)
        + float(z_asiento_cabeza_bulon.magnitude)
        - float(l_bulon_brida_virola.magnitude)
        - (float(a_boca_carga.magnitude) + float(l_guia_carga.magnitude))
    )
    # Resistencia de diseño de soldadura de filete perimetral (CIRSOC 301 / AWS D1.1, E7018 F_EXX = 480 MPa, phi = 0.75)
    garganta_sold_brida = Q_(0.7071 * float(cateto_soldadura_brida.magnitude), "mm")
    long_sold_brida = Q_(float(np.pi * _d_ext_v), "mm")
    R_d_sold_brida = Q_(
        0.75 * 0.60 * 480.0 * float(garganta_sold_brida.magnitude) * float(long_sold_brida.magnitude) / 1000.0,
        "kN",
    )

    cad_extra = {
        # Parámetros secundarios de piezas (antes fijos en FreeCAD)
        "holgura_axial": (Q_(_holg_axial, "mm"), "Holgura axial por lado entre nudillo y arandela de bronce", "geometria-solera-cama-arena", ["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil"]),
        "holgura_perno": (Q_(_holg_perno, "mm"), "Holgura radial entre perno y alojamiento de nudillo (anti-engrane)", "geometria-solera-cama-arena", ["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil"]),
        "d_taladro_ala": (Q_(_ov("d_taladro_ala", 6.5), "mm"), "Diámetro taladro fijación M6 o soldadura tapón en alas de bisagra (×2)", "geometria-solera-cama-arena", ["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil"]),
        "d_cabeza_perno": (Q_(_ov("d_cabeza_perno", 12.0), "mm"), "Diámetro exterior cabezas tope del perno comercial de bisagra", "geometria-solera-cama-arena", ["Bisagra_06C_Perno"]),
        "h_cabeza_perno": (Q_(_ov("h_cabeza_perno", 3.0), "mm"), "Altura axial de cada cabeza terminal del perno de bisagra", "geometria-solera-cama-arena", ["Bisagra_06C_Perno"]),
        "holgura_cabeza": (Q_(_ov("holgura_cabeza", 0.20), "mm"), "Holgura axial entre cabeza del perno y nudillo extremo", "geometria-solera-cama-arena", ["Bisagra_06C_Perno"]),
        "holgura_arandela": (Q_(_ov("holgura_arandela", 0.15), "mm"), "Holgura radial interior de arandela de bronce respecto al perno", "geometria-solera-cama-arena", ["Bisagra_06D_Arandela_Bronce"]),
        "ancho_traba": (Q_(_ov("ancho_traba", 32.0), "mm"), "Ancho exterior (Y) de la horquilla de traba inferior de puerta", "geometria-solera-cama-arena", ["Puerta_Fondo_05"]),
        "alto_traba": (Q_(_ov("alto_traba", 14.0), "mm"), "Altura exterior (Z) de la horquilla de traba bajo la puerta", "geometria-solera-cama-arena", ["Puerta_Fondo_05"]),
        "e_traba": (Q_(_ov("e_traba", 4.0), "mm"), "Espesor de pared de la horquilla de traba inferior reforzada", "geometria-solera-cama-arena", ["Puerta_Fondo_05"]),
        "prof_traba": (Q_(_ov("prof_traba", 12.0), "mm"), "Ancho axial (X) de la horquilla de traba inferior", "geometria-solera-cama-arena", ["Puerta_Fondo_05"]),
        "l_boca_aire": (Q_(_l_boca_aire, "mm"), "Longitud del tramo tangencial de entrada de aire desde soplador (despeja Brida_Entrada_Aire_14)", "fuente-catalogo-chicago-blower", ["Caja_Viento_Toberas_09"]),
        "l_agarre": (Q_(_ov("l_agarre", 50.0), "mm"), "Longitud radial total del pomo de agarre de compuerta de carga", "dec-tapa-carga-guillotina", ["Tapa_Boca_Carga_10"]),
        "d_agarre_ext": (Q_(_ov("d_agarre_ext", 36.0), "mm"), "Diámetro exterior de base y cabeza del pomo de agarre", "dec-tapa-carga-guillotina", ["Tapa_Boca_Carga_10"]),
        "d_agarre_cint": (Q_(_ov("d_agarre_cint", 22.0), "mm"), "Diámetro de cintura del pomo de agarre", "dec-tapa-carga-guillotina", ["Tapa_Boca_Carga_10"]),
        "ala_guia": (Q_(_ala_guia, "mm"), "Profundidad libre interior de las alas del perfil U guía", "dec-tapa-carga-guillotina", ["Guia_Puerta_Carga_11"]),
        "e_guia": (Q_(_e_guia, "mm"), "Espesor de pared del perfil U plegado de guía vertical", "dec-tapa-carga-guillotina", ["Guia_Puerta_Carga_11"]),
        "e_tope": (Q_(_e_tope, "mm"), "Espesor del tope inferior soldado en cada guía vertical", "dec-tapa-carga-guillotina", ["Guia_Puerta_Carga_11"]),
        # Cotas de montaje precalculadas para Ensamblaje_Horno_Cubilote y Subensamblaje_Bisagra_Comercial_06
        "r2_toro_caja_viento": (Q_(_r2_cv, "mm"), "Radio transversal de sección del colector toroidal (sqrt(A_cv/pi))", "fuente-cubilote-ingenieria-quimica", ["Caja_Viento_Toberas_09"]),
        "r1_toro_caja_viento": (Q_(_r1_cv, "mm"), "Radio mayor al eje del colector toroidal (R_ext+l_tob+r2-10)", "fuente-cubilote-ingenieria-quimica", ["Caja_Viento_Toberas_09"]),
        "ang_desfase_toberas": (_ov("ang_desfase_toberas", round(180.0 / max(1, n_tob), 2)), "Desfase angular de la corona de toberas [deg] (despeja piquera y escoria)", "altura-y-distribucion-toberas", ["Cuerpo_Cubilote_01", "Caja_Viento_Toberas_09"]),
        "r_base_patas": (Q_(_r_base_patas, "mm"), "Radio de apoyo superior de las 4 patas bajo Aro_Fondo_04", "partes-funcionales-cubilote", ["Ensamblaje_Horno_Cubilote"]),
        "xy_pata_diag": (Q_(_xy_pata_diag, "mm"), "Coordenada X/Y de apoyo de las 4 patas a 45°/135°/225°/315°", "partes-funcionales-cubilote", ["Ensamblaje_Horno_Cubilote"]),
        "gap_arandela_bisagra": (Q_(_gap_ar, "mm"), "Intersticio axial entre nudillos de bisagra comercial (arandela + 2*holgura)", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "l_nudillo_bisagra": (Q_(_l_nud, "mm"), "Longitud axial de cada uno de los 5 nudillos de la bisagra comercial", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "dy_arandela_1": (Q_(_ov("dy_arandela_1", round(1 * _l_nud + 0.5 * _gap_ar - 0.5 * _l_bis, 3)), "mm"), "Posición Y relativa arandela bronce #1 respecto a LCS_Eje_Giro", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "dy_arandela_2": (Q_(_ov("dy_arandela_2", round(2 * _l_nud + 1.5 * _gap_ar - 0.5 * _l_bis, 3)), "mm"), "Posición Y relativa arandela bronce #2 respecto a LCS_Eje_Giro", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "dy_arandela_3": (Q_(_ov("dy_arandela_3", round(3 * _l_nud + 2.5 * _gap_ar - 0.5 * _l_bis, 3)), "mm"), "Posición Y relativa arandela bronce #3 respecto a LCS_Eje_Giro", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "dy_arandela_4": (Q_(_ov("dy_arandela_4", round(4 * _l_nud + 3.5 * _gap_ar - 0.5 * _l_bis, 3)), "mm"), "Posición Y relativa arandela bronce #4 respecto a LCS_Eje_Giro", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "x_eje_bisagra_fondo": (Q_(_h_lado, "mm"), "Posición ±X del eje de bisagra y borde de abertura cuadrada", "geometria-solera-cama-arena", ["Ensamblaje_Horno_Cubilote"]),
        "y_montaje_bisagra_fondo": (Q_(_y_bis, "mm"), "Posición ±Y de montaje de cada par de bisagras en borde de puerta", "geometria-solera-cama-arena", ["Ensamblaje_Horno_Cubilote"]),
        "ang_borde_boca_carga": (_ang_borde_deg, "Ángulo tangente del borde de la compuerta curva sobre virola [deg]", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
        "dy_tapa_carga": (Q_(_dy_tapa, "mm"), "Despeje radial exterior de compuerta de carga respecto a virola", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
        "pen_canal_guia": (Q_(_pen_canal, "mm"), "Penetración del borde de la compuerta dentro del canal U de guía", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
        "gx_guia_carga": (Q_(_gx_guia, "mm"), "Coordenada ±X de montaje de guías verticales respecto a LCS_Boca_Carga", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
        "gy_guia_carga": (Q_(_gy_guia, "mm"), "Coordenada Y de montaje de guías verticales respecto a LCS_Boca_Carga", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
    }
    verif_montaje = {
        "margen_apoyo_refr": round(_margen_apoyo_refr, 1),
        "luz_piso_puerta": round(_luz_piso_puerta, 1),
        "despeje_cv_esc": round(_despeje_cv_esc, 1),
        "margen_guia_virola": round(_margen_guia_virola, 1),
        "despeje_brida_aire_cv": round(_despeje_brida_aire_cv, 1),
        "dist_borde_brida": round(_dist_borde_brida, 1),
        "despeje_llave_brida": round(_despeje_llave_brida, 1),
        "sobrante_rosca_bulon": round(_sobrante_rosca_bulon, 2),
        "despeje_punta_bulon_guia": round(_despeje_punta_bulon_guia, 1),
        "y_bis": round(_y_bis, 1),
        "dy_tapa": round(_dy_tapa, 1),
        "n_overrides": len(_ovr),
    }

    tema_css
    return (
        A_caja_viento,
        A_conducto,
        A_horno,
        A_salida_vent,
        A_tob_real,
        A_tob_teo,
        D_ext_virola,
        D_int,
        D_int_virola,
        H_util,
        P_soplador_hp,
        P_soplador_kw,
        P_variador_hp,
        Q_aire,
        Q_aire_m3h,
        R_d_sold_brida,
        W_fusion_kgh,
        a_boca_carga,
        a_escoriadero,
        adop_cano,
        ancho_brida_aire,
        ancho_brida_chimenea,
        ancho_brida_virola,
        ang_desfase_bulones_aire,
        ang_desfase_bulones_chimenea,
        ang_desfase_bulones_virola,
        angulo_colada,
        angulo_escoriadero,
        angulo_toberas,
        cad_extra,
        cateto_soldadura_brida,
        cateto_soldadura_brida_sec,
        dP_soplado_mmca,
        d_agujero_brida_aire,
        d_agujero_brida_chimenea,
        d_agujero_brida_virola,
        d_base_patas,
        d_bulon_brida_aire,
        d_bulon_brida_chimenea,
        d_bulon_brida_virola,
        d_chimenea,
        d_colada,
        d_conducto,
        d_escoriadero,
        d_ext_arandela_virola,
        d_ext_brida_aire,
        d_ext_brida_chimenea,
        d_ext_brida_virola,
        d_int_arandela_virola,
        d_int_brida_aire,
        d_int_brida_chimenea,
        d_int_brida_virola,
        d_nucleo_tuerca_virola,
        d_oreja_fondo,
        d_patas,
        d_perno_bisagra,
        d_piso_patas,
        d_salida_vent,
        d_salida_vent_max,
        d_tob_adop,
        d_tob_ext_adop,
        d_tob_teo,
        dbc_brida_aire,
        dbc_brida_chimenea,
        dbc_brida_virola,
        dx_agarre_carga,
        e_arandela_bisagra,
        e_brida_aire,
        e_brida_chimenea,
        e_brida_virola,
        e_caja_viento,
        e_campana,
        e_canal,
        e_planchuela_bisagra,
        e_tapa_carga,
        e_tapa_fondo,
        esbeltez,
        esbeltez_real,
        esp_arena,
        esp_chapa,
        esp_refr,
        garganta_sold_brida,
        h_arandela_virola,
        h_crisol,
        h_cuello_chimenea,
        h_patas,
        h_pollera_campana,
        h_total_campana,
        h_total_estructura,
        holgura_calce_brida,
        k_cabeza_bulon_virola,
        l_bisagra_fondo,
        l_boca_carga,
        l_bulon_brida_virola,
        l_campana,
        l_canal_colada,
        l_canal_escoriadero,
        l_cubilote,
        l_guia_carga,
        l_planchuela_bisagra,
        l_tobera,
        lado_abertura_fondo,
        long_sold_brida,
        luz_guia_carga,
        m_tuerca_virola,
        n_bulones_brida_aire,
        n_bulones_brida_chimenea,
        n_bulones_brida_virola,
        n_tob,
        nombre_tema,
        paleta,
        paso_bulon_virola,
        q_esp,
        r_dbc_brida_virola,
        r_tob,
        r_tob_real,
        r_vastago_bisagra,
        ref_capello,
        rel_h_crisol,
        rel_tob_salida_vent,
        s_hex_bulon_virola,
        v_tob_real,
        verif_montaje,
        z_arandela_inf_virola,
        z_arandela_sup_virola,
        z_asiento_cabeza_bulon,
        z_asiento_tuerca_virola,
    )


@app.cell
def _(
    A_horno,
    A_salida_vent,
    A_tob_real,
    A_tob_teo,
    D_ext_virola,
    D_int,
    H_util,
    P_soplador_hp,
    P_variador_hp,
    Q_aire,
    R_d_sold_brida,
    angulo_toberas,
    cateto_soldadura_brida,
    dP_soplado_mmca,
    d_agujero_brida_virola,
    d_bulon_brida_virola,
    d_salida_vent,
    d_salida_vent_max,
    d_tob_teo,
    esbeltez_real,
    esp_chapa,
    esp_refr,
    garganta_sold_brida,
    h_total_estructura,
    l_cubilote,
    long_sold_brida,
    mch,
    mo,
    n_bulones_brida_virola,
    n_tob,
    q_esp,
    r_tob,
    r_tob_real,
    rel_h_crisol,
    rel_tob_salida_vent,
    v_tob_real,
    verif_montaje,
):
    # Slide 2 — Módulo 1: Ecuaciones estilo Mathcad + Semáforos con citas a Obsidian
    eq1 = mch.ecuacion_mathcad(
        mo,
        titulo="1. Área transversal interna del crisol",
        simbolo_lhs="A_{horno}",
        expr_simbolica=r"\frac{\pi \cdot D_{int}^2}{4}",
        expr_sustitucion=rf"\frac{{\pi \cdot ({D_int.magnitude:.0f}\text{{ mm}})^2}}{{4}}",
        resultado=A_horno,
        unidad_salida="cm**2",
        decimales=1,
    )
    eq2 = mch.ecuacion_mathcad(
        mo,
        titulo="2. Diámetro interno teórico de cada tobera",
        simbolo_lhs="d_{tob,teo}",
        expr_simbolica=r"\sqrt{\frac{4 \cdot r_{tob} \cdot A_{horno}}{\pi \cdot n}}",
        expr_sustitucion=rf"\sqrt{{\frac{{4 \cdot {r_tob:.3f} \cdot {A_horno.magnitude:.1f}\text{{ cm}}^2}}{{\pi \cdot {n_tob}}}}}",
        resultado=d_tob_teo,
        unidad_salida="mm",
        decimales=2,
        ref_wiki="relacion-area-toberas",
        nota=f"Área teórica total de toberas: {A_tob_teo.magnitude:.1f} cm² · Área efectiva real: {A_tob_real.magnitude:.1f} cm².",
    )
    eq3 = mch.ecuacion_mathcad(
        mo,
        titulo="3. Velocidad real en boca de toberas (con caño comercial adoptado)",
        simbolo_lhs="v_{tob,real}",
        expr_simbolica=r"\frac{q_{esp} \cdot A_{horno}}{A_{tob,real}}",
        expr_sustitucion=rf"\frac{{{q_esp.magnitude:.0f} \cdot {A_horno.to('m**2').magnitude:.4f}\text{{ m}}^2}}{{{A_tob_real.to('m**2').magnitude:.5f}\text{{ m}}^2}}",
        resultado=v_tob_real,
        unidad_salida="m/s",
        decimales=1,
        ref_wiki="velocidad-aire-toberas",
        nota=f"Caudal requerido del soplador: Q_aire = {Q_aire.magnitude:.2f} m³/min.",
    )
    eq4 = mch.ecuacion_mathcad(
        mo,
        titulo="4. Altura útil de precalentamiento (eje toberas a puerta de carga)",
        simbolo_lhs="H_{util}",
        expr_simbolica=r"\lambda_{util} \cdot D_{int}",
        expr_sustitucion=rf"{esbeltez_real:.2f} \cdot {D_int.magnitude:.0f}\text{{ mm}}",
        resultado=H_util,
        unidad_salida="mm",
        decimales=0,
        ref_wiki="esbeltez-altura-util-cubilote",
    )
    eq5 = mch.ecuacion_mathcad(
        mo,
        titulo="5. Relación de secciones toberas / boca expelente del ventilador (Capello p. 206)",
        simbolo_lhs="k_{Capello}",
        expr_simbolica=r"\frac{A_{tob,real}}{A_{sal,vent}}",
        expr_sustitucion=rf"\frac{{{A_tob_real.magnitude:.1f}\text{{ cm}}^2}}{{{A_salida_vent.magnitude:.1f}\text{{ cm}}^2}}",
        resultado=rel_tob_salida_vent,
        unidad_salida="",
        decimales=2,
        ref_wiki="fuente-tecnologia-fundicion-capello",
        nota=(
            f"Boca expelente adoptada: Ø {d_salida_vent.magnitude:.1f} mm ({A_salida_vent.magnitude:.1f} cm²). "
            f"Capello p. 206 exige k_Capello ≥ 2,00 → Ø máx. admisible de boca expelente: {d_salida_vent_max.magnitude:.1f} mm."
        ),
    )
    eq6 = mch.ecuacion_mathcad(
        mo,
        titulo="6. Resistencia de diseño de la soldadura perimetral de Brida_Virola_12 (IRAM 4536 / CIRSOC 301 — E7018)",
        simbolo_lhs="R_{d,sold}",
        expr_simbolica=r"\phi \cdot 0{,}60 \cdot F_{EXX} \cdot (0{,}707 \cdot z) \cdot (\pi \cdot D_{ext,vir})",
        expr_sustitucion=rf"0{{,}}75 \cdot 0{{,}}60 \cdot 480\text{{ MPa}} \cdot ({garganta_sold_brida.magnitude:.2f}\text{{ mm}}) \cdot ({long_sold_brida.magnitude:.1f}\text{{ mm}})",
        resultado=R_d_sold_brida,
        unidad_salida="kN",
        decimales=1,
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        nota=(
            f"Cordón continuo perimetral de filete z = {cateto_soldadura_brida.magnitude:.0f} mm (garganta a = {garganta_sold_brida.magnitude:.2f} mm) "
            f"sobre Ø{D_ext_virola.magnitude:.1f} mm + sello frontal enrasado; unión desmontable con {n_bulones_brida_virola}× M{d_bulon_brida_virola.magnitude:.0f} cl. 8.8."
        ),
    )

    sem_vel = mch.semaforo_verificacion(
        mo,
        parametro="Velocidad real de aire en toberas",
        valor=v_tob_real,
        minimo=12.0,
        maximo=25.0,
        unidad="m/s",
        decimales=1,
        ref_wiki="velocidad-aire-toberas",
        criterio_ok="Buena penetración de aire comburente sin riesgo excesivo de puenteo frío.",
        criterio_alerta="Velocidad fuera del rango ideal (12–25 m/s): ajustá cantidad de toberas, caño comercial o caudal.",
    )
    sem_rel = mch.semaforo_verificacion(
        mo,
        parametro="Relación efectiva de áreas (A_tob,real / A_horno)",
        valor=r_tob_real,
        minimo=0.15,
        maximo=0.25,
        decimales=3,
        ref_wiki="relacion-area-toberas",
        criterio_ok="Relación efectiva con el caño comercial dentro del rango clásico (0.15–0.25).",
        criterio_alerta="Al redondear al caño comercial, la relación efectiva salió del rango 0.15–0.25.",
    )
    sem_capello_vent = mch.semaforo_verificacion(
        mo,
        parametro="Comprobación Capello p. 206: A_tob,real / A_salida_ventilador (≥ 2×)",
        valor=rel_tob_salida_vent,
        minimo=2.00,
        decimales=2,
        ref_wiki="fuente-tecnologia-fundicion-capello",
        criterio_ok=(
            f"Cumple Capello p. 206 (≥ 2,0×): Ø máx. de boca expelente admisible = {d_salida_vent_max.magnitude:.1f} mm."
        ),
        criterio_alerta=(
            f"Incumple Capello p. 206 (< 2,0×): reducí la boca expelente a ≤ {d_salida_vent_max.magnitude:.1f} mm o aumentá la sección de toberas."
        ),
    )
    sem_inc_tob = mch.semaforo_verificacion(
        mo,
        parametro="Inclinación descendente de toberas hacia el interior (Capello p. 206)",
        valor=angulo_toberas,
        minimo=3.0,
        maximo=12.0,
        unidad="°",
        decimales=1,
        ref_wiki="fuente-tecnologia-fundicion-capello",
        criterio_ok="Inclinación descendente adecuada: impide reflujo de escoria o metal líquido hacia la caja de viento.",
        criterio_alerta="Menor a 3° (horizontal) conlleva riesgo de ingreso de escoria/metal (Capello p. 206); mayor a 12° dirige el chorro hacia el crisol.",
    )
    sem_esb = mch.semaforo_verificacion(
        mo,
        parametro="Esbeltez útil H_util / D_int",
        valor=esbeltez_real,
        minimo=3.5,
        maximo=7.0,
        decimales=2,
        ref_wiki="esbeltez-altura-util-cubilote",
        criterio_ok="Proporción adecuada para precalentamiento (Capello Tabla XIX: 5,0–7,0; didáctico: 3,5–6,0).",
        criterio_alerta="Esbeltez atípica: menor a 3.5 pierde eficiencia térmica; mayor a 7.0 aumenta pérdida de carga y dificulta carga.",
    )
    sem_crisol = mch.semaforo_verificacion(
        mo,
        parametro="Relación altura de crisol h_crisol / D_int (Capello / EPN / UNAM)",
        valor=rel_h_crisol,
        minimo=0.60,
        maximo=1.50,
        decimales=2,
        ref_wiki="lecciones-arranque-operacion-cubilotes-pequenos",
        criterio_ok="Dentro del límite experimental y Capello (0.6–1.5): evita enfriamiento del metal en la caída al crisol.",
        criterio_alerta="Fuera de 0.6–1.5: si >1.5 el hierro sale pastoso/frío (falla comprobada en UNAM 1992 con 700 mm).",
    )
    _pct_var = (P_soplador_hp / max(0.01, P_variador_hp)) * 100.0
    sem_pot = mch.semaforo_verificacion(
        mo,
        parametro=f"Potencia estimada de ventilador centrífugo ({dP_soplado_mmca:.0f} mmCA, η=60%)",
        valor=P_soplador_hp,
        minimo=0.30,
        maximo=P_variador_hp,
        unidad="HP",
        decimales=2,
        ref_wiki="fuente-catalogo-chicago-blower",
        criterio_ok=(
            f"Compatible con el variador configurado de {P_variador_hp:g} HP (uso estimado: {_pct_var:.0f} %). Ver Chicago Blower D53 / D99 / D2300B."
        ),
        criterio_alerta=(
            f"Supera los {P_variador_hp:g} HP del variador configurado ({_pct_var:.0f} %) o resulta insuficiente: elegí un variador mayor o ajustá D_int / ΔP / q_esp."
        ),
    )
    _max_ntob = 6 if float(D_int.magnitude) <= 500.0 else 12
    sem_ntob = mch.semaforo_verificacion(
        mo,
        parametro="Cantidad de toberas equidistantes n (UNAM / EPN / Capello p. 204)",
        valor=n_tob,
        minimo=4,
        maximo=_max_ntob,
        decimales=0,
        ref_wiki="comparativa-cubilotes-didacticos-construidos",
        criterio_ok=(
            f"Distribución homogénea (rango 4–{_max_ntob} para Ø{D_int.magnitude:.0f} mm según EPN/UNAM/Capello)."
        ),
        criterio_alerta=(
            f"Con n < 4 se forman plastas frías en paredes opuestas (falla UNAM con 2 toberas); para Ø{D_int.magnitude:.0f} mm se recomienda hasta {_max_ntob} toberas."
        ),
    )

    sem_bayona_dint = mch.semaforo_verificacion(
        mo,
        parametro="[TP Cátedra Ravalle/Bayona] Diámetro interno D_int (0,5–1,0 m)",
        valor=D_int,
        minimo=500.0,
        maximo=1000.0,
        unidad="mm",
        decimales=0,
        ref_wiki="requisitos-prof-bayona",
        criterio_ok="Cumple el rango orientativo del TP Experimental (500–1000 mm). Verificá que el variador elegido cubra la potencia de soplado.",
        criterio_alerta=(
            f"Fuera del rango orientativo del TP (500–1000 mm). Con D_int = {D_int.magnitude:.0f} mm se prioriza compatibilidad con el variador disponible de {P_variador_hp:g} HP; definir criterio definitivo con la cátedra."
        ),
    )
    sem_bayona_alt = mch.semaforo_verificacion(
        mo,
        parametro="[TP Cátedra Ravalle/Bayona] Altura del horno / virola l_cubilote (2–3 m)",
        valor=l_cubilote,
        minimo=2000.0,
        maximo=3000.0,
        unidad="mm",
        decimales=0,
        ref_wiki="requisitos-prof-bayona",
        criterio_ok=(
            f"Altura de virola dentro del rango educativo 2–3 m ({l_cubilote.magnitude / 1000:.2f} m; altura total con patas y campana: {h_total_estructura.magnitude / 1000:.2f} m)."
        ),
        criterio_alerta=(
            f"Altura de virola ({l_cubilote.magnitude / 1000:.2f} m; total con patas y campana: {h_total_estructura.magnitude / 1000:.2f} m) fuera de la referencia educativa 2–3 m del TP."
        ),
    )
    sem_bayona_refr = mch.semaforo_verificacion(
        mo,
        parametro="[TP Cátedra Ravalle/Bayona] Espesor revestimiento refractario (10–15 cm)",
        valor=esp_refr,
        minimo=100.0,
        maximo=150.0,
        unidad="mm",
        decimales=0,
        ref_wiki="requisitos-prof-bayona",
        criterio_ok="Cumple el espesor orientativo del TP (100–150 mm, ladrillos refractarios de cuña silicosos + mortero).",
        criterio_alerta=(
            "Fuera de 100–150 mm (TP Ravalle/Bayona): en escala didáctica compacta (Ø290 mm) se adopta 64 mm (ladrillo de canto + 15 mm arena); para Ø500–1000 mm subir a 100–150+ mm."
        ),
    )
    sem_bayona_chapa = mch.semaforo_verificacion(
        mo,
        parametro="[TP Cátedra Ravalle/Bayona] Estructura externa en acero resistente (apunte Bayona: 10–12 mm en Ø800)",
        valor=esp_chapa,
        minimo=3.0,
        maximo=12.7,
        unidad="mm",
        decimales=2,
        ref_wiki="requisitos-prof-bayona",
        criterio_ok="Chapa de acero estructural comercial apta (3,2 mm en escala compacta; considerar 6,35–12 mm si se pasa a carcasa Ø800 mm de chacarita).",
        criterio_alerta="Espesor de chapa atípico (< 3,0 mm poco rígido ante temperatura y soldadura; > 12,7 mm sobredimensionado).",
    )
    sem_brida_llave = mch.semaforo_verificacion(
        mo,
        parametro="Brida_Virola_12 (soldada): despeje arandela ISO 7089 ↔ cordón soldadura y distancia al borde",
        valor=verif_montaje["despeje_llave_brida"],
        minimo=5.0,
        unidad="mm",
        decimales=1,
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        criterio_ok=(
            f"Arandela ISO 7089 libre frente al cordón z={cateto_soldadura_brida.magnitude:.0f} mm; sobrante de rosca = {verif_montaje['sobrante_rosca_bulon']:+.2f} mm (≥ 2 hilos); distancia al borde = {verif_montaje['dist_borde_brida']:.1f} mm ≥ {1.5*d_agujero_brida_virola.magnitude:.1f} mm."
        ),
        criterio_alerta="Aumentá ancho_brida_virola o reducí el diámetro del bulón para despejar la arandela ISO 7089 y el cordón de soldadura.",
    )
    sem_brida_guia = mch.semaforo_verificacion(
        mo,
        parametro="Despeje vertical Brida_Virola_12 ↔ guías y compuerta de carga abierta",
        valor=verif_montaje["margen_guia_virola"],
        minimo=45.0,
        unidad="mm",
        decimales=1,
        ref_wiki="dec-tapa-carga-guillotina",
        criterio_ok="Espacio libre amplio bajo la brida soldada superior para inserción y apriete de bulones sin interferir con guías ni compuerta abierta.",
        criterio_alerta="Despeje ajustado (< 45 mm) bajo Brida_Virola_12: aumentá l_cubilote para facilitar el montaje de bulones.",
    )
    sem_brida_aire = mch.semaforo_verificacion(
        mo,
        parametro="Despeje Brida_Entrada_Aire_14 (soldada) ↔ colector toroidal de caja de viento",
        valor=verif_montaje["despeje_brida_aire_cv"],
        minimo=20.0,
        unidad="mm",
        decimales=1,
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        criterio_ok="Conducto tangencial con proyección suficiente para soldar y abulonar Brida_Entrada_Aire_14 sin colisionar con la caja de viento.",
        criterio_alerta="Brida_Entrada_Aire_14 muy cerca del toroide (< 20 mm): aumentá l_boca_aire.",
    )
    resumen_criterios_tp = mo.callout(
        mo.md(
            "**Checklist cualitativo de consigna TP Experimental (`[[fuente-tp-integrador-horno-cubilote]]` / `[[requisitos-prof-bayona]]`):**  \n"
            "- **Componentes principales (§4.3):** Toberas ✅ · Puerta de carga superior ✅ · Salida metal fundido (piquera) ✅ · Salida escoria (escoriadero) ✅ · **Bridas desmontables soldadas (`12`, `13`, `14`)** ✅  \n"
            "- **Materiales y combustible (§4.1):** Ladrillos refractarios + estructura de acero + coque metalúrgico ✅  \n"
            "- **Pendientes de diseño didáctico, seguridad y entregables (§2, §4.4–4.7):** división intermedia de la cuba (opcional en consulta) 🟡 · ventanas de observación Pyrex 🟡 · ventilación laboratorio + EPP 🟡 · costos (materiales, mano de obra, indirectos y mantenimiento en ARS/USD/diésel) + manual operación/mantenimiento 🟡 *(registrados como tareas en `[[requisitos-prof-bayona]]`)*."
        ),
        kind="info",
    )

    mo.vstack(
        [
            mo.md("## Módulo 1: Memoria estilo Mathcad + Verificación con Fundamentos Atómicos"),
            eq1,
            eq2,
            eq3,
            eq4,
            eq5,
            eq6,
            mo.md("### Semáforos de verificación automática (Capello p. 206 + Tesis EPN 2009 / UNAM 1992 + Bridas Soldadas)"),
            sem_vel,
            sem_rel,
            sem_capello_vent,
            sem_inc_tob,
            sem_esb,
            sem_crisol,
            sem_pot,
            sem_ntob,
            sem_brida_llave,
            sem_brida_guia,
            sem_brida_aire,
            mo.md("### Cumplimiento de Lineamientos de Cátedra (TP Ravalle & Bayona — 16/04/2025)"),
            sem_bayona_dint,
            sem_bayona_alt,
            sem_bayona_refr,
            sem_bayona_chapa,
            resumen_criterios_tp,
        ]
    )


@app.cell
def _(
    D_ext_virola,
    D_int_virola,
    a_boca_carga,
    a_escoriadero,
    adop_cano,
    angulo_toberas,
    cateto_soldadura_brida,
    cateto_soldadura_brida_sec,
    d_agujero_brida_aire,
    d_agujero_brida_chimenea,
    d_agujero_brida_virola,
    d_base_patas,
    d_bulon_brida_aire,
    d_bulon_brida_chimenea,
    d_bulon_brida_virola,
    d_chimenea,
    d_colada,
    d_escoriadero,
    d_ext_brida_aire,
    d_ext_brida_chimenea,
    d_ext_brida_virola,
    d_patas,
    d_piso_patas,
    d_tob_ext_adop,
    dbc_brida_aire,
    dbc_brida_chimenea,
    dbc_brida_virola,
    dd_chapa,
    dd_refractario,
    e_brida_aire,
    e_brida_chimenea,
    e_brida_virola,
    e_campana,
    e_tapa_carga,
    e_tapa_fondo,
    esp_arena,
    esp_chapa,
    esp_refr,
    h_cuello_chimenea,
    h_patas,
    h_pollera_campana,
    h_total_campana,
    l_bisagra_fondo,
    l_boca_carga,
    l_campana,
    l_cubilote,
    l_guia_carga,
    l_tobera,
    lado_abertura_fondo,
    luz_guia_carga,
    mch,
    mo,
    n_bulones_brida_aire,
    n_bulones_brida_chimenea,
    n_bulones_brida_virola,
    verif_montaje,
):
    # Slide 3 — Módulo 3: Adopción Comercial Trazable + Derivación Constructiva Completa (17 Piezas CAD)
    tarj_cano = mch.tarjeta_adopcion_comercial(
        mo,
        titulo="Toberas de inyección de aire (IRAM 2502 / ASTM A53 Sch 40)",
        resultado_adop=adop_cano,
        ref_wiki="relacion-area-toberas",
    )

    resumen_virola = mo.callout(
        mo.md(
            f"**Capas radiales y carcasa adoptadas para el CAD:**  \n"
            f"- **Agujero de alojamiento de tobera en virola (`d_ext_tobera`):** `{d_tob_ext_adop.magnitude:.1f} mm` *(Ø exterior real del {adop_cano['designacion']}, inclinación `{angulo_toberas:.1f}°↓`)*  \n"
            f"- **Pared refractaria (`esp_refractario`):** `{esp_refr.magnitude:.0f} mm` — *{dd_refractario.selected_key}*  \n"
            f"- **Junta dilatación arena seca (`esp_arena_dilatacion`):** `{esp_arena.magnitude:.0f} mm` *(Capello Cap. XII / EPN p. 62)*  \n"
            f"- **Chapa virola (`esp_chapa_virola`):** `{esp_chapa.magnitude:.2f} mm` — *{dd_chapa.selected_key}*  \n"
            f"- **Diámetros de carcasa (`d_int_virola` / `d_ext_virola`):** **`{D_int_virola.magnitude:.1f} mm` / `{D_ext_virola.magnitude:.1f} mm`**"
        ),
        kind="neutral",
    )

    tabla_cad_derivado = mo.callout(
        mo.md(
            f"**Parámetros constructivos derivados para las 17 piezas FreeCAD (`parametros_calculados.json`):**\n\n"
            f"| Subconjunto | Parámetros adoptados (SSOT Marimo → FreeCAD) |\n"
            f"|---|---|\n"
            f"| **Virola (`01`)** | Altura total `l_cubilote = {l_cubilote.magnitude:.0f} mm` · Boca carga `l_boca_carga = {l_boca_carga.magnitude:.0f}×{l_boca_carga.magnitude:.0f} mm` en `Z = {a_boca_carga.magnitude:.0f} mm` |\n"
            f"| **Campana (`02`)** | Pollera inf. `{h_pollera_campana.magnitude:.0f} mm` + cono `h = {l_campana.magnitude:.0f} mm` + cuello chimenea `{h_cuello_chimenea.magnitude:.0f} mm` (`H_tot = {h_total_campana.magnitude:.0f} mm`), salida `Ø{d_chimenea.magnitude:.0f} mm`, `e = {e_campana.magnitude:.1f} mm` |\n"
            f"| **Bridas abulonadas SOLDADAS (`12`/`13`/`14`)** | **`12` Virola↔Campana (×2 soldadas):** `Øext {d_ext_brida_virola.magnitude:.1f}` · `DBC {dbc_brida_virola.magnitude:.1f}` · `e={e_brida_virola.magnitude:.2f} mm` · `{n_bulones_brida_virola}×Ø{d_agujero_brida_virola.magnitude:.1f}` (`M{d_bulon_brida_virola.magnitude:.0f}`) · **filete continuo `z={cateto_soldadura_brida.magnitude:.0f} mm` IRAM 4536** <br/> **`13` Chimenea (×1 soldada):** `Øext {d_ext_brida_chimenea.magnitude:.1f}` · `DBC {dbc_brida_chimenea.magnitude:.1f}` · `e={e_brida_chimenea.magnitude:.2f} mm` · `{n_bulones_brida_chimenea}×Ø{d_agujero_brida_chimenea.magnitude:.1f}` (`M{d_bulon_brida_chimenea.magnitude:.0f}`) · **filete `z={cateto_soldadura_brida_sec.magnitude:.0f} mm`** <br/> **`14` Entrada Aire (×1 soldada):** `Øext {d_ext_brida_aire.magnitude:.1f}` · `DBC {dbc_brida_aire.magnitude:.1f}` · `e={e_brida_aire.magnitude:.2f} mm` · `{n_bulones_brida_aire}×Ø{d_agujero_brida_aire.magnitude:.1f}` (`M{d_bulon_brida_aire.magnitude:.0f}`) · **filete `z={cateto_soldadura_brida_sec.magnitude:.0f} mm`** |\n"
            f"| **Fondo y puertas (`04`/`05`/`06A..D`)** | Abertura cuadrada `lado_abertura_fondo = {lado_abertura_fondo.magnitude:.0f}×{lado_abertura_fondo.magnitude:.0f} mm` (2 puertas `{lado_abertura_fondo.magnitude/2:.0f}×{lado_abertura_fondo.magnitude:.0f}×{e_tapa_fondo.magnitude:.0f} mm` del mismo chapón) · 4 bisagras `L = {l_bisagra_fondo.magnitude:.0f} mm` |\n"
            f"| **Patas (`03`)** | 4 patas a `45°/135°/225°/315°` (frente y escoriadero libres), `h_patas = {h_patas.magnitude:.0f} mm`, `Ø{d_patas.magnitude:.1f} mm`, `Øbase = {d_base_patas.magnitude:.1f} mm` / `Øpiso = {d_piso_patas.magnitude:.1f} mm` |\n"
            f"| **Colada, escoriadero (`07`/`08`), toberas (`09`) y carga (`10`/`11`)** | Piquera `Ø{d_colada.magnitude:.0f} mm` (`-Y`, 10°) · Escoriadero `Ø{d_escoriadero.magnitude:.0f} mm` (`+X`, `Z = {a_escoriadero.magnitude:.0f} mm`, 10°) · Tapa carga `e = {e_tapa_carga.magnitude:.2f} mm` · Guías `L = {l_guia_carga.magnitude:.0f} mm`, luz `{luz_guia_carga.magnitude:.1f} mm` · Caños tobera `L = {l_tobera.magnitude:.0f} mm` (`{angulo_toberas:.1f}°↓`) |"
        ),
        kind="info",
    )

    _nota_ovr = (
        f"  \n- **Ediciones manuales activas desde resumen final (Slide 6):** `{verif_montaje['n_overrides']}` parámetro(s)"
        if verif_montaje.get("n_overrides", 0) > 0
        else ""
    )
    verif_cad = mo.callout(
        mo.md(
            f"**Verificaciones Mecánicas, de Soldadura y Montaje (100 % calculadas en Marimo):**  \n"
            f"- **Apoyo del refractario en las 4 esquinas del aro cuadrado:** margen **`{verif_montaje['margen_apoyo_refr']:+.1f} mm`** *(100 % apoyado si > 0)*  \n"
            f"- **Luz libre al piso con puertas abatidas a -90°:** **`{verif_montaje['luz_piso_puerta']:.0f} mm`**  \n"
            f"- **Despeje vertical Caja de Viento ↔ Escoriadero:** **`{verif_montaje['despeje_cv_esc']:+.1f} mm`**  \n"
            f"- **Margen libre bajo `Brida_Virola_12` soldada ↔ guías de carga:** **`{verif_montaje['margen_guia_virola']:+.1f} mm`** · despeje llave en brida: **`{verif_montaje['despeje_llave_brida']:+.1f} mm`**  \n"
            f"- **Despeje `Brida_Entrada_Aire_14` soldada ↔ colector caja de viento:** **`{verif_montaje['despeje_brida_aire_cv']:+.1f} mm`** · despeje radial compuerta: **`{verif_montaje['dy_tapa']:.0f} mm`** · bisagras: **`Y = ±{verif_montaje['y_bis']:.1f} mm`**{_nota_ovr}"
        ),
        kind="success"
        if min(
            verif_montaje["margen_apoyo_refr"],
            verif_montaje["despeje_cv_esc"],
            verif_montaje["margen_guia_virola"],
            verif_montaje["despeje_brida_aire_cv"],
            verif_montaje["despeje_llave_brida"],
        )
        > 0
        else "warn",
    )

    mo.vstack(
        [
            mo.md("## Módulo 3: Puente Cálculo Teórico → Estándar Comercial Argentino y CAD"),
            tarj_cano,
            resumen_virola,
            tabla_cad_derivado,
            verif_cad,
        ]
    )


@app.cell
def _(
    D_int,
    H_util,
    VALORES_FREECAD,
    ancho_brida_virola,
    angulo_toberas,
    cateto_soldadura_brida,
    d_tob_adop,
    e_brida_virola,
    esp_arena,
    esp_chapa,
    esp_refr,
    get_d_int,
    get_esbeltez,
    h_crisol,
    mch,
    mo,
    n_tob,
    nombre_tema,
    set_d_int,
    set_esbeltez,
):
    # Slide 4 — Módulo 2 + Módulo 4: Croquis Técnico SVG en vivo + Ajuste fino sincronizado al costado
    ctrl_d_fino = mch.controles_sincronizados(
        mo,
        get_d_int,
        set_d_int,
        "D_int",
        160,
        1600,
        paso_grueso=10,
        paso_fino=1,
        unidad="mm",
        valor_freecad=VALORES_FREECAD["d_int_crisol"],
        decimales_fc=0,
    )
    ctrl_esb_fino = mch.controles_sincronizados(
        mo,
        get_esbeltez,
        set_esbeltez,
        "Esbeltez H_util/D_int",
        3.0,
        7.5,
        paso_grueso=0.2,
        paso_fino=0.05,
        valor_freecad=VALORES_FREECAD["esbeltez_cuba"],
        decimales_fc=2,
    )

    croquis_svg = mch.croquis_corte_cubilote_svg(
        d_int_mm=D_int.magnitude,
        esp_refr_mm=esp_refr.magnitude,
        esp_chapa_mm=esp_chapa.magnitude,
        h_crisol_mm=h_crisol.magnitude,
        h_util_mm=H_util.magnitude,
        d_tobera_mm=d_tob_adop.magnitude,
        n_toberas=n_tob,
        tema=nombre_tema,
        esp_arena_mm=esp_arena.magnitude,
        angulo_toberas_deg=angulo_toberas,
        ancho_brida_mm=ancho_brida_virola.magnitude,
        e_brida_mm=e_brida_virola.magnitude,
        cateto_sold_mm=cateto_soldadura_brida.magnitude,
    )

    panel_derecho_svg = mo.vstack(
        [
            mo.md("### Ajuste fino geométrico\n*(Sincronizado con toda la memoria)*"),
            ctrl_d_fino.panel_lateral,
            ctrl_esb_fino.panel_lateral,
            mo.md(
                "*Pasá el mouse sobre las zonas del corte técnico (virola, refractario, crisol, bridas soldadas y toberas inclinadas) para inspeccionar cada elemento.*"
            ),
        ],
        gap=0.75,
    )

    mo.vstack(
        [
            mo.md("## Módulo 2 + 4: Croquis Técnico SVG Paramétrico en Vivo + Controles Sincronizados"),
            mo.hstack([croquis_svg.to_html(mo), panel_derecho_svg], align="center", widths=[0.65, 0.35], gap=2),
        ]
    )
    return (croquis_svg,)


@app.cell
def _(
    D_int,
    P_soplador_hp,
    P_variador_hp,
    Q_aire,
    VALORES_FREECAD,
    adop_cano,
    angulo_toberas,
    d_tob_adop,
    d_tob_teo,
    get_q_esp,
    get_r_tob,
    mch,
    mo,
    n_tob,
    nombre_tema,
    np,
    paleta,
    plt,
    r_tob,
    rel_tob_salida_vent,
    set_q_esp,
    set_r_tob,
    v_tob_real,
):
    # Slide 5 — Curvas paramétricas (adaptables hasta Ø1600 mm) + Diagrama Mermaid reactivo + Ajuste fino
    ctrl_r_fino = mch.controles_sincronizados(
        mo,
        get_r_tob,
        set_r_tob,
        "Relación A_tob / A_horno",
        0.10,
        0.32,
        paso_grueso=0.02,
        paso_fino=0.005,
        valor_freecad=VALORES_FREECAD["r_tob_objetivo"],
        decimales_fc=3,
    )
    ctrl_q_fino = mch.controles_sincronizados(
        mo,
        get_q_esp,
        set_q_esp,
        "Caudal esp. q_esp",
        50,
        180,
        paso_grueso=5,
        paso_fino=1,
        unidad="m³/(min·m²)",
        valor_freecad=VALORES_FREECAD["q_esp_aire"],
        decimales_fc=0,
    )

    _d_cur = float(D_int.magnitude)
    if _d_cur <= 450.0:
        _x_min, _x_max = 160.0, 460.0
    elif _d_cur <= 900.0:
        _x_min, _x_max = 160.0, 1000.0
    else:
        _x_min, _x_max = 160.0, max(1650.0, _d_cur * 1.08)

    d_rango = np.linspace(_x_min, _x_max, 160)
    a_rango = np.pi * (d_rango / 2) ** 2
    d_tob_curva = 2 * np.sqrt((r_tob * a_rango / n_tob) / np.pi)

    fig, ax = plt.subplots(figsize=(6.8, 4.1))
    st0 = mch.estilo_serie(nombre_tema, 0)
    st1 = mch.estilo_serie(nombre_tema, 1)
    st2 = mch.estilo_serie(nombre_tema, 2)
    ax.plot(
        d_rango,
        d_tob_curva,
        color=st0["color"],
        linestyle=st0["linestyle"],
        linewidth=st0["linewidth"],
        label=f"Ø teórico ({n_tob} tob., r={r_tob:.3f})",
        zorder=3,
    )

    _y_top = max(float(d_tob_curva.max()), float(d_tob_adop.magnitude) * 1.12)
    _y_bot = max(15.0, float(d_tob_curva.min()) * 0.85)
    _y_mid = 0.5 * (_y_top + _y_bot)
    _min_sep = (_y_top - _y_bot) * 0.06
    _ultimo_y_izq = -1e9
    _ultimo_y_der = -1e9
    for it in mch.CATALOGOS_COMERCIALES_AR["canos_acero_sch40"]:
        _di = float(it["d_int_mm"])
        if _y_bot <= _di <= _y_top * 1.04:
            ax.axhline(_di, color=paleta["gris"], linestyle=":", linewidth=0.85, zorder=1)
            _etq_cano = it["designacion"].split(" Sch")[0]
            # Colocar etiquetas en la zona vacía respecto a la curva ascendente (arriba->izq, abajo->der)
            if _di >= _y_mid:
                if (_di - _ultimo_y_izq) >= _min_sep:
                    ax.text(
                        _x_min + (_x_max - _x_min) * 0.015,
                        _di + (_y_top - _y_bot) * 0.010,
                        _etq_cano,
                        fontsize=7.8,
                        color=paleta["gris"],
                        ha="left",
                        va="bottom",
                        bbox=dict(boxstyle="round,pad=0.14", facecolor=paleta["fondo"], edgecolor="none", alpha=0.88),
                        zorder=4,
                    )
                    _ultimo_y_izq = _di
            else:
                if (_di - _ultimo_y_der) >= _min_sep:
                    ax.text(
                        _x_max - (_x_max - _x_min) * 0.015,
                        _di + (_y_top - _y_bot) * 0.010,
                        _etq_cano,
                        fontsize=7.8,
                        color=paleta["gris"],
                        ha="right",
                        va="bottom",
                        bbox=dict(boxstyle="round,pad=0.14", facecolor=paleta["fondo"], edgecolor="none", alpha=0.88),
                        zorder=4,
                    )
                    _ultimo_y_der = _di

    ax.scatter(
        [D_int.magnitude],
        [d_tob_teo.magnitude],
        color=st2["color"],
        marker="^",
        s=st2["markersize"] ** 2 * 1.5,
        zorder=5,
        label=f"Teórico ({d_tob_teo.magnitude:.1f} mm)",
    )
    ax.scatter(
        [D_int.magnitude],
        [d_tob_adop.magnitude],
        color=st1["color"],
        marker="s",
        s=st1["markersize"] ** 2 * 1.6,
        zorder=6,
        label=f"Adoptado Sch 40 ({d_tob_adop.magnitude:.1f} mm)",
    )
    ax.set_xlim(_x_min - (_x_max - _x_min) * 0.03, _x_max + (_x_max - _x_min) * 0.03)
    ax.set_ylim(_y_bot * 0.94, _y_top * 1.09)
    ax.set_xlabel("Diámetro interno del crisol D_int [mm]")
    ax.set_ylabel("Diámetro interno de tobera [mm]")
    ax.set_title('Escalones comerciales Sch 40 (3/4"–16") vs Curva teórica', color=paleta["titulo"], pad=30)
    ax.grid(True)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.015),
        ncol=3,
        fontsize=8.0,
        frameon=True,
        facecolor=paleta["superficie"],
        edgecolor=paleta["borde"],
        columnspacing=1.0,
        handletextpad=0.45,
        borderpad=0.45,
    )
    fig.tight_layout()

    est_s = "ok" if P_soplador_hp <= P_variador_hp else "alerta"
    est_c = "cian" if rel_tob_salida_vent >= 2.0 else "alerta"
    est_z = "ok" if 12.0 <= v_tob_real.magnitude <= 25.0 else "alerta"
    desig_segura = mch.etiqueta_mermaid(adop_cano["designacion"])
    diagrama_mermaid_str = f"""flowchart LR
    S["Soplador ({P_soplador_hp:.2f} / {P_variador_hp:g} HP)<br/>Q = {Q_aire.magnitude:.2f} m³/min"] --> C["{desig_segura}<br/>{n_tob} × Ø{d_tob_adop.magnitude:.1f} mm ({angulo_toberas:.1f}°↓) · k={rel_tob_salida_vent:.2f}×"]
    C --> Z["Zona de Fusión<br/>v = {v_tob_real.magnitude:.1f} m/s"]
    style S {mch.estilo_mermaid_nodo(nombre_tema, est_s)}
    style C {mch.estilo_mermaid_nodo(nombre_tema, est_c)}
    style Z {mch.estilo_mermaid_nodo(nombre_tema, est_z)}"""

    mo.vstack(
        [
            mo.md("## Sensibilidad Comercial y Flujo Reactivo Mermaid"),
            mo.hstack(
                [
                    mo.vstack([fig, mo.mermaid(diagrama_mermaid_str)]),
                    mo.vstack(
                        [
                            mo.md("### Ajuste fino aerodinámico"),
                            ctrl_r_fino.panel_lateral,
                            ctrl_q_fino.panel_lateral,
                        ],
                        gap=0.75,
                    ),
                ],
                align="center",
                widths=[0.64, 0.36],
                gap=2,
            ),
        ]
    )
    return (diagrama_mermaid_str,)


@app.cell
def _(
    A_caja_viento,
    A_conducto,
    A_salida_vent,
    D_ext_virola,
    D_int,
    H_util,
    P_soplador_hp,
    P_soplador_kw,
    P_variador_hp,
    Q_aire,
    Q_aire_m3h,
    W_fusion_kgh,
    angulo_toberas,
    dP_soplado_mmca,
    d_conducto,
    d_salida_vent,
    d_salida_vent_max,
    d_tob_adop,
    esp_arena,
    esp_chapa,
    esp_refr,
    h_crisol,
    h_total_estructura,
    l_cubilote,
    mo,
    n_tob,
    r_tob_real,
    ref_capello,
    rel_h_crisol,
    rel_tob_salida_vent,
):
    # Slide 5B — Validación Experimental (EPN 2009 + UNAM 1992 + Capello T. XIX + Consigna TP Cátedra)
    _h_tot_boca = h_crisol.magnitude + H_util.magnitude
    tabla_benchmark = f"""
    ## Módulo 4B: Validación Experimental (`EPN 2009` + `UNAM 1992` + `Capello T. XIX` + `TP Ravalle/Bayona`), Soplador (`≤ {P_variador_hp:g} HP`) y Operación

    Comparativa en vivo del **diseño actual** frente a cubilotes didácticos probados en caliente (`[[comparativa-cubilotes-didacticos-construidos]]`), **Capello Tabla XIX** y la **consigna oficial del TP** (`[[requisitos-prof-bayona]]`):

    | Parámetro | **Tu diseño (en vivo)** | TP Cátedra (Ravalle/Bayona) | EPN Quito (2009) | UNAM México (1992) | Capello T. XIX (ref. `Ø{ref_capello['d_i']}`) |
    |---|---:|---:|---:|---:|---:|
    | **Diámetro interno $D_{{int}}$** | **`{D_int.magnitude:.0f} mm`** | `500–1000 mm` | `230 mm` | `254 mm` | `{ref_capello['d_i']} mm` |
    | **Diámetro exterior $D_{{ext}}$** | **`{D_ext_virola.magnitude:.1f} mm`** | `±800 mm` *(apunte)* | `480 mm` | `508 mm` | `{ref_capello['d_e']} mm` |
    | **Chapa / Refract. + Arena** | **`{esp_chapa.magnitude:.1f} / {esp_refr.magnitude:.0f}+{esp_arena.magnitude:.0f} mm`** | `Acero (10–12*) / 100–150 mm` | `3 / 97+25 mm` | `12,7 / 114 mm` | `s = {ref_capello['s_rev']} mm` |
    | **Altura crisol $h_{{crisol}}$ ($h/D$)** | **`{h_crisol.magnitude:.0f} mm` (`{rel_h_crisol:.2f}`)** | Según diseño | `180 mm` (`0,78`) | `305–380 mm` (`1,2–1,5`) | `0,6–0,8 · D` |
    | **Altura virola / total (boca carga)** | **`{l_cubilote.magnitude:.0f}` / `{h_total_estructura.magnitude:.0f} mm`** *(`{_h_tot_boca:.0f}`)* | `2000–3000 mm` (`2–3 m`) | `1380 mm` *(boca)* | `2040 mm` *(boca)* | `H = {ref_capello['H']} mm` (`C={ref_capello['C']:.1f}`) |
    | **Toberas ($n$ y $A_{{tob}}/A_{{horno}}$)** | **`{n_tob}` (`{r_tob_real*100:.1f} %`, `{angulo_toberas:.1f}°↓`)** | Con mirillas Pyrex | `4` (`20,0 %`) | `6` (`16,7 %`) | `16–25 %` (`≥ 2×` vent.) |
    | **Aire / Presión / Potencia** | **`{Q_aire.magnitude:.1f} m³/min` · `{dP_soplado_mmca:.0f} mmCA` · `{P_soplador_hp:.2f} HP`** | Variador `2 HP` *(apunte)* | Didáctico | Didáctico | `{ref_capello['Q']} m³/min` · `{ref_capello['p_cm']} cmH₂O` · `{ref_capello['pot_cv']} CV` |
    | **Producción / Arquitectura** | **`~{W_fusion_kgh:.0f} kg/h`** | Pequeño y desmontable | Didáctico (desmont.) | `~100 kg/h` | `{ref_capello['prod']} kg/h` |
    """

    _ok_capello_v = rel_tob_salida_vent >= 2.0
    _ok_sopl = P_soplador_hp <= P_variador_hp
    caja_y_soplador = mo.callout(
        mo.md(
            f"**Dimensionamiento de Caja de Viento, Conducto, Comprobación Capello p. 206 y Ventilador:**  \n"
            f"- **Sección caja de viento anular rectangular (`2,15 × A_tob,real`):** **`{A_caja_viento.magnitude:.1f} cm²`** *(UNAM p. 63: rango `2,0–2,5 × A_tt`)*  \n"
            f"- **Conducto circular recto (`1,15 × A_tob,real`, entrada tangencial):** **`{A_conducto.magnitude:.1f} cm²`** → **`Ø {d_conducto.magnitude:.0f} mm`** *(EPN p. 50)*  \n"
            f"- **Comprobación Capello p. 206 (toberas ≥ 2× boca expelente):** boca `Ø {d_salida_vent.magnitude:.0f} mm` (`{A_salida_vent.magnitude:.1f} cm²`) → relación **`{rel_tob_salida_vent:.2f}×`** {'✅' if _ok_capello_v else '⚠️'} *(Ø máx. boca expelente: `{d_salida_vent_max.magnitude:.1f} mm` · inclinación toberas: `{angulo_toberas:.1f}°↓`)*  \n"
            f"- **Caudal de aire requerido:** **`{Q_aire.magnitude:.2f} m³/min`** (**`{Q_aire_m3h.magnitude:.0f} m³/h`**) a **`{dP_soplado_mmca:.0f} mmCA`**  \n"
            f"- **Potencia estimada en eje (η = 60 %):** **`{P_soplador_hp:.2f} HP`** (`{P_soplador_kw:.2f} kW`) — **Variador configurado: `{P_variador_hp:g} HP`** {'✅' if _ok_sopl else '⚠️'} *(ver `[[fuente-catalogo-chicago-blower]]`: Series D53 / D99 SW / D2300B)*"
        ),
        kind="info" if (_ok_sopl and _ok_capello_v) else ("warn" if _ok_sopl else "danger"),
    )

    checklist_op = mo.callout(
        mo.md(
            f"**Checklist Operativo Didáctico (`[[lecciones-arranque-operacion-cubilotes-pequenos]]` y `[[precalentamiento-aire-y-cuba-desmontable-didactico]]`):**  \n"
            f"- **Granulometría máxima del coque:** **`≤ {d_tob_adop.magnitude:.0f} mm`** *(no superar Ø interno de tobera para evitar taponamiento — UNAM p. 88; usar coque `≥90–95 %` C fijo)*  \n"
            f"- **Chatarra recomendada en primeras hornadas:** fundición gris común troceada a **`1\"–2\"`** *(evitar camisas de motor aleadas al inicio — UNAM p. 88)*  \n"
            f"- **Dilatación refractaria:** prever **`15–20 mm`** de arena seca o diatomita entre ladrillo y virola *(Capello Cap. XII / EPN p. 62)*  \n"
            f"- **Arranque y seguridad:** dejar fluir el primer metal para calentar solera, prever lanza de O₂ en aire frío, cubrir piso bajo solera con **arena seca** y operar con **mín. 4 personas** *(EPN pp. 179–180)*  \n"
            f"- **Mejora modular futura:** precalentar aire a `300 °C` ahorró **`30 %` de coque** en EPN (2009); prever brida tangencial y cuba desmontable abulonada."
        ),
        kind="neutral",
    )

    mo.vstack([mo.md(tabla_benchmark), caja_y_soplador, checklist_op])


@app.cell
def _(
    A_caja_viento,
    D_ext_virola,
    D_int,
    D_int_virola,
    H_util,
    P_soplador_hp,
    P_variador_hp,
    a_boca_carga,
    a_escoriadero,
    adop_cano,
    ancho_brida_aire,
    ancho_brida_chimenea,
    ancho_brida_virola,
    ang_desfase_bulones_aire,
    ang_desfase_bulones_chimenea,
    ang_desfase_bulones_virola,
    angulo_colada,
    angulo_escoriadero,
    angulo_toberas,
    cad_extra,
    cateto_soldadura_brida,
    cateto_soldadura_brida_sec,
    dP_soplado_mmca,
    d_agujero_brida_aire,
    d_agujero_brida_chimenea,
    d_agujero_brida_virola,
    d_base_patas,
    d_bulon_brida_aire,
    d_bulon_brida_chimenea,
    d_bulon_brida_virola,
    d_chimenea,
    d_colada,
    d_conducto,
    d_escoriadero,
    d_ext_arandela_virola,
    d_ext_brida_aire,
    d_ext_brida_chimenea,
    d_ext_brida_virola,
    d_int_arandela_virola,
    d_int_brida_aire,
    d_int_brida_chimenea,
    d_int_brida_virola,
    d_nucleo_tuerca_virola,
    d_oreja_fondo,
    d_patas,
    d_perno_bisagra,
    d_piso_patas,
    d_salida_vent,
    d_tob_adop,
    d_tob_ext_adop,
    d_tob_teo,
    dbc_brida_aire,
    dbc_brida_chimenea,
    dbc_brida_virola,
    dd_chapa,
    dd_refractario,
    dd_variador,
    dx_agarre_carga,
    e_arandela_bisagra,
    e_brida_aire,
    e_brida_chimenea,
    e_brida_virola,
    e_caja_viento,
    e_campana,
    e_canal,
    e_planchuela_bisagra,
    e_tapa_carga,
    e_tapa_fondo,
    esbeltez_real,
    esp_arena,
    esp_chapa,
    esp_refr,
    h_arandela_virola,
    h_crisol,
    h_cuello_chimenea,
    h_patas,
    h_pollera_campana,
    h_total_campana,
    h_total_estructura,
    holgura_calce_brida,
    k_cabeza_bulon_virola,
    l_bisagra_fondo,
    l_boca_carga,
    l_bulon_brida_virola,
    l_campana,
    l_canal_colada,
    l_canal_escoriadero,
    l_cubilote,
    l_guia_carga,
    l_planchuela_bisagra,
    l_tobera,
    lado_abertura_fondo,
    luz_guia_carga,
    m_tuerca_virola,
    mch,
    n_bulones_brida_aire,
    n_bulones_brida_chimenea,
    n_bulones_brida_virola,
    n_tob,
    paso_bulon_virola,
    q_esp,
    r_dbc_brida_virola,
    r_tob,
    r_vastago_bisagra,
    s_hex_bulon_virola,
    z_arandela_inf_virola,
    z_arandela_sup_virola,
    z_asiento_cabeza_bulon,
    z_asiento_tuerca_virola,
):
    # Construcción del Registro Trazable para FreeCAD + Obsidian (Fuente Única de Verdad para las 17 piezas)
    reg = mch.RegistroMemoria(
        nombre_memoria="MC_01_Demo_Integral_Cubilote",
        titulo="MC-01: Predimensionamiento Geométrico, Toberas, Soplador y Constructivo del Cubilote Didáctico",
        archivo_py=__file__,
        proyecto="horno_cubilote",
    )
    reg.registrar(
        alias="d_int_crisol",
        valor_adoptado=D_int,
        unidad="mm",
        descripcion="Diámetro interno libre del revestimiento refractario (Capello T. XIX: hasta 1600 mm)",
        ref_wiki="comparativa-cubilotes-didacticos-construidos",
        piezas_destino=["Cuerpo_Cubilote_01", "Aro_Fondo_04", "Puerta_Fondo_05"],
    )
    reg.registrar(
        alias="esbeltez_cuba",
        valor_adoptado=esbeltez_real,
        unidad="",
        descripcion="Relación de esbeltez útil H_util / D_int (Capello T. XIX: 5,0–7,0)",
        ref_wiki="esbeltez-altura-util-cubilote",
        piezas_destino=["Cuerpo_Cubilote_01"],
    )
    reg.registrar(
        alias="r_tob_objetivo",
        valor_adoptado=r_tob,
        unidad="",
        descripcion="Relación teórica objetivo A_tob / A_horno (rango clásico 0,15–0,25)",
        ref_wiki="relacion-area-toberas",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="q_esp_aire",
        valor_adoptado=q_esp.magnitude,
        unidad="m³/(min·m²)",
        descripcion="Caudal específico de aire comburente por m² de sección de crisol",
        ref_wiki="velocidad-aire-toberas",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="p_variador_hp",
        valor_adoptado=P_variador_hp,
        unidad="HP",
        descripcion="Potencia nominal del variador de velocidad configurado",
        designacion_comercial=dd_variador.selected_key,
        ref_wiki="fuente-catalogo-chicago-blower",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="dp_soplado_mmca",
        valor_adoptado=dP_soplado_mmca,
        unidad="mmCA",
        descripcion="Presión estática de soplado adoptada (Capello T. XIX: 200–1100 mmCA)",
        ref_wiki="presion-soplado-ventiladores",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="d_salida_ventilador",
        valor_adoptado=d_salida_vent,
        unidad="mm",
        descripcion="Diámetro equivalente de boca expelente del ventilador (Capello p. 206: A_tob ≥ 2×A_sal)",
        ref_wiki="fuente-tecnologia-fundicion-capello",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="angulo_toberas",
        valor_adoptado=angulo_toberas,
        unidad="",
        descripcion="Inclinación descendente de toberas hacia el interior [deg] (Capello p. 206, anti-reflujo)",
        ref_wiki="fuente-tecnologia-fundicion-capello",
        piezas_destino=["Cuerpo_Cubilote_01", "Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="esp_refractario",
        valor_adoptado=esp_refr,
        unidad="mm",
        descripcion="Espesor radial de pared refractaria",
        designacion_comercial=dd_refractario.selected_key,
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Cuerpo_Cubilote_01", "Aro_Fondo_04"],
    )
    reg.registrar(
        alias="esp_arena_dilatacion",
        valor_adoptado=esp_arena,
        unidad="mm",
        descripcion="Holgura radial de arena seca para dilatación térmica del refractario",
        ref_wiki="ladrillos-refractarios-cuna-silicosos",
        piezas_destino=["Cuerpo_Cubilote_01", "Aro_Fondo_04"],
    )
    reg.registrar(
        alias="esp_chapa_virola",
        valor_adoptado=esp_chapa,
        unidad="mm",
        descripcion="Espesor radial de chapa de acero de la carcasa exterior",
        designacion_comercial=dd_chapa.selected_key,
        ref_wiki="comparativa-cubilotes-didacticos-construidos",
        piezas_destino=["Cuerpo_Cubilote_01", "Campana_Chimenea_02"],
    )
    reg.registrar(
        alias="d_int_virola",
        valor_adoptado=D_int_virola,
        unidad="mm",
        descripcion="Diámetro interior de la virola metálica (D_int + 2*(refractario + arena))",
        ref_wiki="comparativa-cubilotes-didacticos-construidos",
        piezas_destino=["Cuerpo_Cubilote_01", "Campana_Chimenea_02"],
    )
    reg.registrar(
        alias="d_ext_virola",
        valor_adoptado=D_ext_virola,
        unidad="mm",
        descripcion="Diámetro exterior nominal de la virola metálica (incluye junta de arena)",
        ref_wiki="comparativa-cubilotes-didacticos-construidos",
        piezas_destino=[
            "Cuerpo_Cubilote_01",
            "Campana_Chimenea_02",
            "Aro_Fondo_04",
            "Caja_Viento_Toberas_09",
            "Tapa_Boca_Carga_10",
        ],
    )
    reg.registrar(
        alias="h_crisol",
        valor_adoptado=h_crisol,
        unidad="mm",
        descripcion="Altura desde solera Z=0 hasta eje de toberas (<= 1.5*D_int)",
        ref_wiki="lecciones-arranque-operacion-cubilotes-pequenos",
        piezas_destino=["Cuerpo_Cubilote_01"],
    )
    reg.registrar(
        alias="h_util_cuba",
        valor_adoptado=H_util,
        unidad="mm",
        descripcion="Altura útil desde eje de toberas hasta borde inferior de boca de carga",
        ref_wiki="esbeltez-altura-util-cubilote",
        piezas_destino=["Cuerpo_Cubilote_01"],
    )
    reg.registrar(
        alias="a_boca_carga",
        valor_adoptado=a_boca_carga,
        unidad="mm",
        descripcion="Cota Z inferior de la boca de carga (h_crisol + h_util_cuba)",
        ref_wiki="altura-puerta-carga-cubilote",
        piezas_destino=["Cuerpo_Cubilote_01"],
    )
    reg.registrar(
        alias="l_boca_carga",
        valor_adoptado=l_boca_carga,
        unidad="mm",
        descripcion="Lado de la abertura cuadrada de carga y compuerta (~0.75*D_int)",
        ref_wiki="dec-tapa-carga-guillotina",
        piezas_destino=["Cuerpo_Cubilote_01", "Tapa_Boca_Carga_10", "Guia_Puerta_Carga_11"],
    )
    reg.registrar(
        alias="l_cubilote",
        valor_adoptado=l_cubilote,
        unidad="mm",
        descripcion="Altura total de la virola (a_boca_carga + l_boca_carga + 250 mm; TP Cátedra: 2000–3000 mm)",
        ref_wiki="requisitos-prof-bayona",
        piezas_destino=["Cuerpo_Cubilote_01"],
    )
    reg.registrar(
        alias="h_total_estructura",
        valor_adoptado=h_total_estructura,
        unidad="mm",
        descripcion="Altura total ensamblada desde piso hasta tope de campana (h_patas + l_cubilote + l_campana)",
        ref_wiki="requisitos-prof-bayona",
        piezas_destino=["Ensamblaje_Horno_Cubilote"],
    )
    reg.registrar(
        alias="n_toberas",
        valor_adoptado=n_tob,
        unidad="",
        descripcion="Cantidad de toberas radiales equiespaciadas (4–12 según diámetro, orientadas a 180°/n)",
        ref_wiki="relacion-area-toberas",
        piezas_destino=["Cuerpo_Cubilote_01", "Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="d_int_tobera",
        valor_adoptado=d_tob_adop,
        valor_teorico=d_tob_teo,
        unidad="mm",
        descripcion="Diámetro interno efectivo de cada tobera",
        designacion_comercial=adop_cano["designacion"],
        ref_wiki="relacion-area-toberas",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="d_ext_tobera",
        valor_adoptado=d_tob_ext_adop,
        unidad="mm",
        descripcion="Diámetro exterior del caño de tobera (alojamiento en virola)",
        designacion_comercial=adop_cano["designacion"],
        ref_wiki="relacion-area-toberas",
        piezas_destino=["Cuerpo_Cubilote_01", "Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="l_tobera",
        valor_adoptado=l_tobera,
        unidad="mm",
        descripcion="Longitud libre radial de cada caño de tobera entre virola y caja de viento",
        ref_wiki="altura-y-distribucion-toberas",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="a_caja_viento",
        valor_adoptado=A_caja_viento,
        unidad="cm^2",
        descripcion="Sección transversal mínima caja de viento (2.15 * A_tob)",
        ref_wiki="fuente-cubilote-ingenieria-quimica",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="d_conducto_aire",
        valor_adoptado=d_conducto,
        unidad="mm",
        descripcion="Diámetro mínimo conducto tangencial de entrada de aire (1.15 * A_tob)",
        ref_wiki="fuente-cubilote-ingenieria-mecanica",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="e_caja_viento",
        valor_adoptado=e_caja_viento,
        unidad="mm",
        descripcion="Espesor de pared del colector/caja de viento",
        designacion_comercial=dd_chapa.selected_key,
        ref_wiki="fuente-cubilote-ingenieria-quimica",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="p_soplador_hp",
        valor_adoptado=round(P_soplador_hp, 2),
        unidad="HP",
        descripcion=f"Potencia estimada en eje del ventilador ({dP_soplado_mmca:.0f} mmCA, η=60%, variador {P_variador_hp:g} HP)",
        ref_wiki="fuente-catalogo-chicago-blower",
        piezas_destino=["Caja_Viento_Toberas_09"],
    )
    reg.registrar(
        alias="d_colada",
        valor_adoptado=d_colada,
        unidad="mm",
        descripcion="Diámetro interior de la piquera / boca de colada (-Y)",
        ref_wiki="dec-orificio-sangrado-20-40mm",
        piezas_destino=["Cuerpo_Cubilote_01", "Canal_Colada_07"],
    )
    reg.registrar(
        alias="l_canal_colada",
        valor_adoptado=l_canal_colada,
        unidad="mm",
        descripcion="Longitud inclinada del canal de colada",
        ref_wiki="dec-orificio-sangrado-20-40mm",
        piezas_destino=["Cuerpo_Cubilote_01", "Canal_Colada_07"],
    )
    reg.registrar(
        alias="angulo_colada",
        valor_adoptado=angulo_colada,
        unidad="",
        descripcion="Inclinación descendente del canal de colada (grados)",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Cuerpo_Cubilote_01", "Canal_Colada_07"],
    )
    reg.registrar(
        alias="e_canal",
        valor_adoptado=e_canal,
        unidad="mm",
        descripcion="Espesor radial de pared de los canales de colada y escoriadero",
        ref_wiki="dec-orificio-sangrado-20-40mm",
        piezas_destino=["Canal_Colada_07", "Canal_Escoriadero_08"],
    )
    reg.registrar(
        alias="a_escoriadero",
        valor_adoptado=a_escoriadero,
        unidad="mm",
        descripcion="Cota Z inferior del escoriadero (+X, ~135 mm debajo del eje de toberas)",
        ref_wiki="escoriadero-nivel-y-operacion",
        piezas_destino=["Cuerpo_Cubilote_01"],
    )
    reg.registrar(
        alias="d_escoriadero",
        valor_adoptado=d_escoriadero,
        unidad="mm",
        descripcion="Diámetro interior del orificio y canal de escoriadero (+X)",
        ref_wiki="escoriadero-nivel-y-operacion",
        piezas_destino=["Cuerpo_Cubilote_01", "Canal_Escoriadero_08"],
    )
    reg.registrar(
        alias="l_canal_escoriadero",
        valor_adoptado=l_canal_escoriadero,
        unidad="mm",
        descripcion="Longitud inclinada del canal de escoriadero",
        ref_wiki="escoriadero-nivel-y-operacion",
        piezas_destino=["Canal_Escoriadero_08"],
    )
    reg.registrar(
        alias="angulo_escoriadero",
        valor_adoptado=angulo_escoriadero,
        unidad="",
        descripcion="Inclinación descendente del canal de escoriadero (grados)",
        ref_wiki="escoriadero-nivel-y-operacion",
        piezas_destino=["Canal_Escoriadero_08"],
    )
    reg.registrar(
        alias="lado_abertura_fondo",
        valor_adoptado=lado_abertura_fondo,
        unidad="mm",
        descripcion="Lado de la abertura cuadrada inferior (inscrita en D_int; recorte aprovechado para las 2 puertas)",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Aro_Fondo_04", "Puerta_Fondo_05"],
    )
    reg.registrar(
        alias="e_tapa_fondo",
        valor_adoptado=e_tapa_fondo,
        unidad="mm",
        descripcion="Espesor del chapón compartido por aro de fondo y ambas puertas rectangulares",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Aro_Fondo_04", "Puerta_Fondo_05"],
    )
    reg.registrar(
        alias="d_oreja_fondo",
        valor_adoptado=d_oreja_fondo,
        unidad="mm",
        descripcion="Distancia X desde borde de encuentro central hasta la horquilla de traba",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Puerta_Fondo_05"],
    )
    reg.registrar(
        alias="l_bisagra_fondo",
        valor_adoptado=l_bisagra_fondo,
        unidad="mm",
        descripcion="Largo comercial bisagra munición soldable (75×75×3 mm AR, 2 por hoja)",
        designacion_comercial="Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR)",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil", "Bisagra_06C_Perno"],
    )
    reg.registrar(
        alias="l_planchuela_bisagra",
        valor_adoptado=l_planchuela_bisagra,
        unidad="mm",
        descripcion="Semiancho de ala comercial desde eje del perno (75/2 = 37.5 mm)",
        designacion_comercial="Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR)",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil"],
    )
    reg.registrar(
        alias="e_planchuela_bisagra",
        valor_adoptado=e_planchuela_bisagra,
        unidad="mm",
        descripcion="Espesor comercial de chapa de ala reforzada (3.0 mm)",
        designacion_comercial="Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR)",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil"],
    )
    reg.registrar(
        alias="r_vastago_bisagra",
        valor_adoptado=r_vastago_bisagra,
        unidad="mm",
        descripcion="Radio exterior del nudo/barril comercial (Ø14 mm)",
        designacion_comercial="Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR)",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil", "Bisagra_06D_Arandela_Bronce"],
    )
    reg.registrar(
        alias="d_perno_bisagra",
        valor_adoptado=d_perno_bisagra,
        unidad="mm",
        descripcion="Diámetro nominal del perno pasante de acero SAE 1045 (Ø8 mm)",
        designacion_comercial="Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR)",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil", "Bisagra_06C_Perno", "Bisagra_06D_Arandela_Bronce"],
    )
    reg.registrar(
        alias="e_arandela_bisagra",
        valor_adoptado=e_arandela_bisagra,
        unidad="mm",
        descripcion="Espesor de cada arandela/munición antifricción de bronce SAE 841 (×4)",
        designacion_comercial="Arandela Bronce SAE 841 Ø14/Ø8.2×1 mm",
        ref_wiki="geometria-solera-cama-arena",
        piezas_destino=["Bisagra_06D_Arandela_Bronce"],
    )
    reg.registrar(
        alias="h_patas",
        valor_adoptado=h_patas,
        unidad="mm",
        descripcion="Altura libre vertical bajo el aro de fondo para abatir puertas y operar",
        ref_wiki="partes-funcionales-cubilote",
        piezas_destino=["Pata_Soporte_03"],
    )
    reg.registrar(
        alias="d_patas",
        valor_adoptado=d_patas,
        unidad="mm",
        descripcion="Diámetro exterior de cada pata inclinada (Caño 1 1/2\" Sch 40 IRAM 2502)",
        designacion_comercial='Caño 1 1/2" Sch 40 (IRAM 2502)',
        ref_wiki="partes-funcionales-cubilote",
        piezas_destino=["Pata_Soporte_03"],
    )
    reg.registrar(
        alias="d_base_patas",
        valor_adoptado=d_base_patas,
        unidad="mm",
        descripcion="Diámetro de circunferencia de apoyo superior de las 4 patas bajo aro (d_ext_virola - d_patas)",
        ref_wiki="partes-funcionales-cubilote",
        piezas_destino=["Pata_Soporte_03"],
    )
    reg.registrar(
        alias="d_piso_patas",
        valor_adoptado=d_piso_patas,
        unidad="mm",
        descripcion="Diámetro de circunferencia de apoyo de las 4 patas en piso (inclinación 11,31°)",
        ref_wiki="partes-funcionales-cubilote",
        piezas_destino=["Pata_Soporte_03"],
    )
    reg.registrar(
        alias="d_chimenea",
        valor_adoptado=d_chimenea,
        unidad="mm",
        descripcion="Diámetro interior de salida superior de la campana hacia chimenea (~0.55*D_int)",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Campana_Chimenea_02"],
    )
    reg.registrar(
        alias="l_campana",
        valor_adoptado=l_campana,
        unidad="mm",
        descripcion="Altura axial de la campana cónica de transición",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Campana_Chimenea_02"],
    )
    reg.registrar(
        alias="e_campana",
        valor_adoptado=e_campana,
        unidad="mm",
        descripcion="Espesor de chapa de la campana cónica",
        designacion_comercial=dd_chapa.selected_key,
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Campana_Chimenea_02"],
    )
    reg.registrar(
        alias="h_pollera_campana",
        valor_adoptado=h_pollera_campana,
        unidad="mm",
        descripcion="Pollera cilíndrica inferior de campana para soldadura perimetral de Brida_Virola_12",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Campana_Chimenea_02"],
    )
    reg.registrar(
        alias="h_cuello_chimenea",
        valor_adoptado=h_cuello_chimenea,
        unidad="mm",
        descripcion="Cuello cilíndrico superior de campana para soldadura perimetral de Brida_Chimenea_13",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Campana_Chimenea_02"],
    )
    reg.registrar(
        alias="h_total_campana",
        valor_adoptado=h_total_campana,
        unidad="mm",
        descripcion="Altura total de Campana_Chimenea_02 (pollera + cono + cuello superior)",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Campana_Chimenea_02", "Ensamblaje_Horno_Cubilote"],
    )
    reg.registrar(
        alias="holgura_calce_brida",
        valor_adoptado=holgura_calce_brida,
        unidad="mm",
        descripcion="Holgura radial de calce deslizante (slip-on) entre virola/conducto y brida para soldadura perimetral",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12", "Brida_Chimenea_13", "Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="e_brida_virola",
        valor_adoptado=e_brida_virola,
        unidad="mm",
        descripcion="Espesor de chapa mecanizada de Brida_Virola_12 (Chapa LAC 3/8\" / 1/2\" — soldada a virola y campana)",
        designacion_comercial='Chapa LAC 3/8" (9.53 mm)' if e_brida_virola.magnitude < 11.0 else 'Chapa LAC 1/2" (12.70 mm)',
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12", "Ensamblaje_Horno_Cubilote"],
    )
    reg.registrar(
        alias="ancho_brida_virola",
        valor_adoptado=ancho_brida_virola,
        unidad="mm",
        descripcion="Ancho radial de la corona de Brida_Virola_12 (desde Øext virola hasta Øext brida)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12"],
    )
    reg.registrar(
        alias="d_int_brida_virola",
        valor_adoptado=d_int_brida_virola,
        unidad="mm",
        descripcion="Diámetro interior de calce slip-on de Brida_Virola_12 (soldada perimetralmente a virola/campana)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12"],
    )
    reg.registrar(
        alias="d_ext_brida_virola",
        valor_adoptado=d_ext_brida_virola,
        unidad="mm",
        descripcion="Diámetro exterior de Brida_Virola_12 (par desmontable virola ↔ campana)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12"],
    )
    reg.registrar(
        alias="dbc_brida_virola",
        valor_adoptado=dbc_brida_virola,
        unidad="mm",
        descripcion="Diámetro del círculo de centros de bulones (DBC) de Brida_Virola_12",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12"],
    )
    reg.registrar(
        alias="n_bulones_brida_virola",
        valor_adoptado=n_bulones_brida_virola,
        unidad="",
        descripcion="Cantidad de bulones pasantes en la unión desmontable Brida_Virola_12",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12"],
    )
    reg.registrar(
        alias="d_bulon_brida_virola",
        valor_adoptado=d_bulon_brida_virola,
        unidad="mm",
        descripcion="Diámetro nominal de bulonería paso grueso cl. 8.8 en Brida_Virola_12 (M10 / M12)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12"],
    )
    reg.registrar(
        alias="d_agujero_brida_virola",
        valor_adoptado=d_agujero_brida_virola,
        unidad="mm",
        descripcion="Diámetro de taladros pasantes ISO 273 serie media en Brida_Virola_12",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12"],
    )
    reg.registrar(
        alias="ang_desfase_bulones_virola",
        valor_adoptado=ang_desfase_bulones_virola,
        unidad="",
        descripcion="Desfase angular inicial de bulones en Brida_Virola_12 [deg] (despeja ejes y puerta de carga)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Brida_Virola_12"],
    )
    reg.registrar(
        alias="cateto_soldadura_brida",
        valor_adoptado=cateto_soldadura_brida,
        unidad="mm",
        descripcion="Cateto z de soldadura de filete perimetral continua en Brida_Virola_12 (IRAM 4536 / E7018)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Cuerpo_Cubilote_01", "Campana_Chimenea_02", "Brida_Virola_12", "Subensamblaje_Cuerpo_Soldado_01", "Subensamblaje_Campana_Soldada_02"],
    )
    reg.registrar(
        alias="paso_bulon_virola",
        valor_adoptado=paso_bulon_virola,
        unidad="mm",
        descripcion="Paso de rosca métrica gruesa ISO 68-1 / IRAM 5030 del bulón de Brida_Virola_12",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Tornillo_Hex_M10x35_ISO4017", "Tuerca_Hex_M10_ISO4032"],
    )
    reg.registrar(
        alias="l_bulon_brida_virola",
        valor_adoptado=l_bulon_brida_virola,
        unidad="mm",
        descripcion="Longitud normalizada de bulón hexagonal ISO 4017 / IRAM 5094 (2*e_brida + 2*arandela + tuerca + >=2P)",
        designacion_comercial=f"Tornillo Hex M{d_bulon_brida_virola.magnitude:.0f}×{l_bulon_brida_virola.magnitude:.0f} cl. 8.8 (IRAM 5094 / ISO 4017)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Tornillo_Hex_M10x35_ISO4017", "Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="s_hex_bulon_virola",
        valor_adoptado=s_hex_bulon_virola,
        unidad="mm",
        descripcion="Entrecaras s normalizado de cabeza y tuerca hexagonal (IRAM 5094/5095 — ISO 4017/4032)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Tornillo_Hex_M10x35_ISO4017", "Tuerca_Hex_M10_ISO4032"],
    )
    reg.registrar(
        alias="k_cabeza_bulon_virola",
        valor_adoptado=k_cabeza_bulon_virola,
        unidad="mm",
        descripcion="Altura de cabeza hexagonal k según IRAM 5094 / ISO 4017",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Tornillo_Hex_M10x35_ISO4017"],
    )
    reg.registrar(
        alias="m_tuerca_virola",
        valor_adoptado=m_tuerca_virola,
        unidad="mm",
        descripcion="Altura de tuerca hexagonal m según IRAM 5095 / ISO 4032 (clase 8)",
        designacion_comercial=f"Tuerca Hex M{d_bulon_brida_virola.magnitude:.0f} cl. 8 (IRAM 5095 / ISO 4032)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Tuerca_Hex_M10_ISO4032", "Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="d_nucleo_tuerca_virola",
        valor_adoptado=d_nucleo_tuerca_virola,
        unidad="mm",
        descripcion="Diámetro menor (núcleo) de rosca interior tuerca según ISO 724 / IRAM 5030",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Tuerca_Hex_M10_ISO4032"],
    )
    reg.registrar(
        alias="d_ext_arandela_virola",
        valor_adoptado=d_ext_arandela_virola,
        unidad="mm",
        descripcion="Diámetro exterior d2 de arandela plana serie normal IRAM 5106 / ISO 7089",
        designacion_comercial=f"Arandela Plana M{d_bulon_brida_virola.magnitude:.0f} 200 HV (IRAM 5106 / ISO 7089)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Arandela_Plana_M10_ISO7089", "Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="d_int_arandela_virola",
        valor_adoptado=d_int_arandela_virola,
        unidad="mm",
        descripcion="Diámetro interior d1 de arandela plana serie normal IRAM 5106 / ISO 7089",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Arandela_Plana_M10_ISO7089"],
    )
    reg.registrar(
        alias="h_arandela_virola",
        valor_adoptado=h_arandela_virola,
        unidad="mm",
        descripcion="Espesor h de arandela plana serie normal IRAM 5106 / ISO 7089",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Arandela_Plana_M10_ISO7089", "Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="r_dbc_brida_virola",
        valor_adoptado=r_dbc_brida_virola,
        unidad="mm",
        descripcion="Radio del círculo de centros de bulones (dbc_brida_virola / 2)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="z_arandela_sup_virola",
        valor_adoptado=z_arandela_sup_virola,
        unidad="mm",
        descripcion="Cota Z de apoyo arandela superior ISO 7089 respecto a LCS_Plano_Junta (+e_brida)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="z_asiento_cabeza_bulon",
        valor_adoptado=z_asiento_cabeza_bulon,
        unidad="mm",
        descripcion="Cota Z de apoyo bajo cabeza tornillo ISO 4017 respecto a LCS_Plano_Junta (+e_brida + h_arandela)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="z_arandela_inf_virola",
        valor_adoptado=z_arandela_inf_virola,
        unidad="mm",
        descripcion="Cota Z base arandela inferior ISO 7089 respecto a LCS_Plano_Junta (-(e_brida + h_arandela))",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="z_asiento_tuerca_virola",
        valor_adoptado=z_asiento_tuerca_virola,
        unidad="mm",
        descripcion="Cota Z base tuerca ISO 4032 respecto a LCS_Plano_Junta (-(e_brida + h_arandela + m_tuerca))",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Subensamblaje_Buloneria_Brida_Virola_12"],
    )
    reg.registrar(
        alias="e_brida_chimenea",
        valor_adoptado=e_brida_chimenea,
        unidad="mm",
        descripcion="Espesor de chapa de Brida_Chimenea_13 (Chapa LAC 1/4\" — soldada al cuello superior)",
        designacion_comercial='Chapa LAC 1/4" (6.35 mm)',
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13", "Ensamblaje_Horno_Cubilote"],
    )
    reg.registrar(
        alias="ancho_brida_chimenea",
        valor_adoptado=ancho_brida_chimenea,
        unidad="mm",
        descripcion="Ancho radial de la corona de Brida_Chimenea_13",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13"],
    )
    reg.registrar(
        alias="d_int_brida_chimenea",
        valor_adoptado=d_int_brida_chimenea,
        unidad="mm",
        descripcion="Diámetro interior de calce slip-on de Brida_Chimenea_13 (soldada al cuello de Campana_02)",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13"],
    )
    reg.registrar(
        alias="d_ext_brida_chimenea",
        valor_adoptado=d_ext_brida_chimenea,
        unidad="mm",
        descripcion="Diámetro exterior de Brida_Chimenea_13 (acople desmontable chimenea / arrestallamas)",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13"],
    )
    reg.registrar(
        alias="dbc_brida_chimenea",
        valor_adoptado=dbc_brida_chimenea,
        unidad="mm",
        descripcion="Diámetro del círculo de centros de bulones (DBC) de Brida_Chimenea_13",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13"],
    )
    reg.registrar(
        alias="n_bulones_brida_chimenea",
        valor_adoptado=n_bulones_brida_chimenea,
        unidad="",
        descripcion="Cantidad de bulones pasantes en Brida_Chimenea_13",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13"],
    )
    reg.registrar(
        alias="d_bulon_brida_chimenea",
        valor_adoptado=d_bulon_brida_chimenea,
        unidad="mm",
        descripcion="Diámetro nominal de bulonería M8 cl. 8.8 en Brida_Chimenea_13",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13"],
    )
    reg.registrar(
        alias="d_agujero_brida_chimenea",
        valor_adoptado=d_agujero_brida_chimenea,
        unidad="mm",
        descripcion="Diámetro de taladros pasantes ISO 273 serie media en Brida_Chimenea_13",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13"],
    )
    reg.registrar(
        alias="ang_desfase_bulones_chimenea",
        valor_adoptado=ang_desfase_bulones_chimenea,
        unidad="",
        descripcion="Desfase angular inicial de bulones en Brida_Chimenea_13 [deg]",
        ref_wiki="chimenea-y-arrestallamas",
        piezas_destino=["Brida_Chimenea_13"],
    )
    reg.registrar(
        alias="e_brida_aire",
        valor_adoptado=e_brida_aire,
        unidad="mm",
        descripcion="Espesor de chapa de Brida_Entrada_Aire_14 (Chapa LAC 1/4\" — soldada al conducto tangencial)",
        designacion_comercial='Chapa LAC 1/4" (6.35 mm)',
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14", "Ensamblaje_Horno_Cubilote"],
    )
    reg.registrar(
        alias="ancho_brida_aire",
        valor_adoptado=ancho_brida_aire,
        unidad="mm",
        descripcion="Ancho radial de la corona de Brida_Entrada_Aire_14",
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="d_int_brida_aire",
        valor_adoptado=d_int_brida_aire,
        unidad="mm",
        descripcion="Diámetro interior de calce slip-on de Brida_Entrada_Aire_14 (soldada a Caja_Viento_09)",
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="d_ext_brida_aire",
        valor_adoptado=d_ext_brida_aire,
        unidad="mm",
        descripcion="Diámetro exterior de Brida_Entrada_Aire_14 (acople desmontable a soplador / precalentador)",
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="dbc_brida_aire",
        valor_adoptado=dbc_brida_aire,
        unidad="mm",
        descripcion="Diámetro del círculo de centros de bulones (DBC) de Brida_Entrada_Aire_14",
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="n_bulones_brida_aire",
        valor_adoptado=n_bulones_brida_aire,
        unidad="",
        descripcion="Cantidad de bulones pasantes en Brida_Entrada_Aire_14",
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="d_bulon_brida_aire",
        valor_adoptado=d_bulon_brida_aire,
        unidad="mm",
        descripcion="Diámetro nominal de bulonería M8 cl. 8.8 en Brida_Entrada_Aire_14",
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="d_agujero_brida_aire",
        valor_adoptado=d_agujero_brida_aire,
        unidad="mm",
        descripcion="Diámetro de taladros pasantes ISO 273 serie media en Brida_Entrada_Aire_14",
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="ang_desfase_bulones_aire",
        valor_adoptado=ang_desfase_bulones_aire,
        unidad="",
        descripcion="Desfase angular inicial de bulones en Brida_Entrada_Aire_14 [deg]",
        ref_wiki="precalentamiento-aire-y-cuba-desmontable-didactico",
        piezas_destino=["Brida_Entrada_Aire_14"],
    )
    reg.registrar(
        alias="cateto_soldadura_brida_sec",
        valor_adoptado=cateto_soldadura_brida_sec,
        unidad="mm",
        descripcion="Cateto z de soldadura de filete perimetral en bridas secundarias 13 y 14 (IRAM 4536 / E7018)",
        ref_wiki="dudas-abiertas-diseno-mecanico-y-proceso",
        piezas_destino=["Campana_Chimenea_02", "Caja_Viento_Toberas_09", "Brida_Chimenea_13", "Brida_Entrada_Aire_14", "Ensamblaje_Horno_Cubilote"],
    )
    reg.registrar(
        alias="e_tapa_carga",
        valor_adoptado=e_tapa_carga,
        unidad="mm",
        descripcion="Espesor de chapa de la compuerta de carga (Chapa LAC 1/4\" anti-alabeo)",
        designacion_comercial='Chapa LAC 1/4" (6.35 mm)',
        ref_wiki="dec-tapa-carga-guillotina",
        piezas_destino=["Tapa_Boca_Carga_10"],
    )
    reg.registrar(
        alias="dx_agarre_carga",
        valor_adoptado=dx_agarre_carga,
        unidad="mm",
        descripcion="Desplazamiento lateral (-X) del pomo de agarre en la compuerta de carga",
        ref_wiki="dec-tapa-carga-guillotina",
        piezas_destino=["Tapa_Boca_Carga_10"],
    )
    reg.registrar(
        alias="luz_guia_carga",
        valor_adoptado=luz_guia_carga,
        unidad="mm",
        descripcion="Luz interior del canal U de guía vertical (e_tapa_carga + holgura térmica)",
        ref_wiki="dec-tapa-carga-guillotina",
        piezas_destino=["Guia_Puerta_Carga_11"],
    )
    reg.registrar(
        alias="l_guia_carga",
        valor_adoptado=l_guia_carga,
        unidad="mm",
        descripcion="Longitud total de cada guía vertical de puerta de carga (2 * l_boca_carga)",
        ref_wiki="dec-tapa-carga-guillotina",
        piezas_destino=["Guia_Puerta_Carga_11"],
    )
    for _alias_ex, (_val_ex, _desc_ex, _ref_ex, _dest_ex) in cad_extra.items():
        _unid_ex = "mm" if hasattr(_val_ex, "magnitude") else ""
        reg.registrar(
            alias=_alias_ex,
            valor_adoptado=_val_ex,
            unidad=_unid_ex,
            descripcion=_desc_ex,
            ref_wiki=_ref_ex,
            piezas_destino=_dest_ex,
        )
    return (reg,)


@app.cell
def _(
    get_exp_subgrupos,
    get_overrides,
    mo,
    nombre_tema,
    reg,
    restaurar_todos_a_freecad,
    set_ang_tob,
    set_d_int,
    set_d_sal_vent,
    set_dp_sop,
    set_e_arena,
    set_esbeltez,
    set_exp_subgrupos,
    set_h_crisol,
    set_n_tob,
    set_overrides,
    set_p_var,
    set_q_esp,
    set_r_tob,
):
    # Slide 6 — Módulo 5: Resumen Final Editable de Parámetros organizado como tablas por subgrupos
    _setters_maestros = {
        "d_int_crisol": set_d_int,
        "esbeltez_cuba": set_esbeltez,
        "r_tob_objetivo": set_r_tob,
        "q_esp_aire": set_q_esp,
        "n_toberas": set_n_tob,
        "h_crisol": set_h_crisol,
        "esp_arena_dilatacion": set_e_arena,
        "p_variador_hp": set_p_var,
        "dp_soplado_mmca": set_dp_sop,
        "d_salida_ventilador": set_d_sal_vent,
        "angulo_toberas": set_ang_tob,
    }
    _grupos_resumen = [
        (
            "1. Maestros del proceso, soplado y verificación Capello p. 206",
            [
                "d_int_crisol",
                "esbeltez_cuba",
                "r_tob_objetivo",
                "q_esp_aire",
                "n_toberas",
                "h_crisol",
                "p_variador_hp",
                "dp_soplado_mmca",
                "p_soplador_hp",
                "d_salida_ventilador",
                "angulo_toberas",
            ],
        ),
        (
            "2. Sub. 01 — Cuerpo / Virola y Revestimiento Refractario",
            [
                "esp_refractario",
                "esp_arena_dilatacion",
                "esp_chapa_virola",
                "d_int_virola",
                "d_ext_virola",
                "h_util_cuba",
                "a_boca_carga",
                "l_cubilote",
                "h_total_estructura",
            ],
        ),
        (
            "3. Sub. 02 — Campana Superior y Cuello de Chimenea",
            [
                "h_pollera_campana",
                "l_campana",
                "h_cuello_chimenea",
                "h_total_campana",
                "d_chimenea",
                "e_campana",
            ],
        ),
        (
            "4. Sub. 03 — Base: Aro de Fondo y Patas de Soporte",
            [
                "lado_abertura_fondo",
                "e_tapa_fondo",
                "h_patas",
                "d_patas",
                "d_base_patas",
                "d_piso_patas",
                "r_base_patas",
                "xy_pata_diag",
            ],
        ),
        (
            "5. Sub. 05 — Puertas de Fondo y Horquilla de Traba",
            [
                "d_oreja_fondo",
                "ancho_traba",
                "alto_traba",
                "e_traba",
                "prof_traba",
            ],
        ),
        (
            "6. Sub. 06 — Bisagras Comerciales de Puertas de Fondo",
            [
                "l_bisagra_fondo",
                "l_planchuela_bisagra",
                "e_planchuela_bisagra",
                "r_vastago_bisagra",
                "d_perno_bisagra",
                "e_arandela_bisagra",
                "d_taladro_ala",
                "d_cabeza_perno",
                "h_cabeza_perno",
                "holgura_axial",
                "holgura_perno",
                "holgura_cabeza",
                "holgura_arandela",
                "gap_arandela_bisagra",
                "l_nudillo_bisagra",
                "dy_arandela_1",
                "dy_arandela_2",
                "dy_arandela_3",
                "dy_arandela_4",
                "x_eje_bisagra_fondo",
                "y_montaje_bisagra_fondo",
            ],
        ),
        (
            "7. Canales de Colada (Piquera 07) y Escoriadero (08)",
            [
                "d_colada",
                "l_canal_colada",
                "angulo_colada",
                "e_canal",
                "a_escoriadero",
                "d_escoriadero",
                "l_canal_escoriadero",
                "angulo_escoriadero",
            ],
        ),
        (
            "8. Sub. 09 — Toberas y Caja de Viento Toroidal",
            [
                "d_int_tobera",
                "d_ext_tobera",
                "l_tobera",
                "ang_desfase_toberas",
                "a_caja_viento",
                "d_conducto_aire",
                "e_caja_viento",
                "l_boca_aire",
                "r1_toro_caja_viento",
                "r2_toro_caja_viento",
            ],
        ),
        (
            "9. Boca de Carga, Compuerta Guillotina (10) y Guías Verticales (11)",
            [
                "l_boca_carga",
                "e_tapa_carga",
                "dx_agarre_carga",
                "l_agarre",
                "d_agarre_ext",
                "d_agarre_cint",
                "luz_guia_carga",
                "l_guia_carga",
                "ala_guia",
                "e_guia",
                "e_tope",
                "ang_borde_boca_carga",
                "dy_tapa_carga",
                "pen_canal_guia",
                "gx_guia_carga",
                "gy_guia_carga",
            ],
        ),
        (
            "10. Brida Principal Virola ↔ Campana Soldada — IRAM 4536 (Pieza 12)",
            [
                "holgura_calce_brida",
                "cateto_soldadura_brida",
                "e_brida_virola",
                "ancho_brida_virola",
                "d_int_brida_virola",
                "d_ext_brida_virola",
                "dbc_brida_virola",
                "n_bulones_brida_virola",
                "d_bulon_brida_virola",
                "d_agujero_brida_virola",
                "ang_desfase_bulones_virola",
            ],
        ),
        (
            "11. Bridas Secundarias Soldadas — Chimenea (13) y Entrada de Aire (14)",
            [
                "cateto_soldadura_brida_sec",
                "e_brida_chimenea",
                "ancho_brida_chimenea",
                "d_int_brida_chimenea",
                "d_ext_brida_chimenea",
                "dbc_brida_chimenea",
                "n_bulones_brida_chimenea",
                "d_bulon_brida_chimenea",
                "d_agujero_brida_chimenea",
                "ang_desfase_bulones_chimenea",
                "e_brida_aire",
                "ancho_brida_aire",
                "d_int_brida_aire",
                "d_ext_brida_aire",
                "dbc_brida_aire",
                "n_bulones_brida_aire",
                "d_bulon_brida_aire",
                "d_agujero_brida_aire",
                "ang_desfase_bulones_aire",
            ],
        ),
        (
            "12. Sub. 12 — Bulonería Normalizada IRAM-ISO en Brida Virola (ISO 4017 / 4032 / 7089)",
            [
                "paso_bulon_virola",
                "l_bulon_brida_virola",
                "s_hex_bulon_virola",
                "k_cabeza_bulon_virola",
                "m_tuerca_virola",
                "d_nucleo_tuerca_virola",
                "d_ext_arandela_virola",
                "d_int_arandela_virola",
                "h_arandela_virola",
                "r_dbc_brida_virola",
                "z_arandela_sup_virola",
                "z_asiento_cabeza_bulon",
                "z_arandela_inf_virola",
                "z_asiento_tuerca_virola",
            ],
        ),
    ]
    _exp_todos = bool(get_exp_subgrupos())
    btn_toggle_grupos = mo.ui.button(
        label="▴ Contraer subgrupos" if _exp_todos else "▾ Expandir todos los subgrupos",
        kind="neutral",
        on_click=lambda _: set_exp_subgrupos(not _exp_todos),
    )
    tabla_editable_resumen = reg.tabla_editable_parametros(
        mo,
        setters_maestros=_setters_maestros,
        get_overrides=get_overrides,
        set_overrides=set_overrides,
        tema=nombre_tema,
        grupos=_grupos_resumen,
        expandir_todos=_exp_todos,
        on_reset_freecad=restaurar_todos_a_freecad,
    )

    mo.vstack(
        [
            mo.hstack(
                [
                    mo.md("## Módulo 5: Resumen Final Editable de Parámetros (por Subgrupos)"),
                    btn_toggle_grupos,
                ],
                justify="space-between",
                align="center",
            ),
            tabla_editable_resumen,
        ],
        gap=0.7,
    )


@app.cell
def _(D_ext_virola, h_total_estructura, l_cubilote, mo):
    # Slide 7 — Diapositiva dedicada: Vista rápida del ensamblaje 3D actualizado en FreeCAD (Puente 1 clic)
    btn_sync_archivos = mo.ui.run_button(
        label="1) Guardar JSON (Paso 1 CAD) + Actualizar Nota Espejo y SVG en Obsidian",
        kind="success",
    )
    btn_actualizar_cad = mo.ui.run_button(
        label="3) Actualizar y Mostrar Ensamblaje Actualizado en FreeCAD (modo rápido)",
        kind="warn",
    )
    chk_reg_planos = mo.ui.checkbox(
        value=False,
        label="Reconstruir también los planos TechDraw IRAM desde cero (más lento; sin tildar conserva los planos y actualiza el 3D en segundos)",
    )
    chk_abrir_sub_bisagra = mo.ui.checkbox(
        value=False,
        label="Abrir también Subensamblaje_Bisagra_Comercial_06.FCStd para probar la bisagra aparte",
    )
    dd_tipo_html = mo.ui.dropdown(
        options={
            "HTML ligero (instantánea estática rápida, ideal para compartir)": False,
            "HTML interactivo con sliders en vivo (WebAssembly en 1 archivo)": True,
        },
        value="HTML ligero (instantánea estática rápida, ideal para compartir)",
        label="Formato para compartir con terceros",
    )
    btn_export_html = mo.ui.run_button(
        label="2) Generar HTML (con parámetros actuales) + Actualizar QR",
        kind="info",
    )
    chk_push_gh = mo.ui.checkbox(
        value=True,
        label="Subir el HTML a GitHub automáticamente (git push) para que el QR funcione al instante",
    )

    resumen_modulos_cad = mo.callout(
        mo.md(
            f"**Arquitectura modular del ensamblaje FreeCAD (`Ensamblaje_Horno_Cubilote.FCStd` — 8 ítems de primer nivel):**\n\n"
            f"| Subensamblaje / Pieza | Contenido principal | Explotada + Plano IRAM |\n"
            f"|---|---|---|\n"
            f"| `Sub_01_Cuerpo_Soldado` | Virola `Ø{D_ext_virola.magnitude:.1f} × H={l_cubilote.magnitude:.0f}` + Brida 12 + Canales + 2× Guías | `explosion=0..1` · `HC-SUB-01` (4× IRAM 4536) |\n"
            f"| `Sub_02_Campana_Soldada` | Campana + Brida Virola 12 + Brida Chimenea 13 + cordones 3D | `explosion=0..1` · `HC-SUB-02` (2× IRAM 4536) |\n"
            f"| `Sub_03_Base_Soporte_Soldada` | Aro Fondo 04 + 4× Patas + 4× Hojas Fijas Bisagra/Pernos/Arandelas | `explosion=0..1` · `HC-SUB-03` (2× IRAM 4536) |\n"
            f"| `Sub_05_Puerta_Fondo` (`×2`) | Puerta Fondo 05 + 2× Hoja Móvil 06B (`Revolute -90°..0°`) | `explosion=0..1` · `HC-SUB-05` (IRAM 4536) |\n"
            f"| `Sub_09_Caja_Viento_Soldada` | Caja de viento toroidal + toberas + Brida Aire 14 + cordón 3D | `explosion=0..1` · `HC-SUB-09` (IRAM 4536) |\n"
            f"| `Sub_12_Buloneria_Brida_Virola` | 12× M10×35 ISO 4017 + 24× ISO 7089 + 12× ISO 4032 (48 pzas) | `explosion=0..1` · `HC-SUB-12` (IRAM-ISO) |\n"
            f"| `Tapa_Boca_Carga_10` | Compuerta guillotina desmontable (`Slider 0..220 mm`) | Plano propio `Plano_10` *(H tot. = {h_total_estructura.magnitude:.0f} mm)* |"
        ),
        kind="info",
    )

    mo.vstack(
        [
            mo.md("## Vista rápida del ensamblaje 3D actualizado en FreeCAD"),
            mo.callout(
                mo.vstack(
                    [
                        mo.md("### Puente Directo Marimo → FreeCAD y Obsidian (1 clic)"),
                        mo.hstack([btn_sync_archivos, btn_actualizar_cad], gap=1.2, wrap=True),
                        chk_reg_planos,
                        chk_abrir_sub_bisagra,
                    ],
                    gap=0.55,
                ),
                kind="neutral",
            ),
            resumen_modulos_cad,
            mo.callout(
                mo.vstack(
                    [
                        mo.md("### Exportación HTML compartible y publicación QR (ver diapositiva final)"),
                        mo.hstack([dd_tipo_html, btn_export_html], align="end", gap=1.5, wrap=True),
                        chk_push_gh,
                    ],
                    gap=0.5,
                ),
                kind="neutral",
            ),
        ],
        gap=0.8,
    )
    return (
        btn_actualizar_cad,
        btn_export_html,
        btn_sync_archivos,
        chk_abrir_sub_bisagra,
        chk_push_gh,
        chk_reg_planos,
        dd_tipo_html,
    )


@app.cell
def _(
    D_ext_virola,
    D_int,
    btn_actualizar_cad,
    btn_sync_archivos,
    chk_abrir_sub_bisagra,
    chk_reg_planos,
    croquis_svg,
    diagrama_mermaid_str,
    h_total_estructura,
    l_cubilote,
    mch,
    mo,
    nombre_tema,
    reg,
    sys,
):
    # Slide 8 — Diapositiva dedicada: Vista 3D del Ensamblaje
    es_wasm_vista3d = sys.platform == "emscripten"
    bloques_vista3d = [
        mo.md("## Vista 3D del Ensamblaje"),
        mo.md(
            f"*Modelo modular `Ensamblaje_Horno_Cubilote.FCStd`: `D_int = {D_int.magnitude:.0f} mm` · "
            f"`D_ext = {D_ext_virola.magnitude:.1f} mm` · `l_cubilote = {l_cubilote.magnitude:.0f} mm` · "
            f"`H_total = {h_total_estructura.magnitude:.0f} mm` · `8` ítems de primer nivel (`95` sólidos hoja, `0` colisiones).*"
        ),
    ]

    if btn_actualizar_cad.value and not es_wasm_vista3d:
        res_cad = mch.actualizar_y_mostrar_ensamblaje(
            reg,
            regenerar_planos=bool(chk_reg_planos.value),
            abrir_subensamblaje=bool(chk_abrir_sub_bisagra.value),
            diagrama_mermaid=diagrama_mermaid_str,
            croquis_svg=croquis_svg,
        )
        if res_cad.get("ok"):
            bloques_vista3d.append(
                mo.callout(
                    mo.md(
                        f"**Ensamblaje actualizado y abierto en FreeCAD** *(vía {res_cad.get('canal', 'FreeCAD')})*:  \n"
                        f"- **Tiempo total:** `{res_cad.get('tiempo_s', '?')} s` (`{res_cad.get('modo', '')}`)  \n"
                        f"- **Piezas actualizadas:** `{res_cad.get('piezas_actualizadas', '?')}` · **Instancias sólidas:** `{res_cad.get('instancias_ensamblaje', '?')}`  \n"
                        f"- **Masa metálica total resultante:** **`{res_cad.get('masa_total_kg', '?')} kg`**"
                    ),
                    kind="success",
                )
            )
        else:
            bloques_vista3d.append(
                mo.callout(
                    mo.md(f"**Error al actualizar FreeCAD:** `{res_cad.get('error', 'Error desconocido')}`"),
                    kind="danger",
                )
            )

    if btn_sync_archivos.value and not es_wasm_vista3d:
        salidas = reg.guardar_json_y_obsidian(
            diagrama_mermaid=diagrama_mermaid_str,
            croquis_svg=croquis_svg,
        )
        bloques_vista3d.append(
            mo.callout(
                mo.md(
                    "**Archivos de proyecto actualizados con éxito:**  \n"
                    f"- **JSON Puente (Paso 1 FreeCAD):** `{salidas['json'].relative_to(reg.rutas['proyecto'])}`  \n"
                    f"- **Nota Espejo Obsidian:** `{salidas['obsidian_md'].relative_to(reg.rutas['proyecto'])}`  \n"
                    f"- **Croquis SVG embebido en Wiki:** `{salidas['svg'].relative_to(reg.rutas['proyecto'])}`"
                ),
                kind="success",
            )
        )

    if not es_wasm_vista3d:
        bloques_vista3d.append(mch.tarjeta_preview_ensamblaje(mo, reg, tema=nombre_tema, max_height_px=560))
    else:
        bloques_vista3d.append(
            mo.callout(
                mo.md("En modo navegador WebAssembly, abrí `Ensamblaje_Horno_Cubilote.FCStd` en FreeCAD local para explorar los 7 subensamblajes modulares en 3D."),
                kind="info",
            )
        )

    mo.vstack(bloques_vista3d, gap=0.7)


@app.cell
def _(
    Path,
    btn_export_html,
    chk_push_gh,
    dd_chapa,
    dd_modo_cano,
    dd_refractario,
    dd_tipo_html,
    get_ang_tob,
    get_d_int,
    get_d_sal_vent,
    get_dp_sop,
    get_e_arena,
    get_esbeltez,
    get_h_crisol,
    get_n_tob,
    get_overrides,
    get_p_var,
    get_q_esp,
    get_r_tob,
    mch,
    mo,
    nombre_tema,
    reg,
    sys,
):
    # Slide 9 — Compartir Memoria (HTML + QR + Enlace GitHub)
    es_wasm_browser = sys.platform == "emscripten"
    modo_wasm_sel = bool(dd_tipo_html.value)

    valores_vivos_actuales = {
        "tema": nombre_tema,
        "d_int": float(get_d_int()),
        "r_tob": float(get_r_tob()),
        "q_esp": float(get_q_esp()),
        "esbeltez": float(get_esbeltez()),
        "n_toberas": int(round(float(get_n_tob()))),
        "h_crisol": int(round(float(get_h_crisol()))),
        "e_arena": int(round(float(get_e_arena()))),
        "refractario": str(dd_refractario.selected_key),
        "chapa": str(dd_chapa.selected_key),
        "modo_cano": str(dd_modo_cano.selected_key),
        "p_variador_hp": float(get_p_var()),
        "dp_soplado_mmca": float(get_dp_sop()),
        "d_salida_ventilador": float(get_d_sal_vent()),
        "angulo_toberas": float(get_ang_tob()),
        "overrides": dict(get_overrides() or {}),
    }

    nombre_html_obj = (
        "01_demo_integral_cubilote_interactivo_wasm.html"
        if modo_wasm_sel
        else "01_demo_integral_cubilote_estado.html"
    )
    ruta_html_objetivo = (
        Path("/proyectos/horno_cubilote/calculos/compartir_html") / nombre_html_obj
        if es_wasm_browser
        else reg.rutas["export_html"] / nombre_html_obj
    )

    bloques_qr = [mo.md("## Compartir Memoria (HTML + QR + Enlace GitHub)")]

    if btn_export_html.value and not es_wasm_browser:
        try:
            ruta_html_objetivo = mch.exportar_html_compartible(
                __file__,
                interactivo_wasm=modo_wasm_sel,
                valores_vivos=valores_vivos_actuales,
                tema=nombre_tema,
            )
            msg_push = ""
            if chk_push_gh.value:
                res_push = mch.publicar_archivo_en_github(ruta_html_objetivo)
                if res_push.get("ok"):
                    msg_push = f"  \n- **GitHub actualizado:** `{res_push['detalle']}` (¡QR listo para escanear!)"
                else:
                    msg_push = f"  \n- **Aviso Git push:** `{res_push.get('detalle')}`"
            bloques_qr.append(
                mo.callout(
                    mo.md(
                        f"**HTML generado con tus parámetros actuales** (`D_int = {valores_vivos_actuales['d_int']:.0f} mm`, "
                        f"`n = {valores_vivos_actuales['n_toberas']}`): `{ruta_html_objetivo.relative_to(reg.rutas['proyecto'])}`{msg_push}"
                    ),
                    kind="success",
                )
            )
        except Exception as exc:
            bloques_qr.append(mo.callout(mo.md(f"Error al exportar HTML: `{exc}`"), kind="danger"))

    bloques_qr.append(
        mch.tarjeta_qr_y_enlaces(
            mo,
            ruta_archivo=ruta_html_objetivo,
            interactivo_wasm=modo_wasm_sel,
            incluir_descarga_directa=(not es_wasm_browser),
            tema=nombre_tema,
        )
    )

    mo.vstack(bloques_qr)


if __name__ == "__main__":
    app.run()
