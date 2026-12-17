# Cuerpo del Cubilote (Virola Principal) — Pieza 01 — 100% Paramétrico (SSOT Marimo + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_cuerpo_cubilote_01.py
import glob
import math
import os
import sys
import time
import FreeCAD as App

# Compatibilidad FreeCAD Snap 27.1+ (expone freecad.deprecation requerido por Draft)
try:
    _snap_usr = os.path.dirname(os.path.dirname(App.getResourceDir()))
    import freecad as _fc_pkg
    for _d in glob.glob(os.path.join(_snap_usr, "local", "lib", "python*", "dist-packages", "freecad")):
        if _d not in getattr(_fc_pkg, "__path__", []):
            _fc_pkg.__path__.append(_d)
except Exception:
    pass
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
    agregar_simbolo_soldadura_iram,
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
    ("l_cubilote",           "Altura total de la virola desde solera Z=0",             "2250.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[requisitos-prof-bayona]]"),
    ("d_ext_virola",         "Diámetro exterior nominal de la virola metálica",        "454.40 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[comparativa-cubilotes-didacticos-construidos]]"),
    ("esp_chapa_virola",     "Espesor radial real de chapa de acero",                  "3.20 mm",    "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[comparativa-cubilotes-didacticos-construidos]]"),
    ("esp_arena_dilatacion", "Holgura radial de arena seca para dilatación térmica",   "15.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[ladrillos-refractarios-cuna-silicosos]]"),
    ("esp_refractario",      "Espesor radial del revestimiento refractario",           "64.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[precalentamiento-aire-y-cuba-desmontable-didactico]]"),
    ("a_boca_carga",         "Cota Z inferior de la boca de carga (+Y)",               "1730.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[altura-puerta-carga-cubilote]]"),
    ("l_boca_carga",         "Lado de la boca de carga cuadrada (+Y)",                 "220.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dec-tapa-carga-guillotina]]"),
    ("d_colada",             "Diámetro de la boca de colada (-Y)",                     "30.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dec-orificio-sangrado-20-40mm]]"),
    ("l_canal_colada",       "Largo canal de colada (define altura a_colada)",         "150.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dec-orificio-sangrado-20-40mm]]"),
    ("angulo_colada",        "Inclinación del canal de colada (grados)",               "10",         "N", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("a_escoriadero",        "Cota Z inferior del escoriadero (+X)",                   "120.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[escoriadero-nivel-y-operacion]]"),
    ("d_escoriadero",        "Diámetro del escoriadero (+X)",                          "45.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[escoriadero-nivel-y-operacion]]"),
    ("h_crisol",             "Cota Z del eje de la corona de toberas",                 "280.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[lecciones-arranque-operacion-cubilotes-pequenos]]"),
    ("d_ext_tobera",         "Diámetro exterior de alojamiento de cada tobera",        "73.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[relacion-area-toberas]]"),
    ("n_toberas",            "Cantidad de toberas en corona circular (orientadas 45°)","4",          "N", None, "calculado", "MC_01_Demo_Integral_Cubilote [[relacion-area-toberas]]"),
    ("cateto_soldadura_brida","Cateto z soldadura perimetral Brida_Virola_12 (IRAM 4536)","5.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ("ver_alias_cota",       "0=valor cota | 1=nombre parámetro en plano",             "0",          "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Cuerpo_Cubilote_01", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

# Expresiones derivadas desde SSOT Marimo
d_ext_expr = p("d_ext_virola")
d_int_virola_expr = f"({p('d_ext_virola')} - 2 * {p('esp_chapa_virola')})"
r_ext_expr = f"({d_ext_expr} / 2)"
r_int_virola_expr = f"({d_int_virola_expr} / 2)"
a_colada_expr = f"({p('l_canal_colada')} * sin({p('angulo_colada')} * 1 deg))"
z_colada_centro = f"({a_colada_expr} + {p('d_colada')} / 2)"
z_escoria_centro = f"({p('a_escoriadero')} + {p('d_escoriadero')} / 2)"
z_tobera_centro = p("h_crisol")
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

# --- 5. Corona paramétrica de toberas (desfasada 45° respecto a -Y/+X para no caer sobre colada/escoriadero)
tobera_base = pz.cil("Corte_Tobera_Base", f"{p('d_ext_tobera')} / 2", l_corte_rad, z=z_tobera_centro)
tobera_base.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)
tobera_base.Visibility = False

n_tob_val = int(round(float(pz.hoja.get("n_toberas"))))
corona_toberas = Draft.make_polar_array(
    tobera_base,
    number=n_tob_val,
    angle=360.0,
    center=App.Vector(0, 0, 0),
    use_link=False,
)
corona_toberas.Label = "Corona_Corte_Toberas"
corona_toberas.Fuse = False
corona_toberas.setExpression("NumberPolar", p("n_toberas"))
# Desfase angular 180/n_toberas (45° para n=4 -> 45°, 135°, 225°, 315°)
corona_toberas.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), 180.0 / max(1, n_tob_val))
corona_toberas.setExpression("Placement.Rotation.Angle", f"(180 deg / {p('n_toberas')})")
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

