# Tapa de Boca de Carga (Compuerta + Agarre) — Pieza 10 — 100% Paramétrico (Sólido + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_tapa_boca_carga_10.py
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
    agregar_ejes_simetria_iram,
    crear_cuadro_cotas_editable_iram,
    vincular_alias_cota_iram,
    resetear_colisiones_pagina,
    _esperar_hlr_vista,
)

MODO_DISENO = 2  # 2 = CNC / Planos (calderería)
SALIDA = os.path.join(AQUI, "Tapa_Boca_Carga_10.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (Chapa Rolada e=10 mm + Pomo)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.34, 0.37, 0.42),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("d_ext_virola",   "Diámetro exterior de curvatura de la tapa",           "970.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Slice_child1 (R_ext=485)"),
    ("e_tapa",         "Espesor radial de la chapa de la tapa",               "10.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Slice_child1 (R_int=475)"),
    ("l_boca_carga",   "Ancho proyectado (X) y altura (Z) de la compuerta",   "400.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B16"),
    ("l_agarre",       "Longitud radial total del pomo de agarre",            "55.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Sketch024..028"),
    ("d_agarre_ext",   "Diámetro de base y cabeza del pomo",                  "50.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Sketch024/026/027"),
    ("d_agarre_cint",  "Diámetro de cintura del pomo",                        "30.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Sketch025"),
    ("dx_agarre",      "Desplazamiento lateral (-X) del pomo desde el centro",   "140.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Body011"),
    ("ver_alias_cota", "0=valor cota | 1=nombre parámetro en plano",          "0",         "N", None, "usuario", "Conmutador plano IRAM"),
]

