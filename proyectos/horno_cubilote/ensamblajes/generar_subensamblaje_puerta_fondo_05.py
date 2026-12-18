#!/usr/bin/env python3
"""
Subensamblaje 05 — Puerta de Fondo Soldada (Puerta_Fondo_05 + 2× Bisagra_06B_Hoja_Movil).
Se instancia ×2 (Derecha e Izquierda) en `Ensamblaje_Horno_Cubilote.FCStd` con junta Revolute (-90°..0°).
100 % SSOT Marimo -> FreeCAD, con:
  - Vista explotada viva controlada por `Parametros_Generales.explosion` (0.0 armado <-> 1.0 explotado)
  - Conector público `LCS_Borde_Bisagra` para articulación Revolute en el ensamblaje general
  - Plano TechDraw IRAM A3 embebido (`Plano_Sub05_Puerta_Fondo`) con simbología IRAM 4536,
    vista explotada isométrica, globos IRAM 4508 y cuadro BOM/soldadura.

Ejecución:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_puerta_fondo_05.py
"""
import os
import sys
import time
import FreeCAD as App

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get("__file__", "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_puerta_fondo_05.py")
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
RUTA_SALIDA = os.path.join(AQUI, "Subensamblaje_Puerta_Fondo_05.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def main():
    pm = cargar_marimo(RUTA_JSON)

    ens = EnsamblajeNativo(
        "Subensamblaje_Puerta_Fondo_05",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Calderería Soldada (100 % SSOT Marimo)",
        incremental=False,
    )

    x_bis = m_param(pm, "x_eje_bisagra_fondo")
    y_bis = m_param(pm, "y_montaje_bisagra_fondo")
    e_tapa = m_param(pm, "e_tapa_fondo")
    largo_y = 2.0 * x_bis  # abertura cuadrada 200x200 -> 2 * x_eje_bisagra_fondo

    # 1. BASE FIJA: Puerta_Fondo_05
    lnk_puerta = ens.asegurar_link(p("Puerta_Fondo_05.FCStd"), "Puerta_Fondo_05")
    ens.asegurar_grounded(lnk_puerta, "Grounded_Puerta_Fondo")

    # 2. DOS HOJAS MÓVILES DE BISAGRA (06B) SOLDADAS AL BORDE BISAGRA
    for idx, y_pos in ((1, y_bis), (2, -y_bis)):
        lnk_mov = ens.asegurar_link(p("Bisagra_06B_Hoja_Movil.FCStd"), f"Bisagra_06B_Movil_{idx}")
        jt = ens.asegurar_junta(
            f"Joint_Soldadura_Bisagra_Movil_{idx}", "Fixed",
            lnk_puerta, "LCS_Borde_Bisagra",
            lnk_mov, "LCS_Cara_Montaje",
            off1=App.Placement(App.Vector(0.0, y_pos, 0.0), App.Rotation()),
        )
        jt.setExpression("Offset1.Base.x", "<<Parametros_Generales>>.explosion * 45 mm")
        jt.setExpression("Offset1.Base.z", "-<<Parametros_Generales>>.explosion * 25 mm")

    # 3. CONECTORES LCS PÚBLICOS
    ens.agregar_lcs("LCS_Origen", 0.0, 0.0, 0.0)
    ens.agregar_lcs("LCS_Borde_Bisagra", x_bis, 0.0, 0.0)

    registrar_uniones_soldadas(ens.asm, [
        {
            "union": "2× Bisagra_06B_Hoja_Movil -> Puerta_Fondo_05 (cara inferior, borde bisagra)",
            "tipo": "Filete en 3 lados de la planchuela móvil alineando coaxialmente ambos nudillos",
            "cateto_z_mm": 3.0,
            "norma": "IRAM 4536 / ISO 2553 — SMAW AWS E7018",
        },
    ])

    ens.declarar_interfaces(pares_rosca_ajuste=[], interferencias_plano=[])

    # 4. Captura armada + explotada
    establecer_explosion(ens, 0.0)
    ref_arm = capturar_compuesto_estado(ens.doc, "Vista_Armada_Ref")

    establecer_explosion(ens, 1.0)
    ref_exp = capturar_compuesto_estado(ens.doc, "Vista_Explotada_Ref")

    establecer_explosion(ens, 0.0)

    # 5. Plano TechDraw IRAM A3 embebido
    configurar_preferencias_techdraw_iram()
    rutas_tpl = asegurar_plantillas_iram(os.path.join(RAIZ, "_plantillas"))

    page = ens.doc.addObject("TechDraw::DrawPage", "Plano_Sub05_Puerta_Fondo")
    page.Label = "Plano_Sub05_Puerta_Fondo"
    page.ProjectionType = "First angle"
    tpl = ens.doc.addObject("TechDraw::DrawSVGTemplate", "Template_Sub05_Puerta_Fondo")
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
        "TITULO": "Sub. 05: Puerta Fondo Soldada (×2 Izq/Der)",
        "NUM_PLANO": "HC-SUB-05",
        "ESCALA": "1:2 (1:2,5)",
        "HOJA": "4/7",
        "FECHA": "17/12/2026",
        "MATERIAL": "Acero F-24 (Soldado IRAM 4536)",
        "TOL_GRAL": "ISO 2768-mK",
        "MASA": f"{masa_kg:.2f} kg".replace(".", ","),
        "AUTOR": "Dib.: F. Gutiérrez",
        "APROBADO": "Rev.: Marimo",
    }

    resetear_colisiones_pagina(page.Name)
    sc_v = 0.50  # 1:2 (200 mm -> 100 mm)

    v_inf = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub05_Inferior")
    page.addView(v_inf)
    v_inf.Source = [ref_arm]
    v_inf.Direction = App.Vector(0, 0, -1)
    v_inf.XDirection = App.Vector(1, 0, 0)
    v_inf.ScaleType = "Custom"
    v_inf.Scale = sc_v
    v_inf.X = 112.0
    v_inf.Y = 180.0
    v_inf.Caption = ""
    estilizar_vista_iram(v_inf, mostrar_ocultas=False, mostrar_centros=False)

    t_inf = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub05_Inferior")
    page.addView(t_inf)
    t_inf.Text = ["VISTA INFERIOR SOLDADA (1:2)"]
    t_inf.Font = "osifont"
    t_inf.TextSize = 3.6
    t_inf.X = 112.0
    t_inf.Y = 258.0

    v_exp = ens.doc.addObject("TechDraw::DrawViewPart", "VP_Sub05_Explotada")
    page.addView(v_exp)
    v_exp.Source = [ref_exp]
    v_exp.Direction = App.Vector(1, -1.0, -0.65)
    v_exp.XDirection = App.Vector(1, 1, 0)
    v_exp.ScaleType = "Custom"
    v_exp.Scale = 0.40  # 1:2.5
    v_exp.X = 318.0
    v_exp.Y = 198.0
    v_exp.Caption = ""
    estilizar_vista_iram(v_exp, mostrar_ocultas=False, mostrar_centros=False)

    t_exp = ens.doc.addObject("TechDraw::DrawViewAnnotation", "Txt_Sub05_Explotada")
    page.addView(t_exp)
    t_exp.Text = ["VISTA EXPLOTADA (1:2,5 — explosion=1)"]
    t_exp.Font = "osifont"
    t_exp.TextSize = 3.5
    t_exp.X = 318.0
    t_exp.Y = 270.0

    crear_cuadro_cotas_editable_iram(
        ens.doc,
        page,
        "VP_Sub05_Cuadro_Cotas",
        [
            ("Ítem 1 (×1)", f"Puerta_Fondo_05 — Chapa Acero F-24 {x_bis:.0f}×{largo_y:.0f}×e={e_tapa:.0f} mm c/traba"),
            ("Ítem 2 (×2)", f"Bisagra_06B_Hoja_Movil — SOLDAR en borde bisagra Y=±{y_bis:.1f} mm (filete z=3)"),
        ],
        notas_taller=[
            "OPERACIÓN DE SOLDADURA (IRAM 4536 / ISO 2553): Soldar ambas hojas móviles 06B con perno testigo calzado para garantizar coaxialidad en giro Revolute (-90°..0°).",
            "Se fabrican ×2 subensamblajes idénticos (Puerta Derecha e Izquierda). Vista explotada viva: Parametros_Generales.explosion = 1,0.",
        ],
        y_base_min=64.5,
        titulo="LISTA DE COMPONENTES Y OPERACIONES DE SOLDADURA (SUB. 05)",
    )

    ens.doc.recompute()
    _esperar_hlr_vista(ens.doc, v_inf, 15.0)
    _esperar_hlr_vista(ens.doc, v_exp, 15.0)

    agregar_ejes_simetria_iram(v_inf, es_revolucion=False, dx_ext=4.0, dy_ext=4.0, eje_h=True, eje_v=False)

    bb = ref_arm.Shape.BoundBox
    xc_v = 0.5 * (bb.XMin + bb.XMax)
    yc_v = 0.5 * (bb.YMin + bb.YMax)
    # En Direction=(0,0,-1) con XDirection=(1,0,0), eje vertical de vista apunta a -Y global!

    # Símbolo IRAM 4536 sobre soldadura hoja móvil 06B
    agregar_simbolo_soldadura_iram(
        ens.doc, page, v_inf, "Sub05_Sold_Bisagra",
        pt_ancla_2d=(x_bis - 20.0 - xc_v, -y_bis + yc_v),
        dx_codo_mm=28.0, dy_codo_mm=-12.0, largo_ref_mm=22.0,
        lado_flecha={"tipo": "fillet", "izq": "z3"},
        perimetral=False,
        cola_txt="IRAM 4536 / E7018 (2× 06B)",
    )

    # Cotas principales
    acotar_distancia_coords_iram(
        ens.doc, page, v_inf, "Cota_Sub05_Largo",
        (0.0 - xc_v, -(largo_y / 2.0) + yc_v), (0.0 - xc_v, (largo_y / 2.0) + yc_v),
        tipo="DistanceY", offset_x=-22.0, offset_y=0.0,
        prefijo_txt="", fmt="%.0f", tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    acotar_distancia_coords_iram(
        ens.doc, page, v_inf, "Cota_Sub05_Ancho",
        (0.0 - xc_v, (largo_y / 2.0) + yc_v), (x_bis - xc_v, (largo_y / 2.0) + yc_v),
        tipo="DistanceX", offset_x=0.0, offset_y=14.0,
        prefijo_txt="", fmt="%.0f", tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
    )

    # Globos IRAM 4508
    agregar_llamada_lider_iram(
        ens.doc, page, v_inf, "Globo_Sub05_1",
        (25.0 - xc_v, 0.0 + yc_v), (-32.0, -14.0), "1", simbolo="Circular", text_size=3.2,
    )
    agregar_llamada_lider_iram(
        ens.doc, page, v_inf, "Globo_Sub05_2",
        (x_bis - 15.0 - xc_v, y_bis + yc_v), (22.0, 12.0), "2", simbolo="Circular", text_size=3.2,
    )

    ens.doc.recompute()
    time.sleep(1.5)
    for o in ens.doc.Objects:
        if o.isDerivedFrom("TechDraw::DrawViewDimension"):
            o.touch()
    ens.resolver_y_guardar()
    print(f"Subensamblaje 05 generado con éxito (explotada + plano IRAM 4536): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_puerta_fondo_05"):
    main()
