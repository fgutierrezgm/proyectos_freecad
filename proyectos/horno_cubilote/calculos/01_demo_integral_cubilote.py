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
    }
    # FIN_VALORES_VIVOS

    sw_tema = mch.selector_tema(mo, tema_por_defecto=str(VALORES_INICIALES.get("tema", "oceano_oscuro")))

    # Estados reactivos compartidos (permiten tener sliders gruesos y finos sincronizados en varias slides)
    get_d_int, set_d_int = mch.crear_estado_param(mo, VALORES_INICIALES["d_int"])
    get_r_tob, set_r_tob = mch.crear_estado_param(mo, VALORES_INICIALES["r_tob"])
    get_q_esp, set_q_esp = mch.crear_estado_param(mo, VALORES_INICIALES["q_esp"])
    get_esbeltez, set_esbeltez = mch.crear_estado_param(mo, VALORES_INICIALES["esbeltez"])
    return (
        VALORES_INICIALES,
        get_d_int,
        get_esbeltez,
        get_q_esp,
        get_r_tob,
        set_d_int,
        set_esbeltez,
        set_q_esp,
        set_r_tob,
        sw_tema,
    )


@app.cell
def _(
    VALORES_INICIALES,
    get_d_int,
    get_esbeltez,
    get_q_esp,
    get_r_tob,
    mch,
    mo,
    set_d_int,
    set_esbeltez,
    set_q_esp,
    set_r_tob,
    sw_tema,
):
    # Slide 1: Portada y Controles Maestros (ajuste grueso)
    ctrl_d_s1 = mch.controles_sincronizados(
        mo, get_d_int, set_d_int, "Diámetro interno crisol D_int", 160, 450, paso_grueso=10, paso_fino=1, unidad="mm"
    )
    ctrl_r_s1 = mch.controles_sincronizados(
        mo, get_r_tob, set_r_tob, "Relación área toberas (A_tob / A_horno)", 0.10, 0.32, paso_grueso=0.02, paso_fino=0.005
    )
    ctrl_q_s1 = mch.controles_sincronizados(
        mo, get_q_esp, set_q_esp, "Caudal específico aire q_esp", 50, 150, paso_grueso=5, paso_fino=1, unidad="m³/(min·m²)"
    )
    ctrl_esb_s1 = mch.controles_sincronizados(
        mo, get_esbeltez, set_esbeltez, "Esbeltez altura útil (H_util / D_int)", 3.0, 6.5, paso_grueso=0.2, paso_fino=0.05
    )

    sl_n_toberas = mo.ui.slider(
        start=2, stop=8, step=1, value=int(VALORES_INICIALES["n_toberas"]), label="Cantidad de toberas n"
    )
    sl_h_crisol = mo.ui.slider(
        start=180,
        stop=450,
        step=10,
        value=int(VALORES_INICIALES["h_crisol"]),
        label="Altura de crisol bajo toberas h_crisol [mm]",
    )
    sl_e_arena = mo.ui.slider(
        start=0,
        stop=30,
        step=5,
        value=int(VALORES_INICIALES.get("e_arena", 15)),
        label="Junta dilatación arena seca e_arena [mm]",
    )
    dd_refractario = mo.ui.dropdown(
        options={it["designacion"]: it["esp_mm"] for it in mch.CATALOGOS_COMERCIALES_AR["refractario_espesores"]},
        value=str(VALORES_INICIALES["refractario"]),
        label="Revestimiento refractario",
    )
    dd_chapa = mo.ui.dropdown(
        options={it["designacion"]: it["esp_mm"] for it in mch.CATALOGOS_COMERCIALES_AR["chapas_lac_f24"]},
        value=str(VALORES_INICIALES["chapa"]),
        label="Chapa virola exterior (mercado AR)",
    )
    dd_modo_cano = mo.ui.dropdown(
        options={"Automático (caño Sch 40 más cercano)": -1}
        | {it["designacion"]: idx for idx, it in enumerate(mch.CATALOGOS_COMERCIALES_AR["canos_acero_sch40"])},
        value=str(VALORES_INICIALES["modo_cano"]),
        label="Criterio caño comercial para toberas",
    )

    mo.vstack(
        [
            mo.hstack(
                [
                    mo.md("# Demo Integral: Horno de Cubilote Didáctico"),
                    sw_tema,
                ],
                justify="space-between",
                align="center",
            ),
            mo.md(
                """
                **Ecosistema Marimo + Obsidian (Zettelkasten) + FreeCAD**

                > **Tip de presentación:** presioná `Ctrl + .` para ver como aplicación limpia y probá cambiar el diseño arriba a la derecha a **Slides**. Los controles de ajuste fino en las diapositivas de gráficos están **sincronizados bidireccionalmente** con estos controles maestros.
                """
            ),
            mo.hstack(
                [
                    mo.vstack([mo.md("### Parámetros térmicos / geométricos"), ctrl_d_s1.grueso, ctrl_esb_s1.grueso, ctrl_r_s1.grueso, ctrl_q_s1.grueso]),
                    mo.vstack([mo.md("### Configuración constructiva y comercial"), sl_n_toberas, sl_h_crisol, sl_e_arena, dd_refractario, dd_chapa, dd_modo_cano]),
                ],
                gap=2,
            ),
        ]
    )
    return dd_chapa, dd_modo_cano, dd_refractario, sl_e_arena, sl_h_crisol, sl_n_toberas


