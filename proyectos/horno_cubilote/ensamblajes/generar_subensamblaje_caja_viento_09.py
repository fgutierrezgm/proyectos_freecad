#!/usr/bin/env python3
"""
Subensamblaje 09 — Caja de Viento Toroidal y Brida Entrada de Aire Soldada.
100 % SSOT Marimo -> FreeCAD, con:
  - Vista explotada viva controlada por `Parametros_Generales.explosion` (0.0 armado <-> 1.0 explotado)
  - Cordón de soldadura perimetral 3D (`Cordon_Soldadura_Brida_Aire`, filete z=4 mm IRAM 4536)
  - Conectores LCS_* públicos (`LCS_Origen`, `LCS_Centro_Toberas`, `LCS_Entrada_Aire`)
  - Plano TechDraw IRAM A3 embebido (`Plano_Sub09_Caja_Viento_Soldada`) con simbología IRAM 4536,
    vista explotada isométrica, globos IRAM 4508 y tabla BOM/soldadura.

Ejecución:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_caja_viento_09.py
"""
import os
import sys
import time
import FreeCAD as App

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get("__file__", "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_caja_viento_09.py")
    )
)
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "_herramientas"))
sys.path.insert(0, AQUI)

from _helpers_subensamblaje import (
    activar_compat_snap_draft,
    cargar_marimo,
    m_param,
    crear_cordon_filete_3d,
    capturar_compuesto_estado,
    establecer_explosion,
    registrar_uniones_soldadas,
)

activar_compat_snap_draft()

from fc_helpers import EnsamblajeNativo
from planos_iram import (
    asegurar_plantillas_iram,
    configurar_preferencias_techdraw_iram,
    estilizar_vista_iram,
    acotar_distancia_coords_iram,
    agregar_ejes_simetria_iram,
    agregar_llamada_lider_iram,
    agregar_simbolo_soldadura_iram,
    crear_cuadro_cotas_editable_iram,
    resetear_colisiones_pagina,
    _esperar_hlr_vista,
)

