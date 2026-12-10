#!/usr/bin/env python3
"""
Subensamblaje Articulado de Bisagra Comercial Munición 75×75×3 mm (Mercado AR).
CERO cálculos geométricos locales: todas las posiciones (`dy_arandela_1..4`)
se leen directamente de `calculos/parametros_calculados.json` (calculadas en Marimo).

Instancias nativas `Assembly::AssemblyObject` (Solver Ondsel MbD):
- Bisagra_06A_Hoja_Fija (×1, base fija, 3 nudillos + ala soldable/abulonable)
- Bisagra_06B_Hoja_Movil (×1, junta Revolute -180°..0°, 2 nudillos intercalados)
- Bisagra_06C_Perno (×1, Acero SAE 1045 Ø8 mm, Fixed coaxial al eje)
- Bisagra_06D_Arandela_Bronce (×4, Bronce SAE 841 Ø14/Ø8,3×1 mm en los 4 intersticios)

Ejecutar:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_bisagra_06.py
"""
import json
import os
import sys
import FreeCAD as App

AQUI = os.path.dirname(
    os.path.abspath(
        globals().get(
            "__file__",
            "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_bisagra_06.py",
        )
    )
)
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "_herramientas"))
from fc_helpers import EnsamblajeNativo

DIR_PROYECTO = os.path.abspath(os.path.join(AQUI, ".."))
DIR_PIEZAS = os.path.join(DIR_PROYECTO, "piezas")
RUTA_JSON_MARIMO = os.path.join(DIR_PROYECTO, "calculos", "parametros_calculados.json")
RUTA_SALIDA = os.path.join(DIR_PROYECTO, "ensamblajes", "Subensamblaje_Bisagra_Comercial_06.FCStd")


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
        "Subensamblaje_Bisagra_Comercial_06",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Planos (Bisagra comercial 75×75×3 mm — 100% SSOT Marimo)",
        incremental=False,
    )

    # 1. Hoja Fija (3 nudillos) — base fija
    lnk_fija = ens.asegurar_link(p("Bisagra_06A_Hoja_Fija.FCStd"), "Bisagra_06A_Hoja_Fija")
    ens.asegurar_grounded(lnk_fija, "Grounded_Hoja_Fija")

    # 2. Perno pasante de acero SAE 1045 (coaxial en LCS_Eje_Giro)
    lnk_perno = ens.asegurar_link(p("Bisagra_06C_Perno.FCStd"), "Bisagra_06C_Perno")
    ens.asegurar_junta(
        "Joint_Perno_Eje", "Fixed",
        lnk_fija, "LCS_Eje_Giro",
        lnk_perno, "LCS_Eje_Giro",
    )

    # 3. Cuatro arandelas antifricción de bronce SAE 841 (posiciones precalculadas en Marimo)
    for k in range(1, 5):
        dy_rel = _m(pm, f"dy_arandela_{k}")
        lnk_ar = ens.asegurar_link(p("Bisagra_06D_Arandela_Bronce.FCStd"), f"Arandela_Bronce_{k}")
        ens.asegurar_junta(
            f"Joint_Arandela_{k}", "Fixed",
            lnk_fija, "LCS_Eje_Giro",
            lnk_ar, "LCS_Centro",
            off1=App.Placement(App.Vector(0.0, dy_rel, 0.0), App.Rotation()),
        )

    # 4. Hoja Móvil (2 nudillos intercalados) — Junta Revolute (-180°..0°) alrededor del eje Y
    rot_eje_y = App.Rotation(App.Vector(1, 0, 0), -90.0)
    lnk_movil = ens.asegurar_link(p("Bisagra_06B_Hoja_Movil.FCStd"), "Bisagra_06B_Hoja_Movil")
    ens.asegurar_junta(
        "Joint_Articulacion_Bisagra", "Revolute",
        lnk_fija, "LCS_Eje_Giro",
        lnk_movil, "LCS_Eje_Giro",
        off1=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_eje_y),
        off2=App.Placement(App.Vector(0.0, 0.0, 0.0), rot_eje_y),
        propiedades_extra={
            "EnableAngleMin": True,
            "AngleMin": -180.0,
            "EnableAngleMax": True,
            "AngleMax": 0.0,
        },
    )

    ens.declarar_interfaces(pares_rosca_ajuste=[], interferencias_plano=[])
    for o in ens.doc.Objects:
        if o.TypeId == "Assembly::JointGroup" or hasattr(o, "JointType") or o.Name.startswith(("Joint_", "Grounded_")):
            o.Visibility = False
            if getattr(o, "ViewObject", None) is not None:
                o.ViewObject.Visibility = False
    ens.resolver_y_guardar()
    print(f"Subensamblaje Bisagra Comercial generado con éxito (SSOT Marimo): {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_bisagra_06"):
    main()
