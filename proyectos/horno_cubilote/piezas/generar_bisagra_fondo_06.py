# Bisagra Reforzada de Puerta de Fondo — Pieza 06 — 100% Paramétrico (Sólido + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_bisagra_fondo_06.py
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

MODO_DISENO = 2  # 2 = CNC / Planos
SALIDA = os.path.join(AQUI, "Bisagra_Fondo_06.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 / SAE 1010 (Planchuela y Buje)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.55, 0.57, 0.60),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("r_vastago_bisagra",    "Radio exterior del vástago / buje de giro",        "8.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("e_vastago",            "Espesor pared buje de referencia",                 "3.0 mm",   "L", None, "usuario",   "Pared buje reforzada (perno Ø10)"),
    ("l_bisagra_fondo",      "Longitud total del vástago/buje (2 mitades)",      "60.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("l_planchuela_bisagra", "Largo de cada planchuela de fijación",             "40.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("e_planchuela_bisagra", "Espesor de cada planchuela de fijación",           "8.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("r_rosca",              "Radio agujero pasante bulón M6 (×4)",              "3.2 mm",   "L", None, "usuario",   "Taladro pasante M6"),
    ("r_asiento_tornillo",   "Radio alojamiento cabeza de tornillo",             "5.5 mm",   "L", None, "usuario",   "Alojamiento cabeza M6"),
    ("ver_alias_cota",       "0=valor cota | 1=nombre parámetro en plano",       "0",        "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Bisagra_Fondo_06", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

# --- 1. Vástago / buje cilíndrico a lo largo de +Y (Y in [0, l_bisagra_fondo])
vastago = pz.cil("Vastago_Cilindro", p("r_vastago_bisagra"), p("l_bisagra_fondo"), x="0 mm", y="0 mm", z="0 mm")
vastago.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

# --- 2. Planchuela A (+X, Y in [0, l/2], Z in [0, e])
pl_a = pz.caja(
    "Planchuela_A",
    p("l_planchuela_bisagra"),
    f"({p('l_bisagra_fondo')} / 2)",
    p("e_planchuela_bisagra"),
    x="0 mm",
    y="0 mm",
    z="0 mm",
)

# --- 3. Planchuela B (-X, Y in [l/2, l], Z in [-e, 0])
pl_b = pz.caja(
    "Planchuela_B",
    p("l_planchuela_bisagra"),
    f"({p('l_bisagra_fondo')} / 2)",
    p("e_planchuela_bisagra"),
    x=f"-({p('l_planchuela_bisagra')})",
    y=f"({p('l_bisagra_fondo')} / 2)",
    z=f"-({p('e_planchuela_bisagra')})",
)

cuerpo = pz.fusion("Bisagra_Cuerpo_Bruto", [vastago, pl_a, pl_b])

# --- 4. 4 taladros pasantes Ø(2*r_rosca) + lamado cabeza Ø(2*r_asiento_tornillo)
x_a = f"({p('l_planchuela_bisagra')} * 0.65)"
x_b = f"-({p('l_planchuela_bisagra')} * 0.65)"
y_a1 = f"({p('l_bisagra_fondo')} * 0.125)"
y_a2 = f"({p('l_bisagra_fondo')} * 0.375)"
y_b1 = f"({p('l_bisagra_fondo')} * 0.625)"
y_b2 = f"({p('l_bisagra_fondo')} * 0.875)"

h_pas = f"({p('e_planchuela_bisagra')} + 10 mm)"
h_as = f"({p('e_planchuela_bisagra')} * 0.40 + 2 mm)"

taladros = []
for idx, (xe, ye, z_pas, z_as) in enumerate([
    (x_a, y_a1, "-5 mm", f"({p('e_planchuela_bisagra')} * 0.60)"),
    (x_a, y_a2, "-5 mm", f"({p('e_planchuela_bisagra')} * 0.60)"),
    (x_b, y_b1, f"-({p('e_planchuela_bisagra')} + 5 mm)", f"-({p('e_planchuela_bisagra')} + 2 mm)"),
    (x_b, y_b2, f"-({p('e_planchuela_bisagra')} + 5 mm)", f"-({p('e_planchuela_bisagra')} + 2 mm)"),
], 1):
    t_p = pz.cil(f"Taladro_Pas_{idx}", p("r_rosca"), h_pas, x=xe, y=ye, z=z_pas)
    t_a = pz.cil(f"Asiento_Cab_{idx}", p("r_asiento_tornillo"), h_as, x=xe, y=ye, z=z_as)
    taladros.extend([t_p, t_a])

corte_agujeros = pz.fusion("Corte_Agujeros_Bisagra", taladros)
solido = pz.corte("Bisagra_Fondo_06_Solido", cuerpo, corte_agujeros)

for aux in [vastago, pl_a, pl_b, cuerpo, corte_agujeros] + taladros:
    aux.Visibility = False

# Conectores LCS para ensamblaje modular
pz.lcs("LCS_Origen")
pz.lcs("LCS_Eje_Giro", x="0 mm", y=f"({p('l_bisagra_fondo')} / 2)", z="0 mm")
pz.lcs("LCS_Planchuela_Fija", x=f"({p('l_planchuela_bisagra')} / 2)", y=f"({p('l_bisagra_fondo')} / 4)", z="0 mm")
pz.lcs("LCS_Planchuela_Movil", x=f"-({p('l_planchuela_bisagra')} / 2)", y=f"({p('l_bisagra_fondo')} * 0.75)", z="0 mm")

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Bisagra_Fondo_06_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_06_Bisagra_Fondo")
page.Label = "Plano_06_Bisagra_Fondo"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_06_Bisagra_Fondo")
tpl.Template = rutas_tpl["A3"]
page.Template = tpl

masa_g = sol_doc.Shape.Volume * 0.00785
masa_txt = f"{masa_g:.0f} g"
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (Prototipo Base)",
    "TITULO": "Bisagra Reforzada de Puerta de Fondo",
    "NUM_PLANO": "HC-06 - Pieza N° 06",
    "ESCALA": "1:1",
    "HOJA": "6/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 / SAE 1010",
    "TOL_GRAL": "ISO 2768-mK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Planta (desde +Z: muestra las dos planchuelas, el vástago y los 4 agujeros)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_06_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 1.0  # 1:1 -> 100 x 100 mm
v_planta.X = 115.0
v_planta.Y = 128.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

# Vista Frente (desde -Y hacia +Y: muestra sección del vástago Ø20 y escalón de planchuelas e=10 mm)
v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_06_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 1.0  # 1:1 -> 100 x 20 mm
v_frente.X = 115.0
v_frente.Y = 236.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_06_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 1)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.85
v_iso.X = 325.0
v_iso.Y = 200.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_06_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 325.0
t_iso.Y = 260.0

r_v = float(ss.get("r_vastago_bisagra").Value)
l_v = float(ss.get("l_bisagra_fondo").Value)
l_pl = float(ss.get("l_planchuela_bisagra").Value)
e_pl = float(ss.get("e_planchuela_bisagra").Value)
r_ros = float(ss.get("r_rosca").Value)
r_asi = float(ss.get("r_asiento_tornillo").Value)
yc = 0.5 * l_v

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_06_Cuadro_Cotas",
    [
        ("Cantidad", "4 unidades por cubilote (2 por media puerta de fondo)"),
        ("Fijación", f"4× agujero Ø{2*r_ros:.1f} con asiento Ø{2*r_asi:.1f} en planchuelas {l_pl:.0f}×{l_v/2:.0f}×{e_pl:.0f}"),
        ("Eje de giro", f"Vástago/buje Ø{2*r_v:.0f} × {l_v:.0f} mm (2 mitades de {l_v/2:.0f} mm)"),
        ("Sincronización", "SSOT Marimo (MC_01) — proporcionada a puerta rectangular"),
    ],
    notas_taller=[
        f"Eje coaxial con pivote Revolute de Puerta_Fondo_05. Desbarbar alojamientos.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 10.0)
_esperar_hlr_vista(doc_p, v_frente, 10.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=False, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)

# Cotas sobre VP_06_Planta (X = x, Y = y - yc)
cotas_pl = [
    ("Cota_06_LargoTot", (-l_pl, -yc),       (-l_pl, l_v - yc),    "DistanceY", -14.0,  0.0, "", "l_bisagra_fondo"),
    ("Cota_06_AnchoPl",  ( 0.0,  -yc),       ( l_pl, -yc),         "DistanceX",   0.0, -12.0, "", "l_planchuela_bisagra"),
    ("Cota_06_AnchoTot", (-l_pl, l_v - yc),  ( l_pl, l_v - yc),    "DistanceX",   0.0,  12.0, "", "2*l_planchuela_bisagra"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_pl:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_planta, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=5.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Diámetro agujero y asiento en VP_06_Planta (en planchuela A superior)
acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_06_D_Rosca",
    cx_math=l_pl * 0.65, cy_math=l_v * 0.125 - yc, d_objetivo=2.0 * r_ros,
    ang_deg=-35.0, r_offset=22.0, cantidad=4, fmt="%.1f", despejar_colisiones=True,
)
dim_r = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_06_D_Rosca")),
    None,
)
vincular_alias_cota_iram(dim_r, "2*r_rosca")

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_06_D_Asiento",
    cx_math=l_pl * 0.65, cy_math=l_v * 0.375 - yc, d_objetivo=2.0 * r_asi,
    ang_deg=25.0, r_offset=26.0, cantidad=4, fmt="%.1f", despejar_colisiones=True,
)
dim_a = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_06_D_Asiento")),
    None,
)
vincular_alias_cota_iram(dim_a, "2*r_asiento_tornillo")

# Cotas sobre VP_06_Frente (espesor de planchuela y diámetro vástago)
dim_ep = acotar_distancia_coords_iram(
    doc_p, page, v_frente, "Cota_06_EspPlanch",
    (l_pl, 0.0), (l_pl, e_pl),
    tipo="DistanceY", offset_x=12.0, offset_y=0.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=5.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_ep, "e_planchuela_bisagra")

acotar_diametro_exacto_iram(
    doc_p, page, v_frente, "Cota_06_D_Vastago",
    cx_math=0.0, cy_math=0.0, d_objetivo=2.0 * r_v,
    ang_deg=140.0, r_offset=20.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_v = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_06_D_Vastago")),
    None,
)
vincular_alias_cota_iram(dim_v, "2*r_vastago_bisagra")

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
