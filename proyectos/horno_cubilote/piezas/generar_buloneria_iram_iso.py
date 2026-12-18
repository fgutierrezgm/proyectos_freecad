#!/usr/bin/env python3
"""
Generador de Bulonería Normalizada IRAM-ISO para el Horno de Cubilote Didáctico (100 % SSOT Marimo).

Normas aplicadas:
- Tornillo cabeza hexagonal rosca completa: IRAM 5094 / ISO 4017 (Clase 8.8, paso grueso ISO 68-1 / IRAM 5030)
- Tuerca hexagonal normal:                 IRAM 5095 / ISO 4032 (Clase 8, núcleo rosca ISO 724)
- Arandela plana serie normal (forma A):   IRAM 5106 / ISO 7089 (Acero 200 HV)

Salida (carpeta Piezas_Comerciales/ organizada por tipo):
- piezas/Piezas_Comerciales/Tornillos/Tornillo_Hex_M10x35_ISO4017.FCStd
- piezas/Piezas_Comerciales/Tuercas/Tuerca_Hex_M10_ISO4032.FCStd
- piezas/Piezas_Comerciales/Arandelas/Arandela_Plana_M10_ISO7089.FCStd

Ejecución:
  /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_buloneria_iram_iso.py
"""
import os
import sys
import FreeCAD as App

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", "generar_buloneria_iram_iso.py")))
RAIZ = AQUI
while RAIZ != os.path.dirname(RAIZ) and not os.path.isdir(os.path.join(RAIZ, "_herramientas")):
    RAIZ = os.path.dirname(RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "_herramientas"))
from fc_helpers import Pieza

DIR_COMERCIALES = os.path.join(AQUI, "Piezas_Comerciales")

MAT_BULON_88 = {
    "nombre": "Acero Aleado Clase 8.8 Pavonado/Zincado (IRAM 5094 / ISO 898-1)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.26, 0.29, 0.34),
    "transparencia": 0,
}

MAT_TUERCA_8 = {
    "nombre": "Acero Aleado Clase 8 Pavonado/Zincado (IRAM 5095 / ISO 898-2)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.30, 0.33, 0.39),
    "transparencia": 0,
}

MAT_ARANDELA_200HV = {
    "nombre": "Acero al Carbono 200 HV Zincado (IRAM 5106 / ISO 7089)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.68, 0.71, 0.75),
    "transparencia": 0,
}


def _prisma_hex(pz, nombre, expr_s, expr_h, expr_z0):
    f = pz.nuevo("Part::Prism", nombre)
    f.Polygon = 6
    f.setExpression("Circumradius", f"({expr_s}) / sqrt(3)")
    f.setExpression("Height", expr_h)
    f.setExpression(".Placement.Base.z", expr_z0)
    f.Visibility = False
    return f


