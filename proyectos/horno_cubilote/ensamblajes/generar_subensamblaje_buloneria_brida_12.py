#!/usr/bin/env python3
"""
Subensamblaje 12 — Corona de Bulonería Normalizada IRAM-ISO para Brida de Virola (12× M10×35).
100 % SSOT Marimo -> FreeCAD, bajo normas IRAM-ISO:
  - 12× Tornillo cabeza hexagonal M10×35 cl. 8.8 (IRAM 5094 / ISO 4017)
  - 24× Arandela plana M10 serie normal 200 HV   (IRAM 5106 / ISO 7089 — 12 sup. + 12 inf.)
  - 12× Tuerca hexagonal normal M10 cl. 8        (IRAM 5095 / ISO 4032)

Incluye:
  - Organización en carpetas (`Tornillos_ISO4017`, `Arandelas_ISO7089`, `Tuercas_ISO4032`)
  - Vista explotada viva controlada por `Parametros_Generales.explosion` (0.0 armado <-> 1.0 explotado)
  - Conector público `LCS_Plano_Junta` en Z = 0 (plano de contacto entre Brida_Cuerpo y Brida_Campana)
  - Plano TechDraw IRAM A3 embebido (`Plano_Sub12_Buloneria_Brida_Virola`) con planta DBC,
    detalle de apilado normalizado, vista explotada, globos IRAM 4508 y tabla BOM IRAM-ISO.

Ejecución:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_buloneria_brida_12.py
"""
import os
import sys
import time
import FreeCAD as App

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get("__file__", "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_buloneria_brida_12.py")
    )
)
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "_herramientas"))
sys.path.insert(0, AQUI)

from _helpers_subensamblaje import (
    activar_compat_snap_draft,
    cargar_marimo,
    m_param,
    capturar_compuesto_estado,
    establecer_explosion,
)

activar_compat_snap_draft()

from fc_helpers import EnsamblajeNativo
from planos_iram import (
    asegurar_plantillas_iram,
    configurar_preferencias_techdraw_iram,
    estilizar_vista_iram,
    acotar_distancia_coords_iram,
    agregar_circulo_centros_iram,
    agregar_llamada_lider_iram,
    crear_cuadro_cotas_editable_iram,
    resetear_colisiones_pagina,
    _esperar_hlr_vista,
)

DIR_PROYECTO = os.path.abspath(os.path.join(AQUI, ".."))
DIR_COM = os.path.join(DIR_PROYECTO, "piezas", "Piezas_Comerciales")
RUTA_JSON = os.path.join(DIR_PROYECTO, "calculos", "parametros_calculados.json")
RUTA_SALIDA = os.path.join(AQUI, "Subensamblaje_Buloneria_Brida_Virola_12.FCStd")


