#!/usr/bin/env python3
"""
Ensamblaje General Modular del Horno de Cubilote Didáctico (100 % SSOT Marimo -> FreeCAD).

Árbol general limpio y jerárquico — TODOS los subensamblajes viven en sus propios archivos
`.FCStd` con vista explotada viva (`Parametros_Generales.explosion = 0..1`) y plano TechDraw
IRAM A3 embebido (simbología de soldadura IRAM 4536 / ISO 2553 y bulonería IRAM-ISO):
  1. Sub_01_Cuerpo_Soldado          -> Subensamblaje_Cuerpo_Soldado_01.FCStd
     (Virola + Brida Virola 12 + Canal Colada + Canal Escoriadero + 2× Guías Carga 11 + cordón 3D)
  2. Sub_02_Campana_Soldada         -> Subensamblaje_Campana_Soldada_02.FCStd
     (Campana c/pollera y cuello + Brida Virola 12 + Brida Chimenea 13 + cordones 3D)
  3. Sub_12_Buloneria_Brida_Virola  -> Subensamblaje_Buloneria_Brida_Virola_12.FCStd
     (12× M10×35 ISO 4017 + 24× Arandela ISO 7089 + 12× Tuerca ISO 4032 — normas IRAM-ISO)
  4. Sub_09_Caja_Viento_Soldada     -> Subensamblaje_Caja_Viento_Soldada_09.FCStd
     (Caja de viento toroidal + toberas + Brida Entrada Aire 14 + cordón 3D)
  5. Sub_03_Base_Soporte_Soldada    -> Subensamblaje_Base_Soporte_03.FCStd
     (Aro de Fondo 04 + 4× Patas 03 + 4× Hojas Fijas Bisagra 06A/Perno 06C/Arandelas Bronce 06D)
  6. Sub_05_Puerta_Fondo_Der        -> Subensamblaje_Puerta_Fondo_05.FCStd (Revolute -90°..0°)
  7. Sub_05_Puerta_Fondo_Izq        -> Subensamblaje_Puerta_Fondo_05.FCStd (Revolute -90°..0°)
  8. Tapa_Boca_Carga_10             -> Pieza desmontable en guías (Slider 0..220 mm)
  (Referencia comercial: Subensamblaje_Bisagra_Comercial_06.FCStd)

CERO cálculos geométricos o trigonométricos en este script: todas las cotas de montaje
se leen directamente desde `calculos/parametros_calculados.json`.

Ejecutar:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_ensamblaje_cubilote.py
"""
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
sys.path.insert(0, AQUI)

from _helpers_subensamblaje import activar_compat_snap_draft, cargar_marimo, m_param

activar_compat_snap_draft()

from fc_helpers import EnsamblajeNativo

