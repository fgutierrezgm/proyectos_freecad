#!/usr/bin/env python3
"""
Subensamblaje 06 — Bisagra Comercial Articulada Munición 75×75×3 mm (Mercado AR).
100 % SSOT Marimo -> FreeCAD, con:
  - Articulación `Revolute` (-180°..0°) entre Hoja Fija y Hoja Móvil
  - Vista explotada viva controlada por `Parametros_Generales.explosion` (0.0 armado <-> 1.0 explotado)
  - Plano TechDraw IRAM A3 embebido (`Plano_Sub06_Bisagra_Comercial`) con vista armada,
    vista explotada isométrica, globos de despiece IRAM 4508 y tabla BOM.

Ejecución:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_bisagra_06.py
"""
import os
import sys
import time
import FreeCAD as App

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get(
            "__file__",
            "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_bisagra_06.py",
        )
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
    agregar_llamada_lider_iram,
    crear_cuadro_cotas_editable_iram,
    resetear_colisiones_pagina,
    _esperar_hlr_vista,
)

DIR_PROYECTO = os.path.abspath(os.path.join(AQUI, ".."))
DIR_PIEZAS = os.path.join(DIR_PROYECTO, "piezas")
RUTA_JSON = os.path.join(DIR_PROYECTO, "calculos", "parametros_calculados.json")
RUTA_SALIDA = os.path.join(AQUI, "Subensamblaje_Bisagra_Comercial_06.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def main():
    pm = cargar_marimo(RUTA_JSON)

    ens = EnsamblajeNativo(
        "Subensamblaje_Bisagra_Comercial_06",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Planos (Bisagra comercial 75×75×3 mm — 100 % SSOT Marimo)",
        incremental=False,
    )

    # 1. Hoja Fija (3 nudillos) — base fija
    lnk_fija = ens.asegurar_link(p("Bisagra_06A_Hoja_Fija.FCStd"), "Bisagra_06A_Hoja_Fija")
    ens.asegurar_grounded(lnk_fija, "Grounded_Hoja_Fija")

    # 2. Perno pasante de acero SAE 1045 (explota +90 mm a lo largo del eje Y)
    lnk_perno = ens.asegurar_link(p("Bisagra_06C_Perno.FCStd"), "Bisagra_06C_Perno")
    jt_perno = ens.asegurar_junta(
        "Joint_Perno_Eje", "Fixed",
        lnk_fija, "LCS_Eje_Giro",
        lnk_perno, "LCS_Eje_Giro",
    )
    jt_perno.setExpression("Offset1.Base.y", "<<Parametros_Generales>>.explosion * 90 mm")

    # 3. Cuatro arandelas antifricción de bronce SAE 841 (explotan escalonadas a lo largo de Y)
    for k in range(1, 5):
        dy_rel = m_param(pm, f"dy_arandela_{k}")
        lnk_ar = ens.asegurar_link(p("Bisagra_06D_Arandela_Bronce.FCStd"), f"Arandela_Bronce_{k}")
        jt_ar = ens.asegurar_junta(
            f"Joint_Arandela_{k}", "Fixed",
            lnk_fija, "LCS_Eje_Giro",
            lnk_ar, "LCS_Centro",
            off1=App.Placement(App.Vector(0.0, dy_rel, 0.0), App.Rotation()),
        )
        jt_ar.setExpression("Offset1.Base.y", f"{dy_rel:.3f} mm + <<Parametros_Generales>>.explosion * {22 + k * 8} mm")

    # 4. Hoja Móvil (2 nudillos intercalados) — Junta Revolute (-180°..0°) alrededor del eje Y
    rot_eje_y = App.Rotation(App.Vector(1, 0, 0), -90.0)
    lnk_movil = ens.asegurar_link(p("Bisagra_06B_Hoja_Movil.FCStd"), "Bisagra_06B_Hoja_Movil")
    jt_mov = ens.asegurar_junta(
        "Joint_Articulacion_Bisagra", "Revolute",
        lnk_fija, "LCS_Eje_Giro",
        lnk_movil, "LCS_Eje_Giro",
        off1=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_eje_y),
        off2=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_eje_y),
        propiedades_extra={
            "EnableAngleMin": True,
            "AngleMin": -180.0,
            "EnableAngleMax": True,
            "AngleMax": 0.0,
        },
    )
    jt_mov.setExpression("Offset1.Base.x", "-<<Parametros_Generales>>.explosion * 28 mm")

    ens.agregar_lcs("LCS_Origen", 0.0, 0.0, 0.0)
    ens.declarar_interfaces(pares_rosca_ajuste=[], interferencias_plano=[])

    # Capturar armada (explosion=0) y explotada (explosion=1)
    establecer_explosion(ens, 0.0)
    ref_arm = capturar_compuesto_estado(ens.doc, "Vista_Armada_Ref")

    establecer_explosion(ens, 1.0)
    ref_exp = capturar_compuesto_estado(ens.doc, "Vista_Explotada_Ref")

    establecer_explosion(ens, 0.0)

    # Plano TechDraw IRAM A3 embebido (Armada + Explotada + BOM IRAM 4508)
    configurar_preferencias_techdraw_iram()
    rutas_tpl = asegurar_plantillas_iram(os.path.join(RAIZ, "_plantillas"))

    page = ens.doc.addObject("TechDraw::DrawPage", "Plano_Sub06_Bisagra_Comercial")
    page.Label = "Plano_Sub06_Bisagra_Comercial"
    page.ProjectionType = "First angle"
    tpl = ens.doc.addObject("TechDraw::DrawSVGTemplate", "Template_Sub06_Bisagra_Comercial")
    tpl.Template = rutas_tpl["A3"]
    page.Template = tpl

    masa_kg = sum(
        abs(o.Shape.Volume) * (0.00000680 if "Arandela_Bronce" in o.Name else 0.00000785)
        for o in ens.obtener_links()
        if getattr(o, "Shape", None) and not o.Shape.isNull()
    )
    l_bis = m_param(pm, "l_bisagra_fondo")
    tpl.EditableTexts = {
        "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
        "CARRERA": "Ingeniería Mecánica",
        "CATEDRA": "Ciencia y Tecnología de los Materiales",
        "CURSO": "Proyecto Didáctico - Horno de Cubilote",
        "PROFESOR": "Cátedra CyTM",
        "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
        "TITULO": "Sub. 06: Bisagra Comercial 75×75×3 (Despiece)",
        "NUM_PLANO": "HC-SUB-06",
        "ESCALA": "1:1 (1:1,5)",
        "HOJA": "5/7",
        "FECHA": "17/12/2026",
        "MATERIAL": "Acero F-24 / SAE 1045 / Bronce 841",
        "TOL_GRAL": "ISO 2768-mK",
        "MASA": f"{masa_kg:.2f} kg".replace(".", ","),
        "AUTOR": "Dib.: F. Gutiérrez",
        "APROBADO": "Rev.: Marimo",
    }

    resetear_colisiones_pagina(page.Name)

    v_planta = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub06_Planta")
    page.addView(v_planta)
    v_planta.Source = [ref_arm]
    v_planta.Direction = App.Vector(0, 0, 1)
    v_planta.XDirection = App.Vector(1, 0, 0)
    v_planta.ScaleType = "Custom"
    v_planta.Scale = 1.0
    v_planta.X = 112.0
    v_planta.Y = 175.0
    v_planta.Caption = ""
    estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

    t_pl = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub06_Planta")
    page.addView(t_pl)
    t_pl.Text = ["BISAGRA ARMADA (1:1)"]
    t_pl.Font = "osifont"
    t_pl.TextSize = 3.6
    t_pl.X = 112.0
    t_pl.Y = 238.0

    v_exp = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub06_Explotada")
    page.addView(v_exp)
    v_exp.Source = [ref_exp]
    v_exp.Direction = App.Vector(1, -1, 0.85)
    v_exp.XDirection = App.Vector(1, 1, 0)
    v_exp.ScaleType = "Custom"
    v_exp.Scale = 0.65
    v_exp.X = 328.0
    v_exp.Y = 205.0
    v_exp.Caption = ""
    estilizar_vista_iram(v_exp, mostrar_ocultas=False, mostrar_centros=False)

    t_exp = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub06_Explotada")
    page.addView(t_exp)
    t_exp.Text = ["VISTA EXPLOTADA (explosion=1)"]
    t_exp.Font = "osifont"
    t_exp.TextSize = 3.5
    t_exp.X = 328.0
    t_exp.Y = 272.0

    crear_cuadro_cotas_editable_iram(
        ens.doc,
        page,
        "VP_Sub06_Cuadro_Cotas",
        [
            ("Ítem 1 (×1)", "Bisagra_06A_Hoja_Fija — Ala soldable a Aro_Fondo_04 (3 nudillos)"),
            ("Ítem 2 (×1)", "Bisagra_06B_Hoja_Movil — Ala soldable a Puerta_Fondo_05 (2 nudillos)"),
            ("Ítem 3 (×1)", "Bisagra_06C_Perno — Perno pasante SAE 1045 Ø8 mm"),
            ("Ítem 4 (×4)", "Bisagra_06D_Arandela_Bronce — Munición antifricción Bronce SAE 841"),
        ],
        notas_taller=[
            "Se montan 4 unidades por horno (2 por cada puerta de fondo abatible -90°..0°).",
            "Vista explotada viva en 3D cambiando Parametros_Generales.explosion = 1,0.",
        ],
        y_base_min=64.5,
        titulo="LISTA DE COMPONENTES Y ARMADO (SUB. 06)",
    )

    ens.doc.recompute()
    _esperar_hlr_vista(ens.doc, v_planta, 12.0)
    _esperar_hlr_vista(ens.doc, v_exp, 12.0)

    bb = ref_arm.Shape.BoundBox
    xc_p = 0.5 * (bb.XMin + bb.XMax)
    yc_p = 0.5 * (bb.YMin + bb.YMax)
    acotar_distancia_coords_iram(
        ens.doc, page, v_planta, "Cota_Sub06_Largo",
        (bb.XMin - xc_p, bb.YMin - yc_p), (bb.XMin - xc_p, bb.YMax - yc_p),
        tipo="DistanceY", offset_x=-14.0, offset_y=0.0,
        prefijo_txt="", fmt="%.0f", tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    acotar_distancia_coords_iram(
        ens.doc, page, v_planta, "Cota_Sub06_Ancho",
        (bb.XMin - xc_p, bb.YMin - yc_p), (bb.XMax - xc_p, bb.YMin - yc_p),
        tipo="DistanceX", offset_x=0.0, offset_y=-14.0,
        prefijo_txt="", fmt="%.0f", tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
    )

    agregar_llamada_lider_iram(
        ens.doc, page, v_planta, "Globo_Sub06_1",
        (bb.XMax - xc_p - 8.0, 15.0 - yc_p), (14.0, 14.0), "1", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_planta, "Globo_Sub06_2",
        (bb.XMin - xc_p + 8.0, 15.0 - yc_p), (-14.0, 14.0), "2", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_planta, "Globo_Sub06_3",
        (0.0 - xc_p, 0.5 * l_bis - yc_p), (14.0, 14.0), "3", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_planta, "Globo_Sub06_4",
        (0.0 - xc_p, -7.65 - yc_p), (22.0, -14.0), "4", simbolo="Circular", text_size=3.2,
    )

    ens.doc.recompute()
    time.sleep(1.5)
    for o in ens.doc.Objects:
        if o.isDerivedFrom("TechDraw::DrawViewDimension"):
            o.touch()
    ens.resolver_y_guardar()
    print(f"Subensamblaje 06 generado con éxito (explotada + plano IRAM): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_bisagra_06"):
    main()