l_cub = float(ss.get("l_cubilote").Value)
d_ext = float(ss.get("d_ext_virola").Value)
e_ch = float(ss.get("esp_chapa_virola").Value)
e_ar = float(ss.get("esp_arena_dilatacion").Value)
e_ref = float(ss.get("esp_refractario").Value)
d_int_v = d_ext - 2.0 * e_ch
d_crisol = d_ext - 2.0 * (e_ch + e_ar + e_ref)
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
h_cris = float(ss.get("h_crisol").Value)
d_tob = float(ss.get("d_ext_tobera").Value)
n_tob = int(round(float(ss.get("n_toberas"))))
z_sold = float(ss.get("cateto_soldadura_brida").Value)
zc = 0.5 * l_cub

masa_kg = sol_doc.Shape.Volume * 0.00000785
masa_txt = f"{masa_kg:.1f} kg".replace(".", ",")
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
    "TITULO": "Cuerpo del Cubilote (Virola Principal)",
    "NUM_PLANO": "HC-01 - Pieza N° 01",
    "ESCALA": "1:15 (1:10)",
    "HOJA": "1/11",
    "FECHA": "10/12/2026",
    "MATERIAL": f"Acero F-24 (e={e_ch:.1f} mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Marimo",
}

resetear_colisiones_pagina(page.Name)

sc_alzado = 1.0 / 15.0  # 1:15 -> 2200 mm = 146.7 mm alto, Ø454.4 = 30.3 mm
sc_planta = 0.10        # 1:10 -> Ø454.4 = 45.4 mm

# Vista Frente (desde -Y hacia +Y: boca de colada al frente, escoriadero a la derecha +X)
v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_01_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = sc_alzado
v_frente.X = 88.0
v_frente.Y = 196.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

# Vista Lateral Derecha (desde +X hacia -X: escoriadero al frente, boca de carga a derecha +Y)
v_lat = doc_p.addObject("TechDraw::DrawViewPart", "VP_01_Lateral")
page.addView(v_lat)
v_lat.Source = [sol_doc]
v_lat.Direction = App.Vector(1, 0, 0)
v_lat.XDirection = App.Vector(0, 1, 0)
v_lat.ScaleType = "Custom"
v_lat.Scale = sc_alzado
v_lat.X = 192.0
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
v_planta.Scale = sc_planta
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
v_iso.Scale = 0.05  # 1:20
v_iso.X = 330.0
v_iso.Y = 198.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_01_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA (1:20)"]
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
        ("Virola acero", f"Chapa LAC F-24 Ø{d_ext:.1f}/Ø{d_int_v:.1f} × e={e_ch:.2f} mm, H={l_cub:.0f} mm"),
        ("Capas internas", f"Arena {e_ar:.0f} mm + refractario {e_ref:.0f} mm -> Ø_int crisol = {d_crisol:.0f} mm"),
        ("BRIDA SUPERIOR", f"SOLDAR Brida_Virola_12 (slip-on enrasada en Z={l_cub:.0f}): filete continuo z={z_sold:.0f} mm (IRAM 4536 / E7018)"),
        ("Aberturas", f"Carga {l_carga:.0f}×{l_carga:.0f} (+Y) | Colada Ø{d_col:.0f} (-Y) | Escoria Ø{d_esc:.0f} (+X) | {n_tob}×Ø{d_tob:.0f} a 45°"),
    ],
    notas_taller=[
        f"Sincronizado con Marimo (MC_01). Toberas desfasadas {180.0/max(1,n_tob):.0f}° para despejar piquera y escoriadero.",
        f"Borde superior en Z={l_cub:.0f} mm: soldar perimetralmente Brida_Virola_12 (cara de junta plana enrasada con el tope).",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_frente, 15.0)
_esperar_hlr_vista(doc_p, v_lat, 15.0)
_esperar_hlr_vista(doc_p, v_planta, 15.0)

agregar_ejes_simetria_iram(v_frente, es_revolucion=True, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)
agregar_ejes_simetria_iram(v_lat, es_revolucion=True, dx_ext=4.0, dy_ext=5.0, eje_h=False, eje_v=True)
agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)