DIR_PROYECTO = os.path.abspath(os.path.join(AQUI, ".."))
DIR_PIEZAS = os.path.join(DIR_PROYECTO, "piezas")
RUTA_JSON = os.path.join(DIR_PROYECTO, "calculos", "parametros_calculados.json")
RUTA_SALIDA = os.path.join(AQUI, "Subensamblaje_Caja_Viento_Soldada_09.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def main():
    pm = cargar_marimo(RUTA_JSON)

    ens = EnsamblajeNativo(
        "Subensamblaje_Caja_Viento_Soldada_09",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Calderería Soldada (100 % SSOT Marimo)",
        incremental=False,
    )

    # 1. BASE FIJA: Caja_Viento_Toberas_09
    lnk_caja = ens.asegurar_link(p("Caja_Viento_Toberas_09.FCStd"), "Caja_Viento_Toberas_09")
    ens.asegurar_grounded(lnk_caja, "Grounded_Caja_Viento")

    # 2. BRIDA ENTRADA TANGENCIAL DE AIRE SOLDADA (slip-on en LCS_Entrada_Aire, cara junta mirando a +Y)
    rot_x_p90 = App.Rotation(App.Vector(1, 0, 0), 90.0)
    lnk_brida = ens.asegurar_link(p("Brida_Entrada_Aire_14.FCStd"), "Brida_Entrada_Aire_14_Soldada")
    lnk_brida.Label = "Brida_Entrada_Aire_14 (Soldada a Conducto +Y)"
    jt_brida = ens.asegurar_junta(
        "Joint_Soldadura_Brida_Aire", "Fixed",
        lnk_caja, "LCS_Entrada_Aire",
        lnk_brida, "LCS_Cara_Junta",
        off1=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_x_p90),
    )
    jt_brida.setExpression("Offset1.Base.y", "<<Parametros_Generales>>.explosion * 120 mm")

    # 3. CORDÓN DE SOLDADURA PERIMETRAL 3D (IRAM 4536)
    r1_cv = m_param(pm, "r1_toro_caja_viento")
    r2_cv = m_param(pm, "r2_toro_caja_viento")
    l_boca = m_param(pm, "l_boca_aire")
    r_cond = m_param(pm, "d_conducto_aire") / 2.0 + m_param(pm, "e_caja_viento")
    e_br = m_param(pm, "e_brida_aire")
    z_sold = m_param(pm, "cateto_soldadura_brida_sec")

    grp_sold = ens.doc.addObject("App::DocumentObjectGroup", "Cordones_Soldadura_Sub09")
    grp_sold.Label = "Cordones_Soldadura_Sub09 (IRAM 4536)"
    ens.asm.addObject(grp_sold)
    cordon_aire = crear_cordon_filete_3d(
        ens.doc, grp_sold,
        "Cordon_Soldadura_Brida_Aire",
        f"Soldadura Perimetral Brida_Aire (Filete z={z_sold:.0f} mm IRAM 4536)",
        r_cond, e_br, z_sold, dir_z=+1.0,
        plc=App.Placement(App.Vector(-r1_cv, l_boca, 0.0), rot_x_p90),
    )

    # 4. CONECTORES LCS PÚBLICOS
    ens.agregar_lcs("LCS_Origen", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Centro_Toberas", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Entrada_Aire", -r1_cv, l_boca, 0.0)

    registrar_uniones_soldadas(ens.asm, [
        {
            "union": "Brida_Entrada_Aire_14_Soldada -> Caja_Viento_Toberas_09 (extremo conducto +Y)",
            "tipo": "Slip-on: filete perimetral continuo cara posterior + sello frontal enrasado Y=l_boca_aire",
            "cateto_z_mm": z_sold,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018 o GMAW ER70S-6",
        },
    ])
    ens.declarar_interfaces(pares_rosca_ajuste=[], interferencias_plano=[])

    # 5. Captura de vista armada (explosion=0) y vista explotada (explosion=1)
    establecer_explosion(ens, 0.0)
    ref_arm = capturar_compuesto_estado(ens.doc, "Vista_Armada_Ref", extra_objs=[cordon_aire])

    establecer_explosion(ens, 1.0)
    ref_exp = capturar_compuesto_estado(ens.doc, "Vista_Explotada_Ref")

    establecer_explosion(ens, 0.0)

    # 6. Plano TechDraw IRAM A3 embebido (Soldadura IRAM 4536 + Vista Explotada + BOM)
    configurar_preferencias_techdraw_iram()
    rutas_tpl = asegurar_plantillas_iram(os.path.join(RAIZ, "_plantillas"))

    page = ens.doc.addObject("TechDraw::DrawPage", "Plano_Sub09_Caja_Viento_Soldada")
    page.Label = "Plano_Sub09_Caja_Viento_Soldada"
    page.ProjectionType = "First angle"
    tpl = ens.doc.addObject("TechDraw::DrawSVGTemplate", "Template_Sub09_Caja_Viento_Soldada")
    tpl.Template = rutas_tpl["A3"]
    page.Template = tpl

    masa_kg = sum(abs(o.Shape.Volume) * 0.00000785 for o in ens.obtener_links() if getattr(o, "Shape", None) and not o.Shape.isNull())
    r_tot = r1_cv + r2_cv
    sc_p = 0.10 if r_tot <= 600.0 else (1.0 / 15.0)
    tpl.EditableTexts = {
        "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
        "CARRERA": "Ingeniería Mecánica",
        "CATEDRA": "Ciencia y Tecnología de los Materiales",
        "CURSO": "Proyecto Didáctico - Horno de Cubilote",
        "PROFESOR": "Cátedra CyTM",
        "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
        "TITULO": "Sub. 09: Caja Viento Soldada c/Brida Aire",
        "NUM_PLANO": "HC-SUB-09",
        "ESCALA": "1:10 (1:14)" if sc_p >= 0.09 else "1:15",
        "HOJA": "6/7",
        "FECHA": "17/12/2026",
        "MATERIAL": "Acero F-24 (Soldado IRAM 4536)",
        "TOL_GRAL": "ISO 2768-cK",
        "MASA": f"{masa_kg:.1f} kg".replace(".", ","),
        "AUTOR": "Dib.: F. Gutiérrez",
        "APROBADO": "Rev.: Marimo",
    }

    resetear_colisiones_pagina(page.Name)

    v_planta = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub09_Planta")
    page.addView(v_planta)
    v_planta.Source = [ref_arm]
    v_planta.Direction = App.Vector(0, 0, 1)
    v_planta.XDirection = App.Vector(1, 0, 0)
    v_planta.ScaleType = "Custom"
    v_planta.Scale = sc_p
    v_planta.X = 122.0
    v_planta.Y = 160.0
    v_planta.Caption = ""
    estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

    t_pl = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub09_Planta")
    page.addView(t_pl)
    t_pl.Text = ["PLANTA CONJUNTO SOLDADO (1:10)"]
    t_pl.Font = "osifont"
    t_pl.TextSize = 3.6
    t_pl.X = 122.0
    t_pl.Y = 256.0

    v_exp = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub09_Explotada")
    page.addView(v_exp)
    v_exp.Source = [ref_exp]
    v_exp.Direction = App.Vector(1, -1.1, 0.85)
    v_exp.XDirection = App.Vector(1, 0.9, 0)
    v_exp.ScaleType = "Custom"
    v_exp.Scale = sc_p * 0.72
    v_exp.X = 330.0
    v_exp.Y = 200.0
    v_exp.Caption = ""
    estilizar_vista_iram(v_exp, mostrar_ocultas=False, mostrar_centros=False)

    t_exp = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub09_Explotada")
    page.addView(t_exp)
    t_exp.Text = ["VISTA EXPLOTADA (explosion=1)"]
    t_exp.Font = "osifont"
    t_exp.TextSize = 3.5
    t_exp.X = 330.0
    t_exp.Y = 268.0

    crear_cuadro_cotas_editable_iram(
        ens.doc,
        page,
        "VP_Sub09_Cuadro_Cotas",
        [
            ("Ítem 1 (×1)", f"Caja_Viento_Toberas_09 — Colector + 4 toberas + ducto L={l_boca:.0f} mm"),
            ("Ítem 2 (×1)", f"Brida_Entrada_Aire_14 — SOLDAR en extremo +Y: filete z={z_sold:.0f} + sello enrasado"),
            ("Despeje libre", "33,3 mm libres detrás de la brida respecto al colector toroidal (llave y bulones M8)"),
            ("Soldadura", "IRAM 4536 / ISO 2553 — SMAW AWS E7018 o GMAW ER70S-6, estanqueidad al aire"),
        ],
        notas_taller=[
            "Alinear taladros de Brida_Entrada_Aire_14 simétricamente (desfase 22,5°) antes de puntear y soldar.",
            "Vista explotada viva en 3D cambiando Parametros_Generales.explosion = 1,0.",
        ],
        y_base_min=64.5,
        titulo="LISTA DE COMPONENTES Y OPERACIONES DE SOLDADURA (SUB. 09)",
    )

    ens.doc.recompute()
    _esperar_hlr_vista(ens.doc, v_planta, 15.0)
    _esperar_hlr_vista(ens.doc, v_exp, 15.0)

    agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)

    bb = ref_arm.Shape.BoundBox
    xc_p = 0.5 * (bb.XMin + bb.XMax)
    yc_p = 0.5 * (bb.YMin + bb.YMax)

    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_planta, "Sub09_Brida_Aire",
        pt_ancla_2d=(-r1_cv + r_cond - xc_p, (l_boca - e_br) - yc_p),
        dx_codo_mm=20.0, dy_codo_mm=18.0, largo_ref_mm=24.0,
        lado_flecha={"tipo": "fillet", "izq": f"z{z_sold:.0f}"},
        lado_opuesto={"tipo": "bead", "izq": "sello"},
        perimetral=True,
        cola_txt="IRAM 4536 / E7018 (Brida_14)",
    )

    acotar_distancia_coords_iram(
        ens.doc, page, v_planta, "Cota_Sub09_DextTot",
        (-r_tot - xc_p, -yc_p), (r_tot - xc_p, -yc_p),
        tipo="DistanceX", offset_x=0.0, offset_y=-62.0,
        prefijo_txt="⌀", fmt="%.1f", tol_busqueda=20.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    acotar_distancia_coords_iram(
        ens.doc, page, v_planta, "Cota_Sub09_LBoca",
        (-r1_cv - xc_p, -yc_p), (-r1_cv - xc_p, l_boca - yc_p),
        tipo="DistanceY", offset_x=-26.0, offset_y=0.0,
        prefijo_txt="", fmt="%.0f", tol_busqueda=20.0, permitir_cosmetico=True, despejar_colisiones=True,
    )

    agregar_llamada_lider_iram(
        ens.doc, page, v_planta, "Globo_Sub09_1",
        (r_tot - xc_p, -yc_p), (14.0, 14.0), "1", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_planta, "Globo_Sub09_2",
        (-r1_cv - m_param(pm, "d_ext_brida_aire") / 2.0 - xc_p, l_boca - yc_p), (-14.0, 14.0), "2", simbolo="Circular", text_size=3.2,
    )

    ens.doc.recompute()
    time.sleep(1.5)
    for o in ens.doc.Objects:
        if o.isDerivedFrom("TechDraw::DrawViewDimension"):
            o.touch()
    ens.resolver_y_guardar()
    print(f"Subensamblaje 09 generado con éxito (explotada + plano IRAM 4536): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_caja_viento_09"):
    main()
