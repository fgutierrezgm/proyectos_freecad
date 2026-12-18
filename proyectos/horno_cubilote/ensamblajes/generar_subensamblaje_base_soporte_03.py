#!/usr/bin/env python3
"""
Subensamblaje 03 — Base y Soporte Soldado (Aro de Fondo + 4× Patas + 4× Hojas Fijas Bisagra/Pernos).
100 % SSOT Marimo -> FreeCAD, con:
  - Vista explotada viva controlada por `Parametros_Generales.explosion` (0.0 armado <-> 1.0 explotado)
  - Conectores LCS_* públicos (`LCS_Cara_Superior`, `LCS_Cara_Inferior`) para el ensamblaje general
  - Plano TechDraw IRAM A3 embebido (`Plano_Sub03_Base_Soporte`) con simbología de soldadura IRAM 4536,
    vista explotada isométrica, globos IRAM 4508 y cuadro BOM/operaciones de soldadura.

Ejecución:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_base_soporte_03.py
"""
import os
import sys
import time
import FreeCAD as App

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get("__file__", "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_base_soporte_03.py")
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
RUTA_SALIDA = os.path.join(AQUI, "Subensamblaje_Base_Soporte_03.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def main():
    pm = cargar_marimo(RUTA_JSON)

    ens = EnsamblajeNativo(
        "Subensamblaje_Base_Soporte_03",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Calderería Soldada (100 % SSOT Marimo)",
        incremental=False,
    )

    _, grp_patas = ens.asegurar_carpetas(["Patas_Soporte_03"], nombre_raiz="Estructura_Patas")
    _, grp_bis = ens.asegurar_carpetas(["Bisagras_Fijas_Aro_Fondo"], nombre_raiz="Herrajes_Fijos_Fondo")

    # 1. BASE FIJA: Aro_Fondo_04
    lnk_aro = ens.asegurar_link(p("Aro_Fondo_04.FCStd"), "Aro_Fondo_04")
    ens.asegurar_grounded(lnk_aro, "Grounded_Aro_Fondo")

    # 2. CUATRO PATAS DE SOPORTE INCLINADAS (soldadas a cara inferior del aro)
    xy_p = m_param(pm, "xy_pata_diag")
    e_aro = m_param(pm, "e_tapa_fondo")
    h_pat = m_param(pm, "h_patas")
    d_vir = m_param(pm, "d_ext_virola")
    d_piso = m_param(pm, "d_piso_patas")

    patas_spec = [
        (1,  xy_p, -xy_p,  45.0,  1.0, -1.0),
        (2,  xy_p,  xy_p, 135.0,  1.0,  1.0),
        (3, -xy_p,  xy_p, 225.0, -1.0,  1.0),
        (4, -xy_p, -xy_p, 315.0, -1.0, -1.0),
    ]
    for idx, px, py, ang_deg, sx, sy in patas_spec:
        lnk_pata = ens.asegurar_link(
            p("Pata_Soporte_03.FCStd"),
            f"Pata_Soporte_03_{idx}",
            carpeta_grupo=grp_patas["Patas_Soporte_03"],
        )
        jt = ens.asegurar_junta(
            f"Joint_Soldadura_Pata_{idx}", "Fixed",
            lnk_aro, "LCS_Cara_Inferior",
            lnk_pata, "LCS_Asiento_Superior",
            off1=App.Placement(App.Vector(px, py, 0.0), App.Rotation(App.Vector(0, 0, 1), ang_deg)),
        )
        jt.setExpression("Offset1.Base.x", f"{px:.4f} mm + ({sx:+.0f}) * <<Parametros_Generales>>.explosion * 85 mm")
        jt.setExpression("Offset1.Base.y", f"{py:.4f} mm + ({sy:+.0f}) * <<Parametros_Generales>>.explosion * 85 mm")
        jt.setExpression("Offset1.Base.z", "-<<Parametros_Generales>>.explosion * 90 mm")

    # 3. CUATRO HOJAS FIJAS DE BISAGRA (06A) SOLDADAS AL ARO + PERNO (06C) + 4× ARANDELA BRONCE (06D)
    x_bis = m_param(pm, "x_eje_bisagra_fondo")
    y_bis = m_param(pm, "y_montaje_bisagra_fondo")
    dy_ar = [m_param(pm, f"dy_arandela_{k}") for k in range(1, 5)]
    carp_bis = grp_bis["Bisagras_Fijas_Aro_Fondo"]

    bisagras_spec = [
        ("Der_1",  x_bis,  y_bis,   0.0,  1.0),
        ("Der_2",  x_bis, -y_bis,   0.0,  1.0),
        ("Izq_1", -x_bis,  y_bis, 180.0, -1.0),
        ("Izq_2", -x_bis, -y_bis, 180.0, -1.0),
    ]
    for tag, bx, by, bang, sx in bisagras_spec:
        lnk_fija = ens.asegurar_link(p("Bisagra_06A_Hoja_Fija.FCStd"), f"Bisagra_06A_{tag}", carpeta_grupo=carp_bis)
        jt_f = ens.asegurar_junta(
            f"Joint_Soldadura_Bisagra_Fija_{tag}", "Fixed",
            lnk_aro, "LCS_Cara_Inferior",
            lnk_fija, "LCS_Cara_Montaje",
            off1=App.Placement(App.Vector(bx, by, 0.0), App.Rotation(App.Vector(0, 0, 1), bang)),
        )
        jt_f.setExpression("Offset1.Base.x", f"{bx:.4f} mm + ({sx:+.0f}) * <<Parametros_Generales>>.explosion * 55 mm")
        jt_f.setExpression("Offset1.Base.z", "-<<Parametros_Generales>>.explosion * 45 mm")

        lnk_perno = ens.asegurar_link(p("Bisagra_06C_Perno.FCStd"), f"Bisagra_06C_{tag}", carpeta_grupo=carp_bis)
        ens.asegurar_junta(
            f"Joint_Bisagra_Perno_{tag}", "Fixed",
            lnk_fija, "LCS_Eje_Giro",
            lnk_perno, "LCS_Eje_Giro",
        )
        for k, dy_w in enumerate(dy_ar, 1):
            lnk_ar = ens.asegurar_link(p("Bisagra_06D_Arandela_Bronce.FCStd"), f"Bisagra_06D_{tag}_{k}", carpeta_grupo=carp_bis)
            ens.asegurar_junta(
                f"Joint_Bisagra_Arandela_{tag}_{k}", "Fixed",
                lnk_fija, "LCS_Eje_Giro",
                lnk_ar, "LCS_Centro",
                off1=App.Placement(App.Vector(0.0, dy_w, 0.0), App.Rotation()),
            )

    # 4. CONECTORES LCS PÚBLICOS DEL SUBENSAMBLAJE
    ens.agregar_lcs("LCS_Origen", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Cara_Inferior", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Cara_Superior", 0.0, 0.0, e_aro)

    registrar_uniones_soldadas(ens.asm, [
        {
            "union": "4× Pata_Soporte_03 -> Aro_Fondo_04 (cara inferior, 45°/135°/225°/315°)",
            "tipo": "Filete perimetral continuo alrededor del caño Ø48,3 Sch 40 contra cara inferior del aro",
            "cateto_z_mm": 5.0,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018",
        },
        {
            "union": "4× Bisagra_06A_Hoja_Fija -> Aro_Fondo_04 (cara inferior)",
            "tipo": "Filete perimetral en 3 lados de la planchuela fija (alineando coaxialmente eje de bisagras)",
            "cateto_z_mm": 3.0,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018",
        },
    ])

    ens.declarar_interfaces(pares_rosca_ajuste=[], interferencias_plano=[])

    # 5. Captura armada + explotada para TechDraw
    establecer_explosion(ens, 0.0)
    ref_arm = capturar_compuesto_estado(ens.doc, "Vista_Armada_Ref")

    establecer_explosion(ens, 1.0)
    ref_exp = capturar_compuesto_estado(ens.doc, "Vista_Explotada_Ref")

    establecer_explosion(ens, 0.0)

    # 6. Plano TechDraw IRAM A3 embebido
    configurar_preferencias_techdraw_iram()
    rutas_tpl = asegurar_plantillas_iram(os.path.join(RAIZ, "_plantillas"))

    page = ens.doc.addObject("TechDraw::DrawPage", "Plano_Sub03_Base_Soporte")
    page.Label = "Plano_Sub03_Base_Soporte"
    page.ProjectionType = "First angle"
    tpl = ens.doc.addObject("TechDraw::DrawSVGTemplate", "Template_Sub03_Base_Soporte")
    tpl.Template = rutas_tpl["A3"]
    page.Template = tpl

    masa_kg = sum(abs(o.Shape.Volume) * 0.00000785 for o in ens.obtener_links() if getattr(o, "Shape", None) and not o.Shape.isNull())
    tpl.EditableTexts = {
        "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
        "CARRERA": "Ingeniería Mecánica",
        "CATEDRA": "Ciencia y Tecnología de los Materiales",
        "CURSO": "Proyecto Didáctico - Horno de Cubilote",
        "PROFESOR": "Cátedra CyTM",
        "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
        "TITULO": "Sub. 03: Base y Patas Soldadas (IRAM 4536)",
        "NUM_PLANO": "HC-SUB-03",
        "ESCALA": "1:5 (1:8)",
        "HOJA": "3/7",
        "FECHA": "17/12/2026",
        "MATERIAL": "Acero F-24 / Caño Sch 40 (Sold.)",
        "TOL_GRAL": "ISO 2768-cK",
        "MASA": f"{masa_kg:.1f} kg".replace(".", ","),
        "AUTOR": "Dib.: F. Gutiérrez",
        "APROBADO": "Rev.: Marimo",
    }

    resetear_colisiones_pagina(page.Name)
    sc_al = 0.20  # 1:5 (606 mm -> 121 mm, 512 mm -> 102 mm)

    v_frente = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub03_Frente")
    page.addView(v_frente)
    v_frente.Source = [ref_arm]
    v_frente.Direction = App.Vector(0, -1, 0)
    v_frente.XDirection = App.Vector(1, 0, 0)
    v_frente.ScaleType = "Custom"
    v_frente.Scale = sc_al
    v_frente.X = 112.0
    v_frente.Y = 178.0
    v_frente.Caption = ""
    estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

    t_fr = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub03_Frente")
    page.addView(t_fr)
    t_fr.Text = ["ALZADO BASE SOLDADA (1:5)"]
    t_fr.Font = "osifont"
    t_fr.TextSize = 3.6
    t_fr.X = 112.0
    t_fr.Y = 266.0

    v_exp = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub03_Explotada")
    page.addView(v_exp)
    v_exp.Source = [ref_exp]
    v_exp.Direction = App.Vector(1, -1.05, 0.55)
    v_exp.XDirection = App.Vector(1, 0.95, 0)
    v_exp.ScaleType = "Custom"
    v_exp.Scale = 0.125  # 1:8
    v_exp.X = 324.0
    v_exp.Y = 198.0
    v_exp.Caption = ""
    estilizar_vista_iram(v_exp, mostrar_ocultas=False, mostrar_centros=False)

    t_exp = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub03_Explotada")
    page.addView(t_exp)
    t_exp.Text = ["VISTA EXPLOTADA (1:8 — explosion=1)"]
    t_exp.Font = "osifont"
    t_exp.TextSize = 3.5
    t_exp.X = 324.0
    t_exp.Y = 272.0

    crear_cuadro_cotas_editable_iram(
        ens.doc,
        page,
        "VP_Sub03_Cuadro_Cotas",
        [
            ("Ítem 1 (×1)", f"Aro_Fondo_04 — Chapa Acero F-24 Ø{d_vir:.1f} × e={e_aro:.0f} mm (abertura 200×200)"),
            ("Ítem 2 (×4)", f"Pata_Soporte_03 — Caño 1 1/2\" Sch 40 H={h_pat:.0f} mm — SOLDAR a 45°/135°/225°/315° (z=5)"),
            ("Ítem 3 (×4)", "Bisagra_06A (Hoja Fija) + 06C (Perno) + 16× 06D (Arandela Br) — SOLDAR 06A al aro (z=3)"),
        ],
        notas_taller=[
            "OPERACIÓN DE SOLDADURA (IRAM 4536 / ISO 2553): Soldar las 4 patas sobre plantilla de apoyo plano (nivelar base piso ±1 mm). Alinear coaxialmente los pares de bisagras Der/Izq antes de soldar 06A.",
            "Vista explotada viva disponible en 3D cambiando Parametros_Generales.explosion = 1,0.",
        ],
        y_base_min=64.5,
        titulo="LISTA DE COMPONENTES Y OPERACIONES DE SOLDADURA (SUB. 03)",
    )

    ens.doc.recompute()
    _esperar_hlr_vista(ens.doc, v_frente, 15.0)
    _esperar_hlr_vista(ens.doc, v_exp, 15.0)

    agregar_ejes_simetria_iram(v_frente, es_revolucion=True, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)

    bb = ref_arm.Shape.BoundBox
    xc_f = 0.5 * (bb.XMin + bb.XMax)
    zc_f = 0.5 * (bb.ZMin + bb.ZMax)

    # Símbolos IRAM 4536 de soldadura
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_frente, "Sub03_Sold_Patas",
        pt_ancla_2d=(xy_p - xc_f, 0.0 - zc_f),
        dx_codo_mm=24.0, dy_codo_mm=-10.0, largo_ref_mm=22.0,
        lado_flecha={"tipo": "fillet", "izq": "z5"},
        perimetral=True,
        cola_txt="IRAM 4536 / E7018 (4× Patas)",
    )
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_frente, "Sub03_Sold_Bisagra",
        pt_ancla_2d=(x_bis - xc_f, 0.0 - zc_f),
        dx_codo_mm=34.0, dy_codo_mm=-24.0, largo_ref_mm=22.0,
        lado_flecha={"tipo": "fillet", "izq": "z3"},
        perimetral=False,
        cola_txt="E7018 (4× Hoja Fija 06A)",
    )

    # Cotas principales
    acotar_distancia_coords_iram(
        ens.doc, page, v_frente, "Cota_Sub03_Htot",
        (-d_vir / 2.0 - xc_f, e_aro - zc_f), (-d_piso / 2.0 * 0.7071 - xc_f, -h_pat - zc_f),
        tipo="DistanceY", offset_x=-26.0, offset_y=0.0,
        prefijo_txt="", fmt="%.0f", tol_busqueda=22.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    acotar_distancia_coords_iram(
        ens.doc, page, v_frente, "Cota_Sub03_DAro",
        (-d_vir / 2.0 - xc_f, e_aro - zc_f), (d_vir / 2.0 - xc_f, e_aro - zc_f),
        tipo="DistanceX", offset_x=0.0, offset_y=12.0,
        prefijo_txt="⌀", fmt="%.1f", tol_busqueda=12.0, permitir_cosmetico=True, despejar_colisiones=True,
    )

    # Globos IRAM 4508
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub03_1",
        (-d_vir / 2.0 - xc_f, (e_aro * 0.5) - zc_f), (-16.0, 12.0), "1", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub03_2",
        (-xy_p - 30.0 - xc_f, (-h_pat * 0.5) - zc_f), (-18.0, 6.0), "2", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub03_3",
        (-x_bis - xc_f, -10.0 - zc_f), (-20.0, -14.0), "3", simbolo="Circular", text_size=3.2,
    )

    ens.doc.recompute()
    time.sleep(1.5)
    for o in ens.doc.Objects:
        if o.isDerivedFrom("TechDraw::DrawViewDimension"):
            o.touch()
    ens.resolver_y_guardar()
    print(f"Subensamblaje 03 generado con éxito (explotada + plano IRAM 4536): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_base_soporte_03"):
    main()
