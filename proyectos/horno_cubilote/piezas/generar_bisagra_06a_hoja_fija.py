# Bisagra Comercial Munición 75×75×3 — Hoja Fija (3 Nudillos) — Pieza 06A (SSOT Marimo + Plano IRAM)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_bisagra_06a_hoja_fija.py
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
SALIDA = os.path.join(AQUI, "Bisagra_06A_Hoja_Fija.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 / SAE 1010 (Bisagra Comercial 75x75x3)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.58, 0.61, 0.65),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("l_bisagra_fondo",      "Largo total comercial de la bisagra (75 mm)",       "75.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("l_planchuela_bisagra", "Semiancho de ala desde el eje del perno (37.5 mm)", "37.50 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("e_planchuela_bisagra", "Espesor de chapa del ala comercial (3 mm)",         "3.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("r_vastago_bisagra",    "Radio exterior del nudo/barril (Ø14 mm)",           "7.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("d_perno_bisagra",      "Diámetro nominal del perno pasante (Ø8 mm)",        "8.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("e_arandela_bisagra",   "Espesor de arandela de bronce entre nudillos",      "1.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("holgura_axial",        "Holgura axial por lado entre nudillo y arandela",   "0.25 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("holgura_perno",        "Holgura radial entre perno y alojamiento nudillo",  "0.20 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("d_taladro_ala",        "Diámetro taladro fijación opcional M6 en ala (×2)", "6.50 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("ver_alias_cota",       "0=valor cota | 1=nombre parámetro en plano",        "0",        "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Bisagra_06A_Hoja_Fija", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

L = p("l_bisagra_fondo")
W = p("l_planchuela_bisagra")
E = p("e_planchuela_bisagra")
R = p("r_vastago_bisagra")
gap = f"({p('e_arandela_bisagra')} + 2 * {p('holgura_axial')})"
l_nud = f"(({L} - 4 * {gap}) / 5)"
r_bore = f"({p('d_perno_bisagra')} / 2 + {p('holgura_perno')})"
x_ala_ini = f"({R} + 0.5 mm)"
w_ala_libre = f"({W} - {x_ala_ini})"
z_ala_inf = f"({R} - {E})"

# 1. Ala plana continua (+X, cara superior de montaje en Z = +R)
ala = pz.caja(
    "Ala_Fija",
    w_ala_libre,
    L,
    E,
    x=x_ala_ini,
    y="0 mm",
    z=z_ala_inf,
)

# 2. Tres nudillos fijos (F1 extremo inferior, F2 centro, F3 extremo superior) + puentes tangentes
piezas_union = [ala]
y_pos_f = [
    ("F1", "0 mm"),
    ("F2", f"(2 * ({l_nud} + {gap}))"),
    ("F3", f"(4 * ({l_nud} + {gap}))"),
]
for tag, y0 in y_pos_f:
    nud = pz.cil(f"Nudillo_{tag}", R, l_nud, x="0 mm", y=y0, z="0 mm")
    nud.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)
    puente = pz.caja(
        f"Puente_{tag}",
        f"({R} + 1.0 mm)",
        l_nud,
        E,
        x="0 mm",
        y=y0,
        z=z_ala_inf,
    )
    piezas_union.extend([nud, puente])

bruto = pz.fusion("Hoja_Fija_Bruta", piezas_union)

# 3. Alojamiento cilíndrico pasante del perno (Ø = d_perno + 2*holgura_perno) + 2 taladros en ala
corte_perno = pz.cil("Corte_Alojamiento_Perno", r_bore, f"({L} + 20 mm)", x="0 mm", y="-10 mm", z="0 mm")
corte_perno.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

x_tal = f"({x_ala_ini} + {w_ala_libre} / 2)"
t1 = pz.cil("Taladro_Ala_1", f"({p('d_taladro_ala')} / 2)", f"({E} + 10 mm)", x=x_tal, y=f"({L} * 0.25)", z=f"({z_ala_inf} - 5 mm)")
t2 = pz.cil("Taladro_Ala_2", f"({p('d_taladro_ala')} / 2)", f"({E} + 10 mm)", x=x_tal, y=f"({L} * 0.75)", z=f"({z_ala_inf} - 5 mm)")

cortes = pz.fusion("Cortes_Hoja_Fija", [corte_perno, t1, t2])
solido = pz.corte("Bisagra_06A_Hoja_Fija_Solido", bruto, cortes)

for aux in piezas_union + [bruto, corte_perno, t1, t2, cortes]:
    aux.Visibility = False

# Conectores LCS para subensamblaje y ensamblaje principal
pz.lcs("LCS_Origen")
pz.lcs("LCS_Eje_Giro", x="0 mm", y=f"({L} / 2)", z="0 mm")
pz.lcs("LCS_Cara_Montaje", x="0 mm", y=f"({L} / 2)", z=R)

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw IRAM embebido
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Bisagra_06A_Hoja_Fija_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_06A_Bisagra_Hoja_Fija")
page.Label = "Plano_06A_Bisagra_Hoja_Fija"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_06A")
tpl.Template = rutas_tpl["A3"]
page.Template = tpl

l_v = float(ss.get("l_bisagra_fondo").Value)
w_v = float(ss.get("l_planchuela_bisagra").Value)
e_v = float(ss.get("e_planchuela_bisagra").Value)
r_v = float(ss.get("r_vastago_bisagra").Value)
d_p = float(ss.get("d_perno_bisagra").Value)
h_p = float(ss.get("holgura_perno").Value)
d_t = float(ss.get("d_taladro_ala").Value)

masa_g = sol_doc.Shape.Volume * 0.00785
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (Subensamblaje Bisagra 06)",
    "TITULO": "Bisagra Comercial 75x75x3 — Hoja Fija (3 Nudillos)",
    "NUM_PLANO": "HC-06A - Subpieza N° 06A",
    "ESCALA": "2:1",
    "HOJA": "6A/11",
    "FECHA": "10/12/2026",
    "MATERIAL": "Acero F-24 / SAE 1010",
    "TOL_GRAL": "ISO 2768-mK",
    "MASA": f"{masa_g:.0f} g",
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Comercial AR",
}

resetear_colisiones_pagina(page.Name)

v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_06A_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 1.5
v_planta.X = 115.0
v_planta.Y = 128.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_06A_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 1.5
v_frente.X = 115.0
v_frente.Y = 236.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_06A_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 1)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 1.3
v_iso.X = 325.0
v_iso.Y = 200.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_06A_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 325.0
t_iso.Y = 262.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_06A_Cuadro_Cotas",
    [
        ("Comercial AR", f"Bisagra munición ala soldable {l_v:.0f}×{2*w_v:.0f}×{e_v:.1f} mm (3 nudillos fijos)"),
        ("Cantidad", "4 unidades por cubilote (soldadas/abulonadas a Aro_Fondo_04)"),
        ("Alojamiento", f"Nudo Ø{2*r_v:.0f} mm / taladro perno Ø{d_p+2*h_p:.1f} mm (juego {2*h_p:.1f} mm)"),
        ("Fijación ala", f"Soldadura perimetral + 2× Ø{d_t:.1f} mm (M6 / soldadura tapón)"),
    ],
    notas_taller=[
        "Parte del Subensamblaje_Bisagra_Comercial_06. Cara plana superior (Z=+R) coplanar con Hoja Móvil.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 10.0)
_esperar_hlr_vista(doc_p, v_frente, 10.0)
agregar_ejes_simetria_iram(v_planta, es_revolucion=False, dx_ext=4.0, dy_ext=5.0, eje_h=True, eje_v=False)

bb = sol_doc.Shape.BoundBox
xc = 0.5 * (bb.XMin + bb.XMax)
yc = 0.5 * (bb.YMin + bb.YMax)
zc = 0.5 * (bb.ZMin + bb.ZMax)

cotas_pl = [
    ("Cota_06A_Largo", (w_v - xc, -yc),        (w_v - xc, l_v - yc), "DistanceY",  14.0,  0.0, "", "l_bisagra_fondo"),
    ("Cota_06A_Ancho", (-r_v - xc, -yc),       (w_v - xc, -yc),      "DistanceX",   0.0, -14.0, "", "l_planchuela_bisagra+r_vastago_bisagra"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_pl:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_planta, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.1f",
        tol_busqueda=4.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_06A_Taladro",
    cx_math=(r_v + 0.5 + (w_v - r_v - 0.5) / 2.0) - xc, cy_math=l_v * 0.25 - yc, d_objetivo=d_t,
    ang_deg=30.0, r_offset=20.0, cantidad=2, fmt="%.1f", despejar_colisiones=True,
)
dim_tal = next((o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_06A_Taladro")), None)
vincular_alias_cota_iram(dim_tal, "d_taladro_ala")

dim_ep = acotar_distancia_coords_iram(
    doc_p, page, v_frente, "Cota_06A_Esp",
    (w_v - xc, (r_v - e_v) - zc), (w_v - xc, r_v - zc),
    tipo="DistanceY", offset_x=12.0, offset_y=0.0,
    prefijo_txt="", fmt="%.1f",
    tol_busqueda=2.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_ep, "e_planchuela_bisagra")

acotar_diametro_exacto_iram(
    doc_p, page, v_frente, "Cota_06A_DNudo",
    cx_math=-xc, cy_math=-zc, d_objetivo=2.0 * r_v,
    ang_deg=145.0, r_offset=22.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_n = next((o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_06A_DNudo")), None)
vincular_alias_cota_iram(dim_n, "2*r_vastago_bisagra")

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
