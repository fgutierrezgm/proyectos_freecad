# Cuerpo del Cubilote (Virola Principal) — Pieza 01 — 100% Paramétrico (Sólido + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_cuerpo_cubilote_01.py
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
SALIDA = os.path.join(AQUI, "Cuerpo_Cubilote_01.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (IRAM-IAS U 500-42 / SAE 1010)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.42, 0.45, 0.49),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("l_cubilote",      "Altura total de la virola desde solera Z=0",             "2500.0 mm", "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B3"),
    ("d_ext_virola",    "Diámetro exterior del cilindro metálico (Bayona)",       "800.0 mm",  "L", None, "usuario", "Rama prueba: Ø_ext cilindro chacarita ≈ 800 mm"),
    ("e_chapa",         "Espesor radial real de chapa de acero",                  "10.0 mm",   "L", None, "usuario", "Rama prueba: pared radial 10 mm (Bayona 10–12 mm)"),
    ("e_arena",         "Holgura radial de arena seca para dilatación térmica",   "20.0 mm",   "L", None, "norma",   "Capello Cap. XII: junta de dilatación refractario"),
    ("e_recubrimiento", "Espesor radial del revestimiento refractario",           "75.0 mm",   "L", None, "usuario", "Prototipo B6 -> Ø_int crisol = 800-2*(10+20+75) = 590 mm"),
    ("a_boca_carga",    "Cota Z inferior de la boca de carga (+Y)",               "1600.0 mm", "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B15"),
    ("l_boca_carga",    "Lado de la boca de carga cuadrada (+Y)",                 "400.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B16"),
    ("d_colada",        "Diámetro de la boca de colada (-Y)",                     "40.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B19"),
    ("l_canal_colada",  "Largo canal de colada (define altura a_colada)",         "150.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B20"),
    ("angulo_colada",   "Inclinación del canal de colada (grados)",               "10.0",      "N", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B21"),
    ("a_escoriadero",   "Cota Z inferior del escoriadero (+X)",                   "750.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B24"),
    ("d_escoriadero",   "Diámetro del escoriadero (+X)",                          "100.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B25"),
    ("a_toberas",       "Cota Z inferior de la corona de toberas",                "900.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B36"),
    ("d_toberas",       "Diámetro interior de cada tobera",                       "20.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!B38"),
    ("c_toberas",       "Cantidad de toberas en corona circular",                 "20",        "N", None, "usuario", "Prototipo ensamblaje3 Tabla dimensiones!G8"),
    ("ver_alias_cota",  "0=valor cota | 1=nombre parámetro en plano",             "0",         "N", None, "usuario", "Conmutador plano IRAM"),
]

pz = Pieza("Cuerpo_Cubilote_01", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

# Expresiones derivadas (Rama prueba: Ø_ext_virola = 800 mm, e_chapa radial = 10 mm -> Ø_int_virola = 780 mm)
# Con e_arena = 20 mm y e_recubrimiento = 75 mm -> Ø_int_crisol = 590 mm
d_ext_expr = p("d_ext_virola")
d_int_virola_expr = f"({p('d_ext_virola')} - 2 * {p('e_chapa')})"
r_ext_expr = f"({d_ext_expr} / 2)"
r_int_virola_expr = f"({d_int_virola_expr} / 2)"
a_colada_expr = f"({p('l_canal_colada')} * sin({p('angulo_colada')} * 1 deg))"
z_colada_centro = f"({a_colada_expr} + {p('d_colada')} / 2)"
z_escoria_centro = f"({p('a_escoriadero')} + {p('d_escoriadero')} / 2)"
z_tobera_centro = f"({p('a_toberas')} + {p('d_toberas')} / 2)"
l_corte_rad = f"({r_ext_expr} + 100 mm)"

# --- 1. Virola cilíndrica base (Z = 0 .. l_cubilote)
cil_ext = pz.cil("Virola_Ext", r_ext_expr, p("l_cubilote"), z="0 mm")
cil_int = pz.cil("Virola_Int_Corte", r_int_virola_expr, f"{p('l_cubilote')} + 20 mm", z="-10 mm")
virola_bruta = pz.corte("Virola_Base", cil_ext, cil_int)

# --- 2. Corte boca de carga cuadrada (+Y)
corte_carga = pz.caja(
    "Corte_Boca_Carga",
    p("l_boca_carga"),
    l_corte_rad,
    p("l_boca_carga"),
    x=f"-({p('l_boca_carga')} / 2)",
    y="0 mm",
    z=p("a_boca_carga"),
)

# --- 3. Corte boca de colada (-Y)
corte_colada = pz.cil("Corte_Boca_Colada", f"{p('d_colada')} / 2", l_corte_rad, z=z_colada_centro)
corte_colada.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)

# --- 4. Corte escoriadero (+X)
corte_escoria = pz.cil("Corte_Escoriadero", f"{p('d_escoriadero')} / 2", l_corte_rad, z=z_escoria_centro)
corte_escoria.Placement.Rotation = App.Rotation(App.Vector(0, 1, 0), 90)

# --- 5. Corona paramétrica de toberas (arranca en -Y como en el prototipo)
tobera_base = pz.cil("Corte_Tobera_Base", f"{p('d_toberas')} / 2", l_corte_rad, z=z_tobera_centro)
tobera_base.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)
tobera_base.Visibility = False