DIR_PROYECTO = os.path.abspath(os.path.join(AQUI, ".."))
DIR_PIEZAS = os.path.join(DIR_PROYECTO, "piezas")
DIR_ENS = AQUI
RUTA_JSON_MARIMO = os.path.join(DIR_PROYECTO, "calculos", "parametros_calculados.json")
RUTA_SALIDA = os.path.join(DIR_ENS, "Ensamblaje_Horno_Cubilote.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def sub(nombre):
    return os.path.join(DIR_ENS, nombre)


def main():
    pm = cargar_marimo(RUTA_JSON_MARIMO)

    ens = EnsamblajeNativo(
        "Ensamblaje_Horno_Cubilote",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Planos (calderería modular — 100 % SSOT Marimo + IRAM-ISO)",
        incremental=False,
    )

    # 1. SUBENSAMBLAJE 01 (BASE FIJA): Cuerpo Soldado (Virola + Brida Sup. + Canales + Guías Carga)
    lnk_sub_cuerpo = ens.asegurar_link(sub("Subensamblaje_Cuerpo_Soldado_01.FCStd"), "Sub_01_Cuerpo_Soldado")
    lnk_sub_cuerpo.Label = "Sub_01_Cuerpo_Soldado (Virola + Brida + Canales + Guías)"
    ens.asegurar_grounded(lnk_sub_cuerpo, "Grounded_Sub_01_Cuerpo")

    # 2. SUBENSAMBLAJE 02: Campana Soldada con Brida Virola Inf. y Brida Chimenea Sup.
    lnk_sub_campana = ens.asegurar_link(sub("Subensamblaje_Campana_Soldada_02.FCStd"), "Sub_02_Campana_Soldada")
    lnk_sub_campana.Label = "Sub_02_Campana_Soldada (Campana + 2 Bridas)"
    jt_camp = ens.asegurar_junta(
        "Joint_Union_Brida_Virola_Campana", "Fixed",
        lnk_sub_cuerpo, "LCS_Brida_Superior",
        lnk_sub_campana, "LCS_Base_Inferior",
    )
    jt_camp.setExpression("Offset1.Base.z", "<<Parametros_Generales>>.explosion * 260 mm")

    # 3. SUBENSAMBLAJE 12: Corona de Bulonería Normalizada IRAM-ISO (12× M10×35 + 24 arandelas + 12 tuercas)
    lnk_sub_bul = ens.asegurar_link(
        sub("Subensamblaje_Buloneria_Brida_Virola_12.FCStd"),
        "Sub_12_Buloneria_Brida_Virola",
    )
    lnk_sub_bul.Label = "Sub_12_Buloneria_Brida_Virola (12× M10 IRAM-ISO)"
    jt_bul = ens.asegurar_junta(
        "Joint_Buloneria_Brida_Virola", "Fixed",
        lnk_sub_cuerpo, "LCS_Brida_Superior",
        lnk_sub_bul, "LCS_Plano_Junta",
    )
    jt_bul.setExpression("Offset1.Base.z", "<<Parametros_Generales>>.explosion * 125 mm")

    # 4. SUBENSAMBLAJE 09: Caja de Viento Toroidal y Brida Entrada de Aire Soldada
    lnk_sub_caja = ens.asegurar_link(sub("Subensamblaje_Caja_Viento_Soldada_09.FCStd"), "Sub_09_Caja_Viento_Soldada")
    lnk_sub_caja.Label = "Sub_09_Caja_Viento_Soldada (Colector + Brida Aire)"
    ens.asegurar_junta(
        "Joint_Caja_Viento", "Fixed",
        lnk_sub_cuerpo, "LCS_Corona_Toberas",
        lnk_sub_caja, "LCS_Centro_Toberas",
    )

    # 5. SUBENSAMBLAJE 03: Base y Soporte Soldado (Aro Fondo + 4× Patas + 4× Hojas Fijas Bisagra/Pernos)
    lnk_sub_base = ens.asegurar_link(sub("Subensamblaje_Base_Soporte_03.FCStd"), "Sub_03_Base_Soporte_Soldada")
    lnk_sub_base.Label = "Sub_03_Base_Soporte_Soldada (Aro + 4 Patas + Bisagras Fijas)"
    ens.asegurar_junta(
        "Joint_Base_Soporte", "Fixed",
        lnk_sub_cuerpo, "LCS_Asiento_Aro_Fondo",
        lnk_sub_base, "LCS_Cara_Superior",
    )

    # 6 & 7. SUBENSAMBLAJES 05 (×2): Puertas de Fondo Soldadas (c/ 2× Hoja Móvil 06B) — Revolute -90°..0°
    lnk_puerta_der = ens.asegurar_link(sub("Subensamblaje_Puerta_Fondo_05.FCStd"), "Sub_05_Puerta_Fondo_Der")
    lnk_puerta_der.Label = "Sub_05_Puerta_Fondo_Der (Revolute -90°..0°)"
    lnk_puerta_izq = ens.asegurar_link(sub("Subensamblaje_Puerta_Fondo_05.FCStd"), "Sub_05_Puerta_Fondo_Izq")
    lnk_puerta_izq.Label = "Sub_05_Puerta_Fondo_Izq (Revolute -90°..0°)"

    x_bis = m_param(pm, "x_eje_bisagra_fondo")
    r_nudo = m_param(pm, "r_vastago_bisagra")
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
        lnk_sub_base, "LCS_Cara_Inferior",
        lnk_puerta_der, "LCS_Borde_Bisagra",
        off1=App.Placement(App.Vector(x_bis, 0.0, -r_nudo), rot_eje_y),
        off2=App.Placement(App.Vector(0.0, 0.0, -r_nudo), rot_eje_y),
        propiedades_extra=lim_puerta,
    )
    ens.asegurar_junta(
        "Joint_Puerta_Fondo_Izq", "Revolute",
        lnk_sub_base, "LCS_Cara_Inferior",
        lnk_puerta_izq, "LCS_Borde_Bisagra",
        off1=App.Placement(App.Vector(-x_bis, 0.0, -r_nudo), rot_z_180.multiply(rot_eje_y)),
        off2=App.Placement(App.Vector(0.0, 0.0, -r_nudo), rot_eje_y),
        propiedades_extra=lim_puerta,
    )

    # 8. TAPA DE BOCA DE CARGA (+Y, Slider 0..220 mm dentro de las guías soldadas de Sub_01)
    lnk_tapa = ens.asegurar_link(p("Tapa_Boca_Carga_10.FCStd"), "Tapa_Boca_Carga_10")
    lnk_tapa.Label = "Tapa_Boca_Carga_10 (Slider 0..220 mm)"
    dy_tapa = m_param(pm, "dy_tapa_carga")
    dz_tope = m_param(pm, "e_tope")
    l_bc = m_param(pm, "l_boca_carga")

    ens.asegurar_junta(
        "Joint_Tapa_Boca_Carga", "Slider",
        lnk_sub_cuerpo, "LCS_Boca_Carga",
        lnk_tapa, "LCS_Acople_Boca_Carga",
        off1=App.Placement(App.Vector(0.0, dy_tapa, dz_tope), App.Rotation()),
        min_len=0.0,
        max_len=l_bc,
    )

    # INTERFACES DECLARADAS (coaxialidad recursiva entre subensamblajes + encuentros soldados pendientes)
    coaxiales = [
        {
            "ref1": "Sub_01_Cuerpo_Soldado/Brida_Virola_12_Soldada_Cuerpo:Taladro_Bulon_*",
            "ref2": "Sub_02_Campana_Soldada/Brida_Virola_12_Soldada_Campana:Taladro_Bulon_*",
            "descripcion": "12 taladros M10 Brida_Virola_12 (Sub_01_Cuerpo <-> Sub_02_Campana)",
            "tol_mm": 0.05,
        },
        {
            "ref1": "Sub_01_Cuerpo_Soldado/Brida_Virola_12_Soldada_Cuerpo:Taladro_Bulon_*",
            "ref2": "Sub_12_Buloneria_Brida_Virola/Tornillo_M10_*:Vastago",
            "descripcion": "12 tornillos ISO 4017 coaxiales con taladros Brida_Virola_12",
            "tol_mm": 0.05,
        },
        {
            "ref1": "Sub_12_Buloneria_Brida_Virola/Tornillo_M10_*:Vastago",
            "ref2": "Sub_12_Buloneria_Brida_Virola/Tuerca_M10_*:Agujero_Rosca",
            "descripcion": "12 tuercas ISO 4032 coaxiales con tornillos ISO 4017",
            "tol_mm": 0.05,
        },
    ]
    interferencias_plano = [
        {
            "par": ["Sub_01_Cuerpo_Soldado/Cuerpo_Cubilote_01", "Sub_09_Caja_Viento_Soldada/Caja_Viento_Toberas_09"],
            "motivo": "Encuentro soldado de caños de tobera Sch 40 sobre virola cilíndrica (pendiente boca de pescado)",
        },
    ]

    ens.declarar_interfaces(
        pares_rosca_ajuste=[],
        interferencias_plano=interferencias_plano,
        extras={"coaxiales": coaxiales},
    )

    ens.resolver_y_guardar()
    print(f"Ensamblaje general modular generado con éxito (8 ítems de primer nivel, 100 % SSOT Marimo): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_ensamblaje_cubilote"):
    main()
