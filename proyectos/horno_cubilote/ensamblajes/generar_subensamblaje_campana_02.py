#!/usr/bin/env python3
"""
Subensamblaje 02 — Campana y Transición Soldada (Campana + Brida Virola Inf. + Brida Chimenea Sup.).
100 % SSOT Marimo -> FreeCAD, con:
  - Vista explotada viva controlada por `Parametros_Generales.explosion` (0.0 armado <-> 1.0 explotado)
  - 2 cordones de soldadura perimetrales 3D (`z=5 mm` en pollera inf. y `z=4 mm` en cuello sup., IRAM 4536)
  - Conectores LCS_* públicos (`LCS_Origen`, `LCS_Base_Inferior`, `LCS_Salida_Chimenea`)
  - Plano TechDraw IRAM A3 embebido (`Plano_Sub02_Campana_Soldada`) con símbolos de soldadura IRAM 4536,
    vista explotada isométrica, globos IRAM 4508 y cuadro BOM/soldadura.

Ejecución:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_campana_02.py
"""
import os
import sys
import time
import FreeCAD as App

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get("__file__", "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_campana_02.py")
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
RUTA_SALIDA = os.path.join(AQUI, "Subensamblaje_Campana_Soldada_02.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def main():
    pm = cargar_marimo(RUTA_JSON)

    ens = EnsamblajeNativo(
        "Subensamblaje_Campana_Soldada_02",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Calderería Soldada (100 % SSOT Marimo)",
        incremental=False,
    )

    # 1. BASE FIJA: Campana_Chimenea_02 (pollera inf. + cono + cuello sup.)
    lnk_campana = ens.asegurar_link(p("Campana_Chimenea_02.FCStd"), "Campana_Chimenea_02")
    ens.asegurar_grounded(lnk_campana, "Grounded_Campana_Chimenea")

    # 2. BRIDA INFERIOR SOLDADA (slip-on en pollera inferior Z = 0)
    lnk_brida_inf = ens.asegurar_link(p("Brida_Virola_12.FCStd"), "Brida_Virola_12_Soldada_Campana")
    lnk_brida_inf.Label = "Brida_Virola_12 (Soldada a Pollera Inf.)"
    jt_inf = ens.asegurar_junta(
        "Joint_Soldadura_Brida_Campana", "Fixed",
        lnk_campana, "LCS_Base_Inferior",
        lnk_brida_inf, "LCS_Cara_Junta",
    )
    jt_inf.setExpression("Offset1.Base.z", "-<<Parametros_Generales>>.explosion * 95 mm")

    # 3. BRIDA SUPERIOR DE CHIMENEA SOLDADA (slip-on en cuello superior Z = h_total_campana)
    rot_x_180 = App.Rotation(App.Vector(1, 0, 0), 180.0)
    lnk_brida_sup = ens.asegurar_link(p("Brida_Chimenea_13.FCStd"), "Brida_Chimenea_13_Soldada_Campana")
    lnk_brida_sup.Label = "Brida_Chimenea_13 (Soldada a Cuello Sup.)"
    jt_sup = ens.asegurar_junta(
        "Joint_Soldadura_Brida_Chimenea", "Fixed",
        lnk_campana, "LCS_Salida_Chimenea",
        lnk_brida_sup, "LCS_Cara_Junta",
        off1=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_x_180),
    )
    jt_sup.setExpression("Offset1.Base.z", "<<Parametros_Generales>>.explosion * 95 mm")

    # 4. CORDONES DE SOLDADURA PERIMETRALES 3D (IRAM 4536)
    r_vir = m_param(pm, "d_ext_virola") / 2.0
    r_cuello = m_param(pm, "d_chimenea") / 2.0 + m_param(pm, "e_campana")
    e_br_inf = m_param(pm, "e_brida_virola")
    e_br_sup = m_param(pm, "e_brida_chimenea")
    h_tot = m_param(pm, "h_total_campana")
    z_sold_inf = m_param(pm, "cateto_soldadura_brida")
    z_sold_sup = m_param(pm, "cateto_soldadura_brida_sec")
    d_ext_br_inf = m_param(pm, "d_ext_brida_virola")
    d_ext_br_sup = m_param(pm, "d_ext_brida_chimenea")

    grp_sold = ens.doc.addObject("App::DocumentObjectGroup", "Cordones_Soldadura_Sub02")
    grp_sold.Label = "Cordones_Soldadura_Sub02 (IRAM 4536)"
    ens.asm.addObject(grp_sold)
    c_inf = crear_cordon_filete_3d(
        ens.doc, grp_sold,
        "Cordon_Soldadura_Brida_Campana",
        f"Soldadura Perimetral Brida_Inf (Filete z={z_sold_inf:.0f} mm IRAM 4536)",
        r_vir, e_br_inf, z_sold_inf, dir_z=+1.0,
    )
    c_sup = crear_cordon_filete_3d(
        ens.doc, grp_sold,
        "Cordon_Soldadura_Brida_Chimenea",
        f"Soldadura Perimetral Brida_Chimenea (Filete z={z_sold_sup:.0f} mm IRAM 4536)",
        r_cuello, h_tot - e_br_sup, z_sold_sup, dir_z=-1.0,
    )

    # 5. CONECTORES LCS PÚBLICOS DEL SUBENSAMBLAJE
    ens.agregar_lcs("LCS_Origen", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Base_Inferior", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Salida_Chimenea", 0.0, 0.0, h_tot)

    registrar_uniones_soldadas(ens.asm, [
        {
            "union": "Brida_Virola_12_Soldada_Campana -> Campana_Chimenea_02 (pollera inf.)",
            "tipo": "Slip-on: filete perimetral continuo cara superior + sello frontal enrasado Z=0",
            "cateto_z_mm": z_sold_inf,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018 o GMAW ER70S-6",
        },
        {
            "union": "Brida_Chimenea_13_Soldada_Campana -> Campana_Chimenea_02 (cuello sup.)",
            "tipo": "Slip-on: filete perimetral continuo cara inferior + sello frontal enrasado Z=h_total_campana",
            "cateto_z_mm": z_sold_sup,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018 o GMAW ER70S-6",
        },
    ])
    ens.declarar_interfaces(pares_rosca_ajuste=[], interferencias_plano=[])

    # 6. Captura de vista armada (explosion=0) y vista explotada (explosion=1)
    establecer_explosion(ens, 0.0)
    ref_arm = capturar_compuesto_estado(ens.doc, "Vista_Armada_Ref", extra_objs=[c_inf, c_sup])

    establecer_explosion(ens, 1.0)
    ref_exp = capturar_compuesto_estado(ens.doc, "Vista_Explotada_Ref")

    establecer_explosion(ens, 0.0)

    # 7. Plano TechDraw IRAM A3 embebido (Soldadura IRAM 4536 + Vista Explotada + BOM)
    configurar_preferencias_techdraw_iram()
    rutas_tpl = asegurar_plantillas_iram(os.path.join(RAIZ, "_plantillas"))

    page = ens.doc.addObject("TechDraw::DrawPage", "Plano_Sub02_Campana_Soldada")
    page.Label = "Plano_Sub02_Campana_Soldada"
    page.ProjectionType = "First angle"
    tpl = ens.doc.addObject("TechDraw::DrawSVGTemplate", "Template_Sub02_Campana_Soldada")
    tpl.Template = rutas_tpl["A3"]
    page.Template = tpl

    masa_kg = sum(abs(o.Shape.Volume) * 0.00000785 for o in ens.obtener_links() if getattr(o, "Shape", None) and not o.Shape.isNull())
    sc_al = 0.20 if d_ext_br_inf <= 600.0 else 0.10
    tpl.EditableTexts = {
        "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
        "CARRERA": "Ingeniería Mecánica",
        "CATEDRA": "Ciencia y Tecnología de los Materiales",
        "CURSO": "Proyecto Didáctico - Horno de Cubilote",
        "PROFESOR": "Cátedra CyTM",
        "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
        "TITULO": "Sub. 02: Campana Soldada c/Bridas (IRAM 4536)",
        "NUM_PLANO": "HC-SUB-02",
        "ESCALA": "1:5 (1:8)" if sc_al >= 0.15 else "1:10",
        "HOJA": "2/7",
        "FECHA": "17/12/2026",
        "MATERIAL": "Acero F-24 (Soldado IRAM 4536)",
        "TOL_GRAL": "ISO 2768-cK",
        "MASA": f"{masa_kg:.1f} kg".replace(".", ","),
        "AUTOR": "Dib.: F. Gutiérrez",
        "APROBADO": "Rev.: Marimo",
    }

    resetear_colisiones_pagina(page.Name)

    v_alzado = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub02_Alzado")
    page.addView(v_alzado)
    v_alzado.Source = [ref_arm]
    v_alzado.Direction = App.Vector(0, -1, 0)
    v_alzado.XDirection = App.Vector(1, 0, 0)
    v_alzado.ScaleType = "Custom"
    v_alzado.Scale = sc_al
    v_alzado.X = 112.0
    v_alzado.Y = 175.0
    v_alzado.Caption = ""
    estilizar_vista_iram(v_alzado, mostrar_ocultas=False, mostrar_centros=False)

    t_al = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub02_Alzado")
    page.addView(t_al)
    t_al.Text = ["CONJUNTO SOLDADO (1:5)"]
    t_al.Font = "osifont"
    t_al.TextSize = 3.6
    t_al.X = 112.0
    t_al.Y = 252.0

    v_exp = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub02_Explotada")
    page.addView(v_exp)
    v_exp.Source = [ref_exp]
    v_exp.Direction = App.Vector(1, -1, 0.7)
    v_exp.XDirection = App.Vector(1, 1, 0)
    v_exp.ScaleType = "Custom"
    v_exp.Scale = sc_al * 0.62  # ~1:8
    v_exp.X = 330.0
    v_exp.Y = 200.0
    v_exp.Caption = ""
    estilizar_vista_iram(v_exp, mostrar_ocultas=False, mostrar_centros=False)

    t_exp = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub02_Explotada")
    page.addView(t_exp)
    t_exp.Text = ["VISTA EXPLOTADA (1:8 — explosion=1)"]
    t_exp.Font = "osifont"
    t_exp.TextSize = 3.5
    t_exp.X = 330.0
    t_exp.Y = 272.0

    crear_cuadro_cotas_editable_iram(
        ens.doc,
        page,
        "VP_Sub02_Cuadro_Cotas",
        [
            ("Ítem 1 (×1)", f"Campana_Chimenea_02 — Pollera 25 + cono 350 + cuello 60 (H={h_tot:.0f} mm)"),
            ("Ítem 2 (×1)", f"Brida_Virola_12 — SOLDAR en pollera inf. Z=0: filete z={z_sold_inf:.0f} + sello enrasado"),
            ("Ítem 3 (×1)", f"Brida_Chimenea_13 — SOLDAR en cuello sup. Z={h_tot:.0f}: filete z={z_sold_sup:.0f} + sello enrasado"),
            ("Soldadura", "IRAM 4536 / ISO 2553 — SMAW AWS E7018 o GMAW ER70S-6, cordón perimetral continuo"),
        ],
        notas_taller=[
            "Verificar coaxialidad y paralelismo entre cara inferior Z=0 (Brida_12) y cara superior (Brida_13) tras soldar.",
            "Vista explotada viva en 3D cambiando Parametros_Generales.explosion = 1,0.",
        ],
        y_base_min=64.5,
        titulo="LISTA DE COMPONENTES Y OPERACIONES DE SOLDADURA (SUB. 02)",
    )

    ens.doc.recompute()
    _esperar_hlr_vista(ens.doc, v_alzado, 15.0)
    _esperar_hlr_vista(ens.doc, v_exp, 15.0)

    agregar_ejes_simetria_iram(v_alzado, es_revolucion=True, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)

    zc = 0.5 * h_tot
    # Símbolos IRAM 4536 de soldadura perimetral en ambas bridas
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_alzado, "Sub02_Brida_Inf",
        pt_ancla_2d=(r_vir, e_br_inf - zc),
        dx_codo_mm=22.0, dy_codo_mm=16.0, largo_ref_mm=24.0,
        lado_flecha={"tipo": "fillet", "izq": f"z{z_sold_inf:.0f}"},
        lado_opuesto={"tipo": "bead", "izq": "sello"},
        perimetral=True,
        cola_txt="IRAM 4536 / E7018 (Brida_12)",
    )
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_alzado, "Sub02_Brida_Sup",
        pt_ancla_2d=(r_cuello, (h_tot - e_br_sup) - zc),
        dx_codo_mm=24.0, dy_codo_mm=-8.0, largo_ref_mm=24.0,
        lado_flecha={"tipo": "fillet", "izq": f"z{z_sold_sup:.0f}"},
        lado_opuesto={"tipo": "bead", "izq": "sello"},
        perimetral=True,
        cola_txt="IRAM 4536 / E7018 (Brida_13)",
    )

    # Cotas principales del subensamblaje
    acotar_distancia_coords_iram(
        ens.doc, page, v_alzado, "Cota_Sub02_Htot",
        (-d_ext_br_inf / 2.0, -zc), (-d_ext_br_inf / 2.0, h_tot - zc),
        tipo="DistanceY", offset_x=-18.0, offset_y=0.0,
        prefijo_txt="", fmt="%.0f", tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    acotar_distancia_coords_iram(
        ens.doc, page, v_alzado, "Cota_Sub02_DextInf",
        (-d_ext_br_inf / 2.0, -zc), (d_ext_br_inf / 2.0, -zc),
        tipo="DistanceX", offset_x=0.0, offset_y=-14.0,
        prefijo_txt="⌀", fmt="%.1f", tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    acotar_distancia_coords_iram(
        ens.doc, page, v_alzado, "Cota_Sub02_DextSup",
        (-d_ext_br_sup / 2.0, h_tot - zc), (d_ext_br_sup / 2.0, h_tot - zc),
        tipo="DistanceX", offset_x=0.0, offset_y=12.0,
        prefijo_txt="⌀", fmt="%.1f", tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )

    # Globos IRAM 4508
    agregar_llamada_lider_iram(
        ens.doc, page, v_alzado, "Globo_Sub02_1",
        (-0.65 * r_vir, 0.0), (-26.0, 12.0), "1", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_alzado, "Globo_Sub02_2",
        (-d_ext_br_inf / 2.0, 0.5 * e_br_inf - zc), (-12.0, -14.0), "2", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_alzado, "Globo_Sub02_3",
        (-d_ext_br_sup / 2.0, h_tot - 0.5 * e_br_sup - zc), (-18.0, 10.0), "3", simbolo="Circular", text_size=3.2,
    )

    ens.doc.recompute()
    time.sleep(1.5)
    for o in ens.doc.Objects:
        if o.isDerivedFrom("TechDraw::DrawViewDimension"):
            o.touch()
    ens.resolver_y_guardar()
    print(f"Subensamblaje 02 generado con éxito (explotada + plano IRAM 4536): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_campana_02"):
    main()