# Símbolo normativo IRAM 4536 indicando soldadura perimetral de Brida_Virola_12 en el borde superior
agregar_simbolo_soldadura_iram(
    doc_p,
    page,
    v_frente,
    "01_Brida_Superior",
    pt_ancla_2d=(r_ext, l_cub - zc),
    dx_codo_mm=16.0,
    dy_codo_mm=-10.0,
    largo_ref_mm=22.0,
    lado_flecha={"tipo": "fillet", "izq": f"z{z_sold:.0f}"},
    lado_opuesto={"tipo": "bead", "izq": "sello"},
    perimetral=True,
    cola_txt="SOLDAR Brida_Virola_12 (IRAM 4536)",
)

# Cotas sobre VP_01_Frente (X = coord X, Y = Z - zc)
x_tob_f = r_ext * math.sin(math.pi / max(1, n_tob))
cotas_frente = [
    ("Cota_01_Altura",   (-r_ext, -zc),                     (-r_ext, l_cub - zc),                "DistanceY", -14.0,  0.0, "",          "l_cubilote"),
    ("Cota_01_Dext",     (-r_ext, l_cub - zc),              ( r_ext, l_cub - zc),                "DistanceX",   0.0, 10.0, "⌀",         "d_ext_virola"),
    ("Cota_01_H_Crisol", ( r_ext, -zc),                     ( x_tob_f, h_cris - d_tob / 2 - zc), "DistanceY",  14.0,  0.0, "",          "h_crisol-d_ext_tobera/2"),
    ("Cota_01_D_Tob",    ( x_tob_f, h_cris - d_tob/2 - zc), ( x_tob_f, h_cris + d_tob/2 - zc),   "DistanceY",  24.0,  0.0, f"{n_tob}×⌀","d_ext_tobera"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_frente:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_frente, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.1f" if nm_c == "Cota_01_Dext" else "%.0f",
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

# Cotas sobre VP_01_Lateral (X = coord Y, Y = Z - zc)
y_borde_carga = math.sqrt(max(1.0, r_ext * r_ext - (l_carga / 2.0) ** 2))
cotas_lat = [
    ("Cota_01_A_Esc",    (-r_ext, -zc),                  (0.0, a_esc - zc),                       "DistanceY", -14.0, 0.0, "", "a_escoriadero"),
    ("Cota_01_A_Carga",  (r_ext,  -zc),                  (y_borde_carga, a_carga - zc),           "DistanceY",  22.0, 0.0, "", "a_boca_carga"),
    ("Cota_01_L_CargaV", (y_borde_carga, a_carga - zc),  (y_borde_carga, a_carga + l_carga - zc), "DistanceY",  12.0, 0.0, "", "l_boca_carga"),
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

# Diámetro escoriadero en VP_01_Lateral
acotar_diametro_exacto_iram(
    doc_p, page, v_lat, "Cota_01_D_Escoria",
    cx_math=0.0, cy_math=z_esc_c - zc, d_objetivo=d_esc,
    ang_deg=35.0, r_offset=20.0, cantidad=1, fmt="%.0f", despejar_colisiones=True,
)
dim_esc = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_01_D_Escoria")),
    None,
)
vincular_alias_cota_iram(dim_esc, "d_escoriadero")

# Ancho de boca de carga en VP_01_Planta
dim_lc_h = acotar_distancia_coords_iram(
    doc_p, page, v_planta, "Cota_01_L_CargaH",
    (-l_carga / 2.0, y_borde_carga), (l_carga / 2.0, y_borde_carga),
    tipo="DistanceX", offset_x=0.0, offset_y=14.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=12.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_lc_h, "l_boca_carga")

# Diámetros en Planta
acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_01_Planta_Dext",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_ext,
    ang_deg=35.0, r_offset=34.0, cantidad=1, fmt="%.1f", despejar_colisiones=True,
)
dim_pext = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_01_Planta_Dext")),
    None,
)
vincular_alias_cota_iram(dim_pext, "d_ext_virola")

acotar_diametro_exacto_iram(
    doc_p, page, v_planta, "Cota_01_Planta_Dint",
    cx_math=0.0, cy_math=0.0, d_objetivo=d_int_v,
    ang_deg=-35.0, r_offset=34.0, cantidad=1, fmt="%.1f", despejar_colisiones=True,
)
dim_pint = next(
    (o for o in doc_p.Objects if o.isDerivedFrom("TechDraw::DrawViewDimension") and o.Name.startswith("Cota_01_Planta_Dint")),
    None,
)
vincular_alias_cota_iram(dim_pint, "d_ext_virola-2*esp_chapa_virola")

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
