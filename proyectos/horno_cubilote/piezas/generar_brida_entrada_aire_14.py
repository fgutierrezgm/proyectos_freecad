# Brida Plana Deslizante (Slip-On) Entrada Tangencial de Aire — Pieza 14 — 100% Paramétrico (SSOT Marimo + Plano IRAM + Soldadura IRAM 4536)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_brida_entrada_aire_14.py
import math
import os
import sys
import time
import FreeCAD as App

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", "pieza.py")))
RAIZ = AQUI
while RAIZ != os.path.dirname(RAIZ) and not os.path.isdir(os.path.join(RAIZ, "_herramientas")):
    RAIZ = os.path.dirname(RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "_herramientas"))
from fc_helpers import Pieza
from planos_iram import (
    asegurar_plantillas_iram,
    configurar_preferencias_techdraw_iram,
    estilizar_vista_iram,
    acotar_distancia_coords_iram,
    acotar_diametro_exacto_iram,
    agregar_ejes_simetria_iram,
    agregar_circulo_centros_iram,
    agregar_simbolo_soldadura_iram,
    crear_cuadro_cotas_editable_iram,
    vincular_alias_cota_iram,
    resetear_colisiones_pagina,
    _esperar_hlr_vista,
)

MODO_DISENO = 2  # 2 = CNC / Planos (calderería)
SALIDA = os.path.join(AQUI, "Brida_Entrada_Aire_14.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (IRAM-IAS U 500-42 / Chapa LAC 1/4\")",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.58, 0.62, 0.68),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("d_ext_brida_aire",          "Diámetro exterior de brida entrada tangencial de aire",          "220.88 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("d_int_brida_aire",          "Diámetro interior de calce slip-on (soldada a conducto aire)",   "141.38 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("dbc_brida_aire",            "Diámetro del círculo de centros de bulones (DBC)",               "180.88 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("e_brida_aire",              "Espesor axial de brida de entrada de aire (Chapa LAC 1/4\")",    "6.35 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("n_bulones_brida_aire",      "Cantidad de bulones pasantes en corona",                         "8",         "N", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("d_bulon_brida_aire",        "Diámetro nominal de bulonería M8 cl. 8.8",                       "8.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("d_agujero_brida_aire",      "Diámetro de taladros pasantes (ISO 273 serie media)",            "9.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("ang_desfase_bulones_aire",  "Desfase angular inicial de bulones [deg]",                       "22.5",      "N", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("cateto_soldadura_brida_sec","Cateto z de soldadura de filete perimetral (IRAM 4536)",         "4.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ("ver_alias_cota",            "0=valor cota | 1=nombre parámetro en plano",                     "0",         "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Brida_Entrada_Aire_14", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

cil_ext = pz.cil("Brida_Aire_Ext", f"({p('d_ext_brida_aire')} / 2)", p("e_brida_aire"), z="0 mm")
cil_int = pz.cil("Brida_Aire_Int_Corte", f"({p('d_int_brida_aire')} / 2)", f"({p('e_brida_aire')} + 20 mm)", z="-10 mm")
anillo = pz.corte("Brida_Aire_Anillo", cil_ext, cil_int)

n_bul_val = max(4, int(round(float(pz.hoja.get("n_bulones_brida_aire")))))
r_ag_expr = f"({p('d_agujero_brida_aire')} / 2)"
h_ag_expr = f"({p('e_brida_aire')} + 20 mm)"
r_dbc_expr = f"({p('dbc_brida_aire')} / 2)"

taladros = []
for k in range(n_bul_val):
    ang_expr = f"({p('ang_desfase_bulones_aire')} + {k} * 360 / {p('n_bulones_brida_aire')}) * 1 deg"
    t_k = pz.cil(
        f"Taladro_Aire_{k + 1:02d}",
        r_ag_expr,
        h_ag_expr,
        x=f"({r_dbc_expr} * cos({ang_expr}))",
        y=f"({r_dbc_expr} * sin({ang_expr}))",
        z="-10 mm",
    )
    taladros.append(t_k)

corona_aguj = pz.fusion("Corona_Taladros_Aire", taladros)
solido = pz.corte("Brida_Entrada_Aire_14_Solido", anillo, corona_aguj)

for aux in (cil_ext, cil_int, anillo, corona_aguj, *taladros):
    aux.Visibility = False

pz.lcs("LCS_Origen")
pz.lcs("LCS_Cara_Junta", z="0 mm")
pz.lcs("LCS_Cara_Soldadura", z=p("e_brida_aire"))

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd (con símbolo de soldadura IRAM 4536)
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Brida_Entrada_Aire_14_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_14_Brida_Entrada_Aire")
page.Label = "Plano_14_Brida_Entrada_Aire"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_14_Brida_Entrada_Aire")
tpl.Template = rutas_tpl["A3"]
page.Template = tpl

d_ext = float(ss.get("d_ext_brida_aire").Value)
d_int = float(ss.get("d_int_brida_aire").Value)
dbc = float(ss.get("dbc_brida_aire").Value)
e_br = float(ss.get("e_brida_aire").Value)
n_bul = int(round(float(ss.get("n_bulones_brida_aire"))))
d_bul = float(ss.get("d_bulon_brida_aire").Value)
d_ag = float(ss.get("d_agujero_brida_aire").Value)
ang_ini = float(ss.get("ang_desfase_bulones_aire"))
z_sold = float(ss.get("cateto_soldadura_brida_sec").Value)
r_ext = d_ext / 2.0
r_int = d_int / 2.0
r_dbc = dbc / 2.0
zc = 0.5 * e_br

sc_p = 0.40 if d_ext <= 260.0 else 0.20  # 1:2.5 para Ø220.9 (= 88.4 mm)
masa_kg = sol_doc.Shape.Volume * 0.00000785
masa_txt = f"{masa_kg:.2f} kg".replace(".", ",")
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
    "TITULO": "Brida Entrada de Aire (Slip-On Soldada)",
    "NUM_PLANO": "HC-14 - Pieza N° 14",
    "ESCALA": "1:2,5" if sc_p > 0.30 else "1:5",
    "HOJA": "14/14",
    "FECHA": "17/12/2026",
    "MATERIAL": f"Acero F-24 (Chapa {e_br:.2f} mm)",
    "TOL_GRAL": "ISO 2768-mK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Marimo",
}

resetear_colisiones_pagina(page.Name)

v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_14_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = sc_p
v_planta.X = 115.0
v_planta.Y = 112.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

v_corte = doc_p.addObject("TechDraw::DrawViewSection", "VP_14_Corte_AA")
page.addView(v_corte)
v_corte.Source = [sol_doc]
v_corte.BaseView = v_planta
v_corte.SectionNormal = App.Vector(0, -1, 0)
v_corte.Direction = App.Vector(0, -1, 0)
v_corte.XDirection = App.Vector(1, 0, 0)
v_corte.SectionOrigin = App.Vector(0, 0, zc)
v_corte.SectionSymbol = "A"
v_corte.ScaleType = "Custom"
v_corte.Scale = sc_p
v_corte.X = 115.0
v_corte.Y = 232.0
v_corte.Caption = ""
v_corte.CutSurfaceDisplay = "PatHatch"
v_corte.NameGeomPattern = "Diagonal4"
v_corte.HatchScale = 0.5
estilizar_vista_iram(v_corte, mostrar_ocultas=False, mostrar_centros=False)

t_corte = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_14_Corte_AA")
page.addView(t_corte)
t_corte.Text = ["CORTE A-A (INDICA SOLDADURA PERIMETRAL)"]
t_corte.Font = "osifont"
t_corte.TextSize = 3.5
t_corte.X = 115.0
t_corte.Y = 272.0

v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_14_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.85)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = sc_p * 0.72
v_iso.X = 335.0
v_iso.Y = 212.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_14_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 335.0
t_iso.Y = 266.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_14_Cuadro_Cotas",
    [
        ("Cantidad", "1 unidad (+ 1 contra-brida en ducto soplador / precalentador)"),
        ("Fabricación", f"Corte CNC en Chapa LAC F-24 e={e_br:.2f} mm (cara junta plana Z=0)"),
        ("UNIÓN SOLDADA", f"SOLDAR PERIMETRALMENTE al conducto de Caja_Viento_09: filete continuo z={z_sold:.0f} mm (IRAM 4536 / E7018)"),
        ("Bulonería", f"{n_bul}× M{d_bul:.0f}×25 cl. 8.8 (Ø{d_ag:.1f} sobre DBC Ø{dbc:.1f}, desfase {ang_ini:.1f}°) + junta estanca"),
    ],
    notas_taller=[
        "Acopla de forma desmontable el ventilador radial Chicago Blower o un futuro módulo precalentador de aire.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 12.0)
_esperar_hlr_vista(doc_p, v_corte, 12.0)

agregar_circulo_centros_iram(
    v_planta,
    d_dbc=dbc,
    n_aguj=n_bul,
    ang_ini_deg=ang_ini,
    cx_math=0.0,
    cy_math=0.0,
    incluir_cruz=True,
    radio_ext_cruz=6.0,
)
agregar_ejes_simetria_iram(v_corte, es_revolucion=True, dx_ext=4.0, dy_ext=6.0, eje_h=False, eje_v=True)

agregar_simbolo_soldadura_iram(
    doc_p,
    page,
    v_corte,
    "14_Brida_Aire",
    pt_ancla_2d=(r_int, e_br - zc),
    dx_codo_mm=22.0,
    dy_codo_mm=16.0,
    largo_ref_mm=26.0,
    lado_flecha={"tipo": "fillet", "izq": f"z{z_sold:.0f}"},
    lado_opuesto={"tipo": "bead", "izq": "sello"},
    perimetral=True,
    cola_txt="IRAM 4536 / E7018 (SOLDAR A CAJA VIENTO)",
)

dim_esp = acotar_distancia_coords_iram(
    doc_p, page, v_corte, "Cota_14_Espesor",
    (-r_ext, -zc), (-r_ext, e_br - zc),
    tipo="DistanceY", offset_x=-15.0, offset_y=0.0,
    prefijo_txt="", fmt="%.2f",
    tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_esp, "e_brida_aire")

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_14_Dext",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_ext,
    ang_deg=42.0, r_offset=58.0, cantidad=1, fmt="%.1f", despejar_colisiones=True,
)
dim_de = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_14_Dext")),
    None,
)
vincular_alias_cota_iram(dim_de, "d_ext_brida_aire")

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_14_Dint",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_int,
    ang_deg=-42.0, r_offset=58.0, cantidad=1, fmt="%.1f", despejar_colisiones=True,
)
dim_di = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_14_Dint")),
    None,
)
vincular_alias_cota_iram(dim_di, "d_int_brida_aire")