@app.cell
def _(
    Q_,
    dd_chapa,
    dd_modo_cano,
    dd_refractario,
    get_d_int,
    get_esbeltez,
    get_q_esp,
    get_r_tob,
    mch,
    mo,
    np,
    plt,
    sl_e_arena,
    sl_h_crisol,
    sl_n_toberas,
    sw_tema,
):
    # Tema activo de la Familia Océano (4 paletas) aplicado a CSS y Matplotlib
    tema_css, nombre_tema, paleta = mch.aplicar_tema(mo, tema=sw_tema.value, plt=plt)
    es_oscuro = bool(paleta["es_oscuro"])

    # Núcleo de cálculo con unidades físicas verificadas (pint) + adopción comercial
    D_int = Q_(get_d_int(), "mm")
    r_tob = float(get_r_tob())
    q_esp = Q_(get_q_esp(), "m**3 / (min * m**2)")
    esbeltez = float(get_esbeltez())
    n_tob = int(sl_n_toberas.value)
    h_crisol = Q_(sl_h_crisol.value, "mm")
    esp_arena = Q_(sl_e_arena.value, "mm")
    esp_refr = Q_(dd_refractario.value, "mm")
    esp_chapa = Q_(dd_chapa.value, "mm")

    # 1. Sección del horno, altura útil y capas radiales (Refractario + Junta Arena + Chapa)
    A_horno = (np.pi * (D_int / 2) ** 2).to("cm**2")
    H_util = (esbeltez * D_int).to("mm")
    D_int_virola = (D_int + 2 * (esp_refr + esp_arena)).to("mm")
    D_ext_virola = (D_int_virola + 2 * esp_chapa).to("mm")

    # 2. Dimensionamiento teórico de toberas
    A_tob_teo = (r_tob * A_horno).to("cm**2")
    d_tob_teo = (2 * np.sqrt((A_tob_teo / n_tob) / np.pi)).to("mm")

    # 3. Adopción comercial argentina (Caño IRAM 2502 / ASTM A53 Sch 40)
    idx_manual = None if dd_modo_cano.value == -1 else int(dd_modo_cano.value)
    adop_cano = mch.adoptar_comercial(
        d_tob_teo,
        catalogo="canos_acero_sch40",
        clave="d_int_mm",
        criterio="cercano",
        indice_manual=idx_manual,
    )
    d_tob_adop = Q_(adop_cano["valor_adoptado_mm"], "mm")
    d_tob_ext_adop = Q_(adop_cano["item"]["d_ext_mm"], "mm")

    # 4. Verificación aerodinámica con el caño comercial realmente adoptado
    A_tob_real = (n_tob * np.pi * (d_tob_adop / 2) ** 2).to("cm**2")
    r_tob_real = float((A_tob_real / A_horno).to("dimensionless").magnitude)
    Q_aire = (q_esp * A_horno.to("m**2")).to("m**3 / min")
    Q_aire_m3h = Q_aire.to("m**3 / hour")
    v_tob_real = (Q_aire / A_tob_real.to("m**2")).to("m / s")

    # 5. Verificaciones incorporadas de Capello, EPN (2009), UNAM (1992) y Chicago Blower
    rel_h_crisol = float((h_crisol / D_int).to("dimensionless").magnitude)
    A_caja_viento = (2.15 * A_tob_real).to("cm**2")  # UNAM p.63: A_cv = (2.0..2.5) * A_tt
    A_conducto = (1.15 * A_tob_real).to("cm**2")  # EPN p.50: A_c = 1.15 * S_1
    d_conducto = (2 * np.sqrt(A_conducto / np.pi)).to("mm")
    W_fusion_kgh = float(0.75 * A_horno.magnitude)  # Capello / Hilly & Chaussin: ~0.75 kg/(h·cm²)
    dP_soplado_mmca = 400.0  # Rango típico cubilotes chicos (350–500 mmCA, Hilly & Chaussin / Capello)
    eta_vent = 0.60  # Rendimiento global ventilador centrífugo + transmisión
    P_soplador_kw = float((Q_aire.to("m**3 / s").magnitude) * (dP_soplado_mmca * 9.80665) / (eta_vent * 1000.0))
    P_soplador_hp = P_soplador_kw / 0.7457

    # 6. Dimensionamiento constructivo completo para las 11 piezas CAD (Fuente Única de Verdad)
    _d_int_v = float(D_int.magnitude)
    _d_ext_v = float(D_ext_virola.magnitude)
    _h_cris_v = float(h_crisol.magnitude)
    _h_util_v = float(H_util.magnitude)

    a_boca_carga = Q_(_h_cris_v + _h_util_v, "mm")
    # Boca de carga cuadrada: ~0.75*D_int redondeado a 10 mm, acotada <= 0.50*D_ext para curvatura limpia
    l_boca_carga = Q_(max(160.0, min(round((0.75 * _d_int_v) / 10.0) * 10.0, round((0.50 * _d_ext_v) / 10.0) * 10.0)), "mm")
    # Altura total virola: boca de carga + altura puerta + margen superior 250 mm (aloja guías 2*l_boca_carga)
    l_cubilote = Q_(a_boca_carga.magnitude + l_boca_carga.magnitude + 250.0, "mm")

    # Abertura cuadrada inferior del aro (inscrita en D_int: lado <= D_int/sqrt(2), múltiplo de 10 mm -> 100% apoyo refractario)
    lado_abertura_fondo = Q_(max(120.0, float(int((_d_int_v / np.sqrt(2.0)) // 10.0) * 10)), "mm")
    e_tapa_fondo = Q_(12.0 if _d_ext_v <= 550.0 else 20.0, "mm")
    d_oreja_fondo = Q_(round((0.30 * (lado_abertura_fondo.magnitude / 2.0)) / 5.0) * 5.0, "mm")

    # Bisagras comerciales munición de ala soldable (catálogo AR: 75×75×3 mm para fondo <=250, 100×75×3 mm para >250)
    l_bisagra_fondo = Q_(75.0 if lado_abertura_fondo.magnitude <= 250.0 else 100.0, "mm")
    l_planchuela_bisagra = Q_(37.5, "mm")  # ala comercial 75/2 = 37.5 mm (catálogo TBM / herrero)
    e_planchuela_bisagra = Q_(3.0, "mm")   # chapa comercial 3.0 mm reforzada
    r_vastago_bisagra = Q_(7.0, "mm")      # nudo exterior Ø14 mm (perno Ø8 mm + arandelas bronce)
    d_perno_bisagra = Q_(8.0, "mm")
    e_arandela_bisagra = Q_(1.0, "mm")

    # Patas de soporte inclinadas (4 unidades a 45°/135°/225°/315° con Caño 1 1/2" Sch 40 = Ø48.3 mm)
    h_patas = Q_(500.0, "mm")
    d_patas = Q_(48.3, "mm")
    d_base_patas = Q_(_d_ext_v - d_patas.magnitude, "mm")
    d_piso_patas = Q_(d_base_patas.magnitude + 200.0, "mm")

    # Piquera de colada (-Y) y escoriadero (+X, ~135 mm bajo eje de toberas)
    d_colada = Q_(30.0 if _d_int_v <= 350.0 else 40.0, "mm")
    l_canal_colada = Q_(150.0, "mm")
    angulo_colada = 10.0
    e_canal = Q_(4.0, "mm")
    d_escoriadero = Q_(45.0 if _d_int_v <= 350.0 else 80.0, "mm")
    a_escoriadero = Q_(max(90.0, round((_h_cris_v - 160.0) / 10.0) * 10.0), "mm")
    l_canal_escoriadero = Q_(150.0, "mm")
    angulo_escoriadero = 10.0

    # Campana superior y salida de chimenea (~0.55*D_int redondeado a 10 mm)
    d_chimenea = Q_(max(120.0, round((0.55 * _d_int_v) / 10.0) * 10.0), "mm")
    l_campana = Q_(max(250.0, round((0.80 * _d_ext_v) / 50.0) * 50.0), "mm")
    e_campana = Q_(float(esp_chapa.magnitude), "mm")

    # Caja de viento y caños de tobera
    l_tobera = Q_(120.0 if _d_ext_v <= 550.0 else 200.0, "mm")
    e_caja_viento = Q_(float(esp_chapa.magnitude), "mm")

    # Compuerta de boca de carga y guías verticales
    e_tapa_carga = Q_(6.35 if _d_ext_v <= 550.0 else 10.0, "mm")
    dx_agarre_carga = Q_(round((0.30 * l_boca_carga.magnitude) / 5.0) * 5.0, "mm")
    luz_guia_carga = Q_(round((e_tapa_carga.magnitude + 3.65) * 2.0) / 2.0, "mm")
    l_guia_carga = Q_(2.0 * l_boca_carga.magnitude, "mm")

    # 7. Parámetros secundarios de piezas + TODA la geometría/trigonometría de montaje de ensamblajes
    #    (CERO cálculos en los scripts de FreeCAD: todo nace, se verifica y se exporta desde aquí)
    _r_ext_v = _d_ext_v / 2.0
    _r_int_tapa = _r_ext_v - float(e_tapa_carga.magnitude)
    _x_borde_carga = float(l_boca_carga.magnitude) / 2.0
    _ang_borde_rad = float(np.arcsin(min(0.95, _x_borde_carga / _r_ext_v)))
    _ang_borde_deg = float(np.degrees(_ang_borde_rad))
    _y_ext_b = float(np.sqrt(max(1.0, _r_ext_v**2 - _x_borde_carga**2)))
    _y_int_b = float(np.sqrt(max(1.0, _r_int_tapa**2 - _x_borde_carga**2)))
    _ala_guia = 15.0
    _e_guia = 3.0
    _e_tope = 5.0
    _dy_tapa = float(np.ceil((float(e_tapa_carga.magnitude) + 0.5 * float(luz_guia_carga.magnitude) + _e_guia + 4.0) / max(0.5, float(np.cos(_ang_borde_rad)))))
    _pen_canal = 5.0
    _y_mid_rel = 0.5 * (_y_ext_b + _y_int_b) + _dy_tapa - _r_ext_v
    _gx_guia = _x_borde_carga - _pen_canal * float(np.cos(_ang_borde_rad))
    _gy_guia = _y_mid_rel + _pen_canal * float(np.sin(_ang_borde_rad))

    _holg_axial = 0.25
    _holg_perno = 0.20
    _gap_ar = float(e_arandela_bisagra.magnitude) + 2.0 * _holg_axial
    _l_bis = float(l_bisagra_fondo.magnitude)
    _l_nud = (_l_bis - 4.0 * _gap_ar) / 5.0
    _h_lado = float(lado_abertura_fondo.magnitude) / 2.0
    _y_bis = min(_h_lado - 0.5 * _l_bis - 6.0, max(0.55 * _h_lado, 0.5 * _l_bis + 18.0))

    _r2_cv = float(np.sqrt(float(A_caja_viento.magnitude) * 100.0 / np.pi))
    _r1_cv = _r_ext_v + float(l_tobera.magnitude) + _r2_cv - 10.0
    _r_base_patas = float(d_base_patas.magnitude) / 2.0
    _xy_pata_diag = _r_base_patas * float(np.sin(np.radians(45.0)))

    # Verificaciones geométricas y de despeje en ensamblaje (100% en Marimo)
    _margen_apoyo_refr = (_d_int_v - float(lado_abertura_fondo.magnitude) * float(np.sqrt(2.0))) / 2.0
    _luz_piso_puerta = float(h_patas.magnitude) - (_h_lado + float(r_vastago_bisagra.magnitude))
    _z_min_cv = _h_cris_v - _r2_cv
    _z_max_esc = float(a_escoriadero.magnitude) + float(d_escoriadero.magnitude) + float(e_canal.magnitude)
    _despeje_cv_esc = _z_min_cv - _z_max_esc
    _margen_guia_virola = float(l_cubilote.magnitude) - (float(a_boca_carga.magnitude) + float(l_guia_carga.magnitude))

    cad_extra = {
        # Parámetros secundarios de piezas (antes fijos en FreeCAD)
        "holgura_axial": (Q_(_holg_axial, "mm"), "Holgura axial por lado entre nudillo y arandela de bronce", "geometria-solera-cama-arena", ["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil"]),
        "holgura_perno": (Q_(_holg_perno, "mm"), "Holgura radial entre perno y alojamiento de nudillo (anti-engrane)", "geometria-solera-cama-arena", ["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil"]),
        "d_taladro_ala": (Q_(6.5, "mm"), "Diámetro taladro fijación M6 o soldadura tapón en alas de bisagra (×2)", "geometria-solera-cama-arena", ["Bisagra_06A_Hoja_Fija", "Bisagra_06B_Hoja_Movil"]),
        "d_cabeza_perno": (Q_(12.0, "mm"), "Diámetro exterior cabezas tope del perno comercial de bisagra", "geometria-solera-cama-arena", ["Bisagra_06C_Perno"]),
        "h_cabeza_perno": (Q_(3.0, "mm"), "Altura axial de cada cabeza terminal del perno de bisagra", "geometria-solera-cama-arena", ["Bisagra_06C_Perno"]),
        "holgura_cabeza": (Q_(0.20, "mm"), "Holgura axial entre cabeza del perno y nudillo extremo", "geometria-solera-cama-arena", ["Bisagra_06C_Perno"]),
        "holgura_arandela": (Q_(0.15, "mm"), "Holgura radial interior de arandela de bronce respecto al perno", "geometria-solera-cama-arena", ["Bisagra_06D_Arandela_Bronce"]),
        "ancho_traba": (Q_(32.0, "mm"), "Ancho exterior (Y) de la horquilla de traba inferior de puerta", "geometria-solera-cama-arena", ["Puerta_Fondo_05"]),
        "alto_traba": (Q_(14.0, "mm"), "Altura exterior (Z) de la horquilla de traba bajo la puerta", "geometria-solera-cama-arena", ["Puerta_Fondo_05"]),
        "e_traba": (Q_(4.0, "mm"), "Espesor de pared de la horquilla de traba inferior reforzada", "geometria-solera-cama-arena", ["Puerta_Fondo_05"]),
        "prof_traba": (Q_(12.0, "mm"), "Ancho axial (X) de la horquilla de traba inferior", "geometria-solera-cama-arena", ["Puerta_Fondo_05"]),
        "l_boca_aire": (Q_(220.0, "mm"), "Longitud del tramo tangencial de entrada de aire desde soplador", "fuente-catalogo-chicago-blower", ["Caja_Viento_Toberas_09"]),
        "l_agarre": (Q_(50.0, "mm"), "Longitud radial total del pomo de agarre de compuerta de carga", "dec-tapa-carga-guillotina", ["Tapa_Boca_Carga_10"]),
        "d_agarre_ext": (Q_(36.0, "mm"), "Diámetro exterior de base y cabeza del pomo de agarre", "dec-tapa-carga-guillotina", ["Tapa_Boca_Carga_10"]),
        "d_agarre_cint": (Q_(22.0, "mm"), "Diámetro de cintura del pomo de agarre", "dec-tapa-carga-guillotina", ["Tapa_Boca_Carga_10"]),
        "ala_guia": (Q_(_ala_guia, "mm"), "Profundidad libre interior de las alas del perfil U guía", "dec-tapa-carga-guillotina", ["Guia_Puerta_Carga_11"]),
        "e_guia": (Q_(_e_guia, "mm"), "Espesor de pared del perfil U plegado de guía vertical", "dec-tapa-carga-guillotina", ["Guia_Puerta_Carga_11"]),
        "e_tope": (Q_(_e_tope, "mm"), "Espesor del tope inferior soldado en cada guía vertical", "dec-tapa-carga-guillotina", ["Guia_Puerta_Carga_11"]),
        # Cotas de montaje precalculadas para Ensamblaje_Horno_Cubilote y Subensamblaje_Bisagra_Comercial_06
        "r2_toro_caja_viento": (Q_(round(_r2_cv, 2), "mm"), "Radio transversal de sección del colector toroidal (sqrt(A_cv/pi))", "fuente-cubilote-ingenieria-quimica", ["Caja_Viento_Toberas_09"]),
        "r1_toro_caja_viento": (Q_(round(_r1_cv, 2), "mm"), "Radio mayor al eje del colector toroidal (R_ext+l_tob+r2-10)", "fuente-cubilote-ingenieria-quimica", ["Caja_Viento_Toberas_09"]),
        "ang_desfase_toberas": (round(180.0 / max(1, n_tob), 2), "Desfase angular de la corona de toberas [deg] (despeja piquera y escoria)", "altura-y-distribucion-toberas", ["Cuerpo_Cubilote_01", "Caja_Viento_Toberas_09"]),
        "r_base_patas": (Q_(round(_r_base_patas, 2), "mm"), "Radio de apoyo superior de las 4 patas bajo Aro_Fondo_04", "partes-funcionales-cubilote", ["Ensamblaje_Horno_Cubilote"]),
        "xy_pata_diag": (Q_(round(_xy_pata_diag, 2), "mm"), "Coordenada X/Y de apoyo de las 4 patas a 45°/135°/225°/315°", "partes-funcionales-cubilote", ["Ensamblaje_Horno_Cubilote"]),
        "gap_arandela_bisagra": (Q_(round(_gap_ar, 2), "mm"), "Intersticio axial entre nudillos de bisagra comercial (arandela + 2*holgura)", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "l_nudillo_bisagra": (Q_(round(_l_nud, 2), "mm"), "Longitud axial de cada uno de los 5 nudillos de la bisagra comercial", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "dy_arandela_1": (Q_(round(1 * _l_nud + 0.5 * _gap_ar - 0.5 * _l_bis, 3), "mm"), "Posición Y relativa arandela bronce #1 respecto a LCS_Eje_Giro", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "dy_arandela_2": (Q_(round(2 * _l_nud + 1.5 * _gap_ar - 0.5 * _l_bis, 3), "mm"), "Posición Y relativa arandela bronce #2 respecto a LCS_Eje_Giro", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "dy_arandela_3": (Q_(round(3 * _l_nud + 2.5 * _gap_ar - 0.5 * _l_bis, 3), "mm"), "Posición Y relativa arandela bronce #3 respecto a LCS_Eje_Giro", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "dy_arandela_4": (Q_(round(4 * _l_nud + 3.5 * _gap_ar - 0.5 * _l_bis, 3), "mm"), "Posición Y relativa arandela bronce #4 respecto a LCS_Eje_Giro", "geometria-solera-cama-arena", ["Subensamblaje_Bisagra_Comercial_06", "Ensamblaje_Horno_Cubilote"]),
        "x_eje_bisagra_fondo": (Q_(round(_h_lado, 2), "mm"), "Posición ±X del eje de bisagra y borde de abertura cuadrada", "geometria-solera-cama-arena", ["Ensamblaje_Horno_Cubilote"]),
        "y_montaje_bisagra_fondo": (Q_(round(_y_bis, 2), "mm"), "Posición ±Y de montaje de cada par de bisagras en borde de puerta", "geometria-solera-cama-arena", ["Ensamblaje_Horno_Cubilote"]),
        "ang_borde_boca_carga": (round(_ang_borde_deg, 3), "Ángulo tangente del borde de la compuerta curva sobre virola [deg]", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
        "dy_tapa_carga": (Q_(round(_dy_tapa, 2), "mm"), "Despeje radial exterior de compuerta de carga respecto a virola", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
        "pen_canal_guia": (Q_(_pen_canal, "mm"), "Penetración del borde de la compuerta dentro del canal U de guía", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
        "gx_guia_carga": (Q_(round(_gx_guia, 3), "mm"), "Coordenada ±X de montaje de guías verticales respecto a LCS_Boca_Carga", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
        "gy_guia_carga": (Q_(round(_gy_guia, 3), "mm"), "Coordenada Y de montaje de guías verticales respecto a LCS_Boca_Carga", "dec-tapa-carga-guillotina", ["Ensamblaje_Horno_Cubilote"]),
    }
    verif_montaje = {
        "margen_apoyo_refr": round(_margen_apoyo_refr, 1),
        "luz_piso_puerta": round(_luz_piso_puerta, 1),
        "despeje_cv_esc": round(_despeje_cv_esc, 1),
        "margen_guia_virola": round(_margen_guia_virola, 1),
        "y_bis": round(_y_bis, 1),
        "dy_tapa": round(_dy_tapa, 1),
    }

    tema_css
    return (
        A_caja_viento,
        A_conducto,
        A_horno,
        A_tob_real,
        A_tob_teo,
        D_ext_virola,
        D_int,
        D_int_virola,
        H_util,
        P_soplador_hp,
        P_soplador_kw,
        Q_aire,
        Q_aire_m3h,
        W_fusion_kgh,
        a_boca_carga,
        a_escoriadero,
        adop_cano,
        angulo_colada,
        angulo_escoriadero,
        cad_extra,
        dP_soplado_mmca,
        d_base_patas,
        d_chimenea,
        d_colada,
        d_conducto,
        d_escoriadero,
        d_oreja_fondo,
        d_patas,
        d_perno_bisagra,
        d_piso_patas,
        d_tob_adop,
        d_tob_ext_adop,
        d_tob_teo,
        dx_agarre_carga,
        e_arandela_bisagra,
        e_caja_viento,
        e_campana,
        e_canal,
        e_planchuela_bisagra,
        e_tapa_carga,
        e_tapa_fondo,
        esbeltez,
        esp_arena,
        esp_chapa,
        esp_refr,
        h_crisol,
        h_patas,
        l_bisagra_fondo,
        l_boca_carga,
        l_campana,
        l_canal_colada,
        l_canal_escoriadero,
        l_cubilote,
        l_guia_carga,
        l_planchuela_bisagra,
        l_tobera,
        lado_abertura_fondo,
        luz_guia_carga,
        n_tob,
        nombre_tema,
        paleta,
        q_esp,
        r_tob,
        r_tob_real,
        r_vastago_bisagra,
        rel_h_crisol,
        v_tob_real,
        verif_montaje,
    )


@app.cell
def _(
    A_horno,
    A_tob_real,
    A_tob_teo,
    D_int,
    H_util,
    P_soplador_hp,
    Q_aire,
    d_tob_teo,
    esbeltez,
    mch,
    mo,
    n_tob,
    q_esp,
    r_tob,
    r_tob_real,
    rel_h_crisol,
    v_tob_real,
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
        nota=f"Área teórica total de toberas: {A_tob_teo.magnitude:.1f} cm².",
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
        expr_sustitucion=rf"{esbeltez:.2f} \cdot {D_int.magnitude:.0f}\text{{ mm}}",
        resultado=H_util,
        unidad_salida="mm",
        decimales=0,
        ref_wiki="esbeltez-altura-util-cubilote",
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
    sem_esb = mch.semaforo_verificacion(
        mo,
        parametro="Esbeltez útil H_util / D_int",
        valor=esbeltez,
        minimo=3.5,
        maximo=6.0,
        decimales=2,
        ref_wiki="esbeltez-altura-util-cubilote",
        criterio_ok="Proporción adecuada para precalentamiento y operación segura en laboratorio.",
        criterio_alerta="Esbeltez atípica: menor a 3.5 pierde eficiencia térmica; mayor a 6.0 dificulta carga didáctica.",
    )
    sem_crisol = mch.semaforo_verificacion(
        mo,
        parametro="Relación altura de crisol h_crisol / D_int (EPN / UNAM)",
        valor=rel_h_crisol,
        minimo=0.80,
        maximo=1.50,
        decimales=2,
        ref_wiki="lecciones-arranque-operacion-cubilotes-pequenos",
        criterio_ok="Dentro del límite experimental (0.8–1.5): evita enfriamiento del metal en la caída al crisol.",
        criterio_alerta="Fuera de 0.8–1.5: si >1.5 el hierro sale pastoso/frío (falla comprobada en UNAM 1992 con 700 mm).",
    )
    sem_pot = mch.semaforo_verificacion(
        mo,
        parametro="Potencia estimada de ventilador centrífugo (400 mmCA, η=60%)",
        valor=P_soplador_hp,
        minimo=0.40,
        maximo=2.00,
        unidad="HP",
        decimales=2,
        ref_wiki="fuente-catalogo-chicago-blower",
        criterio_ok="Compatible con el variador de velocidad disponible (≤ 2.0 HP). Ver Chicago Blower D53 / D99.",
        criterio_alerta="Supera los 2.0 HP del variador disponible (o resulta insuficiente): ajustá D_int o q_esp.",
    )
    sem_ntob = mch.semaforo_verificacion(
        mo,
        parametro="Cantidad de toberas equidistantes n (UNAM / EPN / Capello)",
        valor=n_tob,
        minimo=4,
        maximo=6,
        decimales=0,
        ref_wiki="comparativa-cubilotes-didacticos-construidos",
        criterio_ok="Distribución homogénea probada en caliente (EPN: 4 toberas; UNAM: 6 toberas).",
        criterio_alerta="Con n < 4 se forman plastas frías en paredes opuestas (falla UNAM con 2 toberas); con n > 6 se complica la fabricación.",
    )

    mo.vstack(
        [
            mo.md("## Módulo 1: Memoria estilo Mathcad + Verificación con Fundamentos Atómicos"),
            eq1,
            eq2,
            eq3,
            eq4,
            mo.md("### Semáforos de verificación automática (Capello + Tesis EPN 2009 / UNAM 1992)"),
            sem_vel,
            sem_rel,
            sem_esb,
            sem_crisol,
            sem_pot,
            sem_ntob,
        ]
    )


@app.cell
def _(
    D_ext_virola,
    D_int_virola,
    a_boca_carga,
    a_escoriadero,
    adop_cano,
    d_base_patas,
    d_chimenea,
    d_colada,
    d_escoriadero,
    d_patas,
    d_piso_patas,
    d_tob_ext_adop,
    dd_chapa,
    dd_refractario,
    e_campana,
    e_tapa_carga,
    e_tapa_fondo,
    esp_arena,
    esp_chapa,
    esp_refr,
    h_patas,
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
    verif_montaje,
):
    # Slide 3 — Módulo 3: Adopción Comercial Trazable + Derivación Constructiva Completa (11 Piezas CAD)
    tarj_cano = mch.tarjeta_adopcion_comercial(
        mo,
        titulo="Toberas de inyección de aire (IRAM 2502 / Sch 40)",
        resultado_adop=adop_cano,
        ref_wiki="relacion-area-toberas",
    )

    resumen_virola = mo.callout(
        mo.md(
            f"**Capas radiales y carcasa adoptadas para el CAD:**  \n"
            f"- **Agujero de alojamiento de tobera en virola (`d_ext_tobera`):** `{d_tob_ext_adop.magnitude:.1f} mm` *(Ø exterior real del {adop_cano['designacion']})*  \n"
            f"- **Pared refractaria (`esp_refractario`):** `{esp_refr.magnitude:.0f} mm` — *{dd_refractario.selected_key}*  \n"
            f"- **Junta dilatación arena seca (`esp_arena_dilatacion`):** `{esp_arena.magnitude:.0f} mm` *(Capello Cap. XII / EPN p. 62)*  \n"
            f"- **Chapa virola (`esp_chapa_virola`):** `{esp_chapa.magnitude:.2f} mm` — *{dd_chapa.selected_key}*  \n"
            f"- **Diámetros de carcasa (`d_int_virola` / `d_ext_virola`):** **`{D_int_virola.magnitude:.1f} mm` / `{D_ext_virola.magnitude:.1f} mm`**"
        ),
        kind="neutral",
    )

    tabla_cad_derivado = mo.callout(
        mo.md(
            f"**Parámetros constructivos derivados para las 11 piezas FreeCAD (`parametros_calculados.json`):**\n\n"
            f"| Subconjunto | Parámetros adoptados (SSOT Marimo → FreeCAD) |\n"
            f"|---|---|\n"
            f"| **Virola (`01`)** | Altura total `l_cubilote = {l_cubilote.magnitude:.0f} mm` · Boca carga `l_boca_carga = {l_boca_carga.magnitude:.0f}×{l_boca_carga.magnitude:.0f} mm` en `Z = {a_boca_carga.magnitude:.0f} mm` |\n"
            f"| **Fondo y puertas (`04`/`05`/`06`)** | Abertura cuadrada `lado_abertura_fondo = {lado_abertura_fondo.magnitude:.0f}×{lado_abertura_fondo.magnitude:.0f} mm` (2 puertas `{lado_abertura_fondo.magnitude/2:.0f}×{lado_abertura_fondo.magnitude:.0f}×{e_tapa_fondo.magnitude:.0f} mm` del mismo chapón) · 4 bisagras `L = {l_bisagra_fondo.magnitude:.0f} mm` |\n"
            f"| **Patas (`03`)** | 4 patas a `45°/135°/225°/315°` (frente y escoriadero libres), `h_patas = {h_patas.magnitude:.0f} mm`, `Ø{d_patas.magnitude:.1f} mm` (caño 1 1/2\" Sch 40), `Øbase = {d_base_patas.magnitude:.1f} mm` / `Øpiso = {d_piso_patas.magnitude:.1f} mm` |\n"
            f"| **Colada y escoriadero (`07`/`08`)** | Piquera `Ø{d_colada.magnitude:.0f} mm` (`-Y`, 10°) · Escoriadero `Ø{d_escoriadero.magnitude:.0f} mm` (`+X`, `Z = {a_escoriadero.magnitude:.0f} mm`, 10°) |\n"
            f"| **Campana (`02`) y carga (`10`/`11`)** | Campana `h = {l_campana.magnitude:.0f} mm`, salida `Ø{d_chimenea.magnitude:.0f} mm`, `e = {e_campana.magnitude:.1f} mm` · Tapa carga `e = {e_tapa_carga.magnitude:.2f} mm` · Guías `L = {l_guia_carga.magnitude:.0f} mm`, luz `{luz_guia_carga.magnitude:.1f} mm` · Caños tobera `L = {l_tobera.magnitude:.0f} mm` |"
        ),
        kind="info",
    )

    verif_cad = mo.callout(
        mo.md(
            f"**Verificaciones Mecánicas y de Montaje (100 % calculadas en Marimo):**  \n"
            f"- **Apoyo del refractario en las 4 esquinas del aro cuadrado:** margen **`+{verif_montaje['margen_apoyo_refr']:.1f} mm`** *(100 % apoyado)*  \n"
            f"- **Luz libre al piso con puertas abatidas a -90°:** **`{verif_montaje['luz_piso_puerta']:.0f} mm`**  \n"
            f"- **Despeje vertical Caja de Viento ↔ Escoriadero:** **`+{verif_montaje['despeje_cv_esc']:.1f} mm`**  \n"
            f"- **Margen superior guías de carga ↔ brida campana:** **`+{verif_montaje['margen_guia_virola']:.0f} mm`** · despeje radial compuerta: **`{verif_montaje['dy_tapa']:.0f} mm`** · montaje bisagras: **`Y = ±{verif_montaje['y_bis']:.1f} mm`**"
        ),
        kind="success" if min(verif_montaje["margen_apoyo_refr"], verif_montaje["despeje_cv_esc"], verif_montaje["margen_guia_virola"]) > 0 else "warn",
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
    d_tob_adop,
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
        mo, get_d_int, set_d_int, "D_int", 160, 450, paso_grueso=10, paso_fino=1, unidad="mm"
    )
    ctrl_esb_fino = mch.controles_sincronizados(
        mo, get_esbeltez, set_esbeltez, "Esbeltez H_util/D_int", 3.0, 6.5, paso_grueso=0.2, paso_fino=0.05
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
    )

    panel_derecho_svg = mo.vstack(
        [
            mo.md("### Ajuste fino geométrico\n*(Sincronizado con toda la memoria)*"),
            ctrl_d_fino.panel_lateral,
            mo.md("---"),
            ctrl_esb_fino.panel_lateral,
            mo.md(
                "*Pasá el mouse sobre las zonas del corte técnico (virola, refractario, crisol, toberas) para inspeccionar cada elemento.*"
            ),
        ],
        gap=0.8,
    )

    mo.vstack(
        [
            mo.md("## Módulo 2 + 4: Croquis Técnico SVG Paramétrico en Vivo + Controles Sincronizados"),
            mo.hstack([croquis_svg.to_html(mo), panel_derecho_svg], align="center", widths=[0.62, 0.38], gap=2),
        ]
    )
    return (croquis_svg,)


@app.cell
def _(
    D_int,
    Q_aire,
    adop_cano,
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
    set_q_esp,
    set_r_tob,
    v_tob_real,
):
    # Slide 5 — Curvas paramétricas + Diagrama Mermaid reactivo + Ajuste fino aerodinámico al costado
    ctrl_r_fino = mch.controles_sincronizados(
        mo, get_r_tob, set_r_tob, "Relación A_tob / A_horno", 0.10, 0.32, paso_grueso=0.02, paso_fino=0.005
    )
    ctrl_q_fino = mch.controles_sincronizados(
        mo, get_q_esp, set_q_esp, "Caudal esp. q_esp", 50, 150, paso_grueso=5, paso_fino=1, unidad="m³/(min·m²)"
    )

    d_rango = np.linspace(160, 450, 120)
    a_rango = np.pi * (d_rango / 2) ** 2
    d_tob_curva = 2 * np.sqrt((r_tob * a_rango / n_tob) / np.pi)

    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    st0 = mch.estilo_serie(nombre_tema, 0)
    st1 = mch.estilo_serie(nombre_tema, 1)
    st2 = mch.estilo_serie(nombre_tema, 2)
    ax.plot(
        d_rango,
        d_tob_curva,
        color=st0["color"],
        linestyle=st0["linestyle"],
        linewidth=st0["linewidth"],
        label=f"Ø teórico ({n_tob} toberas, r={r_tob:.3f})",
    )
    for it in mch.CATALOGOS_COMERCIALES_AR["canos_acero_sch40"]:
        if 18 <= it["d_int_mm"] <= 70:
            ax.axhline(it["d_int_mm"], color=paleta["gris"], linestyle=":", linewidth=0.9)
            ax.text(163, it["d_int_mm"] + 0.9, it["designacion"].split(" Sch")[0], fontsize=8, color=paleta["gris"])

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
    ax.set_xlabel("Diámetro interno del crisol D_int [mm]")
    ax.set_ylabel("Diámetro interno de tobera [mm]")
    ax.set_title("Escalones comerciales IRAM 2502 vs Curva teórica", color=paleta["titulo"])
    ax.grid(True)
    ax.legend(loc="upper left", fontsize=8.5, frameon=False)
    plt.tight_layout()

    est_z = "ok" if 12.0 <= v_tob_real.magnitude <= 25.0 else "alerta"
    desig_segura = mch.etiqueta_mermaid(adop_cano["designacion"])
    diagrama_mermaid_str = f"""flowchart LR
    S["Soplador<br/>Q = {Q_aire.magnitude:.2f} m³/min"] --> C["{desig_segura}<br/>{n_tob} × Øint {d_tob_adop.magnitude:.1f} mm"]
    C --> Z["Zona de Fusión<br/>v = {v_tob_real.magnitude:.1f} m/s"]
    style S {mch.estilo_mermaid_nodo(nombre_tema, "normal")}
    style C {mch.estilo_mermaid_nodo(nombre_tema, "cian")}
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
                            mo.md("---"),
                            ctrl_q_fino.panel_lateral,
                        ]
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
    D_ext_virola,
    D_int,
    H_util,
    P_soplador_hp,
    P_soplador_kw,
    Q_aire,
    Q_aire_m3h,
    W_fusion_kgh,
    dP_soplado_mmca,
    d_conducto,
    d_tob_adop,
    esp_arena,
    esp_chapa,
    esp_refr,
    h_crisol,
    mo,
    n_tob,
    r_tob_real,
    rel_h_crisol,
):
    # Slide 5B — Validación Experimental (Tesis EPN 2009 & UNAM 1992), Soplador ≤2 HP y Checklist Operativo
    _h_tot_boca = h_crisol.magnitude + H_util.magnitude
    tabla_benchmark = f"""
    ## Módulo 4B: Validación Experimental (`EPN 2009` + `UNAM 1992`), Soplador (`≤ 2 HP`) y Operación

    Comparativa en vivo del **diseño actual** frente a dos cubilotes didácticos **construidos y probados en caliente** (`[[comparativa-cubilotes-didacticos-construidos]]`):

    | Parámetro | **Tu diseño (en vivo)** | EPN Quito (2009) | UNAM México (1992) | Prototipo CAD inicial |
    |---|---:|---:|---:|---:|
    | **Diámetro interno $D_{{int}}$** | **`{D_int.magnitude:.0f} mm`** | `230 mm` | `254 mm` | `800 mm` *(industrial)* |
    | **Diámetro exterior $D_{{ext}}$** | **`{D_ext_virola.magnitude:.1f} mm`** | `480 mm` | `508 mm` | `970 mm` |
    | **Chapa / Refract. + Arena** | **`{esp_chapa.magnitude:.1f} / {esp_refr.magnitude:.0f}+{esp_arena.magnitude:.0f} mm`** | `3 / 97+25 mm` | `12,7 / 114 mm` | `10 / 75 mm` |
    | **Altura crisol $h_{{crisol}}$ ($h/D$)** | **`{h_crisol.magnitude:.0f} mm` (`{rel_h_crisol:.2f}`)** | `180 mm` (`0,78`) | `305–380 mm` (`1,2–1,5`) | `874 mm` (`1,09`) |
    | **Altura total a boca de carga** | **`{_h_tot_boca:.0f} mm`** | `1380 mm` | `2040 mm` | `1600 mm` |
    | **Toberas ($n$ y $A_{{tob}}/A_{{horno}}$)** | **`{n_tob}` (`{r_tob_real*100:.1f} %`)** | `4` (`20,0 %`) | `6` (`16,7 %`) | `20×Ø20` (`1,25 %` ⚠️) |
    | **Producción estimada** | **`~{W_fusion_kgh:.0f} kg/h`** | Didáctico | `~100 kg/h` | `~4000 kg/h` |
    """

    caja_y_soplador = mo.callout(
        mo.md(
            f"**Dimensionamiento de Caja de Viento, Conducto y Ventilador (Capello + EPN + UNAM + Chicago Blower):**  \n"
            f"- **Sección caja de viento anular rectangular (`2,15 × A_tob,real`):** **`{A_caja_viento.magnitude:.1f} cm²`** *(UNAM p. 63: rango `2,0–2,5 × A_tt`)*  \n"
            f"- **Conducto circular recto (`1,15 × A_tob,real`, entrada tangencial):** **`{A_conducto.magnitude:.1f} cm²`** → **`Ø {d_conducto.magnitude:.0f} mm`** *(EPN p. 50)*  \n"
            f"- **Caudal de aire requerido:** **`{Q_aire.magnitude:.2f} m³/min`** (**`{Q_aire_m3h.magnitude:.0f} m³/h`**) a **`{dP_soplado_mmca:.0f} mmCA`**  \n"
            f"- **Potencia estimada en eje (η = 60 %):** **`{P_soplador_hp:.2f} HP`** (`{P_soplador_kw:.2f} kW`) — **Límite variador disponible: `2,00 HP`** *(ver `[[fuente-catalogo-chicago-blower]]`: Series D53 / D99 SW / D2300B)*"
        ),
        kind="info" if P_soplador_hp <= 2.0 else "danger",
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
    a_boca_carga,
    a_escoriadero,
    adop_cano,
    angulo_colada,
    angulo_escoriadero,
    cad_extra,
    d_base_patas,
    d_chimenea,
    d_colada,
    d_conducto,
    d_escoriadero,
    d_oreja_fondo,
    d_patas,
    d_perno_bisagra,
    d_piso_patas,
    d_tob_adop,
    d_tob_ext_adop,
    d_tob_teo,
    dd_chapa,
    dd_refractario,
    dx_agarre_carga,
    e_arandela_bisagra,
    e_caja_viento,
    e_campana,
    e_canal,
    e_planchuela_bisagra,
    e_tapa_carga,
    e_tapa_fondo,
    esp_arena,
    esp_chapa,
    esp_refr,
    h_crisol,
    h_patas,
    l_bisagra_fondo,
    l_boca_carga,
    l_campana,
    l_canal_colada,
    l_canal_escoriadero,
    l_cubilote,
    l_guia_carga,
    l_planchuela_bisagra,
    l_tobera,
    lado_abertura_fondo,
    luz_guia_carga,
    mch,
    n_tob,
    r_vastago_bisagra,
):
    # Construcción del Registro Trazable para FreeCAD + Obsidian (Fuente Única de Verdad para las 11 piezas)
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
        descripcion="Diámetro interno libre del revestimiento refractario",
        ref_wiki="comparativa-cubilotes-didacticos-construidos",
        piezas_destino=["Cuerpo_Cubilote_01", "Aro_Fondo_04", "Puerta_Fondo_05"],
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
        descripcion="Altura total de la virola (a_boca_carga + l_boca_carga + 250 mm margen superior)",
        ref_wiki="esbeltez-altura-util-cubilote",
        piezas_destino=["Cuerpo_Cubilote_01"],
    )
    reg.registrar(
        alias="n_toberas",
        valor_adoptado=n_tob,
        unidad="",
        descripcion="Cantidad de toberas radiales equiespaciadas (4–6 recomendadas, orientadas a 45°)",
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
        descripcion="Potencia estimada en eje del ventilador (400 mmCA, η=60%, límite 2 HP)",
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
def _(mo, reg):
    # Slide 6 — Sincronización Rápida FreeCAD (1 clic) + Nota Espejo Obsidian + Exportación HTML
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

    mo.vstack(
        [
            mo.md("## Módulo 5: Puente Directo a FreeCAD (1 clic), Espejo en Obsidian y HTML para Terceros"),
            mo.md(reg.tabla_diferencias_markdown()),
            mo.md("---"),
            mo.md("### Vista rápida del ensamblaje 3D actualizado en FreeCAD"),
            btn_actualizar_cad,
            chk_reg_planos,
            chk_abrir_sub_bisagra,
            mo.md("---"),
            btn_sync_archivos,
            mo.hstack([dd_tipo_html, btn_export_html], align="end", gap=1.5),
            chk_push_gh,
        ]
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
    Path,
    btn_actualizar_cad,
    btn_export_html,
    btn_sync_archivos,
    chk_abrir_sub_bisagra,
    chk_push_gh,
    chk_reg_planos,
    croquis_svg,
    dd_chapa,
    dd_modo_cano,
    dd_refractario,
    dd_tipo_html,
    diagrama_mermaid_str,
    get_d_int,
    get_esbeltez,
    get_q_esp,
    get_r_tob,
    mch,
    mo,
    nombre_tema,
    reg,
    sl_e_arena,
    sl_h_crisol,
    sl_n_toberas,
    sys,
):
    es_wasm_browser = sys.platform == "emscripten"
    modo_wasm_sel = bool(dd_tipo_html.value)

    valores_vivos_actuales = {
        "tema": nombre_tema,
        "d_int": float(get_d_int()),
        "r_tob": float(get_r_tob()),
        "q_esp": float(get_q_esp()),
        "esbeltez": float(get_esbeltez()),
        "n_toberas": int(sl_n_toberas.value),
        "h_crisol": int(sl_h_crisol.value),
        "e_arena": int(sl_e_arena.value),
        "refractario": str(dd_refractario.selected_key),
        "chapa": str(dd_chapa.selected_key),
        "modo_cano": str(dd_modo_cano.selected_key),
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

    bloques_pie = [mo.md("## Vista 3D del Ensamblaje y Compartir Memoria (QR + Enlace)")]

    if btn_actualizar_cad.value and not es_wasm_browser:
        res_cad = mch.actualizar_y_mostrar_ensamblaje(
            reg,
            regenerar_planos=bool(chk_reg_planos.value),
            abrir_subensamblaje=bool(chk_abrir_sub_bisagra.value),
            diagrama_mermaid=diagrama_mermaid_str,
            croquis_svg=croquis_svg,
        )
        if res_cad.get("ok"):
            bloques_pie.append(
                mo.callout(
                    mo.md(
                        f"**Ensamblaje actualizado y abierto en FreeCAD** *(vía {res_cad.get('canal', 'FreeCAD')})*:  \n"
                        f"- **Tiempo total:** `{res_cad.get('tiempo_s', '?')} s` (`{res_cad.get('modo', '')}`)  \n"
                        f"- **Piezas actualizadas:** `{res_cad.get('piezas_actualizadas', '?')}` · **Instancias ensamblaje:** `{res_cad.get('instancias_ensamblaje', '?')}`  \n"
                        f"- **Masa metálica total resultante:** **`{res_cad.get('masa_total_kg', '?')} kg`**"
                    ),
                    kind="success",
                )
            )
        else:
            bloques_pie.append(
                mo.callout(
                    mo.md(f"**Error al actualizar FreeCAD:** `{res_cad.get('error', 'Error desconocido')}`"),
                    kind="danger",
                )
            )

    if not es_wasm_browser:
        bloques_pie.append(mch.tarjeta_preview_ensamblaje(mo, reg, tema=nombre_tema))

    if btn_sync_archivos.value and not es_wasm_browser:
        salidas = reg.guardar_json_y_obsidian(
            diagrama_mermaid=diagrama_mermaid_str,
            croquis_svg=croquis_svg,
        )
        bloques_pie.append(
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
            bloques_pie.append(
                mo.callout(
                    mo.md(
                        f"**HTML generado con tus parámetros actuales** (`D_int = {valores_vivos_actuales['d_int']:.0f} mm`, "
                        f"`n = {valores_vivos_actuales['n_toberas']}`): `{ruta_html_objetivo.relative_to(reg.rutas['proyecto'])}`{msg_push}"
                    ),
                    kind="success",
                )
            )
        except Exception as exc:
            bloques_pie.append(mo.callout(mo.md(f"Error al exportar HTML: `{exc}`"), kind="danger"))

    bloques_pie.append(
        mch.tarjeta_qr_y_enlaces(
            mo,
            ruta_archivo=ruta_html_objetivo,
            interactivo_wasm=modo_wasm_sel,
            incluir_descarga_directa=(not es_wasm_browser),
            tema=nombre_tema,
        )
    )

    mo.vstack(bloques_pie)


if __name__ == "__main__":
    app.run()
