#!/usr/bin/env python3
"""
Subensamblaje Articulado de Bisagra Comercial Munición 75×75×3 mm (Mercado AR).
Usa `Assembly::AssemblyObject` nativo (Solver Ondsel MbD) con 7 instancias reales:
- Bisagra_06A_Hoja_Fija (×1, base fija, 3 nudillos + ala soldable/abulonable)
- Bisagra_06B_Hoja_Movil (×1, junta Revolute -180°..0°, 2 nudillos intercalados)
- Bisagra_06C_Perno (×1, Acero SAE 1045 Ø8 mm, Fixed coaxial al eje)
- Bisagra_06D_Arandela_Bronce (×4, Bronce SAE 841 Ø14/Ø8,3×1 mm en los 4 intersticios)

Al abrir en FreeCAD (AssemblyWorkbench), arrastrá `Bisagra_06B_Hoja_Movil` para
ver la articulación real de 0° a -180° con 0 mm³ de colisión.

Ejecutar:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_bisagra_06.py
"""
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
RUTA_SALIDA = os.path.join(DIR_PROYECTO, "ensamblajes", "Subensamblaje_Bisagra_Comercial_06.FCStd")


def p(nombre):
    return os.path.join(DIR_PIEZAS, nombre)


def _leer_mm(lnk, alias, default):
    try:
        doc_lnk = lnk.LinkedObject.Document
        ss = doc_lnk.getObject("Parametros")
        val = ss.get(alias)
        return float(val.Value) if hasattr(val, "Value") else float(val)
    except Exception:
        return float(default)


def main():
    ens = EnsamblajeNativo(
        "Subensamblaje_Bisagra_Comercial_06",
        RUTA_SALIDA,
        modo_diseno_global=2,
        desc_modo="2 = CNC / Planos (Bisagra comercial munición 75×75×3 mm articulada)",
        incremental=False,
    )

    # 1. Hoja Fija (3 nudillos) — base fija
    lnk_fija = ens.asegurar_link(p("Bisagra_06A_Hoja_Fija.FCStd"), "Bisagra_06A_Hoja_Fija")
    ens.asegurar_grounded(lnk_fija, "Grounded_Hoja_Fija")

    L = _leer_mm(lnk_fija, "l_bisagra_fondo", 75.0)
    e_ar = _leer_mm(lnk_fija, "e_arandela_bisagra", 1.0)
    h_ax = _leer_mm(lnk_fija, "holgura_axial", 0.25)
    gap = e_ar + 2.0 * h_ax
    l_nud = (L - 4.0 * gap) / 5.0

    # 2. Perno pasante de acero SAE 1045 (coaxial en LCS_Eje_Giro)
    lnk_perno = ens.asegurar_link(p("Bisagra_06C_Perno.FCStd"), "Bisagra_06C_Perno")
    ens.asegurar_junta(
        "Joint_Perno_Eje", "Fixed",
        lnk_fija, "LCS_Eje_Giro",
        lnk_perno, "LCS_Eje_Giro",
    )

    # 3. Cuatro arandelas antifricción de bronce SAE 841 en los 4 intersticios entre nudillos
    # Centros respecto a LCS_Eje_Giro (Y = L/2):
    # gap_k (k=1..4) empieza en k*l_nud + (k-1)*gap y su centro está en +gap/2
    for k in range(1, 5):
        y_abs = k * l_nud + (k - 1) * gap + 0.5 * gap
        dy_rel = y_abs - 0.5 * L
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
    ens.resolver_y_guardar()
    print(f"Subensamblaje Bisagra Comercial generado con éxito: {RUTA_SALIDA}")


if __name__ in ("__main__", "generar_subensamblaje_bisagra_06"):
    main()
