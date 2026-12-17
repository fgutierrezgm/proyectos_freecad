#!/usr/bin/env python3
"""
Ensamblaje completo modular del Horno de Cubilote Didáctico (100% SSOT Marimo -> FreeCAD).
CERO cálculos geométricos o trigonométricos en este script: todas las cotas de montaje
(`xy_pata_diag`, `x_eje_bisagra_fondo`, `y_montaje_bisagra_fondo`, `r_vastago_bisagra`,
`dy_arandela_1..4`, `dy_tapa_carga`, `e_tope`, `l_boca_carga`, `ang_borde_boca_carga`,
`gx_guia_carga`, `gy_guia_carga`) se calculan en `calculos/01_demo_integral_cubilote.py`
y se leen directamente desde `calculos/parametros_calculados.json`.

Ejecutar:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_ensamblaje_cubilote.py
"""
import glob
import json
import os
import sys
import FreeCAD as App
import Part

# Compatibilidad FreeCAD Snap 27.1+ (expone freecad.deprecation requerido por Draft al abrir 01 y 09)
try:
    _snap_usr = os.path.dirname(os.path.dirname(App.getResourceDir()))
    for _dp in glob.glob(os.path.join(_snap_usr, "local", "lib", "python*", "dist-packages")):
        if _dp not in sys.path:
            sys.path.insert(0, _dp)
    import freecad as _fc_pkg
    for _d in glob.glob(os.path.join(_snap_usr, "local", "lib", "python*", "dist-packages", "freecad")):
        if _d not in getattr(_fc_pkg, "__path__", []):
            _fc_pkg.__path__.append(_d)
except Exception:
    pass

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get(
            "__file__",
            "proyectos/horno_cubilote/ensamblajes/generar_ensamblaje_cubilote.py",
        )
    )
)
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "_herramientas"))
from fc_helpers import EnsamblajeNativo