def generar_tornillo_iso4017():
    """Tornillo cabeza hexagonal rosca completa IRAM 5094 / ISO 4017 (M10×35 cl. 8.8).
    Convención uniforme:
      - Cabeza hexagonal en z = [-k, 0]
      - Asiento bajo cabeza en z = 0 (LCS_Origen)
      - Vástago roscado hacia +Z en z = [0, l] (LCS_Punta en z = l)
    """
    ruta = os.path.join(DIR_COMERCIALES, "Tornillos", "Tornillo_Hex_M10x35_ISO4017.FCStd")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    dims = [
        ("d_bulon_brida_virola",  "Diámetro nominal rosca d (ISO 4017 / IRAM 5094)",    "10.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
        ("l_bulon_brida_virola",  "Longitud nominal bajo cabeza l (ISO 4017)",          "35.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
        ("s_hex_bulon_virola",    "Entrecaras cabeza hexagonal s (ISO 4017)",           "16.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
        ("k_cabeza_bulon_virola", "Altura cabeza hexagonal k (ISO 4017)",               "6.40 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
        ("paso_bulon_virola",     "Paso rosca métrica gruesa P (ISO 68-1 / IRAM 5030)", "1.50 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ]
    pz = Pieza("Tornillo_Hex_M10x35_ISO4017", ruta_salida=ruta, ruta_script=os.path.abspath(__file__))
    pz.parametros(dims, modo=2, escala="1.0", holgura_fdm="0.00 mm")
    pz.materiales(MAT_BULON_88, origen="norma")
    p = pz.p

    s_e = p("s_hex_bulon_virola")
    k_e = p("k_cabeza_bulon_virola")
    d_e = p("d_bulon_brida_virola")
    l_e = p("l_bulon_brida_virola")

    hex_raw = _prisma_hex(pz, "Cabeza_Hex", s_e, k_e, f"-({k_e})")
    cono_cab = pz.cono("Cono_Bisel_Cab", f"({s_e}) * 0.47", f"({s_e}) * 0.72", k_e, z=f"-({k_e})")
    cab_bisel = pz.interseccion("Cabeza_Biselada", hex_raw, cono_cab)

    vastago = pz.cil("Vastago", f"({d_e}) / 2", f"({l_e}) - 0.8 mm", z="0 mm")
    punta = pz.cono("Punta_Chaflan", f"({d_e}) / 2", f"({d_e}) * 0.38", "0.8 mm", z=f"({l_e}) - 0.8 mm")
    sol = pz.fusion("Tornillo_Hex_M10x35_ISO4017_Solido", [cab_bisel, vastago, punta])

    for aux in (hex_raw, cono_cab, cab_bisel, vastago, punta):
        aux.Visibility = False

    pz.lcs("LCS_Origen", z="0 mm")
    pz.lcs("LCS_Punta", z=l_e)
    pz.reporte_fisico(sol)
    pz.cerrar(sol, ruta)
    print("OK:", ruta)


def generar_tuerca_iso4032():
    """Tuerca hexagonal normal IRAM 5095 / ISO 4032 (M10 cl. 8) con doble biselado a 30°.
    Convención: cara inferior en z = 0 (LCS_Origen), cara superior en z = m (LCS_Cara_Sup).
    """
    ruta = os.path.join(DIR_COMERCIALES, "Tuercas", "Tuerca_Hex_M10_ISO4032.FCStd")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    dims = [
        ("s_hex_bulon_virola",     "Entrecaras hexágono s (ISO 4032 / IRAM 5095)",       "16.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
        ("m_tuerca_virola",        "Altura tuerca hexagonal m (ISO 4032 / IRAM 5095)",   "8.40 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
        ("d_nucleo_tuerca_virola", "Diámetro menor rosca interior d1 (ISO 724)",         "8.38 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ]
    pz = Pieza("Tuerca_Hex_M10_ISO4032", ruta_salida=ruta, ruta_script=os.path.abspath(__file__))
    pz.parametros(dims, modo=2, escala="1.0", holgura_fdm="0.00 mm")
    pz.materiales(MAT_TUERCA_8, origen="norma")
    p = pz.p

    s_e = p("s_hex_bulon_virola")
    m_e = p("m_tuerca_virola")
    di_e = p("d_nucleo_tuerca_virola")

    hex_raw = _prisma_hex(pz, "Prisma_Hex", s_e, m_e, "0 mm")
    cono_sup = pz.cono("Cono_Bisel_Sup", f"({s_e}) * 0.72", f"({s_e}) * 0.47", m_e, z="0 mm")
    cono_inf = pz.cono("Cono_Bisel_Inf", f"({s_e}) * 0.47", f"({s_e}) * 0.72", m_e, z="0 mm")
    inter1 = pz.interseccion("Hex_Bisel_1", hex_raw, cono_sup)
    inter2 = pz.interseccion("Hex_Bisel_2", inter1, cono_inf)
    aguj = pz.cil("Agujero_Rosca", f"({di_e}) / 2", f"({m_e}) + 2 mm", z="-1 mm")
    sol = pz.corte("Tuerca_Hex_M10_ISO4032_Solido", inter2, aguj)

    for aux in (hex_raw, cono_sup, cono_inf, inter1, inter2, aguj):
        aux.Visibility = False

    pz.lcs("LCS_Origen", z="0 mm")
    pz.lcs("LCS_Cara_Sup", z=m_e)
    pz.reporte_fisico(sol)
    pz.cerrar(sol, ruta)
    print("OK:", ruta)


def generar_arandela_iso7089():
    """Arandela plana serie normal forma A — IRAM 5106 / ISO 7089 (M10, 200 HV).
    Convención: cara inferior en z = 0 (LCS_Origen), cara superior en z = h (LCS_Cara_Sup).
    """
    ruta = os.path.join(DIR_COMERCIALES, "Arandelas", "Arandela_Plana_M10_ISO7089.FCStd")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    dims = [
        ("d_ext_arandela_virola", "Diámetro exterior d2 (ISO 7089 / IRAM 5106)", "20.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
        ("d_int_arandela_virola", "Diámetro interior d1 (ISO 7089 / IRAM 5106)", "10.50 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
        ("h_arandela_virola",     "Espesor nominal h (ISO 7089 / IRAM 5106)",    "2.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ]
    pz = Pieza("Arandela_Plana_M10_ISO7089", ruta_salida=ruta, ruta_script=os.path.abspath(__file__))
    pz.parametros(dims, modo=2, escala="1.0", holgura_fdm="0.00 mm")
    pz.materiales(MAT_ARANDELA_200HV, origen="norma")
    p = pz.p

    c_ext = pz.cil("Cil_Ext", f"({p('d_ext_arandela_virola')}) / 2", p("h_arandela_virola"), z="0 mm")
    c_int = pz.cil("Cil_Int", f"({p('d_int_arandela_virola')}) / 2", f"({p('h_arandela_virola')}) + 2 mm", z="-1 mm")
    sol = pz.corte("Arandela_Plana_M10_ISO7089_Solido", c_ext, c_int)

    for aux in (c_ext, c_int):
        aux.Visibility = False

    pz.lcs("LCS_Origen", z="0 mm")
    pz.lcs("LCS_Cara_Sup", z=p("h_arandela_virola"))
    pz.reporte_fisico(sol)
    pz.cerrar(sol, ruta)
    print("OK:", ruta)


def main():
    generar_tornillo_iso4017()
    generar_tuerca_iso4032()
    generar_arandela_iso7089()
    print("Bulonería normalizada IRAM-ISO generada con éxito.")


if __name__ in ("__main__", "generar_buloneria_iram_iso"):
    main()