corona_toberas = Draft.make_polar_array(
    tobera_base,
    number=20,
    angle=360.0,
    center=App.Vector(0, 0, 0),
    use_link=False,
)
corona_toberas.Label = "Corona_Corte_Toberas"
corona_toberas.Fuse = False
corona_toberas.setExpression("NumberPolar", p("c_toberas"))
pz.part.addObject(corona_toberas)
pz._usados.add(corona_toberas.Name)
corona_toberas.Visibility = False

# --- 6. Cortes booleanos limpios sobre la virola
c1 = pz.corte("Virola_Sin_Carga", virola_bruta, corte_carga)
c2 = pz.corte("Virola_Sin_Colada", c1, corte_colada)
c3 = pz.corte("Virola_Sin_Escoria", c2, corte_escoria)
solido = pz.corte("Cuerpo_Cubilote_01_Solido", c3, corona_toberas)

for aux in (
    cil_ext, cil_int, virola_bruta,
    corte_carga, corte_colada, corte_escoria,
    tobera_base, corona_toberas, c1, c2, c3,
):
    aux.Visibility = False

# --- 7. Conectores LCS para ensamblaje modular
pz.lcs("LCS_Origen")
pz.lcs("LCS_Asiento_Aro_Fondo", z="0 mm")
pz.lcs("LCS_Brida_Superior", z=p("l_cubilote"))
pz.lcs("LCS_Boca_Carga", y=r_ext_expr, z=p("a_boca_carga"))
pz.lcs("LCS_Boca_Colada", y=f"-({r_ext_expr})", z=z_colada_centro)
pz.lcs("LCS_Escoriadero", x=r_ext_expr, z=z_escoria_centro)
pz.lcs("LCS_Corona_Toberas", z=z_tobera_centro)

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- 8. Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Cuerpo_Cubilote_01_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_01_Cuerpo_Cubilote")
page.Label = "Plano_01_Cuerpo_Cubilote"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_01_Cuerpo_Cubilote")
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
    "TITULO": "Cuerpo del Cubilote (Virola Principal)",
    "NUM_PLANO": "HC-01 - Pieza N° 01",
    "ESCALA": "1:20",
    "HOJA": "1/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 (LAC)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Frente (desde -Y hacia +Y: boca de colada al frente, escoriadero a la derecha +X)
v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_01_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 0.05  # 1:20
v_frente.X = 88.0
v_frente.Y = 196.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

# Vista Lateral Derecha (desde +X hacia -X: escoriadero al frente, boca de carga a derecha +Y, colada a izquierda -Y)
v_lat = doc_p.addObject("TechDraw::DrawViewPart", "VP_01_Lateral")
page.addView(v_lat)
v_lat.Source = [sol_doc]
v_lat.Direction = App.Vector(1, 0, 0)
v_lat.XDirection = App.Vector(0, 1, 0)
v_lat.ScaleType = "Custom"
v_lat.Scale = 0.05  # 1:20
v_lat.X = 198.0
v_lat.Y = 196.0
v_lat.Caption = ""
estilizar_vista_iram(v_lat, mostrar_ocultas=False, mostrar_centros=False)

# Vista Superior / Planta (desde +Z)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_01_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 0.05  # 1:20
v_planta.X = 88.0
v_planta.Y = 66.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_01_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.7)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.04  # 1:25
v_iso.X = 330.0
v_iso.Y = 198.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_01_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA (1:25)"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 330.0
t_iso.Y = 266.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_01_Cuadro_Cotas",
    [
        ("Cantidad", "1 unidad"),
        ("Fabricación", "Cilindro acero Ø800×10 mm (chacarita Bayona) + calado aberturas"),
        ("Capas internas", "Arena dilatación 20 mm + refractario 75 mm -> Ø_int crisol = 590 mm"),
        ("Aberturas", "Carga 400×400 (+Y) | Colada Ø40 (-Y) | Escoria Ø100 (+X) | 20×Ø20 toberas"),
    ],
    notas_taller=[
        "Rama prueba: Ø_ext = 800 mm (cilindro exterior). Ø_int libre resultante = 590 mm.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_frente, 10.0)
_esperar_hlr_vista(doc_p, v_lat, 10.0)
_esperar_hlr_vista(doc_p, v_planta, 10.0)

agregar_ejes_simetria_iram(v_frente, es_revolucion=True, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)
agregar_ejes_simetria_iram(v_lat, es_revolucion=True, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)
agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)

