# Caja de Viento Toroidal y Corona de Toberas — Pieza 09 — 100% Paramétrico (Sólido + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_caja_viento_toberas_09.py
import math
import os
import sys
import time
import FreeCAD as App
import Draft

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
SALIDA = os.path.join(AQUI, "Caja_Viento_Toberas_09.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 / SAE 1010 (Chapa y Caños)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.28, 0.36, 0.46),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("d_ext_virola",   "Diámetro exterior de la virola (asiento toberas)",       "970.0 mm", "L", None, "usuario",  "Prototipo ensamblaje3 Tabla dimensiones!G3"),
    ("l_tobera",       "Longitud libre de cada caño de tobera",                  "200.0 mm", "L", None, "usuario",  "Prototipo ensamblaje3 Tabla dimensiones!B34"),
    ("d_toberas",      "Diámetro interior de cada tobera",                       "20.0 mm",  "L", None, "usuario",  "Prototipo ensamblaje3 Tabla dimensiones!B38"),
    ("e_toberas",      "Espesor radial de pared del caño de tobera",             "1.0 mm",   "L", None, "usuario",  "Prototipo ensamblaje3 Tabla dimensiones!B35"),
    ("c_toberas",      "Cantidad de toberas en corona circular",                 "20",       "N", None, "usuario",  "Prototipo ensamblaje3 Tabla dimensiones!G8"),
    ("rel_areas",      "Relación área transversal caja viento / suma toberas",   "1.0",      "N", None, "usuario",  "Prototipo ensamblaje3 Tabla dimensiones!B39"),
    ("e_caja_viento",  "Espesor de pared del colector toroidal (hueco)",         "3.0 mm",   "L", None, "supuesto", "Prototipo era macizo (224 kg); hueco realista e=3 mm"),
    ("ver_alias_cota", "0=valor cota | 1=nombre parámetro en plano",             "0",        "N", None, "usuario",  "Conmutador plano IRAM"),
]

pz = Pieza("Caja_Viento_Toberas_09", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

# Expresiones derivadas fieles a Tabla dimensiones!G10 y G11
r_virola = f"({p('d_ext_virola')} / 2)"
r2_toro = f"sqrt({p('rel_areas')} * {p('c_toberas')} * {p('d_toberas')} * {p('d_toberas')} / 4)"
r1_toro = f"({r_virola} + {p('l_tobera')} + {r2_toro} - 6 mm)"
r_tob_int = f"({p('d_toberas')} / 2)"
r_tob_ext = f"({p('d_toberas')} / 2 + {p('e_toberas')})"
l_cano_tot = f"({r1_toro} - {r_virola})"

# --- 1. Toroide exterior (colector de aire, centrado en Z=0 local)
toro_ext = pz.nuevo("Part::Torus", "Toroide_Ext")
toro_ext.setExpression("Radius1", r1_toro)
toro_ext.setExpression("Radius2", r2_toro)

# --- 2. Toroide interior (cavidad de aire)
toro_int = pz.nuevo("Part::Torus", "Toroide_Int_Corte")
toro_int.setExpression("Radius1", r1_toro)
toro_int.setExpression("Radius2", f"({r2_toro} - {p('e_caja_viento')})")

# --- 3. Caño de tobera base (arranca en -Y como las perforaciones de Cuerpo_Cubilote_01)
cano_ext_0 = pz.cil("Cano_Tobera_Ext_Base", r_tob_ext, l_cano_tot, y=f"-({r_virola})")
cano_ext_0.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)
cano_ext_0.Visibility = False

corona_ext = Draft.make_polar_array(
    cano_ext_0, number=20, angle=360.0, center=App.Vector(0, 0, 0), use_link=False
)
corona_ext.Label = "Corona_Canos_Ext"
corona_ext.Fuse = False
corona_ext.setExpression("NumberPolar", p("c_toberas"))
pz.part.addObject(corona_ext)
pz._usados.add(corona_ext.Name)
corona_ext.Visibility = False

# Conducto interior de las toberas (sobresale 10 mm hacia adentro para corte limpio)
cano_int_0 = pz.cil("Cano_Tobera_Int_Base", r_tob_int, f"({l_cano_tot} + 10 mm)", y=f"-({r_virola} - 10 mm)")
cano_int_0.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)
cano_int_0.Visibility = False

corona_int = Draft.make_polar_array(
    cano_int_0, number=20, angle=360.0, center=App.Vector(0, 0, 0), use_link=False
)
corona_int.Label = "Corona_Canos_Int_Corte"
corona_int.Fuse = False
corona_int.setExpression("NumberPolar", p("c_toberas"))
pz.part.addObject(corona_int)
pz._usados.add(corona_int.Name)
corona_int.Visibility = False

