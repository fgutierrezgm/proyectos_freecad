#!/usr/bin/env python3
"""
Ensamblaje completo modular del Horno de Cubilote Didáctico (Prototipo Base).
Usa `Assembly::AssemblyObject` nativo (Solver Ondsel MbD) vinculando por `App::Link`
las 11 piezas paramétricas (18 instancias totales) mediante sus conectores `LCS_*`:
- Cuerpo_Cubilote_01 (×1, base fija)
- Campana_Chimenea_02 (×1)
- Pata_Soporte_03 (×4)
- Aro_Fondo_04 (×1)
- Puerta_Fondo_05 (×2)
- Bisagra_Fondo_06 (×4)
- Canal_Colada_07 (×1)
- Canal_Escoriadero_08 (×1)
- Caja_Viento_Toberas_09 (×1)
- Tapa_Boca_Carga_10 (×1)
- Guia_Puerta_Carga_11 (×2)

Ejecutar:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_ensamblaje_cubilote.py
"""
import math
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
RUTA_SALIDA = os.path.join(DIR_PROYECTO, "ensamblajes", "Ensamblaje_Horno_Cubilote.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def main():
    ens = EnsamblajeNativo(
        "Ensamblaje_Horno_Cubilote",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Planos (calderería — prototipo base fiel)",
        incremental=False,
    )

    # =========================================================================
    # 1. BASE FIJA: Cuerpo_Cubilote_01
    # =========================================================================
    lnk_cuerpo = ens.asegurar_link(p("Cuerpo_Cubilote_01.FCStd"), "Cuerpo_Cubilote_01")
    ens.asegurar_grounded(lnk_cuerpo, "Grounded_Cuerpo_Cubilote")

    # =========================================================================
    # 2. CAMPANA SUPERIOR: Campana_Chimenea_02
    # =========================================================================
    lnk_campana = ens.asegurar_link(p("Campana_Chimenea_02.FCStd"), "Campana_Chimenea_02")
    ens.asegurar_junta(
        "Joint_Campana_Superior", "Fixed",
        lnk_cuerpo, "LCS_Brida_Superior",
        lnk_campana, "LCS_Base_Inferior",
    )

    # =========================================================================
    # 3. 4 PATAS DE SOPORTE INCLINADAS: Pata_Soporte_03 (×4 en -Y, +X, +Y, -X)
    # =========================================================================
    r_base_patas = 460.0  # d_base_patas / 2 (920 / 2)
    for idx, ang_deg in enumerate((0.0, 90.0, 180.0, 270.0), 1):
        rad = math.radians(ang_deg)
        px = r_base_patas * math.sin(rad)
        py = -r_base_patas * math.cos(rad)
        lnk_pata = ens.asegurar_link(p("Pata_Soporte_03.FCStd"), f"Pata_Soporte_03_{idx}")
        ens.asegurar_junta(
            f"Joint_Pata_{idx}", "Fixed",
            lnk_cuerpo, "LCS_Asiento_Aro_Fondo",
            lnk_pata, "LCS_Asiento_Superior",
            off1=App.Placement(App.Vector(px, py, 0.0), App.Rotation(App.Vector(0, 0, 1), ang_deg)),
        )

    # =========================================================================
    # 4. ARO DE FONDO: Aro_Fondo_04
    # =========================================================================
    lnk_aro = ens.asegurar_link(p("Aro_Fondo_04.FCStd"), "Aro_Fondo_04")
    ens.asegurar_junta(
        "Joint_Aro_Fondo", "Fixed",
        lnk_cuerpo, "LCS_Asiento_Aro_Fondo",
        lnk_aro, "LCS_Cara_Inferior",
    )

    # =========================================================================
    # 5. DOS MEDIAS PUERTAS DE FONDO: Puerta_Fondo_05 (×2 abatibles Revolute -90°..0°)
    # =========================================================================
    # En Assembly::JointObject, Revolute gira alrededor del eje Z del frame de la junta.
    # Rotamos X=-90° para alinear +Z_junta con +Y_global (eje colineal de las bisagras en X=±400).
    # Con AngleMin=-90°, AngleMax=0°, ambas hojas abren hacia abajo (-Z) de 0° (cerrada) a -90° (abierta).
    rot_eje_y = App.Rotation(App.Vector(1, 0, 0), -90.0)
    rot_z_180 = App.Rotation(App.Vector(0, 0, 1), 180.0)
    lim_puerta = {
        "EnableAngleMin": True,
        "AngleMin": -90.0,
        "EnableAngleMax": True,
        "AngleMax": 0.0,
    }

    lnk_puerta_der = ens.asegurar_link(p("Puerta_Fondo_05.FCStd"), "Puerta_Fondo_05_Der")
    ens.asegurar_junta(
        "Joint_Puerta_Fondo_Der", "Revolute",
        lnk_aro, "LCS_Cara_Inferior",
        lnk_puerta_der, "LCS_Borde_Bisagra",
        off1=App.Placement(App.Vector(400.0, 0.0, 0.0), rot_eje_y),
        off2=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_eje_y),
        propiedades_extra=lim_puerta,
    )

    lnk_puerta_izq = ens.asegurar_link(p("Puerta_Fondo_05.FCStd"), "Puerta_Fondo_05_Izq")
    ens.asegurar_junta(
        "Joint_Puerta_Fondo_Izq", "Revolute",
        lnk_aro, "LCS_Cara_Inferior",
        lnk_puerta_izq, "LCS_Borde_Bisagra",
        off1=App.Placement(App.Vector(-400.0, 0.0, 0.0), rot_z_180.multiply(rot_eje_y)),
        off2=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_eje_y),
        propiedades_extra=lim_puerta,
    )

    # =========================================================================
    # 6. CUATRO BISAGRAS DE FONDO: Bisagra_Fondo_06 (×4, 2 por hoja bajo Z=0)
    # =========================================================================
    # Ejes de giro colineales en X = ±400 mm (tangentes al encuentro Aro Ø800 / Puerta R400)
    # Centradas en Y = ±80 mm (Y in [30..130] y [-130..-30]) para que ambas planchuelas
    # apoyen 100% dentro del Aro_Fondo_04 (R=475) y Puerta_Fondo_05 (R=400)
    bisagras_pos = [
        ("Bisagra_Fondo_06_Der_1",  400.0,   80.0,   0.0),
        ("Bisagra_Fondo_06_Der_2",  400.0,  -80.0,   0.0),
        ("Bisagra_Fondo_06_Izq_1", -400.0,   80.0, 180.0),
        ("Bisagra_Fondo_06_Izq_2", -400.0,  -80.0, 180.0),
    ]
    for nm_b, bx, by, bang in bisagras_pos:
        lnk_b = ens.asegurar_link(p("Bisagra_Fondo_06.FCStd"), nm_b)
        ens.asegurar_junta(
            f"Joint_{nm_b}", "Fixed",
            lnk_aro, "LCS_Cara_Inferior",
            lnk_b, "LCS_Eje_Giro",
            off1=App.Placement(App.Vector(bx, by, -10.0), App.Rotation(App.Vector(0, 0, 1), bang)),
        )

    # =========================================================================
    # 7. CANAL DE COLADA (-Y): Canal_Colada_07
    # =========================================================================
    lnk_colada = ens.asegurar_link(p("Canal_Colada_07.FCStd"), "Canal_Colada_07")
    ens.asegurar_junta(
        "Joint_Canal_Colada", "Fixed",
        lnk_cuerpo, "LCS_Boca_Colada",
        lnk_colada, "LCS_Acople_Virola",
    )

    # =========================================================================
    # 8. CANAL DE ESCORIADERO (+X): Canal_Escoriadero_08
    # =========================================================================
    lnk_escoria = ens.asegurar_link(p("Canal_Escoriadero_08.FCStd"), "Canal_Escoriadero_08")
    ens.asegurar_junta(
        "Joint_Canal_Escoriadero", "Fixed",
        lnk_cuerpo, "LCS_Escoriadero",
        lnk_escoria, "LCS_Acople_Virola",
    )

    # =========================================================================
    # 9. CAJA DE VIENTO TOROIDAL Y 20 TOBERAS: Caja_Viento_Toberas_09
    # =========================================================================
    lnk_caja = ens.asegurar_link(p("Caja_Viento_Toberas_09.FCStd"), "Caja_Viento_Toberas_09")
    ens.asegurar_junta(
        "Joint_Caja_Viento", "Fixed",
        lnk_cuerpo, "LCS_Corona_Toberas",
        lnk_caja, "LCS_Centro_Toberas",
    )

    # =========================================================================
    # 10. TAPA DE BOCA DE CARGA (+Y): Tapa_Boca_Carga_10 (deslizante Slider Z: 0..400 mm)
    # =========================================================================
    dy_tapa = 20.0  # despeje radial exterior respecto a la virola (evita choque al deslizar)
    dz_tope = 5.0   # espesor e_tope inferior de Guia_Puerta_Carga_11
    lnk_tapa = ens.asegurar_link(p("Tapa_Boca_Carga_10.FCStd"), "Tapa_Boca_Carga_10")
    ens.asegurar_junta(
        "Joint_Tapa_Boca_Carga", "Slider",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_tapa, "LCS_Acople_Boca_Carga",
        off1=App.Placement(App.Vector(0.0, dy_tapa, dz_tope), App.Rotation()),
        min_len=0.0,
        max_len=400.0,
    )

    # =========================================================================
    # 11. DOS GUÍAS VERTICALES DE PUERTA DE CARGA: Guia_Puerta_Carga_11 (×2)
    # =========================================================================
    # En X = ±200, la tapa desplazada +dy_tapa ocupa Y_global in [430.84+dy, 441.84+dy],
    # con centro medio en Y_mid_rel = (436.34 + dy_tapa) - 485.0 = -33.66 mm.
    # Centramos LCS_Centro_Canal (luz 21 mm, ala 15 mm) abrazando ambos bordes de la tapa.
    r_ext = 485.0
    r_int = 475.0
    x_borde = 200.0
    ang_borde = math.degrees(math.asin(x_borde / r_ext))  # ~24.35°
    y_ext_b = math.sqrt(r_ext * r_ext - x_borde * x_borde)
    y_int_b = math.sqrt(r_int * r_int - x_borde * x_borde)
    y_mid_rel = 0.5 * (y_ext_b + y_int_b) + dy_tapa - r_ext
    # Penetración de la tapa dentro del canal U (~4 mm desde el borde X=±200 hacia adentro)
    pen_canal = 4.0
    rad_b = math.radians(ang_borde)
    gx_rel = x_borde - pen_canal * math.cos(rad_b)
    gy_rel = y_mid_rel + pen_canal * math.sin(rad_b)

    # Guía Izquierda (-X): perfil U abierto hacia +X (abrazando borde izquierdo de la tapa)
    lnk_guia_izq = ens.asegurar_link(p("Guia_Puerta_Carga_11.FCStd"), "Guia_Puerta_Carga_11_Izq")
    ens.asegurar_junta(
        "Joint_Guia_Carga_Izq", "Fixed",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_guia_izq, "LCS_Centro_Canal",
        off1=App.Placement(
            App.Vector(-gx_rel, gy_rel, dz_tope),
            App.Rotation(App.Vector(0, 0, 1), ang_borde),
        ),
    )

    # Guía Derecha (+X): perfil U rotado 180° (abierto hacia -X, abrazando borde derecho)
    lnk_guia_der = ens.asegurar_link(p("Guia_Puerta_Carga_11.FCStd"), "Guia_Puerta_Carga_11_Der")
    ens.asegurar_junta(
        "Joint_Guia_Carga_Der", "Fixed",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_guia_der, "LCS_Centro_Canal",
        off1=App.Placement(
            App.Vector(gx_rel, gy_rel, dz_tope),
            App.Rotation(App.Vector(0, 0, 1), 180.0 - ang_borde),
        ),
    )

    # =========================================================================
    # INTERFACES CONOCIDAS DEL PROTOTIPO (documentadas en fichas de diseño)
    # =========================================================================
    interferencias_plano = [
        {
            "par": ["Cuerpo_Cubilote_01", "Caja_Viento_Toberas_09"],
            "motivo": "Encuentro soldado de 20 caños de tobera Ø22 sobre virola cilíndrica Ø970 (sin boca de pescado)",
        },
        {
            "par": ["Cuerpo_Cubilote_01", "Canal_Colada_07"],
            "motivo": "Encuentro soldado de canal inclinado 10° sobre virola cilíndrica Ø970 (pendiente boca de pescado)",
        },
        {
            "par": ["Cuerpo_Cubilote_01", "Canal_Escoriadero_08"],
            "motivo": "Encuentro soldado de escoriadero inclinado 10° sobre virola cilíndrica Ø970 (pendiente boca de pescado)",
        },
        {
            "par": ["Cuerpo_Cubilote_01", "Guia_Puerta_Carga_11_Izq"],
            "motivo": "Defecto prototipo: guías montadas sobre virola curva (se resolverá en Subensamblaje_Boca_Carga con marco plano)",
        },
        {
            "par": ["Cuerpo_Cubilote_01", "Guia_Puerta_Carga_11_Der"],
            "motivo": "Defecto prototipo: guías montadas sobre virola curva (se resolverá en Subensamblaje_Boca_Carga con marco plano)",
        },
        {
            "par": ["Tapa_Boca_Carga_10", "Guia_Puerta_Carga_11_Izq"],
            "motivo": "Defecto prototipo: tapa curva sin marco plano (se resolverá en Subensamblaje_Boca_Carga)",
        },
        {
            "par": ["Tapa_Boca_Carga_10", "Guia_Puerta_Carga_11_Der"],
            "motivo": "Defecto prototipo: tapa curva sin marco plano (se resolverá en Subensamblaje_Boca_Carga)",
        },
    ]

    ens.declarar_interfaces(
        pares_rosca_ajuste=[],
        interferencias_plano=interferencias_plano,
    )

    ens.resolver_y_guardar(transp_insp_map={"Cuerpo_Cubilote_01": 65})
    print(f"Ensamblaje generado con éxito: {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_ensamblaje_cubilote"):
    main()