def main():
    pm = cargar_marimo(RUTA_JSON)

    ens = EnsamblajeNativo(
        "Subensamblaje_Buloneria_Brida_Virola_12",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = Bulonería Normalizada IRAM-ISO (ISO 4017 / 4032 / 7089 — SSOT Marimo)",
        incremental=False,
    )

    # Carpetas ordenadas por tipo normalizado IRAM-ISO
    _, subs = ens.asegurar_carpetas(
        ["Tornillos_ISO4017", "Arandelas_ISO7089", "Tuercas_ISO4032"],
        nombre_raiz="Buloneria_IRAM_ISO",
    )

    n_bul = int(round(m_param(pm, "n_bulones_brida_virola")))
    ang_ini = m_param(pm, "ang_desfase_bulones_virola")
    r_dbc = m_param(pm, "r_dbc_brida_virola")
    dbc = m_param(pm, "dbc_brida_virola")
    e_br = m_param(pm, "e_brida_virola")
    h_ar = m_param(pm, "h_arandela_virola")
    m_tu = m_param(pm, "m_tuerca_virola")
    l_bul = m_param(pm, "l_bulon_brida_virola")
    d_bul = m_param(pm, "d_bulon_brida_virola")
    z_cab = m_param(pm, "z_asiento_cabeza_bulon")  # +e_br + h_ar (+11.53 mm)

    z_loc_ar_inf = h_ar + 2.0 * e_br          # +21.06 mm a lo largo del vástago (+Z local = -Z global)
    z_loc_tuerca = 2.0 * h_ar + 2.0 * e_br    # +23.06 mm a lo largo del vástago

    ruta_torn = os.path.join(DIR_COM, "Tornillos", "Tornillo_Hex_M10x35_ISO4017.FCStd")
    ruta_aran = os.path.join(DIR_COM, "Arandelas", "Arandela_Plana_M10_ISO7089.FCStd")
    ruta_tuer = os.path.join(DIR_COM, "Tuercas", "Tuerca_Hex_M10_ISO4032.FCStd")

    rot_x_180 = App.Rotation(App.Vector(1, 0, 0), 180.0)
    paso_ang = 360.0 / max(1, n_bul)

    def _plc_tornillo(k):
        ang_k = ang_ini + k * paso_ang
        p_z = App.Placement(App.Vector(0.0, 0.0, 0.0), App.Rotation(App.Vector(0, 0, 1), ang_k))
        p_r = App.Placement(App.Vector(r_dbc, 0.0, z_cab), rot_x_180)
        return p_z.multiply(p_r)

    plc_0 = _plc_tornillo(0)
    lnk_t0 = None
    pares_rosca = []

    for k in range(n_bul):
        tag = f"{k + 1:02d}"
        plc_k = _plc_tornillo(k)
        lnk_t = ens.asegurar_link(ruta_torn, f"Tornillo_M10_{tag}", carpeta_grupo=subs["Tornillos_ISO4017"], plc_inicial=plc_k)
        if k == 0:
            lnk_t.Placement = plc_k
            ens.asegurar_grounded(lnk_t, "Grounded_Tornillo_01")
            lnk_t0 = lnk_t
        else:
            off_rel = plc_0.inverse().multiply(plc_k)
            ens.asegurar_junta(
                f"Joint_Corona_Tornillo_{tag}", "Fixed",
                lnk_t0, "LCS_Origen",
                lnk_t, "LCS_Origen",
                off1=off_rel,
            )

        # Arandela superior ISO 7089 (bajo cabeza de tornillo, z_local = 0 .. h_ar)
        lnk_as = ens.asegurar_link(ruta_aran, f"Arandela_Sup_M10_{tag}", carpeta_grupo=subs["Arandelas_ISO7089"])
        jt_as = ens.asegurar_junta(
            f"Joint_Arandela_Sup_{tag}", "Fixed",
            lnk_t, "LCS_Origen",
            lnk_as, "LCS_Origen",
        )
        jt_as.setExpression("Offset1.Base.z", "<<Parametros_Generales>>.explosion * 35 mm")

        # Arandela inferior ISO 7089 (bajo Brida_Cuerpo, z_local = h_ar + 2*e_br)
        lnk_ai = ens.asegurar_link(ruta_aran, f"Arandela_Inf_M10_{tag}", carpeta_grupo=subs["Arandelas_ISO7089"])
        jt_ai = ens.asegurar_junta(
            f"Joint_Arandela_Inf_{tag}", "Fixed",
            lnk_t, "LCS_Origen",
            lnk_ai, "LCS_Origen",
            off1=App.Placement(App.Vector(0.0, 0.0, z_loc_ar_inf), App.Rotation()),
        )
        jt_ai.setExpression("Offset1.Base.z", f"{z_loc_ar_inf:.3f} mm + <<Parametros_Generales>>.explosion * 95 mm")

        # Tuerca hexagonal ISO 4032 (bajo arandela inferior, z_local = 2*h_ar + 2*e_br)
        lnk_tu = ens.asegurar_link(ruta_tuer, f"Tuerca_M10_{tag}", carpeta_grupo=subs["Tuercas_ISO4032"])
        jt_tu = ens.asegurar_junta(
            f"Joint_Tuerca_{tag}", "Fixed",
            lnk_t, "LCS_Origen",
            lnk_tu, "LCS_Origen",
            off1=App.Placement(App.Vector(0.0, 0.0, z_loc_tuerca), App.Rotation()),
        )
        jt_tu.setExpression("Offset1.Base.z", f"{z_loc_tuerca:.3f} mm + <<Parametros_Generales>>.explosion * 145 mm")

        pares_rosca.append([f"Tornillo_M10_{tag}", f"Tuerca_M10_{tag}"])

    # Conector LCS público en el plano de contacto entre las dos Brida_Virola_12 (Z = 0)
    ens.agregar_lcs("LCS_Origen", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Plano_Junta", 0.0, 0.0, 0.0)

    ens.declarar_interfaces(
        pares_rosca_ajuste=pares_rosca,
        interferencias_plano=[],
        extras={
            "coaxiales": [
                {
                    "ref1": "Tornillo_M10_*:Vastago",
                    "ref2": "Tuerca_M10_*:Agujero_Rosca",
                    "descripcion": "12 juegos coaxiales Tornillo ISO 4017 <-> Tuerca ISO 4032",
                    "tol_mm": 0.05,
                }
            ]
        },
    )

    # Capturar vista armada (explosion=0) y vista explotada (explosion=1)
    establecer_explosion(ens, 0.0)
    ref_arm = capturar_compuesto_estado(ens.doc, "Vista_Armada_Ref")

    establecer_explosion(ens, 1.0)
    ref_exp = capturar_compuesto_estado(ens.doc, "Vista_Explotada_Ref")

    # Restaurar armado (explosion=0.0) para vínculo en ensamblaje maestro
    establecer_explosion(ens, 0.0)

    # Plano TechDraw IRAM A3 embebido (Corona DBC + Apilado Normalizado + Vista Explotada + BOM IRAM-ISO)
    configurar_preferencias_techdraw_iram()
    rutas_tpl = asegurar_plantillas_iram(os.path.join(RAIZ, "_plantillas"))

    page = ens.doc.addObject("TechDraw::DrawPage", "Plano_Sub12_Buloneria_Brida_Virola")
    page.Label = "Plano_Sub12_Buloneria_Brida_Virola"
    page.ProjectionType = "First angle"
    tpl = ens.doc.addObject("TechDraw::DrawSVGTemplate", "Template_Sub12_Buloneria_Brida_Virola")
    tpl.Template = rutas_tpl["A3"]
    page.Template = tpl

    masa_kg = sum(abs(o.Shape.Volume) * 0.00000785 for o in ens.obtener_links() if getattr(o, "Shape", None) and not o.Shape.isNull())
    sc_p = 0.20 if dbc <= 560.0 else 0.10
    tpl.EditableTexts = {
        "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
        "CARRERA": "Ingeniería Mecánica",
        "CATEDRA": "Ciencia y Tecnología de los Materiales",
        "CURSO": "Proyecto Didáctico - Horno de Cubilote",
        "PROFESOR": "Cátedra CyTM",
        "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
        "TITULO": "Sub. 12: Bulonería Brida Virola (IRAM-ISO)",
        "NUM_PLANO": "HC-SUB-12",
        "ESCALA": "1:5 (1:8)" if sc_p >= 0.15 else "1:10",
        "HOJA": "7/7",
        "FECHA": "17/12/2026",
        "MATERIAL": "Acero Cl. 8.8 / Cl. 8 / 200 HV",
        "TOL_GRAL": "ISO 4759-1",
        "MASA": f"{masa_kg:.2f} kg".replace(".", ","),
        "AUTOR": "Dib.: F. Gutiérrez",
        "APROBADO": "Rev.: Marimo",
    }

    resetear_colisiones_pagina(page.Name)

    v_planta = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub12_Planta")
    page.addView(v_planta)
    v_planta.Source = [ref_arm]
    v_planta.Direction = App.Vector(0, 0, 1)
    v_planta.XDirection = App.Vector(1, 0, 0)
    v_planta.ScaleType = "Custom"
    v_planta.Scale = sc_p
    v_planta.X = 115.0
    v_planta.Y = 108.0
    v_planta.Caption = ""
    estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

    v_frente = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub12_Frente")
    page.addView(v_frente)
    v_frente.Source = [ref_arm]
    v_frente.Direction = App.Vector(0, -1, 0)
    v_frente.XDirection = App.Vector(1, 0, 0)
    v_frente.ScaleType = "Custom"
    v_frente.Scale = sc_p
    v_frente.X = 115.0
    v_frente.Y = 232.0
    v_frente.Caption = ""
    estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

    t_fr = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub12_Frente")
    page.addView(t_fr)
    t_fr.Text = ["ALZADO CORONA BULONERÍA ARMADA (1:5)"]
    t_fr.Font = "osifont"
    t_fr.TextSize = 3.5
    t_fr.X = 115.0
    t_fr.Y = 266.0

    v_exp = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub12_Explotada")
    page.addView(v_exp)
    v_exp.Source = [ref_exp]
    v_exp.Direction = App.Vector(1, -1, 0.65)
    v_exp.XDirection = App.Vector(1, 1, 0)
    v_exp.ScaleType = "Custom"
    v_exp.Scale = sc_p * 0.65
    v_exp.X = 330.0
    v_exp.Y = 205.0
    v_exp.Caption = ""
    estilizar_vista_iram(v_exp, mostrar_ocultas=False, mostrar_centros=False)

    t_exp = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub12_Explotada")
    page.addView(t_exp)
    t_exp.Text = ["VISTA EXPLOTADA (explosion=1)"]
    t_exp.Font = "osifont"
    t_exp.TextSize = 3.5
    t_exp.X = 330.0
    t_exp.Y = 272.0

    crear_cuadro_cotas_editable_iram(
        ens.doc,
        page,
        "VP_Sub12_Cuadro_Cotas",
        [
            ("Ítem 1 (×12)", f"Tornillo Hex M{d_bul:.0f}×{l_bul:.0f} cl. 8.8 — IRAM 5094 / ISO 4017 (s=16, k=6,4)"),
            ("Ítem 2 (×24)", f"Arandela Plana M{d_bul:.0f} 200 HV — IRAM 5106 / ISO 7089 (Ø20/Ø10,5×2,0)"),
            ("Ítem 3 (×12)", f"Tuerca Hex Normal M{d_bul:.0f} cl. 8 — IRAM 5095 / ISO 4032 (s=16, m=8,4)"),
            ("Montaje", f"Cabeza arriba (lado campana) sobre DBC Ø{dbc:.1f}, desfase {ang_ini:.0f}°, apriete en cruz ~40 N·m"),
        ],
        notas_taller=[
            f"Apilado verificado: 2×brida ({2*e_br:.2f}) + 2×arandela ({2*h_ar:.1f}) + tuerca ({m_tu:.1f}) = {2*e_br+2*h_ar+m_tu:.2f} mm -> sobrante {l_bul-(2*e_br+2*h_ar+m_tu):.2f} mm (>= 2 hilos).",
            "Vista explotada viva en 3D cambiando Parametros_Generales.explosion = 1,0.",
        ],
        y_base_min=64.5,
        titulo="LISTA DE BULONERÍA NORMALIZADA IRAM-ISO (SUB. 12)",
    )

    ens.doc.recompute()
    _esperar_hlr_vista(ens.doc, v_planta, 15.0)
    _esperar_hlr_vista(ens.doc, v_frente, 15.0)
    _esperar_hlr_vista(ens.doc, v_exp, 15.0)

    agregar_circulo_centros_iram(
        v_planta, d_dbc=dbc, n_aguj=n_bul, ang_ini_deg=ang_ini,
        cx_math=0.0, cy_math=0.0, incluir_cruz=True, radio_ext_cruz=6.0,
    )

    acotar_distancia_coords_iram(
        ens.doc, page, v_planta, "Cota_Sub12_DBC",
        (-r_dbc, 0.0), (r_dbc, 0.0),
        tipo="DistanceX", offset_x=0.0, offset_y=-62.0,
        prefijo_txt="DBC ⌀", fmt="%.1f", tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )

    bb_f = ref_arm.Shape.BoundBox
    zc_f = 0.5 * (bb_f.ZMin + bb_f.ZMax)
    acotar_distancia_coords_iram(
        ens.doc, page, v_frente, "Cota_Sub12_AltoTot",
        (-r_dbc, bb_f.ZMin - zc_f), (-r_dbc, bb_f.ZMax - zc_f),
        tipo="DistanceY", offset_x=-18.0, offset_y=0.0,
        prefijo_txt="", fmt="%.1f", tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )

    # Globos IRAM 4508 sobre alzado armado (1: Tornillo, 2: Arandela, 3: Tuerca)
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub12_1",
        (r_dbc * 0.96, (z_cab + 3.0) - zc_f), (16.0, 12.0), "1", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub12_2",
        (r_dbc * 0.96, (e_br + 1.0) - zc_f), (24.0, 2.0), "2", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub12_3",
        (r_dbc * 0.96, (-e_br - h_ar - 4.0) - zc_f), (16.0, -12.0), "3", simbolo="Circular", text_size=3.2,
    )

    ens.doc.recompute()
    time.sleep(1.5)
    for o in ens.doc.Objects:
        if o.isDerivedFrom("TechDraw::DrawViewDimension"):
            o.touch()
    ens.resolver_y_guardar()
    print(f"Subensamblaje 12 generado con éxito (48 piezas IRAM-ISO + explotada + plano): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_buloneria_brida_12"):
    main()
