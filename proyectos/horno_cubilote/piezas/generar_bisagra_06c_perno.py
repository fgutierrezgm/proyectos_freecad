# Bisagra Comercial Munición 75×75×3 — Perno Pasante Acero SAE 1045 — Pieza 06C (SSOT Marimo + Plano IRAM)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_bisagra_06c_perno.py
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

MODO_DISENO = 2
SALIDA = os.path.join(AQUI, "Bisagra_06C_Perno.FCStd")

MATERIAL_ACERO_1045 = {
    "nombre": "Acero SAE 1045 (Perno Eje Comercial Bisagra Ø8)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.76, 0.78, 0.82),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("l_bisagra_fondo", "Longitud útil del cuerpo del perno (75 mm)",        "75.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("d_perno_bisagra", "Diámetro nominal del vástago del perno (Ø8 mm)",    "8.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("d_cabeza_perno",  "Diámetro exterior de cabezas remachadas/bocha",     "12.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("h_cabeza_perno",  "Altura de cada cabeza terminal del perno",          "3.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("holgura_cabeza",  "Holgura axial entre cabeza y nudillo extremo",      "0.20 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("ver_alias_cota",  "0=valor cota | 1=nombre parámetro en plano",        "0",        "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Bisagra_06C_Perno", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_1045, origen="norma")
p = pz.p

L = p("l_bisagra_fondo")
rp = f"({p('d_perno_bisagra')} / 2)"
rc = f"({p('d_cabeza_perno')} / 2)"
hc = p("h_cabeza_perno")
hg = p("holgura_cabeza")

# Vástago central a lo largo de +Y (Y in [-hg, L + hg])
vastago = pz.cil("Vastago_Perno", rp, f"({L} + 2 * {hg})", x="0 mm", y=f"-({hg})", z="0 mm")
vastago.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

# Cabeza inferior (Y in [-(hg+hc), -hg]) y cabeza superior (Y in [L+hg, L+hg+hc])
cab_inf = pz.cil("Cabeza_Inf", rc, hc, x="0 mm", y=f"-({hg} + {hc})", z="0 mm")
cab_inf.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

cab_sup = pz.cil("Cabeza_Sup", rc, hc, x="0 mm", y=f"({L} + {hg})", z="0 mm")
cab_sup.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

solido = pz.fusion("Bisagra_06C_Perno_Solido", [vastago, cab_inf, cab_sup])
for aux in (vastago, cab_inf, cab_sup):
    aux.Visibility = False

pz.lcs("LCS_Origen")
pz.lcs("LCS_Eje_Giro", x="0 mm", y=f"({L} / 2)", z="0 mm")

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw IRAM embebido
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Bisagra_06C_Perno_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_06C_Bisagra_Perno")
page.Label = "Plano_06C_Bisagra_Perno"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_06C")
tpl.Template = rutas_tpl["A3"]
page.Template = tpl

l_v = float(ss.get("l_bisagra_fondo").Value)
d_p = float(ss.get("d_perno_bisagra").Value)
d_c = float(ss.get("d_cabeza_perno").Value)
h_c = float(ss.get("h_cabeza_perno").Value)
h_g = float(ss.get("holgura_cabeza").Value)
l_tot = l_v + 2.0 * (h_c + h_g)

masa_g = sol_doc.Shape.Volume * 0.00785
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (Subensamblaje Bisagra 06)",
    "TITULO": "Perno Pasante de Bisagra Comercial (Ø8)",
    "NUM_PLANO": "HC-06C - Subpieza N° 06C",
    "ESCALA": "2:1",
    "HOJA": "6C/11",
    "FECHA": "10/12/2026",
    "MATERIAL": "Acero SAE 1045",
    "TOL_GRAL": "ISO 2768-mK",
    "MASA": f"{masa_g:.0f} g",
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Comercial AR",
}

resetear_colisiones_pagina(page.Name)

v_lat = doc_p.addObject("TechDraw::DrawViewPart", "VP_06C_Lateral")
page.addView(v_lat)
v_lat.Source = [sol_doc]
v_lat.Direction = App.Vector(1, 0, 0)
v_lat.XDirection = App.Vector(0, 1, 0)
v_lat.ScaleType = "Custom"
v_lat.Scale = 2.0
v_lat.X = 140.0
v_lat.Y = 180.0
v_lat.Caption = ""
estilizar_vista_iram(v_lat, mostrar_ocultas=False, mostrar_centros=False)

v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_06C_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 2.0
v_frente.X = 255.0
v_frente.Y = 180.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_06C_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.8)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 1.6
v_iso.X = 340.0
v_iso.Y = 200.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_06C_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 340.0
t_iso.Y = 255.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_06C_Cuadro_Cotas",
    [
        ("Componente", f"Perno eje de bisagra comercial Ø{d_p:.0f} × {l_tot:.1f} mm"),
        ("Cantidad", "4 unidades por cubilote (1 por bisagra)"),
        ("Material", "Acero SAE 1045 trefilado (cabezas Ø12 × 3 mm)"),
        ("Ajuste", "Juego diametral 0,4 mm en nudillos + 0,3 mm en arandelas bronce"),
    ],
    notas_taller=[
        "Lubricar con grafito seco o grasa alta temperatura (MoS2) en servicio.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_lat, 10.0)
_esperar_hlr_vista(doc_p, v_frente, 10.0)
agregar_ejes_simetria_iram(v_lat, es_revolucion=True, dx_ext=6.0, dy_ext=4.0, eje_h=True, eje_v=False)
agregar_ejes_simetria_iram(v_frente, es_revolucion=True, dx_ext=4.0, dy_ext=4.0, eje_h=True, eje_v=True)

cotas_lat = [
    ("Cota_06C_LTot",  (-l_tot / 2.0, d_c / 2.0), (l_tot / 2.0, d_c / 2.0), "DistanceX", 0.0,  14.0, "", "l_bisagra_fondo+2*(h_cabeza_perno+holgura_cabeza)"),
    ("Cota_06C_LUtil", (-l_v / 2.0, -d_p / 2.0),  (l_v / 2.0, -d_p / 2.0),  "DistanceX", 0.0, -14.0, "", "l_bisagra_fondo"),
    ("Cota_06C_DVast", (0.0, -d_p / 2.0),         (0.0, d_p / 2.0),         "DistanceY", 18.0, 0.0, "⌀", "d_perno_bisagra"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_lat:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_lat, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.1f",
        tol_busqueda=3.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

acotar_diametro_exacto_iram(
    doc_p, page, v_frente, "Cota_06C_DCab",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_c,
    ang_deg=40.0, r_offset=20.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_dc = next((o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_06C_DCab")), None)
vincular_alias_cota_iram(dim_dc, "d_cabeza_perno")

doc_p.recompute()
time.sleep(1.5)
for o in doc_p.Objects:
    if o.isDerivedFrom("TechDraw::DrawViewDimension"):
        o.touch()
doc_p.recompute()
time.sleep(0.8)
doc_p.save()
App.closeDocument(doc_p.Name)
print(f"Generado con éxito (sólido + plano): {SALIDA}")
