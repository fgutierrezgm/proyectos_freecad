# Aro de Fondo (Anillo de Solera) — Pieza 04 — 100% Paramétrico (Sólido + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_aro_fondo_04.py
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
SALIDA = os.path.join(AQUI, "Aro_Fondo_04.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (IRAM-IAS U 500-42 / Chapa Gruesa LAC)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.48, 0.50, 0.54),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("d_interno",       "Diámetro interior libre (abertura descarga fondo)", "800.0 mm", "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B4"),
    ("e_recubrimiento", "Ancho radial de la corona (apoyo refractario)",     "75.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B6"),
    ("e_tapa_fondo",    "Espesor axial del aro de fondo",                    "20.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B41"),
    ("ver_alias_cota",  "0=valor cota | 1=nombre parámetro en plano",        "0",        "N", None, "usuario", "Conmutador plano IRAM"),
]

pz = Pieza("Aro_Fondo_04", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

r_int_expr = f"({p('d_interno')} / 2)"
r_ext_expr = f"({p('d_interno')} / 2 + {p('e_recubrimiento')})"

cil_ext = pz.cil("Aro_Ext", r_ext_expr, p("e_tapa_fondo"), z="0 mm")
cil_int = pz.cil("Aro_Int_Corte", r_int_expr, f"{p('e_tapa_fondo')} + 20 mm", z="-10 mm")
solido = pz.corte("Aro_Fondo_04_Solido", cil_ext, cil_int)

for aux in (cil_ext, cil_int):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular
pz.lcs("LCS_Origen")
pz.lcs("LCS_Cara_Inferior", z="0 mm")
pz.lcs("LCS_Cara_Superior", z=p("e_tapa_fondo"))

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Aro_Fondo_04_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_04_Aro_Fondo")
page.Label = "Plano_04_Aro_Fondo"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_04_Aro_Fondo")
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
    "TITULO": "Aro de Fondo (Anillo de Solera)",
    "NUM_PLANO": "HC-04 - Pieza N° 04",
    "ESCALA": "1:10",
    "HOJA": "4/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 (Chapa 20 mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Planta (BaseView para Corte A-A)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_04_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 0.10  # 1:10 -> Ø950 = 95 mm
v_planta.X = 115.0
v_planta.Y = 105.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

# Corte A-A vertical
v_corte = doc_p.addObject("TechDraw::DrawViewSection", "VP_04_Corte_AA")
page.addView(v_corte)
v_corte.Source = [sol_doc]
v_corte.BaseView = v_planta
v_corte.SectionNormal = App.Vector(0, -1, 0)
v_corte.Direction = App.Vector(0, -1, 0)
v_corte.XDirection = App.Vector(1, 0, 0)
v_corte.SectionOrigin = App.Vector(0, 0, 10)
v_corte.SectionSymbol = "A"
v_corte.ScaleType = "Custom"
v_corte.Scale = 0.10  # 1:10
v_corte.X = 115.0
v_corte.Y = 228.0
v_corte.Caption = ""
v_corte.CutSurfaceDisplay = "PatHatch"
v_corte.NameGeomPattern = "Diagonal4"
v_corte.HatchScale = 0.5
estilizar_vista_iram(v_corte, mostrar_ocultas=False, mostrar_centros=False)

t_corte = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_04_Corte_AA")
page.addView(t_corte)
t_corte.Text = ["CORTE A-A"]
t_corte.Font = "osifont"
t_corte.TextSize = 4.0
t_corte.X = 115.0
t_corte.Y = 262.0

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_04_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.9)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.08
v_iso.X = 325.0
v_iso.Y = 200.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_04_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 325.0
t_iso.Y = 258.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_04_Cuadro_Cotas",
    [
        ("Cantidad", "1 unidad"),
        ("Fabricación", "Corte plasma/oxicorte CNC en chapa LAC F-24 e=20 mm"),
        ("Acople", "Interior base Cuerpo_Cubilote_01 (Ø950) | Paso Puerta_Fondo_05 (Ø800)"),
        ("Estado prototipo", "Fiel a Body012 — Ver FICHA_aro_fondo_04.md (ala exterior y holgura)"),
    ],
    notas_taller=[
        "Aprovechar el disco central Ø800 recortado para fabricar las 2 medias puertas de fondo.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 10.0)
_esperar_hlr_vista(doc_p, v_corte, 10.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)
agregar_ejes_simetria_iram(v_corte, es_revolucion=True, dx_ext=4.0, dy_ext=6.0, eje_h=False, eje_v=True)

d_int = float(ss.get("d_interno").Value)
e_rec = float(ss.get("e_recubrimiento").Value)
e_tf = float(ss.get("e_tapa_fondo").Value)
d_ext = d_int + 2.0 * e_rec
r_int = d_int / 2.0
r_ext = d_ext / 2.0
zc = 0.5 * e_tf

# Cotas sobre Corte A-A
cotas_corte = [
    ("Cota_04_Espesor", (-r_ext, -zc), (-r_ext,  e_tf - zc), "DistanceY", -14.0,  0.0, "", "e_tapa_fondo"),
    ("Cota_04_Ancho",   ( r_int,  zc), ( r_ext,  zc),        "DistanceX",   0.0, 12.0, "", "e_recubrimiento"),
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
    doc_p, page, v_planta, "Cota_04_Dext",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_ext,
    ang_deg=35.0, r_offset=56.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_de = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_04_Dext")),
    None,
)
vincular_alias_cota_iram(dim_de, "d_interno+2*e_recubrimiento")

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_04_Dint",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_int,
    ang_deg=-40.0, r_offset=34.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_di = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_04_Dint")),
    None,
)
vincular_alias_cota_iram(dim_di, "d_interno")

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
