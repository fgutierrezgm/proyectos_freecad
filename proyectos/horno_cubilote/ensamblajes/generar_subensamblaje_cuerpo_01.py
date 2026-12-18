#!/usr/bin/env python3
"""
Subensamblaje 01 — Cuerpo del Cubilote Soldado (Virola + Brida Superior + Piquera + Escoriadero).
100 % SSOT Marimo -> FreeCAD, con:
  - Vista explotada viva controlada por `Parametros_Generales.explosion` (0.0 armado <-> 1.0 explotado)
  - Cordón de soldadura perimetral 3D (`Cordon_Soldadura_Brida_Cuerpo`, filete z=5 mm IRAM 4536)
  - Conectores LCS_* públicos para inserción limpia en `Ensamblaje_Horno_Cubilote.FCStd`
  - Plano TechDraw IRAM A3 embebido (`Plano_Sub01_Cuerpo_Soldado`) con simbología de soldadura IRAM 4536,
    vista explotada isométrica, globos de despiece IRAM 4508 y tabla BOM/soldadura.

Ejecución:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_cuerpo_01.py
"""
import os
import sys
import time
import FreeCAD as App

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get("__file__", "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_cuerpo_01.py")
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
RUTA_SALIDA = os.path.join(AQUI, "Subensamblaje_Cuerpo_Soldado_01.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def main():
    pm = cargar_marimo(RUTA_JSON)

    ens = EnsamblajeNativo(
        "Subensamblaje_Cuerpo_Soldado_01",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Calderería Soldada (100 % SSOT Marimo)",
        incremental=False,
    )

    # 1. BASE FIJA: Cuerpo_Cubilote_01
    lnk_cuerpo = ens.asegurar_link(p("Cuerpo_Cubilote_01.FCStd"), "Cuerpo_Cubilote_01")
    ens.asegurar_grounded(lnk_cuerpo, "Grounded_Cuerpo_Cubilote")

    # 2. BRIDA SUPERIOR SOLDADA (slip-on en Z = l_cubilote, cara junta enrasada arriba)
    rot_x_180 = App.Rotation(App.Vector(1, 0, 0), 180.0)
    lnk_brida = ens.asegurar_link(p("Brida_Virola_12.FCStd"), "Brida_Virola_12_Soldada_Cuerpo")
    lnk_brida.Label = "Brida_Virola_12 (Soldada a Cuerpo_01)"
    jt_brida = ens.asegurar_junta(
        "Joint_Soldadura_Brida_Cuerpo", "Fixed",
        lnk_cuerpo, "LCS_Brida_Superior",
        lnk_brida, "LCS_Cara_Junta",
        off1=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_x_180),
    )
    jt_brida.setExpression("Offset1.Base.z", "<<Parametros_Generales>>.explosion * 140 mm")

    # 3. CANAL DE COLADA (-Y) SOLDADO
    lnk_colada = ens.asegurar_link(p("Canal_Colada_07.FCStd"), "Canal_Colada_07")
    jt_colada = ens.asegurar_junta(
        "Joint_Soldadura_Canal_Colada", "Fixed",
        lnk_cuerpo, "LCS_Boca_Colada",
        lnk_colada, "LCS_Acople_Virola",
    )
    jt_colada.setExpression("Offset1.Base.y", "-<<Parametros_Generales>>.explosion * 140 mm")

    # 4. CANAL DE ESCORIADERO (+X) SOLDADO
    lnk_escoria = ens.asegurar_link(p("Canal_Escoriadero_08.FCStd"), "Canal_Escoriadero_08")
    jt_escoria = ens.asegurar_junta(
        "Joint_Soldadura_Canal_Escoriadero", "Fixed",
        lnk_cuerpo, "LCS_Escoriadero",
        lnk_escoria, "LCS_Acople_Virola",
    )
    jt_escoria.setExpression("Offset1.Base.x", "<<Parametros_Generales>>.explosion * 140 mm")

    # 4b. GUÍAS VERTICALES DE PUERTA DE CARGA (+Y) SOLDADAS A LA VIROLA
    _, grp_guias = ens.asegurar_carpetas(["Guias_Puerta_Carga_Soldadas"], nombre_raiz="Guias_Carga_Sub01")
    lnk_guia_izq = ens.asegurar_link(
        p("Guia_Puerta_Carga_11.FCStd"),
        "Guia_Puerta_Carga_11_Izq",
        carpeta_grupo=grp_guias["Guias_Puerta_Carga_Soldadas"],
    )
    lnk_guia_der = ens.asegurar_link(
        p("Guia_Puerta_Carga_11.FCStd"),
        "Guia_Puerta_Carga_11_Der",
        carpeta_grupo=grp_guias["Guias_Puerta_Carga_Soldadas"],
    )
    dz_tope = m_param(pm, "e_tope")
    ang_borde = m_param(pm, "ang_borde_boca_carga")
    gx_rel = m_param(pm, "gx_guia_carga")
    gy_rel = m_param(pm, "gy_guia_carga")

    jt_guia_izq = ens.asegurar_junta(
        "Joint_Soldadura_Guia_Carga_Izq", "Fixed",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_guia_izq, "LCS_Centro_Canal",
        off1=App.Placement(App.Vector(-gx_rel, gy_rel, dz_tope), App.Rotation(App.Vector(0, 0, 1), ang_borde)),
    )
    jt_guia_izq.setExpression("Offset1.Base.x", f"{-gx_rel:.4f} mm - <<Parametros_Generales>>.explosion * 90 mm")
    jt_guia_izq.setExpression("Offset1.Base.y", f"{gy_rel:.4f} mm + <<Parametros_Generales>>.explosion * 80 mm")

    jt_guia_der = ens.asegurar_junta(
        "Joint_Soldadura_Guia_Carga_Der", "Fixed",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_guia_der, "LCS_Centro_Canal",
        off1=App.Placement(App.Vector(gx_rel, gy_rel, dz_tope), App.Rotation(App.Vector(0, 0, 1), 180.0 - ang_borde)),
    )
    jt_guia_der.setExpression("Offset1.Base.x", f"{gx_rel:.4f} mm + <<Parametros_Generales>>.explosion * 90 mm")
    jt_guia_der.setExpression("Offset1.Base.y", f"{gy_rel:.4f} mm + <<Parametros_Generales>>.explosion * 80 mm")

    # 5. CORDÓN DE SOLDADURA PERIMETRAL 3D (IRAM 4536)
    r_vir = m_param(pm, "d_ext_virola") / 2.0
    l_cub = m_param(pm, "l_cubilote")
    e_br = m_param(pm, "e_brida_virola")
    z_sold = m_param(pm, "cateto_soldadura_brida")
    a_carga = m_param(pm, "a_boca_carga")
    h_cris = m_param(pm, "h_crisol")
    d_ext_br = m_param(pm, "d_ext_brida_virola")

    grp_sold = ens.doc.addObject("App::DocumentObjectGroup", "Cordones_Soldadura_Sub01")
    grp_sold.Label = "Cordones_Soldadura_Sub01 (IRAM 4536)"
    ens.asm.addObject(grp_sold)
    cordon_brida = crear_cordon_filete_3d(
        ens.doc, grp_sold,
        "Cordon_Soldadura_Brida_Cuerpo",
        f"Soldadura Perimetral Brida_Cuerpo (Filete z={z_sold:.0f} mm IRAM 4536)",
        r_vir, l_cub - e_br, z_sold, dir_z=-1.0,
    )

    # 6. CONECTORES LCS PÚBLICOS DEL SUBENSAMBLAJE (para vínculo directo en Ensamblaje_Horno_Cubilote)
    ens.agregar_lcs("LCS_Origen", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Asiento_Aro_Fondo", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Brida_Superior", 0.0, 0.0, l_cub)
    ens.agregar_lcs("LCS_Boca_Carga", 0.0, r_vir, a_carga)
    ens.agregar_lcs("LCS_Corona_Toberas", 0.0, 0.0, h_cris)

    registrar_uniones_soldadas(ens.asm, [
        {
            "union": "Brida_Virola_12_Soldada_Cuerpo -> Cuerpo_Cubilote_01",
            "tipo": "Slip-on: filete perimetral continuo cara posterior + sello frontal enrasado Z=l_cubilote",
            "cateto_z_mm": z_sold,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018 o GMAW ER70S-6",
        },
        {
            "union": "Canal_Colada_07 -> Cuerpo_Cubilote_01 (-Y)",
            "tipo": "Filete perimetral continuo alrededor de la boca de colada",
            "cateto_z_mm": 4.0,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018",
        },
        {
            "union": "Canal_Escoriadero_08 -> Cuerpo_Cubilote_01 (+X)",
            "tipo": "Filete perimetral continuo alrededor del escoriadero",
            "cateto_z_mm": 4.0,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018",
        },
        {
            "union": "Guia_Puerta_Carga_11_Izq/Der (×2) -> Cuerpo_Cubilote_01 (+Y)",
            "tipo": "Filete longitudinal intermitente 40-100 en ambos laterales de boca de carga",
            "cateto_z_mm": 4.0,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018",
        },
    ])

    ens.declarar_interfaces(
        pares_rosca_ajuste=[],
        interferencias_plano=[
            {
                "par": ["Cuerpo_Cubilote_01", "Canal_Colada_07"],
                "motivo": "Encuentro soldado de piquera inclinada 10° sobre virola cilíndrica (pendiente boca de pescado)",
            },
            {
                "par": ["Cuerpo_Cubilote_01", "Canal_Escoriadero_08"],
                "motivo": "Encuentro soldado de escoriadero inclinado 10° sobre virola cilíndrica (pendiente boca de pescado)",
            },
        ],
    )

    # 7. Capturar referencias geométricas ocultas en armado (explosion=0) y explotado (explosion=1)
    establecer_explosion(ens, 0.0)
    ref_arm = capturar_compuesto_estado(ens.doc, "Vista_Armada_Ref", extra_objs=[cordon_brida])

    establecer_explosion(ens, 1.0)
    ref_exp = capturar_compuesto_estado(ens.doc, "Vista_Explotada_Ref")

    # Restaurar posición armada (explosion=0.0) antes de guardar para el ensamblaje general
    establecer_explosion(ens, 0.0)

    # 8. Plano TechDraw IRAM A3 embebido (Soldadura IRAM 4536 + Vista Explotada + BOM IRAM 4508)
    configurar_preferencias_techdraw_iram()
    rutas_tpl = asegurar_plantillas_iram(os.path.join(RAIZ, "_plantillas"))

    page = ens.doc.addObject("TechDraw::DrawPage", "Plano_Sub01_Cuerpo_Soldado")
    page.Label = "Plano_Sub01_Cuerpo_Soldado"
    page.ProjectionType = "First angle"
    tpl = ens.doc.addObject("TechDraw::DrawSVGTemplate", "Template_Sub01_Cuerpo_Soldado")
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
        "TITULO": "Sub. 01: Cuerpo Soldado (Operac. Soldadura)",
        "NUM_PLANO": "HC-SUB-01",
        "ESCALA": "1:15 (1:20)",
        "HOJA": "1/7",
        "FECHA": "17/12/2026",
        "MATERIAL": "Acero F-24 (Soldado IRAM 4536)",
        "TOL_GRAL": "ISO 2768-cK",
        "MASA": f"{masa_kg:.1f} kg".replace(".", ","),
        "AUTOR": "Dib.: F. Gutiérrez",
        "APROBADO": "Rev.: Marimo",
    }

    resetear_colisiones_pagina(page.Name)
    sc_al = 1.0 / 15.0  # 2250 mm -> 150 mm

    v_frente = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub01_Frente")
    page.addView(v_frente)
    v_frente.Source = [ref_arm]
    v_frente.Direction = App.Vector(0, -1, 0)
    v_frente.XDirection = App.Vector(1, 0, 0)
    v_frente.ScaleType = "Custom"
    v_frente.Scale = sc_al
    v_frente.X = 95.0
    v_frente.Y = 162.0
    v_frente.Caption = ""
    estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

    t_fr = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub01_Frente")
    page.addView(t_fr)
    t_fr.Text = ["CONJUNTO SOLDADO (1:15)"]
    t_fr.Font = "osifont"
    t_fr.TextSize = 3.6
    t_fr.X = 95.0
    t_fr.Y = 258.0

    v_exp = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub01_Explotada")
    page.addView(v_exp)
    v_exp.Source = [ref_exp]
    v_exp.Direction = App.Vector(1, -1.1, 0.55)
    v_exp.XDirection = App.Vector(1, 0.9, 0)
    v_exp.ScaleType = "Custom"
    v_exp.Scale = 0.05  # 1:20
    v_exp.X = 328.0
    v_exp.Y = 198.0
    v_exp.Caption = ""
    estilizar_vista_iram(v_exp, mostrar_ocultas=False, mostrar_centros=False)

    t_exp = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub01_Explotada")
    page.addView(t_exp)
    t_exp.Text = ["VISTA EXPLOTADA (1:20 — explosion=1)"]
    t_exp.Font = "osifont"
    t_exp.TextSize = 3.5
    t_exp.X = 328.0
    t_exp.Y = 272.0

    crear_cuadro_cotas_editable_iram(
        ens.doc,
        page,
        "VP_Sub01_Cuadro_Cotas",
        [
            ("Ítem 1 (×1)", "Cuerpo_Cubilote_01 — Virola Ø454,4 × H=2250 mm (Acero F-24 e=3,2)"),
            ("Ítem 2 (×1)", f"Brida_Virola_12 — SOLDAR slip-on Z={l_cub:.0f} (filete z={z_sold:.0f} + sello enrasado)"),
            ("Ítem 3 (×1)", "Canal_Colada_07 — SOLDAR en boca colada -Y (filete continuo z=4 mm)"),
            ("Ítem 4 (×1)", "Canal_Escoriadero_08 — SOLDAR en escoriadero +X (filete continuo z=4 mm)"),
            ("Ítem 5 (×2)", "Guia_Puerta_Carga_11 — SOLDAR flancos boca de carga +Y (filete z=4 40-100)"),
        ],
        notas_taller=[
            "OPERACIÓN DE SOLDADURA (IRAM 4536 / ISO 2553): SMAW AWS E7018 o GMAW ER70S-6. Soldar Brida_Virola_12 en secuencia diametral alternada y verificar planitud cara Z=l_cubilote.",
            "Vista explotada viva disponible en 3D cambiando Parametros_Generales.explosion = 1,0.",
        ],
        y_base_min=64.5,
        titulo="LISTA DE COMPONENTES Y OPERACIONES DE SOLDADURA (SUB. 01)",
    )

    ens.doc.recompute()
    _esperar_hlr_vista(ens.doc, v_frente, 15.0)
    _esperar_hlr_vista(ens.doc, v_exp, 15.0)

    agregar_ejes_simetria_iram(v_frente, es_revolucion=True, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)

    bb = ref_arm.Shape.BoundBox
    xc_f = 0.5 * (bb.XMin + bb.XMax)
    zc_f = 0.5 * (bb.ZMin + bb.ZMax)

    # Símbolos normativos IRAM 4536 sobre las 4 familias de uniones soldadas del subensamblaje
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_frente, "Sub01_Brida_Sup",
        pt_ancla_2d=(r_vir - xc_f, (l_cub - e_br) - zc_f),
        dx_codo_mm=20.0, dy_codo_mm=-6.0, largo_ref_mm=24.0,
        lado_flecha={"tipo": "fillet", "izq": f"z{z_sold:.0f}"},
        lado_opuesto={"tipo": "bead", "izq": "sello"},
        perimetral=True,
        cola_txt="IRAM 4536 / E7018 (Brida_12)",
    )
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_frente, "Sub01_Guias_Carga",
        pt_ancla_2d=(gx_rel - xc_f, (a_carga + 180.0) - zc_f),
        dx_codo_mm=28.0, dy_codo_mm=-14.0, largo_ref_mm=22.0,
        lado_flecha={"tipo": "fillet", "izq": "z4", "der": "40-100"},
        perimetral=False,
        cola_txt="E7018 (2× Guías_11)",
    )
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_frente, "Sub01_Escoriadero",
        pt_ancla_2d=(r_vir - xc_f, (m_param(pm, "a_escoriadero") + 22.0) - zc_f),
        dx_codo_mm=28.0, dy_codo_mm=14.0, largo_ref_mm=22.0,
        lado_flecha={"tipo": "fillet", "izq": "z4"},
        perimetral=True,
        cola_txt="E7018 (Canal_08)",
    )
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_frente, "Sub01_Colada",
        pt_ancla_2d=(0.0 - xc_f, 40.0 - zc_f),
        dx_codo_mm=34.0, dy_codo_mm=-12.0, largo_ref_mm=22.0,
        lado_flecha={"tipo": "fillet", "izq": "z4"},
        perimetral=True,
        cola_txt="E7018 (Canal_07)",
    )

    # Cotas generales del subensamblaje soldado (altura total exacta a cara superior de brida Z=2250)
    acotar_distancia_coords_iram(
        ens.doc, page, v_frente, "Cota_Sub01_Htot",
        (-r_vir - xc_f, -zc_f), (-d_ext_br / 2.0 - xc_f, l_cub - zc_f),
        tipo="DistanceY", offset_x=-22.0, offset_y=0.0,
        prefijo_txt="", fmt="%.0f", tol_busqueda=6.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    acotar_distancia_coords_iram(
        ens.doc, page, v_frente, "Cota_Sub01_DextBrida",
        (-d_ext_br / 2.0 - xc_f, l_cub - zc_f), (d_ext_br / 2.0 - xc_f, l_cub - zc_f),
        tipo="DistanceX", offset_x=0.0, offset_y=12.0,
        prefijo_txt="⌀", fmt="%.1f", tol_busqueda=8.0, permitir_cosmetico=True, despejar_colisiones=True,
    )

    # Globos IRAM 4508 de despiece sobre vista frente
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub01_1",
        (-r_vir - xc_f, 1100.0 - zc_f), (-14.0, 12.0), "1", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub01_2",
        (-d_ext_br / 2.0 - xc_f, (l_cub - 0.5 * e_br) - zc_f), (-14.0, 14.0), "2", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub01_3",
        (-25.0 - xc_f, 25.0 - zc_f), (-32.0, -8.0), "3", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub01_4",
        (r_vir + 90.0 - xc_f, m_param(pm, "a_escoriadero") - zc_f), (16.0, -8.0), "4", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_frente, "Globo_Sub01_5",
        (-gx_rel - xc_f, (a_carga + 260.0) - zc_f), (-20.0, 10.0), "5", simbolo="Circular", text_size=3.2,
    )

    ens.doc.recompute()
    time.sleep(1.5)
    for o in ens.doc.Objects:
        if o.isDerivedFrom("TechDraw::DrawViewDimension"):
            o.touch()
    ens.resolver_y_guardar()
    print(f"Subensamblaje 01 generado con éxito (explotada + plano IRAM 4536): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_cuerpo_01"):
    main()