pz = Pieza("Tapa_Boca_Carga_10", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

r_ext = f"({p('d_ext_virola')} / 2)"
r_int = f"({p('d_ext_virola')} / 2 - {p('e_tapa')})"

# --- 1. Placa curva exacta (intersección de virola R_int..R_ext con prisma l_boca_carga x l_boca_carga en +Y)
cil_ext = pz.cil("Ref_Cil_Ext", r_ext, p("l_boca_carga"), z="0 mm")
cil_int = pz.cil("Ref_Cil_Int", r_int, f"({p('l_boca_carga')} + 20 mm)", z="-10 mm")
anillo_ref = pz.corte("Ref_Anillo", cil_ext, cil_int)

ventana = pz.caja(
    "Ventana_Recorte",
    p("l_boca_carga"),
    f"({r_ext} + 50 mm)",
    p("l_boca_carga"),
    x=f"-({p('l_boca_carga')} / 2)",
    y="0 mm",
    z="0 mm",
)
tapa_curva = pz.interseccion("Tapa_Curva_Base", anillo_ref, ventana)

# --- 2. Pomo de agarre cilíndrico abocardado (eje normal +Y en x=x_agarre, z=l_boca_carga/2)
# Arranca 5 mm empotrado dentro de la pared curva para fusión booleana limpia
y_sup_pomo = f"sqrt({r_ext} * {r_ext} - {p('dx_agarre')} * {p('dx_agarre')})"
z_pomo = f"({p('l_boca_carga')} / 2)"
r_ag_e = f"({p('d_agarre_ext')} / 2)"
r_ag_c = f"({p('d_agarre_cint')} / 2)"
x_pomo = f"-({p('dx_agarre')})"

# Tramo 1: base cilíndrica empotrada (-5..+5 mm)
p_t1 = pz.cil("Pomo_Base", r_ag_e, "10 mm", x=x_pomo, y=f"({y_sup_pomo} - 5 mm)", z=z_pomo)
p_t1.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

# Tramo 2: cono convergente (+5..+35 mm, Ø50 -> Ø30)
l_t2 = f"({p('l_agarre')} * 0.55)"
p_t2 = pz.cono("Pomo_Cuello_1", r_ag_e, r_ag_c, l_t2, x=x_pomo, y=f"({y_sup_pomo} + 5 mm)", z=z_pomo)
p_t2.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

# Tramo 3: cono divergente (+35..+50 mm, Ø30 -> Ø50)
l_t3 = f"({p('l_agarre')} * 0.27)"
p_t3 = pz.cono("Pomo_Cuello_2", r_ag_c, r_ag_e, l_t3, x=x_pomo, y=f"({y_sup_pomo} + 5 mm + {l_t2})", z=z_pomo)
p_t3.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

# Tramo 4: cabeza cilíndrica (+50..+55 mm, Ø50)
l_t4 = f"({p('l_agarre')} - 5 mm - {l_t2} - {l_t3})"
p_t4 = pz.cil("Pomo_Cabeza", r_ag_e, l_t4, x=x_pomo, y=f"({y_sup_pomo} + 5 mm + {l_t2} + {l_t3})", z=z_pomo)
p_t4.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

pomo = pz.fusion("Agarre_Pomo", [p_t1, p_t2, p_t3, p_t4])
solido = pz.fusion("Tapa_Boca_Carga_10_Solido", [tapa_curva, pomo])

for aux in (cil_ext, cil_int, anillo_ref, ventana, tapa_curva, p_t1, p_t2, p_t3, p_t4, pomo):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular (LCS_Acople_Boca_Carga acopla con Cuerpo_Cubilote_01.LCS_Boca_Carga)
pz.lcs("LCS_Origen")
pz.lcs("LCS_Acople_Boca_Carga", x="0 mm", y=r_ext, z="0 mm")

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Tapa_Boca_Carga_10_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_10_Tapa_Boca_Carga")
page.Label = "Plano_10_Tapa_Boca_Carga"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_10_Tapa_Boca_Carga")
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
    "TITULO": "Tapa de Boca de Carga (Compuerta + Agarre)",
    "NUM_PLANO": "HC-10 - Pieza N° 10",
    "ESCALA": "1:5",
    "HOJA": "10/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 (Chapa 10 mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Frente exterior (desde +Y hacia -Y: muestra la cara exterior 400x400 y el pomo)
v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_10_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, 1, 0)
v_frente.XDirection = App.Vector(-1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 0.20  # 1:5 -> 400 mm = 80 mm
v_frente.X = 105.0
v_frente.Y = 205.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

# Vista Planta (desde +Z: muestra curvatura R485/R475, espesor 10 mm y saliente del pomo)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_10_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(-1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 0.20  # 1:5
v_planta.X = 105.0
v_planta.Y = 112.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

# Vista Lateral (desde +X hacia -X: muestra altura 400 mm y proyección radial del pomo)
v_lat = doc_p.addObject("TechDraw::DrawViewPart", "VP_10_Lateral")
page.addView(v_lat)
v_lat.Source = [sol_doc]
v_lat.Direction = App.Vector(1, 0, 0)
v_lat.XDirection = App.Vector(0, 1, 0)
v_lat.ScaleType = "Custom"
v_lat.Scale = 0.20  # 1:5
v_lat.X = 215.0
v_lat.Y = 205.0
v_lat.Caption = ""
estilizar_vista_iram(v_lat, mostrar_ocultas=False, mostrar_centros=False)

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_10_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(-0.8, 1, 0.7)
v_iso.XDirection = App.Vector(-1, -0.8, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.16
v_iso.X = 330.0
v_iso.Y = 200.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_10_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 330.0
t_iso.Y = 262.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_10_Cuadro_Cotas",
    [
        ("Cantidad", "1 unidad"),
        ("Compuerta", "Chapa rolada Acero F-24 R485/R475 (e=10 mm), 400×400 mm"),
        ("Agarre", "Pomo torneado Ø50/Ø30 × 55 mm en X=-140 mm, Z=200 mm"),
        ("Estado prototipo", "Fiel a Slice_child1 + Body011 — Evaluar compuerta plana c/solape"),
    ],
    notas_taller=[
        "ATENCIÓN: Tapa sin solape respecto a la abertura. Ver mejoras en FICHA_tapa_boca_carga_10.md.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_frente, 10.0)
_esperar_hlr_vista(doc_p, v_planta, 10.0)
_esperar_hlr_vista(doc_p, v_lat, 10.0)

agregar_ejes_simetria_iram(v_frente, es_revolucion=False, dx_ext=4.0, dy_ext=5.0, eje_h=True, eje_v=True)

l_bc = float(ss.get("l_boca_carga").Value)
d_vir = float(ss.get("d_ext_virola").Value)
e_t = float(ss.get("e_tapa").Value)
l_ag = float(ss.get("l_agarre").Value)
x_ag = -float(ss.get("dx_agarre").Value)
r_e = d_vir / 2.0
r_i = r_e - e_t
y_p = math.sqrt(r_e * r_e - x_ag * x_ag)

bb = sol_doc.Shape.BoundBox
yc = 0.5 * (bb.YMin + bb.YMax)
zc = 0.5 * (bb.ZMin + bb.ZMax)

# Cotas sobre VP_10_Frente (X = -x, Y = z - zc)
cotas_fr = [
    ("Cota_10_Ancho", (-l_bc / 2.0, -zc),       (l_bc / 2.0, -zc),       "DistanceX",   0.0, -14.0, "", "l_boca_carga"),
    ("Cota_10_Alto",  (-l_bc / 2.0, -zc),       (-l_bc / 2.0, l_bc - zc),"DistanceY", -14.0,   0.0, "", "l_boca_carga"),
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

# Cotas sobre VP_10_Planta (X = -x, Y = -(y - yc))
dim_ep = acotar_distancia_coords_iram(
    doc_p, page, v_planta, "Cota_10_Espesor",
    (0.0, -(r_e - yc)), (0.0, -(r_i - yc)),
    tipo="DistanceY", offset_x=18.0, offset_y=0.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=12.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_ep, "e_tapa")

# Cotas sobre VP_10_Lateral (X = y - yc, Y = z - zc)
dim_la = acotar_distancia_coords_iram(
    doc_p, page, v_lat, "Cota_10_LargoAgarre",
    (y_p - yc, 0.0), (y_p + l_ag - yc, 0.0),
    tipo="DistanceX", offset_x=0.0, offset_y=16.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=12.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_la, "l_agarre")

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
