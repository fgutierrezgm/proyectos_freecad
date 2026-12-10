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
import json
import os
import sys
import FreeCAD as App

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

    # 2. CAMPANA SUPERIOR: Campana_Chimenea_02
    lnk_campana = ens.asegurar_link(p("Campana_Chimenea_02.FCStd"), "Campana_Chimenea_02")
    ens.asegurar_junta(
        "Joint_Campana_Superior", "Fixed",
        lnk_cuerpo, "LCS_Brida_Superior",
        lnk_campana, "LCS_Base_Inferior",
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

    ens.declarar_interfaces(
        pares_rosca_ajuste=[],
        interferencias_plano=interferencias_plano,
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
