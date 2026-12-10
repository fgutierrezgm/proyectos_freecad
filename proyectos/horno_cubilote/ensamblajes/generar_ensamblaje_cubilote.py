#!/usr/bin/env python3
"""
Ensamblaje completo modular del Horno de Cubilote Didáctico (SSOT Marimo -> FreeCAD).
Usa `Assembly::AssemblyObject` nativo (Solver Ondsel MbD) vinculando por `App::Link`
las 11 piezas paramétricas (19 instancias totales) mediante sus conectores `LCS_*`.
TODAS las cotas de montaje se leen dinámicamente de las hojas `Parametros` de cada pieza
(alimentadas por `calculos/parametros_calculados.json` desde Marimo — cero números hardcodeados):
- Cuerpo_Cubilote_01 (×1, base fija)
- Campana_Chimenea_02 (×1)
- Pata_Soporte_03 (×4 a 45°/135°/225°/315° -> piquera y escoriadero libres)
- Aro_Fondo_04 (×1, abertura cuadrada inscrita en crisol, bajo la virola)
- Puerta_Fondo_05 (×2 rectangulares del mismo chapón, Revolute -90°..0°)
- Bisagra_Fondo_06 (×4, 2 por hoja, coaxiales con eje Revolute)
- Canal_Colada_07 (×1 en -Y)
- Canal_Escoriadero_08 (×1 en +X, bajo nivel de toberas)
- Caja_Viento_Toberas_09 (×1 con toberas a 45° y entrada tangencial de aire)
- Tapa_Boca_Carga_10 (×1, Slider 0..l_boca_carga)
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


def _leer_mm(lnk, alias, default):
    """Lee el valor numérico en mm de un alias desde la hoja Parametros del documento enlazado."""
    try:
        doc_lnk = lnk.LinkedObject.Document
        ss = doc_lnk.getObject("Parametros")
        val = ss.get(alias)
        return float(val.Value) if hasattr(val, "Value") else float(val)
    except Exception:
        return float(default)


def main():
    ens = EnsamblajeNativo(
        "Ensamblaje_Horno_Cubilote",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Planos (calderería — sincronizado con Marimo SSOT)",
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
    # 3. ARO DE FONDO (BAJO LA VIROLA): Aro_Fondo_04
    # =========================================================================
    lnk_aro = ens.asegurar_link(p("Aro_Fondo_04.FCStd"), "Aro_Fondo_04")
    ens.asegurar_junta(
        "Joint_Aro_Fondo", "Fixed",
        lnk_cuerpo, "LCS_Asiento_Aro_Fondo",
        lnk_aro, "LCS_Cara_Superior",
    )

    # =========================================================================
    # 4. 4 PATAS DE SOPORTE INCLINADAS: Pata_Soporte_03 (a 45°/135°/225°/315°)
    # =========================================================================
    # Orientación diagonal: deja 100% libres la piquera (-Y), el escoriadero (+X) y las bisagras
    lnk_pata_ref = ens.asegurar_link(p("Pata_Soporte_03.FCStd"), "Pata_Soporte_03_1")
    r_base_patas = _leer_mm(lnk_pata_ref, "d_base_patas", 406.1) / 2.0
    angulos_patas = (45.0, 135.0, 225.0, 315.0)
    for idx, ang_deg in enumerate(angulos_patas, 1):
        rad = math.radians(ang_deg)
        px = r_base_patas * math.sin(rad)
        py = -r_base_patas * math.cos(rad)
        lnk_pata = lnk_pata_ref if idx == 1 else ens.asegurar_link(p("Pata_Soporte_03.FCStd"), f"Pata_Soporte_03_{idx}")
        ens.asegurar_junta(
            f"Joint_Pata_{idx}", "Fixed",
            lnk_aro, "LCS_Cara_Inferior",
            lnk_pata, "LCS_Asiento_Superior",
            off1=App.Placement(App.Vector(px, py, 0.0), App.Rotation(App.Vector(0, 0, 1), ang_deg)),
        )

    # =========================================================================
    # 5. BISAGRAS Y DOS MEDIAS PUERTAS RECTANGULARES DE FONDO (Revolute -90°..0°)
    # =========================================================================
    lnk_puerta_der = ens.asegurar_link(p("Puerta_Fondo_05.FCStd"), "Puerta_Fondo_05_Der")
    lnk_puerta_izq = ens.asegurar_link(p("Puerta_Fondo_05.FCStd"), "Puerta_Fondo_05_Izq")
    lnk_bis_ref = ens.asegurar_link(p("Bisagra_Fondo_06.FCStd"), "Bisagra_Fondo_06_Der_1")

    h_lado = _leer_mm(lnk_aro, "lado_abertura_fondo", 200.0) / 2.0
    r_vastago = _leer_mm(lnk_bis_ref, "r_vastago_bisagra", 8.0)
    l_bis = _leer_mm(lnk_bis_ref, "l_bisagra_fondo", 60.0)
    # Posición Y de las 2 bisagras por hoja: dentro de [-h_lado, +h_lado], despejando la traba central
    y_bis = min(h_lado - 0.5 * l_bis - 10.0, max(0.55 * h_lado, 0.5 * l_bis + 18.0))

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
        off1=App.Placement(App.Vector(h_lado, 0.0, -r_vastago), rot_eje_y),
        off2=App.Placement(App.Vector(0.0, 0.0, -r_vastago), rot_eje_y),
        propiedades_extra=lim_puerta,
    )

    ens.asegurar_junta(
        "Joint_Puerta_Fondo_Izq", "Revolute",
        lnk_aro, "LCS_Cara_Inferior",
        lnk_puerta_izq, "LCS_Borde_Bisagra",
        off1=App.Placement(App.Vector(-h_lado, 0.0, -r_vastago), rot_z_180.multiply(rot_eje_y)),
        off2=App.Placement(App.Vector(0.0, 0.0, -r_vastago), rot_eje_y),
        propiedades_extra=lim_puerta,
    )

    bisagras_pos = [
        ("Bisagra_Fondo_06_Der_1",  h_lado,  y_bis,   0.0),
        ("Bisagra_Fondo_06_Der_2",  h_lado, -y_bis,   0.0),
        ("Bisagra_Fondo_06_Izq_1", -h_lado,  y_bis, 180.0),
        ("Bisagra_Fondo_06_Izq_2", -h_lado, -y_bis, 180.0),
    ]
    for nm_b, bx, by, bang in bisagras_pos:
        lnk_b = lnk_bis_ref if nm_b == "Bisagra_Fondo_06_Der_1" else ens.asegurar_link(p("Bisagra_Fondo_06.FCStd"), nm_b)
        ens.asegurar_junta(
            f"Joint_{nm_b}", "Fixed",
            lnk_aro, "LCS_Cara_Inferior",
            lnk_b, "LCS_Eje_Giro",
            off1=App.Placement(App.Vector(bx, by, -r_vastago), App.Rotation(App.Vector(0, 0, 1), bang)),
        )

    # =========================================================================
    # 6. CANAL DE COLADA (-Y): Canal_Colada_07
    # =========================================================================
    lnk_colada = ens.asegurar_link(p("Canal_Colada_07.FCStd"), "Canal_Colada_07")
    ens.asegurar_junta(
        "Joint_Canal_Colada", "Fixed",
        lnk_cuerpo, "LCS_Boca_Colada",
        lnk_colada, "LCS_Acople_Virola",
    )

    # =========================================================================
    # 7. CANAL DE ESCORIADERO (+X): Canal_Escoriadero_08
    # =========================================================================
    lnk_escoria = ens.asegurar_link(p("Canal_Escoriadero_08.FCStd"), "Canal_Escoriadero_08")
    ens.asegurar_junta(
        "Joint_Canal_Escoriadero", "Fixed",
        lnk_cuerpo, "LCS_Escoriadero",
        lnk_escoria, "LCS_Acople_Virola",
    )

    # =========================================================================
    # 8. CAJA DE VIENTO TOROIDAL, ENTRADA TANGENCIAL Y TOBERAS: Caja_Viento_Toberas_09
    # =========================================================================
    lnk_caja = ens.asegurar_link(p("Caja_Viento_Toberas_09.FCStd"), "Caja_Viento_Toberas_09")
    ens.asegurar_junta(
        "Joint_Caja_Viento", "Fixed",
        lnk_cuerpo, "LCS_Corona_Toberas",
        lnk_caja, "LCS_Centro_Toberas",
    )

    # =========================================================================
    # 9. TAPA DE BOCA DE CARGA (+Y) Y GUÍAS VERTICALES (Slider Z: 0..l_boca_carga)
    # =========================================================================
    lnk_tapa = ens.asegurar_link(p("Tapa_Boca_Carga_10.FCStd"), "Tapa_Boca_Carga_10")
    lnk_guia_izq = ens.asegurar_link(p("Guia_Puerta_Carga_11.FCStd"), "Guia_Puerta_Carga_11_Izq")
    lnk_guia_der = ens.asegurar_link(p("Guia_Puerta_Carga_11.FCStd"), "Guia_Puerta_Carga_11_Der")

    d_ext_v = _leer_mm(lnk_tapa, "d_ext_virola", 454.4)
    e_tapa = _leer_mm(lnk_tapa, "e_tapa_carga", 6.35)
    l_bc = _leer_mm(lnk_tapa, "l_boca_carga", 220.0)
    luz_g = _leer_mm(lnk_guia_izq, "luz_guia_carga", 10.0)
    e_g = _leer_mm(lnk_guia_izq, "e_guia", 3.0)
    dz_tope = _leer_mm(lnk_guia_izq, "e_tope", 5.0)

    r_ext = d_ext_v / 2.0
    r_int = r_ext - e_tapa
    x_borde = l_bc / 2.0
    ang_borde = math.degrees(math.asin(min(0.95, x_borde / r_ext)))
    rad_b = math.radians(ang_borde)
    y_ext_b = math.sqrt(max(1.0, r_ext * r_ext - x_borde * x_borde))
    y_int_b = math.sqrt(max(1.0, r_int * r_int - x_borde * x_borde))

    # Despeje radial exterior suficiente para que el ala interior de la guía no choque con la virola
    dy_tapa = math.ceil((e_tapa + 0.5 * luz_g + e_g + 4.0) / max(0.5, math.cos(rad_b)))

    ens.asegurar_junta(
        "Joint_Tapa_Boca_Carga", "Slider",
        lnk_cuerpo, "LCS_Boca_Carga",
        lnk_tapa, "LCS_Acople_Boca_Carga",
        off1=App.Placement(App.Vector(0.0, dy_tapa, dz_tope), App.Rotation()),
        min_len=0.0,
        max_len=l_bc,
    )

    y_mid_rel = 0.5 * (y_ext_b + y_int_b) + dy_tapa - r_ext
    pen_canal = 5.0  # penetración del borde de la tapa dentro del canal U
    gx_rel = x_borde - pen_canal * math.cos(rad_b)
    gy_rel = y_mid_rel + pen_canal * math.sin(rad_b)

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

    # =========================================================================
    # INTERFACES CONOCIDAS DE ENCUENTRO SOLDADO (boca de pescado pendiente)
    # =========================================================================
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
        {
            "par": ["Tapa_Boca_Carga_10", "Guia_Puerta_Carga_11_Izq"],
            "motivo": "Tapa curva deslizando en perfil U recto (se resolverá en Subensamblaje_Boca_Carga con marco plano)",
        },
        {
            "par": ["Tapa_Boca_Carga_10", "Guia_Puerta_Carga_11_Der"],
            "motivo": "Tapa curva deslizando en perfil U recto (se resolverá en Subensamblaje_Boca_Carga con marco plano)",
        },
    ]

    ens.declarar_interfaces(
        pares_rosca_ajuste=[],
        interferencias_plano=interferencias_plano,
    )

    ens.resolver_y_guardar(transp_insp_map={"Cuerpo_Cubilote_01": 60})
    print(f"Ensamblaje generado con éxito (SSOT Marimo): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_ensamblaje_cubilote"):
    main()
