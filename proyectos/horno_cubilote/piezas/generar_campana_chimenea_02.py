# Campana y Transición a Chimenea — Pieza 02 — 100% Paramétrico (Sólido + Plano IRAM embebido)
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
    ("d_ext_base",     "Diámetro exterior base inferior (acople a virola)",        "970.0 mm", "L", None, "usuario", "Prototipo ensamblaje3 Sketch020 (d_externo=970)"),
    ("d_chimenea",     "Diámetro interior salida superior de chimenea",            "200.0 mm", "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B32"),
    ("l_campana",      "Altura axial de la campana cónica",                        "400.0 mm", "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B31"),
    ("e_campana",      "Espesor radial horizontal de chapa en bases",              "10.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B30"),
    ("ver_alias_cota", "0=valor cota | 1=nombre parámetro en plano",               "0",        "N", None, "usuario", "Conmutador plano IRAM"),
]

pz = Pieza("Campana_Chimenea_02", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

# Radios exterior e interior fieles a Sketch020 y Sketch021 (corrigiendo loft invertido del prototipo)
r_inf_ext = f"({p('d_ext_base')} / 2)"
r_inf_int = f"({p('d_ext_base')} / 2 - {p('e_campana')})"
r_sup_int = f"({p('d_chimenea')} / 2)"
r_sup_ext = f"({p('d_chimenea')} / 2 + {p('e_campana')})"

# Extensión de 10 mm en cada extremo del cono de corte respetando la misma generatriz (evita caras coplanares)
dr_int = f"({r_sup_int} - {r_inf_int})"
r_cut_inf = f"({r_inf_int} - {dr_int} * (10 mm / {p('l_campana')}))"
r_cut_sup = f"({r_sup_int} + {dr_int} * (10 mm / {p('l_campana')}))"

cono_ext = pz.cono("Campana_Cono_Ext", r_inf_ext, r_sup_ext, p("l_campana"), z="0 mm")
cono_int = pz.cono("Campana_Cono_Int_Corte", r_cut_inf, r_cut_sup, f"{p('l_campana')} + 20 mm", z="-10 mm")
solido = pz.corte("Campana_Chimenea_02_Solido", cono_ext, cono_int)

for aux in (cono_ext, cono_int):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular
pz.lcs("LCS_Origen")
pz.lcs("LCS_Base_Inferior", z="0 mm")
pz.lcs("LCS_Salida_Chimenea", z=p("l_campana"))

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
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

masa_kg = sol_doc.Shape.Volume * 0.00000785
masa_txt = f"{masa_kg:.1f} kg".replace(".", ",")
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (Prototipo Base)",
    "TITULO": "Campana y Transición a Chimenea",
    "NUM_PLANO": "HC-02 - Pieza N° 02",
    "ESCALA": "1:10",
    "HOJA": "2/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 (LAC)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Planta (BaseView para Corte A-A)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_02_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 0.10  # 1:10 -> Ø970 = 97 mm
v_planta.X = 115.0
v_planta.Y = 92.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

# Corte A-A vertical (IRAM 4502 / 4507)
v_corte = doc_p.addObject("TechDraw::DrawViewSection", "VP_02_Corte_AA")
page.addView(v_corte)
v_corte.Source = [sol_doc]
v_corte.BaseView = v_planta
v_corte.SectionNormal = App.Vector(0, -1, 0)
v_corte.Direction = App.Vector(0, -1, 0)
v_corte.XDirection = App.Vector(1, 0, 0)
v_corte.SectionOrigin = App.Vector(0, 0, 200)
v_corte.SectionSymbol = "A"
v_corte.ScaleType = "Custom"
v_corte.Scale = 0.10  # 1:10 -> 97 x 40 mm
v_corte.X = 115.0
v_corte.Y = 220.0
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
t_corte.Y = 266.0

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_02_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.8)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.08  # 1:12.5
v_iso.X = 325.0
v_iso.Y = 205.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_02_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 325.0
t_iso.Y = 264.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_02_Cuadro_Cotas",
    [
        ("Cantidad", "1 unidad"),
        ("Fabricación", "Chapa LAC F-24 (e=10 mm hor. / 7,3 mm norm.) rolada cónica"),
        ("Acople inferior", "Con Cuerpo_Cubilote_01 (Ø970 / Ø950) en Z = l_cubilote"),
        ("Estado prototipo", "Fiel a Sketch020/021 (corrigiendo loft invertido original)"),
    ],
    notas_taller=[
        "ATENCIÓN: Revisar espesor definitivo (3,2–4,75 mm recomendado) y brida desmontable.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 10.0)
_esperar_hlr_vista(doc_p, v_corte, 10.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)
agregar_ejes_simetria_iram(v_corte, es_revolucion=True, dx_ext=4.0, dy_ext=6.0, eje_h=False, eje_v=True)

# Lectura numérica de parámetros efectivos para posicionar cotas 2D
d_ext = float(ss.get("d_ext_base").Value)
d_chim = float(ss.get("d_chimenea").Value)
l_camp = float(ss.get("l_campana").Value)
e_camp = float(ss.get("e_campana").Value)
r_ie = d_ext / 2.0
r_ii = r_ie - e_camp
r_si = d_chim / 2.0
r_se = r_si + e_camp
zc = 0.5 * l_camp

# Cotas sobre Corte A-A
cotas_corte = [
    ("Cota_02_Altura",   (-r_ie, -zc),        (-r_ie,  l_camp - zc),  "DistanceY", -14.0,  0.0, "",  "l_campana"),
    ("Cota_02_DextBase", (-r_ie, -zc),        ( r_ie, -zc),           "DistanceX",   0.0, -12.0, "⌀", "d_ext_base"),
    ("Cota_02_DintBase", (-r_ii, -zc),        ( r_ii, -zc),           "DistanceX",   0.0, -21.0, "⌀", "d_ext_base-2*e_campana"),
    ("Cota_02_DintSup",  (-r_si, l_camp - zc),( r_si, l_camp - zc),   "DistanceX",   0.0,  10.0, "⌀", "d_chimenea"),
    ("Cota_02_DextSup",  (-r_se, l_camp - zc),( r_se, l_camp - zc),   "DistanceX",   0.0,  19.0, "⌀", "d_chimenea+2*e_campana"),
    ("Cota_02_Espesor",  ( r_si, l_camp - zc),( r_se, l_camp - zc),   "DistanceX",  16.0,  10.0, "",  "e_campana"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_corte:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_corte, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Cotas diametrales en Planta
acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_02_Planta_Dext",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_ext,
    ang_deg=35.0, r_offset=56.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_pe = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_02_Planta_Dext")),
    None,
)
vincular_alias_cota_iram(dim_pe, "d_ext_base")

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_02_Planta_Dchim",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_chim,
    ang_deg=-40.0, r_offset=28.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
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
print(f"Generado con éxito (sólido + plano): {SALIDA}")
