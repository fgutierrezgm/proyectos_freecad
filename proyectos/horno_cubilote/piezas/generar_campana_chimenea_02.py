# Campana y Transición a Chimenea (con Pollera Inferior y Cuello Superior para Bridas Soldadas) — Pieza 02 — 100% Paramétrico (SSOT Marimo + Plano IRAM + Soldadura IRAM 4536)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_campana_chimenea_02.py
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
    agregar_simbolo_soldadura_iram,
    crear_cuadro_cotas_editable_iram,
    vincular_alias_cota_iram,
    resetear_colisiones_pagina,
    _esperar_hlr_vista,
)

MODO_DISENO = 2  # 2 = CNC / Planos (calderería)
SALIDA = os.path.join(AQUI, "Campana_Chimenea_02.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (IRAM-IAS U 500-42 / SAE 1010)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.36, 0.39, 0.43),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("d_ext_virola",             "Diámetro exterior base inferior (acople a virola)",             "454.40 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[comparativa-cubilotes-didacticos-construidos]]"),
    ("d_chimenea",               "Diámetro interior salida superior de chimenea",                 "160.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[chimenea-y-arrestallamas]]"),
    ("h_pollera_campana",        "Pollera cilíndrica inferior para soldar Brida_Virola_12",       "25.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ("l_campana",                "Altura axial del tramo cónico de transición",                   "350.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[chimenea-y-arrestallamas]]"),
    ("h_cuello_chimenea",        "Cuello cilíndrico superior para soldar Brida_Chimenea_13",      "60.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[chimenea-y-arrestallamas]]"),
    ("e_campana",                "Espesor radial horizontal de chapa en bases y cuellos",         "3.20 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[chimenea-y-arrestallamas]]"),
    ("cateto_soldadura_brida",   "Cateto z soldadura perimetral Brida_Virola_12 (IRAM 4536)",     "5.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ("cateto_soldadura_brida_sec","Cateto z soldadura perimetral Brida_Chimenea_13 (IRAM 4536)",  "4.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ("ver_alias_cota",           "0=valor cota | 1=nombre parámetro en plano",                    "0",         "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Campana_Chimenea_02", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

r_inf_ext = f"({p('d_ext_virola')} / 2)"
r_inf_int = f"({p('d_ext_virola')} / 2 - {p('e_campana')})"
r_sup_int = f"({p('d_chimenea')} / 2)"
r_sup_ext = f"({p('d_chimenea')} / 2 + {p('e_campana')})"
z_cono_ini = p("h_pollera_campana")
z_cuello_ini = f"({p('h_pollera_campana')} + {p('l_campana')})"
h_tot_expr = f"({p('h_pollera_campana')} + {p('l_campana')} + {p('h_cuello_chimenea')})"

# --- 1. Envolvente exterior: pollera cilíndrica inf. + cono truncado + cuello cilíndrico sup.
pollera_ext = pz.cil("Campana_Pollera_Ext", r_inf_ext, p("h_pollera_campana"), z="0 mm")
cono_ext = pz.cono("Campana_Cono_Ext", r_inf_ext, r_sup_ext, p("l_campana"), z=z_cono_ini)
cuello_ext = pz.cil("Campana_Cuello_Ext", r_sup_ext, p("h_cuello_chimenea"), z=z_cuello_ini)
ext_unido = pz.fusion("Campana_Ext_Unida", [pollera_ext, cono_ext, cuello_ext])

# --- 2. Vaciado interior continuo (proyectado 10 mm fuera de ambos extremos para corte limpio)
pollera_int = pz.cil("Campana_Pollera_Int", r_inf_int, f"({p('h_pollera_campana')} + 10 mm)", z="-10 mm")
cono_int = pz.cono("Campana_Cono_Int", r_inf_int, r_sup_int, p("l_campana"), z=z_cono_ini)
cuello_int = pz.cil("Campana_Cuello_Int", r_sup_int, f"({p('h_cuello_chimenea')} + 10 mm)", z=z_cuello_ini)
int_unido = pz.fusion("Campana_Int_Unido", [pollera_int, cono_int, cuello_int])

solido = pz.corte("Campana_Chimenea_02_Solido", ext_unido, int_unido)

for aux in (pollera_ext, cono_ext, cuello_ext, ext_unido, pollera_int, cono_int, cuello_int, int_unido):
    aux.Visibility = False

pz.lcs("LCS_Origen")
pz.lcs("LCS_Base_Inferior", z="0 mm")
pz.lcs("LCS_Salida_Chimenea", z=h_tot_expr)

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd (con símbolos de soldadura IRAM 4536)
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Campana_Chimenea_02_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_02_Campana_Chimenea")
page.Label = "Plano_02_Campana_Chimenea"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_02_Campana_Chimenea")
tpl.Template = rutas_tpl["A3"]
page.Template = tpl

d_ext = float(ss.get("d_ext_virola").Value)
d_chim = float(ss.get("d_chimenea").Value)
h_pol = float(ss.get("h_pollera_campana").Value)
l_camp = float(ss.get("l_campana").Value)
h_cue = float(ss.get("h_cuello_chimenea").Value)
e_camp = float(ss.get("e_campana").Value)
z_sold_inf = float(ss.get("cateto_soldadura_brida").Value)
z_sold_sup = float(ss.get("cateto_soldadura_brida_sec").Value)
h_tot = h_pol + l_camp + h_cue
r_ie = d_ext / 2.0
r_si = d_chim / 2.0
r_se = r_si + e_camp
zc = 0.5 * h_tot

masa_kg = sol_doc.Shape.Volume * 0.00000785
masa_txt = f"{masa_kg:.1f} kg".replace(".", ",")
sc_p = 0.20 if (d_ext <= 550.0 and h_tot <= 500.0) else 0.10
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
    "TITULO": "Campana y Transición (Pollera + Cuello)",
    "NUM_PLANO": "HC-02 - Pieza N° 02",
    "ESCALA": "1:5" if sc_p >= 0.15 else "1:10",
    "HOJA": "2/14",
    "FECHA": "17/12/2026",
    "MATERIAL": f"Acero F-24 (e={e_camp:.1f} mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Marimo",
}

resetear_colisiones_pagina(page.Name)

v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_02_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = sc_p
v_planta.X = 115.0
v_planta.Y = 82.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

v_corte = doc_p.addObject("TechDraw::DrawViewSection", "VP_02_Corte_AA")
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
v_corte.Y = 208.0
v_corte.Caption = ""
v_corte.CutSurfaceDisplay = "PatHatch"
v_corte.NameGeomPattern = "Diagonal4"
v_corte.HatchScale = 0.5
estilizar_vista_iram(v_corte, mostrar_ocultas=False, mostrar_centros=False)

t_corte = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_02_Corte_AA")
page.addView(t_corte)
t_corte.Text = ["CORTE A-A"]
t_corte.Font = "osifont"
t_corte.TextSize = 4.0
t_corte.X = 115.0
t_corte.Y = 278.0

v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_02_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.8)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = sc_p * 0.65
v_iso.X = 335.0
v_iso.Y = 212.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_02_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 335.0
t_iso.Y = 268.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_02_Cuadro_Cotas",
    [
        ("Cantidad", "1 unidad"),
        ("Fabricación", f"Chapa LAC F-24 e={e_camp:.2f} mm: pollera {h_pol:.0f} + cono {l_camp:.0f} + cuello {h_cue:.0f} (H={h_tot:.0f} mm)"),
        ("BRIDA INFERIOR", f"SOLDAR Brida_Virola_12 sobre pollera Ø{d_ext:.1f} (enrasada Z=0): filete z={z_sold_inf:.0f} mm (IRAM 4536)"),
        ("BRIDA SUPERIOR", f"SOLDAR Brida_Chimenea_13 sobre cuello Ø{2*r_se:.1f} (enrasada tope): filete z={z_sold_sup:.0f} mm (IRAM 4536)"),
    ],
    notas_taller=[
        "Sincronizado con Marimo (MC_01). Soldar ambas bridas perimetralmente con electrodo E7018 / MIG ER70S-6.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 10.0)
_esperar_hlr_vista(doc_p, v_corte, 10.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)
agregar_ejes_simetria_iram(v_corte, es_revolucion=True, dx_ext=4.0, dy_ext=6.0, eje_h=False, eje_v=True)

# Símbolos normativos IRAM 4536 de soldadura de bridas en pollera inferior y cuello superior
agregar_simbolo_soldadura_iram(
    doc_p,
    page,
    v_corte,
    "02_Brida_Inferior",
    pt_ancla_2d=(r_ie, h_pol * 0.5 - zc),
    dx_codo_mm=18.0,
    dy_codo_mm=8.0,
    largo_ref_mm=24.0,
    lado_flecha={"tipo": "fillet", "izq": f"z{z_sold_inf:.0f}"},
    lado_opuesto={"tipo": "bead", "izq": "sello"},
    perimetral=True,
    cola_txt="SOLDAR Brida_Virola_12",
)
agregar_simbolo_soldadura_iram(
    doc_p,
    page,
    v_corte,
    "02_Brida_Superior",
    pt_ancla_2d=(r_se, h_tot - 0.3 * h_cue - zc),
    dx_codo_mm=22.0,
    dy_codo_mm=10.0,
    largo_ref_mm=24.0,
    lado_flecha={"tipo": "fillet", "izq": f"z{z_sold_sup:.0f}"},
    lado_opuesto={"tipo": "bead", "izq": "sello"},
    perimetral=True,
    cola_txt="SOLDAR Brida_Chimenea_13",
)

cotas_corte = [
    ("Cota_02_AlturaTot", (-r_ie, -zc),                 (-r_ie, h_tot - zc),       "DistanceY", -22.0,  0.0, "",  "h_total_campana"),
    ("Cota_02_Pollera",   (-r_ie, -zc),                 (-r_ie, h_pol - zc),       "DistanceY", -11.0,  0.0, "",  "h_pollera_campana"),
    ("Cota_02_Cuello",    (-r_se, h_pol + l_camp - zc), (-r_se, h_tot - zc),       "DistanceY", -14.0,  0.0, "",  "h_cuello_chimenea"),
    ("Cota_02_DextBase",  (-r_ie, -zc),                 ( r_ie, -zc),              "DistanceX",   0.0, -10.0, "⌀", "d_ext_virola"),
    ("Cota_02_DintSup",   (-r_si, h_tot - zc),          ( r_si, h_tot - zc),       "DistanceX",   0.0,  10.0, "⌀", "d_chimenea"),
    ("Cota_02_DextSup",   (-r_se, h_tot - zc),          ( r_se, h_tot - zc),       "DistanceX",   0.0,  18.0, "⌀", "d_chimenea+2*e_campana"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_corte:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_corte, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.1f" if nm_c == "Cota_02_DextBase" else "%.0f",
        tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_02_Planta_Dext",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_ext,
    ang_deg=35.0, r_offset=56.0, cantidad=1, fmt="%.1f", despejar_colisiones=True,
)
dim_pe = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_02_Planta_Dext")),
    None,
)
vincular_alias_cota_iram(dim_pe, "d_ext_virola")

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_02_Planta_Dchim",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_chim,
    ang_deg=-40.0, r_offset=30.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_pc = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_02_Planta_Dchim")),
    None,
)
vincular_alias_cota_iram(dim_pc, "d_chimenea")

doc_p.recompute()
time.sleep(2.0)
for o in doc_p.Objects:
    if o.isDerivedFrom("TechDraw::DrawViewDimension"):
        o.touch()
doc_p.recompute()
time.sleep(1.0)
doc_p.save()
App.closeDocument(doc_p.Name)
print(f"Generado con éxito (sólido + plano + soldaduras IRAM 4536): {SALIDA}")