DIR_PROYECTO = os.path.abspath(os.path.join(AQUI, ".."))
DIR_PIEZAS = os.path.join(DIR_PROYECTO, "piezas")
RUTA_JSON_MARIMO = os.path.join(DIR_PROYECTO, "calculos", "parametros_calculados.json")
RUTA_SALIDA = os.path.join(DIR_PROYECTO, "ensamblajes", "Ensamblaje_Horno_Cubilote.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def _cargar_marimo():
    with open(RUTA_JSON_MARIMO, "r", encoding="utf-8") as f:
        return json.load(f).get("parametros", {})


def _m(params, alias):
    return float(params[alias]["valor_adoptado"])


def main():
    pm = _cargar_marimo()

    ens = EnsamblajeNativo(
        "Ensamblaje_Horno_Cubilote",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Planos (calderería — 100% SSOT Marimo)",
        incremental=False,
    )

    # 1. BASE FIJA: Cuerpo_Cubilote_01
    lnk_cuerpo = ens.asegurar_link(p("Cuerpo_Cubilote_01.FCStd"), "Cuerpo_Cubilote_01")
    ens.asegurar_grounded(lnk_cuerpo, "Grounded_Cuerpo_Cubilote")

    # 2. CAMPANA SUPERIOR (CON POLLERA INFERIOR Y CUELLO SUPERIOR): Campana_Chimenea_02
    lnk_campana = ens.asegurar_link(p("Campana_Chimenea_02.FCStd"), "Campana_Chimenea_02")
    ens.asegurar_junta(
        "Joint_Campana_Superior", "Fixed",
        lnk_cuerpo, "LCS_Brida_Superior",
        lnk_campana, "LCS_Base_Inferior",
    )

    # 2B. BRIDAS PLANAS DESLIZANTES (SLIP-ON) SOLDADAS PERIMETRALMENTE (IRAM 4536 / ISO 2553)
    rot_x_180 = App.Rotation(App.Vector(1, 0, 0), 180.0)
    rot_x_p90 = App.Rotation(App.Vector(1, 0, 0), 90.0)

    # 2B.1 Brida superior SOLDADA a Cuerpo_Cubilote_01 (cara junta enrasada en Z = l_cubilote)
    lnk_brida_cuerpo = ens.asegurar_link(p("Brida_Virola_12.FCStd"), "Brida_Virola_12_Soldada_Cuerpo")
    lnk_brida_cuerpo.Label = "Brida_Virola_12 (Soldada a Cuerpo_01)"
    ens.asegurar_junta(
        "Joint_Soldadura_Brida_Cuerpo", "Fixed",
        lnk_cuerpo, "LCS_Brida_Superior",
        lnk_brida_cuerpo, "LCS_Cara_Junta",
        off1=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_x_180),
    )

    # 2B.2 Contra-brida inferior SOLDADA a pollera de Campana_Chimenea_02 (cara a cara con Brida_Cuerpo, 12× M10 coaxiales)
    lnk_brida_campana = ens.asegurar_link(p("Brida_Virola_12.FCStd"), "Brida_Virola_12_Soldada_Campana")
    lnk_brida_campana.Label = "Brida_Virola_12 (Soldada a Campana_02)"
    ens.asegurar_junta(
        "Joint_Soldadura_Brida_Campana", "Fixed",
        lnk_campana, "LCS_Base_Inferior",
        lnk_brida_campana, "LCS_Cara_Junta",
    )

    # 2B.3 Brida superior de chimenea SOLDADA al cuello superior de Campana_Chimenea_02 (8× M8)
    lnk_brida_chim = ens.asegurar_link(p("Brida_Chimenea_13.FCStd"), "Brida_Chimenea_13_Soldada_Campana")
    lnk_brida_chim.Label = "Brida_Chimenea_13 (Soldada a Cuello Campana_02)"
    ens.asegurar_junta(
        "Joint_Soldadura_Brida_Chimenea", "Fixed",
        lnk_campana, "LCS_Salida_Chimenea",
        lnk_brida_chim, "LCS_Cara_Junta",
        off1=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_x_180),
    )

    # 3. ARO DE FONDO (BAJO LA VIROLA): Aro_Fondo_04
    lnk_aro = ens.asegurar_link(p("Aro_Fondo_04.FCStd"), "Aro_Fondo_04")
    ens.asegurar_junta(
        "Joint_Aro_Fondo", "Fixed",
        lnk_cuerpo, "LCS_Asiento_Aro_Fondo",
        lnk_aro, "LCS_Cara_Superior",
    )

    # 4. 4 PATAS DE SOPORTE INCLINADAS A 45°/135°/225°/315° (coordenadas precalculadas en Marimo)
    xy_p = _m(pm, "xy_pata_diag")
    patas_spec = [
        (1,  xy_p, -xy_p,  45.0),
        (2,  xy_p,  xy_p, 135.0),
        (3, -xy_p,  xy_p, 225.0),
        (4, -xy_p, -xy_p, 315.0),
    ]
    for idx, px, py, ang_deg in patas_spec:
        lnk_pata = ens.asegurar_link(p("Pata_Soporte_03.FCStd"), f"Pata_Soporte_03_{idx}")
        ens.asegurar_junta(
            f"Joint_Pata_{idx}", "Fixed",
            lnk_aro, "LCS_Cara_Inferior",
            lnk_pata, "LCS_Asiento_Superior",
            off1=App.Placement(App.Vector(px, py, 0.0), App.Rotation(App.Vector(0, 0, 1), ang_deg)),
        )

    # 5. BISAGRAS COMERCIALES ARTICULADAS (75×75×3 mm) Y DOS PUERTAS RECTANGULARES DE FONDO
    lnk_puerta_der = ens.asegurar_link(p("Puerta_Fondo_05.FCStd"), "Puerta_Fondo_05_Der")
    lnk_puerta_izq = ens.asegurar_link(p("Puerta_Fondo_05.FCStd"), "Puerta_Fondo_05_Izq")

    x_bis = _m(pm, "x_eje_bisagra_fondo")
    y_bis = _m(pm, "y_montaje_bisagra_fondo")
    r_nudo = _m(pm, "r_vastago_bisagra")
    dy_ar = [_m(pm, f"dy_arandela_{k}") for k in range(1, 5)]

    rot_eje_y = App.Rotation(App.Vector(1, 0, 0), -90.0)
    rot_z_180 = App.Rotation(App.Vector(0, 0, 1), 180.0)
    lim_puerta = {
        "EnableAngleMin": True,
        "AngleMin": -90.0,
        "EnableAngleMax": True,
        "AngleMax": 0.0,
    }

    ens.asegurar_junta(
        "Joint_Puerta_Fondo_Der", "Revolute",
        lnk_aro, "LCS_Cara_Inferior",
        lnk_puerta_der, "LCS_Borde_Bisagra",
        off1=App.Placement(App.Vector(x_bis, 0.0, -r_nudo), rot_eje_y),
        off2=App.Placement(App.Vector(0.0, 0.0, -r_nudo), rot_eje_y),
        propiedades_extra=lim_puerta,
    )

    ens.asegurar_junta(
        "Joint_Puerta_Fondo_Izq", "Revolute",
        lnk_aro, "LCS_Cara_Inferior",
        lnk_puerta_izq, "LCS_Borde_Bisagra",
        off1=App.Placement(App.Vector(-x_bis, 0.0, -r_nudo), rot_z_180.multiply(rot_eje_y)),
        off2=App.Placement(App.Vector(0.0, 0.0, -r_nudo), rot_eje_y),
        propiedades_extra=lim_puerta,
    )

    bisagras_spec = [
        ("Der_1",  x_bis,  y_bis,   0.0, lnk_puerta_der,  y_bis),
        ("Der_2",  x_bis, -y_bis,   0.0, lnk_puerta_der, -y_bis),
        ("Izq_1", -x_bis,  y_bis, 180.0, lnk_puerta_izq, -y_bis),
        ("Izq_2", -x_bis, -y_bis, 180.0, lnk_puerta_izq,  y_bis),
    ]
    for tag, bx, by, bang, lnk_puerta, by_local in bisagras_spec:
        lnk_fija = ens.asegurar_link(p("Bisagra_06A_Hoja_Fija.FCStd"), f"Bisagra_06A_{tag}")
        ens.asegurar_junta(
            f"Joint_Bisagra_Fija_{tag}", "Fixed",
            lnk_aro, "LCS_Cara_Inferior",
            lnk_fija, "LCS_Cara_Montaje",
            off1=App.Placement(App.Vector(bx, by, 0.0), App.Rotation(App.Vector(0, 0, 1), bang)),
        )
        lnk_perno = ens.asegurar_link(p("Bisagra_06C_Perno.FCStd"), f"Bisagra_06C_{tag}")
        ens.asegurar_junta(
            f"Joint_Bisagra_Perno_{tag}", "Fixed",
            lnk_fija, "LCS_Eje_Giro",
            lnk_perno, "LCS_Eje_Giro",
        )
        for k, dy_w in enumerate(dy_ar, 1):
            lnk_ar = ens.asegurar_link(p("Bisagra_06D_Arandela_Bronce.FCStd"), f"Bisagra_06D_{tag}_{k}")
            ens.asegurar_junta(
                f"Joint_Bisagra_Arandela_{tag}_{k}", "Fixed",
                lnk_fija, "LCS_Eje_Giro",
                lnk_ar, "LCS_Centro",
                off1=App.Placement(App.Vector(0.0, dy_w, 0.0), App.Rotation()),
            )
        lnk_movil = ens.asegurar_link(p("Bisagra_06B_Hoja_Movil.FCStd"), f"Bisagra_06B_{tag}")
        ens.asegurar_junta(
            f"Joint_Bisagra_Movil_{tag}", "Fixed",
            lnk_puerta, "LCS_Borde_Bisagra",
            lnk_movil, "LCS_Cara_Montaje",
            off1=App.Placement(App.Vector(0.0, by_local, 0.0), App.Rotation()),
        )

    # 6. CANAL DE COLADA (-Y): Canal_Colada_07
    lnk_colada = ens.asegurar_link(p("Canal_Colada_07.FCStd"), "Canal_Colada_07")
    ens.asegurar_junta(
        "Joint_Canal_Colada", "Fixed",
        lnk_cuerpo, "LCS_Boca_Colada",
        lnk_colada, "LCS_Acople_Virola",
    )

    # 7. CANAL DE ESCORIADERO (+X): Canal_Escoriadero_08
    lnk_escoria = ens.asegurar_link(p("Canal_Escoriadero_08.FCStd"), "Canal_Escoriadero_08")
    ens.asegurar_junta(
        "Joint_Canal_Escoriadero", "Fixed",
        lnk_cuerpo, "LCS_Escoriadero",
        lnk_escoria, "LCS_Acople_Virola",
    )

    # 8. CAJA DE VIENTO TOROIDAL, ENTRADA TANGENCIAL Y TOBERAS: Caja_Viento_Toberas_09
    lnk_caja = ens.asegurar_link(p("Caja_Viento_Toberas_09.FCStd"), "Caja_Viento_Toberas_09")
    ens.asegurar_junta(
        "Joint_Caja_Viento", "Fixed",
        lnk_cuerpo, "LCS_Corona_Toberas",
        lnk_caja, "LCS_Centro_Toberas",
    )

    # 8B. BRIDA ENTRADA TANGENCIAL DE AIRE SOLDADA a Caja_Viento_Toberas_09 (8× M8, para soplador / precalentador)
    lnk_brida_aire = ens.asegurar_link(p("Brida_Entrada_Aire_14.FCStd"), "Brida_Entrada_Aire_14_Soldada_CajaViento")
    lnk_brida_aire.Label = "Brida_Entrada_Aire_14 (Soldada a Caja_Viento_09)"
    ens.asegurar_junta(
        "Joint_Soldadura_Brida_Aire", "Fixed",
        lnk_caja, "LCS_Entrada_Aire",
        lnk_brida_aire, "LCS_Cara_Junta",
        off1=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_x_p90),
    )

    # 9. TAPA DE BOCA DE CARGA (+Y) Y GUÍAS VERTICALES (todas las coords precalculadas en Marimo)
    lnk_tapa = ens.asegurar_link(p("Tapa_Boca_Carga_10.FCStd"), "Tapa_Boca_Carga_10")
    lnk_guia_izq = ens.asegurar_link(p("Guia_Puerta_Carga_11.FCStd"), "Guia_Puerta_Carga_11_Izq")
    lnk_guia_der = ens.asegurar_link(p("Guia_Puerta_Carga_11.FCStd"), "Guia_Puerta_Carga_11_Der")

    dy_tapa = _m(pm, "dy_tapa_carga")
    dz_tope = _m(pm, "e_tope")
    l_bc = _m(pm, "l_boca_carga")
    ang_borde = _m(pm, "ang_borde_boca_carga")
    gx_rel = _m(pm, "gx_guia_carga")
    gy_rel = _m(pm, "gy_guia_carga")

    ens.asegurar_junta(
        "Joint_Tapa_Boca_Carga", "Slider",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_tapa, "LCS_Acople_Boca_Carga",
        off1=App.Placement(App.Vector(0.0, dy_tapa, dz_tope), App.Rotation()),
        min_len=0.0,
        max_len=l_bc,
    )

    ens.asegurar_junta(
        "Joint_Guia_Carga_Izq", "Fixed",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_guia_izq, "LCS_Centro_Canal",
        off1=App.Placement(
            App.Vector(-gx_rel, gy_rel, dz_tope),
            App.Rotation(App.Vector(0, 0, 1), ang_borde),
        ),
    )

    ens.asegurar_junta(
        "Joint_Guia_Carga_Der", "Fixed",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_guia_der, "LCS_Centro_Canal",
        off1=App.Placement(
            App.Vector(gx_rel, gy_rel, dz_tope),
            App.Rotation(App.Vector(0, 0, 1), 180.0 - ang_borde),
        ),
    )

    # 10. INDICACIÓN 3D EXPLÍCITA DE CORDONES DE SOLDADURA PERIMETRALES EN BRIDAS (IRAM 4536 / E7018)
    def _crear_cordon_filete_3d(doc_e, grupo, nombre, etiqueta, r_tubo, z_base, cateto_z, dir_z=1.0, plc=None):
        p0 = App.Vector(r_tubo, 0.0, z_base)
        p1 = App.Vector(r_tubo + cateto_z, 0.0, z_base)
        p2 = App.Vector(r_tubo, 0.0, z_base + dir_z * cateto_z)
        wire = Part.makePolygon([p0, p1, p2, p0])
        cara = Part.Face(wire)
        sol_w = cara.revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)
        obj_w = doc_e.addObject("Part::Feature", nombre)
        obj_w.Label = etiqueta
        obj_w.Shape = sol_w
        if plc is not None:
            obj_w.Placement = plc
        if getattr(obj_w, "ViewObject", None) is not None:
            obj_w.ViewObject.ShapeColor = (0.88, 0.56, 0.16)
            obj_w.ViewObject.Transparency = 0
        grupo.addObject(obj_w)
        return obj_w

    grp_sold = ens.doc.addObject("App::DocumentObjectGroup", "Cordones_Soldadura_Bridas")
    grp_sold.Label = "Cordones_Soldadura_Bridas (IRAM 4536)"
    ens.asm.addObject(grp_sold)

    r_vir = _m(pm, "d_ext_virola") / 2.0
    l_cub = _m(pm, "l_cubilote")
    e_br_vir = _m(pm, "e_brida_virola")
    z_sold_p = _m(pm, "cateto_soldadura_brida")
    z_sold_s = _m(pm, "cateto_soldadura_brida_sec")
    h_tot_camp = _m(pm, "h_total_campana")
    r_cuello = _m(pm, "d_chimenea") / 2.0 + _m(pm, "e_campana")
    e_br_chim = _m(pm, "e_brida_chimenea")
    r_cond = _m(pm, "d_conducto_aire") / 2.0 + _m(pm, "e_caja_viento")
    e_br_aire = _m(pm, "e_brida_aire")
    r1_cv = _m(pm, "r1_toro_caja_viento")
    l_boca_aire = _m(pm, "l_boca_aire")
    h_crisol = _m(pm, "h_crisol")

    _crear_cordon_filete_3d(
        ens.doc, grp_sold,
        "Cordon_Soldadura_Brida_Cuerpo",
        f"Soldadura Perimetral Brida_Cuerpo (Filete z={z_sold_p:.0f} mm IRAM 4536)",
        r_vir, l_cub - e_br_vir, z_sold_p, dir_z=-1.0,
    )
    _crear_cordon_filete_3d(
        ens.doc, grp_sold,
        "Cordon_Soldadura_Brida_Campana",
        f"Soldadura Perimetral Brida_Campana (Filete z={z_sold_p:.0f} mm IRAM 4536)",
        r_vir, l_cub + e_br_vir, z_sold_p, dir_z=+1.0,
    )
    _crear_cordon_filete_3d(
        ens.doc, grp_sold,
        "Cordon_Soldadura_Brida_Chimenea",
        f"Soldadura Perimetral Brida_Chimenea (Filete z={z_sold_s:.0f} mm IRAM 4536)",
        r_cuello, l_cub + h_tot_camp - e_br_chim, z_sold_s, dir_z=-1.0,
    )
    _crear_cordon_filete_3d(
        ens.doc, grp_sold,
        "Cordon_Soldadura_Brida_Aire",
        f"Soldadura Perimetral Brida_Aire (Filete z={z_sold_s:.0f} mm IRAM 4536)",
        r_cond, e_br_aire, z_sold_s, dir_z=+1.0,
        plc=App.Placement(App.Vector(-r1_cv, l_boca_aire, h_crisol), rot_x_p90),
    )

    # Metadatos estructurados de uniones soldadas en el ensamblaje (trazables para BOM / planos de conjunto)
    uniones_soldadas = [
        {
            "brida": "Brida_Virola_12_Soldada_Cuerpo",
            "pieza_base": "Cuerpo_Cubilote_01",
            "tipo": "Filete perimetral continuo + sello frontal enrasado (slip-on)",
            "cateto_z_mm": z_sold_p,
            "norma": "IRAM 4536 / ISO 2553 — SMAW E7018 o GMAW ER70S-6",
        },
        {
            "brida": "Brida_Virola_12_Soldada_Campana",
            "pieza_base": "Campana_Chimenea_02",
            "tipo": "Filete perimetral continuo + sello frontal enrasado (slip-on)",
            "cateto_z_mm": z_sold_p,
            "norma": "IRAM 4536 / ISO 2553 — SMAW E7018 o GMAW ER70S-6",
        },
        {
            "brida": "Brida_Chimenea_13_Soldada_Campana",
            "pieza_base": "Campana_Chimenea_02",
            "tipo": "Filete perimetral continuo + sello frontal enrasado (slip-on)",
            "cateto_z_mm": z_sold_s,
            "norma": "IRAM 4536 / ISO 2553 — SMAW E7018 o GMAW ER70S-6",
        },
        {
            "brida": "Brida_Entrada_Aire_14_Soldada_CajaViento",
            "pieza_base": "Caja_Viento_Toberas_09",
            "tipo": "Filete perimetral continuo + sello frontal enrasado (slip-on)",
            "cateto_z_mm": z_sold_s,
            "norma": "IRAM 4536 / ISO 2553 — SMAW E7018 o GMAW ER70S-6",
        },
    ]
    if not hasattr(ens.asm, "Uniones_Soldadas_IRAM4536"):
        ens.asm.addProperty(
            "App::PropertyString",
            "Uniones_Soldadas_IRAM4536",
            "Fabricacion",
            "Especificación JSON de bridas soldadas perimetralmente según IRAM 4536 / ISO 2553",
        )
    ens.asm.Uniones_Soldadas_IRAM4536 = json.dumps(uniones_soldadas, ensure_ascii=False)

    # INTERFACES CONOCIDAS DE ENCUENTRO SOLDADO (boca de pescado pendiente)
    interferencias_plano = [
        {
            "par": ["Cuerpo_Cubilote_01", "Caja_Viento_Toberas_09"],
            "motivo": "Encuentro soldado de caños de tobera Sch 40 sobre virola cilíndrica (pendiente boca de pescado)",
        },
        {
            "par": ["Cuerpo_Cubilote_01", "Canal_Colada_07"],
            "motivo": "Encuentro soldado de piquera inclinada 10° sobre virola cilíndrica (pendiente boca de pescado)",
        },
        {
            "par": ["Cuerpo_Cubilote_01", "Canal_Escoriadero_08"],
            "motivo": "Encuentro soldado de escoriadero inclinado 10° sobre virola cilíndrica (pendiente boca de pescado)",
        },
    ]

    coaxiales = [
        {
            "ref1": "Brida_Virola_12_Soldada_Cuerpo:Taladro_Bulon_*",
            "ref2": "Brida_Virola_12_Soldada_Campana:Taladro_Bulon_*",
            "descripcion": "Taladros pasantes M10 Brida_Virola_12 (Cuerpo_01 <-> Campana_02)",
            "tol_mm": 0.05,
        },
    ]

    ens.declarar_interfaces(
        pares_rosca_ajuste=[],
        interferencias_plano=interferencias_plano,
        extras={"coaxiales": coaxiales},
    )
    for o in ens.doc.Objects:
        if o.TypeId == "Assembly::JointGroup" or hasattr(o, "JointType") or o.Name.startswith(("Joint_", "Grounded_")):
            o.Visibility = False
            if getattr(o, "ViewObject", None) is not None:
                o.ViewObject.Visibility = False

    ens.resolver_y_guardar(transp_insp_map={"Cuerpo_Cubilote_01": 55})
    print(f"Ensamblaje generado con éxito (100% SSOT Marimo): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_ensamblaje_cubilote"):
    main()