dim_dbc = acotar_distancia_coords_iram(
    doc_p, page, v_planta, "Cota_14_DBC",
    (-r_dbc, 0.0), (r_dbc, 0.0),
    tipo="DistanceX", offset_x=0.0, offset_y=-58.0,
    prefijo_txt="DBC ⌀", fmt="%.1f",
    tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_dbc, "dbc_brida_aire")

ang_h = math.radians(180.0 - ang_ini)
xh = r_dbc * math.cos(ang_h)
yh = r_dbc * math.sin(ang_h)
acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_14_Aguj",
    cx_math=xh, cy_math=yh, d_objetivo=d_ag,
    ang_deg=145.0, r_offset=28.0, cantidad=n_bul, fmt="%.1f", despejar_colisiones=True,
)
dim_ag = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_14_Aguj")),
    None,
)
vincular_alias_cota_iram(dim_ag, f"{n_bul}×d_agujero_brida_aire")

doc_p.recompute()
time.sleep(2.0)
for o in doc_p.Objects:
    if o.isDerivedFrom("TechDraw::DrawViewDimension"):
        o.touch()
doc_p.recompute()
time.sleep(1.0)
doc_p.save()
App.closeDocument(doc_p.Name)
print(f"Generado con éxito (sólido + plano + soldadura IRAM 4536): {SALIDA}")