# Lectura numérica de parámetros efectivos para posicionar cotas 2D
l_cub = float(ss.get("l_cubilote").Value)
d_ext = float(ss.get("d_ext_virola").Value)
e_ch = float(ss.get("e_chapa").Value)
d_int_v = d_ext - 2.0 * e_ch
r_ext = d_ext / 2.0
a_carga = float(ss.get("a_boca_carga").Value)
l_carga = float(ss.get("l_boca_carga").Value)
d_col = float(ss.get("d_colada").Value)
l_ccol = float(ss.get("l_canal_colada").Value)
ang_col = float(ss.get("angulo_colada"))
a_col = l_ccol * math.sin(math.radians(ang_col))
z_col_c = a_col + d_col / 2.0
a_esc = float(ss.get("a_escoriadero").Value)
d_esc = float(ss.get("d_escoriadero").Value)
z_esc_c = a_esc + d_esc / 2.0
a_tob = float(ss.get("a_toberas").Value)
d_tob = float(ss.get("d_toberas").Value)
z_tob_c = a_tob + d_tob / 2.0
c_tob = int(round(float(ss.get("c_toberas"))))
zc = 0.5 * l_cub

# Cotas sobre VP_01_Frente (X = coord X, Y = Z - zc)
cotas_frente = [
    ("Cota_01_Altura",   (-r_ext, -zc),            (-r_ext, l_cub - zc),       "DistanceY", -14.0, 0.0, "",  "l_cubilote"),
    ("Cota_01_Dext",     (-r_ext, l_cub - zc),     (r_ext,  l_cub - zc),       "DistanceX",   0.0, 10.0, "⌀", "d_ext_virola"),
    ("Cota_01_A_Tob",    (r_ext,  -zc),            (r_ext,  a_tob - zc),       "DistanceY",  12.0, 0.0, "",  "a_toberas"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_frente:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_frente, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Diámetro boca de colada en VP_01_Frente
acotar_diametro_exacto_iram(
    doc_p, page, v_frente, "Cota_01_D_Colada",
    cx_math=0.0, cy_math=z_col_c - zc, d_objetivo=d_col,
    ang_deg=-35.0, r_offset=20.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_col = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_01_D_Colada")),
    None,
)
vincular_alias_cota_iram(dim_col, "d_colada")

# Diámetro toberas en VP_01_Frente (tobera frontal en X=0, Z=z_tob_c)
acotar_diametro_exacto_iram(
    doc_p, page, v_frente, "Cota_01_D_Toberas",
    cx_math=0.0, cy_math=z_tob_c - zc, d_objetivo=d_tob,
    ang_deg=-150.0, r_offset=22.0, cantidad=c_tob, fmt="%.0f", despejar_colisiones=True,
)
dim_tob = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_01_D_Toberas")),
    None,
)
vincular_alias_cota_iram(dim_tob, "d_toberas")

# Cotas sobre VP_01_Lateral (X = coord Y, Y = Z - zc)
y_borde_carga = math.sqrt(max(1.0, r_ext * r_ext - (l_carga / 2.0) ** 2))
cotas_lat = [
    ("Cota_01_A_Esc",    (-r_ext, -zc),                  (0.0, a_esc - zc),                   "DistanceY", -14.0, 0.0, "", "a_escoriadero"),
    ("Cota_01_A_Carga",  (r_ext,  -zc),                  (y_borde_carga, a_carga - zc),       "DistanceY",  22.0, 0.0, "", "a_boca_carga"),
    ("Cota_01_L_CargaV", (y_borde_carga, a_carga - zc),  (y_borde_carga, a_carga + l_carga - zc), "DistanceY", 12.0, 0.0, "", "l_boca_carga"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_lat:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_lat, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Ancho de boca de carga en VP_01_Planta (cuerda visible en +Y)
dim_lc_h = acotar_distancia_coords_iram(
    doc_p, page, v_planta, "Cota_01_L_CargaH",
    (-l_carga / 2.0, y_borde_carga), (l_carga / 2.0, y_borde_carga),
    tipo="DistanceX", offset_x=0.0, offset_y=12.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_lc_h, "l_boca_carga")

# Diámetro escoriadero en VP_01_Lateral (en Y=0, Z=z_esc_c)
acotar_diametro_exacto_iram(
    doc_p, page, v_lat, "Cota_01_D_Escoria",
    cx_math=0.0, cy_math=z_esc_c - zc, d_objetivo=d_esc,
    ang_deg=35.0, r_offset=22.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_esc = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_01_D_Escoria")),
    None,
)
vincular_alias_cota_iram(dim_esc, "d_escoriadero")

# Cotas sobre VP_01_Planta (diámetros exterior e interior de virola)
acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_01_Planta_Dext",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_ext,
    ang_deg=40.0, r_offset=32.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_pext = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_01_Planta_Dext")),
    None,
)
vincular_alias_cota_iram(dim_pext, "d_ext_virola")

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_01_Planta_Dint",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_int_v,
    ang_deg=-40.0, r_offset=32.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_pint = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_01_Planta_Dint")),
    None,
)
vincular_alias_cota_iram(dim_pint, "d_ext_virola-2*e_chapa")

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