# --- 4. Fusión exterior + vaciado interior (caja de viento hueca y comunicada con las 20 toberas)
ext_unido = pz.fusion("Caja_Viento_Ext_Unida", [toro_ext, corona_ext])
c1 = pz.corte("Caja_Viento_Sin_ToroInt", ext_unido, toro_int)
solido = pz.corte("Caja_Viento_Toberas_09_Solido", c1, corona_int)

for aux in (toro_ext, toro_int, cano_ext_0, corona_ext, cano_int_0, corona_int, ext_unido, c1):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular (LCS_Centro_Toberas acopla con Cuerpo_Cubilote_01.LCS_Corona_Toberas)
pz.lcs("LCS_Origen")
pz.lcs("LCS_Centro_Toberas", z="0 mm")

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Caja_Viento_Toberas_09_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_09_Caja_Viento_Toberas")
page.Label = "Plano_09_Caja_Viento_Toberas"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_09_Caja_Viento_Toberas")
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
    "TITULO": "Caja de Viento Toroidal y Corona de Toberas",
    "NUM_PLANO": "HC-09 - Pieza N° 09",
    "ESCALA": "1:15",
    "HOJA": "9/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 (e=3 mm / 1 mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Planta (desde +Z: muestra el toroide Ø1537 ext. y las 20 toberas radiales)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_09_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 1.0 / 15.0  # 1:15 -> Ø1537 = 102.5 mm
v_planta.X = 115.0
v_planta.Y = 120.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

# Vista Frente (desde -Y hacia +Y: muestra perfil lateral y altura 2*r2_toroide)
v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_09_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 1.0 / 15.0
v_frente.X = 115.0
v_frente.Y = 238.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_09_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.9)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 1.0 / 18.0
v_iso.X = 325.0
v_iso.Y = 200.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_09_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA (1:18)"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 325.0
t_iso.Y = 262.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_09_Cuadro_Cotas",
    [
        ("Cantidad", "1 conjunto soldado (colector + 20 toberas)"),
        ("Colector", "Toroide hueco R1=723,7 mm, Ø89,4 mm, pared e=3 mm (supuesto)"),
        ("Toberas", "20× caño Ø22×1 mm, largo libre 200 mm, asiento Ø970 mm"),
        ("Estado prototipo", "Fiel a Body010+Torus (corrigiendo toroide macizo original)"),
    ],
    notas_taller=[
        "ATENCIÓN: Evaluar caja anular rectangular con 4–6 toberas, mirillas y boca ventilador.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 12.0)
_esperar_hlr_vista(doc_p, v_frente, 12.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)
agregar_ejes_simetria_iram(v_frente, es_revolucion=False, dx_ext=5.0, dy_ext=4.0, eje_h=True, eje_v=True)

d_vir = float(ss.get("d_ext_virola").Value)
l_tob = float(ss.get("l_tobera").Value)
d_tob = float(ss.get("d_toberas").Value)
e_tob = float(ss.get("e_toberas").Value)
c_tob = int(round(float(ss.get("c_toberas"))))
rel_a = float(ss.get("rel_areas"))
r2_t = math.sqrt(rel_a * c_tob * d_tob * d_tob / 4.0)
r1_t = d_vir / 2.0 + l_tob + r2_t - 6.0
r_ext_tot = r1_t + r2_t
r_int_tot = r1_t - r2_t

# Cotas sobre VP_09_Planta
cotas_pl = [
    ("Cota_09_DextTot", (-r_ext_tot, 0.0), (r_ext_tot, 0.0), "DistanceX", 0.0,  62.0, "⌀", "2*(r1_toroide+r2_toroide)"),
    ("Cota_09_DintAs",  (-d_vir / 2.0, 0.0), (d_vir / 2.0, 0.0), "DistanceX", 0.0, -45.0, "⌀", "d_ext_virola"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_pl:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_planta, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=25.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Cota altura del toroide (2*r2_toroide) en VP_09_Frente
dim_h = acotar_distancia_coords_iram(
    doc_p, page, v_frente, "Cota_09_D_SeccToro",
    (-r_ext_tot, -r2_t), (-r_ext_tot, r2_t),
    tipo="DistanceY", offset_x=-16.0, offset_y=0.0,
    prefijo_txt="⌀", fmt="%.1f",
    tol_busqueda=25.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_h, "2*r2_toroide")

# Cota diámetro exterior de tobera frontal en VP_09_Frente
acotar_diametro_exacto_iram(
    doc_p, page, v_frente, "Cota_09_D_Tobera",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_tob + 2.0 * e_tob,
    ang_deg=45.0, r_offset=18.0, cantidad=c_tob, fmt="%.0f", despejar_colisiones=True,
)
dim_t = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_09_D_Tobera")),
    None,
)
vincular_alias_cota_iram(dim_t, "d_toberas+2*e_toberas")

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
