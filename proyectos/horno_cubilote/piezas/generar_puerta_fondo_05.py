# Media Puerta Abatible de Fondo (Rectangular de Chapón Cuadrado) — Pieza 05 (Rama de Prueba)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_puerta_fondo_05.py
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
    agregar_ejes_simetria_iram,
    crear_cuadro_cotas_editable_iram,
    vincular_alias_cota_iram,
    resetear_colisiones_pagina,
    _esperar_hlr_vista,
)

MODO_DISENO = 2  # 2 = CNC / Planos (calderería)
SALIDA = os.path.join(AQUI, "Puerta_Fondo_05.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (IRAM-IAS U 500-42 / Chapa Gruesa LAC)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.38, 0.41, 0.46),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("lado_abertura",  "Lado de la abertura cuadrada (largo Y de cada hoja)",  "400.0 mm", "L", None, "usuario", "Rama prueba: mismo chapón 400×400 de Aro_Fondo_04"),
    ("e_tapa_fondo",   "Espesor de la chapa de la puerta de fondo",            "20.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B41"),
    ("d_oreja_fondo",  "Distancia X desde borde de encuentro a la traba",      "50.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B42"),
    ("ancho_traba",    "Ancho exterior (Y) de la horquilla de traba",          "32.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Sketch034 (Y=-16..+16)"),
    ("alto_traba",     "Altura exterior (Z) de la horquilla bajo la puerta",   "11.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Sketch034 (Z=-11..0)"),
    ("e_traba",        "Espesor de pared de la horquilla de traba",            "2.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Sketch034"),
    ("prof_traba",     "Ancho axial (X) de la horquilla de traba",             "10.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Pad013 (Length=10)"),
    ("ver_alias_cota", "0=valor cota | 1=nombre parámetro en plano",           "0",        "N", None, "usuario", "Conmutador plano IRAM"),
]

pz = Pieza("Puerta_Fondo_05", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

ancho_x = f"({p('lado_abertura')} / 2)"
largo_y = p("lado_abertura")

# --- 1. Media hoja rectangular (X in [0, lado/2], Y in [-lado/2, +lado/2], Z in [0, e_tapa_fondo])
hoja = pz.caja(
    "Hoja_Rectangular",
    ancho_x,
    largo_y,
    p("e_tapa_fondo"),
    x="0 mm",
    y=f"-({largo_y} / 2)",
    z="0 mm",
)

# --- 2. Horquilla de traba inferior en U
traba_ext = pz.caja(
    "Traba_Ext",
    p("prof_traba"),
    p("ancho_traba"),
    f"({p('alto_traba')} + 1 mm)",
    x=p("d_oreja_fondo"),
    y=f"-({p('ancho_traba')} / 2)",
    z=f"-({p('alto_traba')})",
)
traba_hueco = pz.caja(
    "Traba_Hueco",
    f"({p('prof_traba')} + 4 mm)",
    f"({p('ancho_traba')} - 2 * {p('e_traba')})",
    f"({p('alto_traba')} - {p('e_traba')} + 1 mm)",
    x=f"({p('d_oreja_fondo')} - 2 mm)",
    y=f"-({p('ancho_traba')} / 2 - {p('e_traba')})",
    z=f"-({p('alto_traba')} - {p('e_traba')})",
)
traba_u = pz.corte("Horquilla_Traba", traba_ext, traba_hueco)

solido = pz.fusion("Puerta_Fondo_05_Solido", [hoja, traba_u])

for aux in (hoja, traba_ext, traba_hueco, traba_u):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular (2 instancias simétricas en torno a Z)
pz.lcs("LCS_Origen")
pz.lcs("LCS_Encuentro_Central", x="0 mm", y="0 mm", z="0 mm")
pz.lcs("LCS_Borde_Bisagra", x=ancho_x, y="0 mm", z="0 mm")
pz.lcs("LCS_Traba", x=f"({p('d_oreja_fondo')} + {p('prof_traba')} / 2)", y="0 mm", z=f"-({p('alto_traba')} / 2)")

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Puerta_Fondo_05_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_05_Puerta_Fondo")
page.Label = "Plano_05_Puerta_Fondo"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_05_Puerta_Fondo")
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
    "TITULO": "Media Puerta Rectangular de Fondo",
    "NUM_PLANO": "HC-05 - Pieza N° 05",
    "ESCALA": "1:5",
    "HOJA": "5/11",
    "FECHA": "10/12/2026",
    "MATERIAL": "Acero F-24 (Chapa 20 mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Prueba",
}

resetear_colisiones_pagina(page.Name)

v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_05_Vista_Inferior")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, -1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 0.20  # 1:5 -> 250x500 = 50x100 mm
v_planta.X = 95.0
v_planta.Y = 128.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

t_planta = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_05_Inferior")
page.addView(t_planta)
t_planta.Text = ["VISTA INFERIOR (1:5)"]
t_planta.Font = "osifont"
t_planta.TextSize = 3.5
t_planta.X = 95.0
t_planta.Y = 66.0

v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_05_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 0.20
v_frente.X = 95.0
v_frente.Y = 236.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_05_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, -0.8)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.14
v_iso.X = 330.0
v_iso.Y = 205.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_05_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA INFERIOR"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 330.0
t_iso.Y = 264.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_05_Cuadro_Cotas",
    [
        ("Cantidad", "2 unidades por cubilote (simétricas)"),
        ("Fabricación", "Chapa LAC F-24 e=20 mm (mitad del chapón 400×400 de Aro_Fondo_04)"),
        ("Traba inferior", "Horquilla U 32×11×10 mm (e=2 mm) a X=50 mm del encuentro"),
        ("Rama prueba", "Tapa rectangular 200×400 mm coincidente con abertura cuadrada"),
    ],
    notas_taller=[
        "Corte recto de 200×400 mm extraído directamente del recorte central de Aro_Fondo_04.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 10.0)
_esperar_hlr_vista(doc_p, v_frente, 10.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=False, dx_ext=5.0, dy_ext=4.0, eje_h=True, eje_v=False)

lado = float(ss.get("lado_abertura").Value)
ax = lado / 2.0
hy = lado / 2.0
e_tf = float(ss.get("e_tapa_fondo").Value)
d_or = float(ss.get("d_oreja_fondo").Value)
al_t = float(ss.get("alto_traba").Value)

xc_pl = 0.5 * ax
zc_fr = 0.5 * (e_tf - al_t)

cotas_pl = [
    ("Cota_05_Largo",     (-xc_pl, -hy),       (-xc_pl, hy),         "DistanceY", -14.0,  0.0, "", "lado_abertura"),
    ("Cota_05_Ancho",     (-xc_pl, -hy),       (ax - xc_pl, -hy),    "DistanceX",   0.0, -14.0, "", "lado_abertura/2"),
    ("Cota_05_DistTraba", (-xc_pl, 0.0),       (d_or - xc_pl, 0.0),  "DistanceX",   0.0,  16.0, "", "d_oreja_fondo"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_pl:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_planta, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

cotas_fr = [
    ("Cota_05_Espesor",   (ax - xc_pl, 0.0 - zc_fr),   (ax - xc_pl, e_tf - zc_fr),  "DistanceY",  12.0, 0.0, "", "e_tapa_fondo"),
    ("Cota_05_AltoTraba", (d_or - xc_pl, -al_t - zc_fr),(d_or - xc_pl, 0.0 - zc_fr), "DistanceY", -14.0, 0.0, "", "alto_traba"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_fr:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_frente, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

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
