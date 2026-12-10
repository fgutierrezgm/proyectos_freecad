# Pata de Soporte Inclinada — Pieza 03 — 100% Paramétrico (Sólido + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_pata_soporte_03.py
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

MODO_DISENO = 2  # 2 = CNC / Planos (calderería / herrería)
SALIDA = os.path.join(AQUI, "Pata_Soporte_03.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (IRAM-IAS U 500-42 / Barra Redonda)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.30, 0.33, 0.37),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("h_patas",        "Altura vertical libre de la pata (piso Z=0 a apoyo Z=h)", "500.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B9"),
    ("d_patas",        "Diámetro exterior de la pata",                            "50.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B11"),
    ("d_base_patas",   "Diámetro circunferencia de apoyo superior bajo aro",      "750.0 mm",  "L", None, "usuario", "Rama prueba: d_ext_virola - d_patas = 800 - 50"),
    ("d_piso_patas",   "Diámetro circunferencia de apoyo en piso",                "950.0 mm",  "L", None, "usuario", "Rama prueba: d_base_patas + 200 mm (11,31°)"),
    ("ver_alias_cota", "0=valor cota | 1=nombre parámetro en plano",              "0",         "N", None, "usuario", "Conmutador plano IRAM"),
]

pz = Pieza("Pata_Soporte_03", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

# Expresiones geométricas de inclinación (eje de (0,0,0) en piso hacia (0, desp, h_patas) en apoyo superior)
desp_expr = f"(({p('d_piso_patas')} - {p('d_base_patas')}) / 2)"
l_eje_expr = f"sqrt({p('h_patas')} * {p('h_patas')} + {desp_expr} * {desp_expr})"
ang_expr = f"atan({desp_expr} / {p('h_patas')})"
margen_expr = f"(2 * {p('d_patas')})"
l_bruta_expr = f"({l_eje_expr} + 2 * {margen_expr})"

# Cilindro inclinado macizo Ød_patas (eje en plano YZ, rotado -ang alrededor de +X)
barra = pz.cil(
    "Barra_Inclinada_Bruta",
    f"{p('d_patas')} / 2",
    l_bruta_expr,
    x="0 mm",
    y=f"-({margen_expr} * sin({ang_expr}))",
    z=f"-({margen_expr} * cos({ang_expr}))",
)
barra.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -1.0)
barra.setExpression("Placement.Rotation.Angle", f"-({ang_expr})")

# Cortes horizontales exactos en Z = 0 (piso) y Z = h_patas (apoyo superior)
ancho_corte = f"(4 * {p('d_patas')} + 2 * abs({desp_expr}))"
corte_piso = pz.caja(
    "Corte_Plano_Piso",
    ancho_corte,
    ancho_corte,
    f"(3 * {p('d_patas')})",
    x=f"-({ancho_corte} / 2)",
    y=f"-({ancho_corte} / 2)",
    z=f"-(3 * {p('d_patas')})",
)
corte_sup = pz.caja(
    "Corte_Plano_Superior",
    ancho_corte,
    ancho_corte,
    f"(3 * {p('d_patas')})",
    x=f"-({ancho_corte} / 2)",
    y=f"-({ancho_corte} / 2)",
    z=p("h_patas"),
)

c1 = pz.corte("Barra_Cortada_Piso", barra, corte_piso)
solido = pz.corte("Pata_Soporte_03_Solido", c1, corte_sup)

for aux in (barra, corte_piso, corte_sup, c1):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular (4 instancias en circunferencia Ød_base_patas)
pz.lcs("LCS_Origen")
pz.lcs("LCS_Base_Piso", y="0 mm", z="0 mm")
pz.lcs("LCS_Asiento_Superior", y=desp_expr, z=p("h_patas"))

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Pata_Soporte_03_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_03_Pata_Soporte")
page.Label = "Plano_03_Pata_Soporte"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_03_Pata_Soporte")
tpl.Template = rutas_tpl["A3"]
page.Template = tpl

masa_kg = sol_doc.Shape.Volume * 0.00000785
masa_txt = f"{masa_kg:.2f} kg".replace(".", ",")
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (Prototipo Base)",
    "TITULO": "Pata de Soporte Inclinada",
    "NUM_PLANO": "HC-03 - Pieza N° 03",
    "ESCALA": "1:5",
    "HOJA": "3/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 (Barra Ø50)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Lateral (desde +X hacia -X: se ve verdadera magnitud de altura 500 mm y desplazamiento 100 mm)
