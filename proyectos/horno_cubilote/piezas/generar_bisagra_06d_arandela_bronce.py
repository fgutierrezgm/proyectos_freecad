# Bisagra Comercial Munición 75×75×3 — Arandela Antifricción Bronce SAE 841 — Pieza 06D (SSOT Marimo + Plano IRAM)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_bisagra_06d_arandela_bronce.py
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
SALIDA = os.path.join(AQUI, "Bisagra_06D_Arandela_Bronce.FCStd")

MATERIAL_BRONCE = {
    "nombre": "Bronce Sinterizado SAE 841 / DIN 1850 (Arandela Antifricción)",
    "densidad_num": "0.00000680",
    "densidad_desc": "6.80 g / cm^3 (kg / mm^3)",
    "color": (0.80, 0.56, 0.18),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("r_vastago_bisagra",  "Radio exterior de la arandela (Ø14 mm)",            "7.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("d_perno_bisagra",    "Diámetro nominal del perno pasante (Ø8 mm)",        "8.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("e_arandela_bisagra", "Espesor axial de la arandela antifricción (1 mm)",  "1.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("holgura_arandela",   "Holgura radial interior respecto al perno",         "0.15 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("ver_alias_cota",     "0=valor cota | 1=nombre parámetro en plano",        "0",       "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Bisagra_06D_Arandela_Bronce", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_BRONCE, origen="norma")
p = pz.p

E = p("e_arandela_bisagra")
R = p("r_vastago_bisagra")
r_int = f"({p('d_perno_bisagra')} / 2 + {p('holgura_arandela')})"

# Anillo centrado en Y=0, eje a lo largo de +Y (Y in [-E/2, +E/2])
cil_ext = pz.cil("Arandela_Ext", R, E, x="0 mm", y=f"-({E} / 2)", z="0 mm")
cil_ext.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

cil_int = pz.cil("Arandela_Int_Corte", r_int, f"({E} + 6 mm)", x="0 mm", y=f"-({E} / 2 + 3 mm)", z="0 mm")
cil_int.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

solido = pz.corte("Bisagra_06D_Arandela_Bronce_Solido", cil_ext, cil_int)
for aux in (cil_ext, cil_int):
    aux.Visibility = False

pz.lcs("LCS_Origen")
pz.lcs("LCS_Centro", x="0 mm", y="0 mm", z="0 mm")

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw IRAM embebido
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Bisagra_06D_Arandela_Bronce_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_06D_Arandela_Bronce")
page.Label = "Plano_06D_Arandela_Bronce"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_06D")
tpl.Template = rutas_tpl["A3"]
page.Template = tpl

r_v = float(ss.get("r_vastago_bisagra").Value)
d_p = float(ss.get("d_perno_bisagra").Value)
e_a = float(ss.get("e_arandela_bisagra").Value)
h_a = float(ss.get("holgura_arandela").Value)
d_i = d_p + 2.0 * h_a

masa_g = sol_doc.Shape.Volume * 0.00680
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (Subensamblaje Bisagra 06)",
    "TITULO": "Arandela Antifricción Bronce SAE 841 (Bisagra 75x75x3)",
    "NUM_PLANO": "HC-06D - Subpieza N° 06D",
    "ESCALA": "5:1",
    "HOJA": "6D/11",
    "FECHA": "10/12/2026",
    "MATERIAL": "Bronce SAE 841",
    "TOL_GRAL": "ISO 2768-mK",
    "MASA": f"{masa_g:.1f} g".replace(".", ","),
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Comercial AR",
}

resetear_colisiones_pagina(page.Name)

v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_06D_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 5.0
v_frente.X = 115.0
v_frente.Y = 175.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

v_lat = doc_p.addObject("TechDraw::DrawViewPart", "VP_06D_Lateral")
page.addView(v_lat)
v_lat.Source = [sol_doc]
v_lat.Direction = App.Vector(1, 0, 0)
v_lat.XDirection = App.Vector(0, 1, 0)
v_lat.ScaleType = "Custom"
v_lat.Scale = 5.0
v_lat.X = 215.0
v_lat.Y = 175.0
v_lat.Caption = ""
estilizar_vista_iram(v_lat, mostrar_ocultas=False, mostrar_centros=False)

v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_06D_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.8)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 4.0
v_iso.X = 330.0
v_iso.Y = 195.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_06D_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 330.0
t_iso.Y = 250.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_06D_Cuadro_Cotas",
    [
        ("Componente", f"Arandela antifricción bronce Ø{2*r_v:.0f}/Ø{d_i:.1f} × {e_a:.1f} mm"),
        ("Cantidad", "4 unidades por bisagra (16 por cubilote)"),
        ("Función", "Reduce fricción y evita engrane acero-acero entre nudillos"),
        ("Sincronización", "SSOT Marimo (MC_01) — Subensamblaje_Bisagra_Comercial_06"),
    ],
    notas_taller=[
        "Bronce SAE 841 autolubricado. Juego axial 0,25 mm por lado.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_frente, 10.0)
_esperar_hlr_vista(doc_p, v_lat, 10.0)
agregar_ejes_simetria_iram(v_frente, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)

acotar_diametro_exacto_iram(
    doc_p, page, v_frente, "Cota_06D_Dext",
    cx_math=0.0, cy_math=0.0, d_objetivo=2.0 * r_v,
    ang_deg=35.0, r_offset=46.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_de = next((o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_06D_Dext")), None)
vincular_alias_cota_iram(dim_de, "2*r_vastago_bisagra")

acotar_diametro_exacto_iram(
    doc_p, page, v_frente, "Cota_06D_Dint",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_i,
    ang_deg=-40.0, r_offset=46.0, cantidad=1, fmt="%.1f", despejar_colisiones=True,
)
dim_di = next((o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_06D_Dint")), None)
vincular_alias_cota_iram(dim_di, "d_perno_bisagra+2*holgura_arandela")

dim_e = acotar_distancia_coords_iram(
    doc_p, page, v_lat, "Cota_06D_Esp",
    (-e_a / 2.0, r_v), (e_a / 2.0, r_v),
    tipo="DistanceX", offset_x=0.0, offset_y=12.0,
    prefijo_txt="", fmt="%.1f",
    tol_busqueda=1.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_e, "e_arandela_bisagra")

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
