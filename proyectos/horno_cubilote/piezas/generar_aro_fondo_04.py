# Aro de Fondo (Anillo de Solera con Abertura Cuadrada) — Pieza 04 (Rama de Prueba)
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
    ("d_ext_aro",      "Diámetro exterior del aro (igual a Ø_ext virola Bayona)", "800.0 mm", "L", None, "usuario", "Rama prueba: Ø_ext cilindro chacarita ≈ 800 mm"),
    ("lado_abertura",  "Lado de la abertura cuadrada interior (mismo chapón)",   "400.0 mm", "L", None, "usuario", "Rama prueba: inscrito en Ø590 crisol (diag. 565,7 mm)"),
    ("e_tapa_fondo",   "Espesor axial del aro de fondo",                         "20.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B41"),
    ("ver_alias_cota", "0=valor cota | 1=nombre parámetro en plano",             "0",        "N", None, "usuario", "Conmutador plano IRAM"),
]

pz = Pieza("Aro_Fondo_04", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

r_ext_expr = f"({p('d_ext_aro')} / 2)"
lado_expr = p("lado_abertura")

cil_ext = pz.cil("Aro_Ext", r_ext_expr, p("e_tapa_fondo"), z="0 mm")
caja_int = pz.caja(
    "Aro_Cuadrado_Corte",
    lado_expr,
    lado_expr,
    f"({p('e_tapa_fondo')} + 20 mm)",
    x=f"-({lado_expr} / 2)",
    y=f"-({lado_expr} / 2)",
    z="-10 mm",
)
solido = pz.corte("Aro_Fondo_04_Solido", cil_ext, caja_int)

for aux in (cil_ext, caja_int):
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
    "PROYECTO": "Horno de Cubilote Didáctico (Rama Prueba)",
    "TITULO": "Aro de Fondo (Abertura Cuadrada)",
    "NUM_PLANO": "HC-04 - Pieza N° 04",
    "ESCALA": "1:10",
    "HOJA": "4/11",
    "FECHA": "10/12/2026",
    "MATERIAL": "Acero F-24 (Chapa 20 mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Prueba",
}

resetear_colisiones_pagina(page.Name)

# Vista Planta (BaseView para Corte A-A)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_04_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 0.10  # 1:10 -> Ø800 = 80 mm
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
v_corte.Scale = 0.10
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
        ("Abertura interior", "Cuadrada 400×400 mm (inscrita en Ø590 crisol -> 100% apoyo ladrillos)"),
        ("Rama prueba", "Ø_ext = 800 mm (diámetro exterior virola Bayona)"),
    ],
    notas_taller=[
        "El recorte cuadrado central 400×400 mm se divide en 2 mitades de 200×400 mm para las puertas.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 10.0)
_esperar_hlr_vista(doc_p, v_corte, 10.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)
agregar_ejes_simetria_iram(v_corte, es_revolucion=True, dx_ext=4.0, dy_ext=6.0, eje_h=False, eje_v=True)

d_ext = float(ss.get("d_ext_aro").Value)
lado = float(ss.get("lado_abertura").Value)
e_tf = float(ss.get("e_tapa_fondo").Value)
r_ext = d_ext / 2.0
h_l = lado / 2.0
zc = 0.5 * e_tf

# Cotas sobre Corte A-A
dim_esp = acotar_distancia_coords_iram(
    doc_p, page, v_corte, "Cota_04_Espesor",
    (-r_ext, -zc), (-r_ext, e_tf - zc),
    tipo="DistanceY", offset_x=-14.0, offset_y=0.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_esp, "e_tapa_fondo")

# Cotas en Planta: diámetro exterior y lado cuadrado interior
acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_04_Dext",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_ext,
    ang_deg=35.0, r_offset=52.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_de = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_04_Dext")),
    None,
)
vincular_alias_cota_iram(dim_de, "d_ext_aro")

dim_lh = acotar_distancia_coords_iram(
    doc_p, page, v_planta, "Cota_04_LadoH",
    (-h_l, -h_l), (h_l, -h_l),
    tipo="DistanceX", offset_x=0.0, offset_y=-28.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=12.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_lh, "lado_abertura")

dim_lv = acotar_distancia_coords_iram(
    doc_p, page, v_planta, "Cota_04_LadoV",
    (-h_l, -h_l), (-h_l, h_l),
    tipo="DistanceY", offset_x=-28.0, offset_y=0.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=12.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_lv, "lado_abertura")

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