v_lat = doc_p.addObject("TechDraw::DrawViewPart", "VP_03_Lateral")
page.addView(v_lat)
v_lat.Source = [sol_doc]
v_lat.Direction = App.Vector(1, 0, 0)
v_lat.XDirection = App.Vector(0, 1, 0)
v_lat.ScaleType = "Custom"
v_lat.Scale = 0.25  # 1:4 -> 500 mm = 125 mm alto
v_lat.X = 115.0
v_lat.Y = 188.0
v_lat.Caption = ""
estilizar_vista_iram(v_lat, mostrar_ocultas=False, mostrar_centros=False)

# Vista Frente (desde -Y hacia +Y: se ve ancho real Ø50 mm)
v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_03_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 0.25  # 1:4
v_frente.X = 215.0
v_frente.Y = 188.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

# Vista Superior / Planta
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_03_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(0, 1, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 0.25  # 1:4
v_planta.X = 115.0
v_planta.Y = 66.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_03_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.7)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.20  # 1:5
v_iso.X = 330.0
v_iso.Y = 195.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_03_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA (1:5)"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 330.0
t_iso.Y = 260.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_03_Cuadro_Cotas",
    [
        ("Cantidad", "4 unidades por cubilote"),
        ("Fabricación", "Barra redonda Acero F-24 Ø50, cortes paralelos a 11,31°"),
        ("Montaje", "Apoyo superior Ø750 mm | Apoyo piso Ø950 mm (desp. 100 mm)"),
        ("Estado prototipo", "Fiel a Body001 — Ver FICHA_pata_soporte_03.md (propuesta caño 2\")"),
    ],
    notas_taller=[
        "Corte a 11,31° en ambos extremos paralelos. Evaluar placa base y caño 2\" Sch 40.",
    ],
    y_base_min=64.5,
)

# Actualizar escala en rótulo a 1:4 (1:5 iso)
ed = dict(tpl.EditableTexts)
ed["ESCALA"] = "1:4 (1:5)"
tpl.EditableTexts = ed

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_lat, 10.0)
_esperar_hlr_vista(doc_p, v_frente, 10.0)
_esperar_hlr_vista(doc_p, v_planta, 10.0)

agregar_ejes_simetria_iram(v_frente, es_revolucion=True, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)

# Lectura numérica de parámetros efectivos para posicionar cotas 2D
h_p = float(ss.get("h_patas").Value)
d_p = float(ss.get("d_patas").Value)
d_b = float(ss.get("d_base_patas").Value)
d_pi = float(ss.get("d_piso_patas").Value)
desp = (d_pi - d_b) / 2.0
ang = math.atan2(desp, h_p)
rx_elip = (d_p / 2.0) / math.cos(ang)  # semieje mayor en corte horizontal

# Centro del BoundBox proyectado en VP_03_Lateral: Y in [-rx_elip, desp + rx_elip], Z in [0, h_p]
yc_lat = 0.5 * desp
zc_lat = 0.5 * h_p

# Cotas sobre VP_03_Lateral (X = Y - yc_lat, Y = Z - zc_lat)
cotas_lat = [
    ("Cota_03_Altura", (-rx_elip - yc_lat, -zc_lat),            (desp - rx_elip - yc_lat, h_p - zc_lat), "DistanceY", -16.0,  0.0, "", "h_patas"),
    ("Cota_03_Desp",   (-rx_elip - yc_lat, -zc_lat),            (desp - rx_elip - yc_lat, h_p - zc_lat), "DistanceX",   0.0, 12.0, "", "(d_piso_patas-d_base_patas)/2"),
    ("Cota_03_LBarra", (-rx_elip - yc_lat, -zc_lat),            (desp - rx_elip - yc_lat, h_p - zc_lat), "Distance",  -14.0,  0.0, "", "sqrt(h_patas^2+((d_piso_patas-d_base_patas)/2)^2)"),
    ("Cota_03_AnchoH", (-rx_elip - yc_lat, -zc_lat),            ( rx_elip - yc_lat,       -zc_lat),      "DistanceX",   0.0, -12.0, "", "d_patas/cos(atan((d_piso_patas-d_base_patas)/(2*h_patas)))"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_lat:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_lat, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.1f",
        tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Cota de diámetro real en VP_03_Frente
dim_d = acotar_distancia_coords_iram(
    doc_p, page, v_frente, "Cota_03_Diametro",
    (-d_p / 2.0, -zc_lat), (d_p / 2.0, -zc_lat),
    tipo="DistanceX", offset_x=0.0, offset_y=-12.0,
    prefijo_txt="⌀", fmt="%.0f",
    tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_d, "d_patas")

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
