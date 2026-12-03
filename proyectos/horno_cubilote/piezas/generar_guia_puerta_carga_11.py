# Guía Vertical de Puerta de Carga — Pieza 11 — 100% Paramétrico (Sólido + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_guia_puerta_carga_11.py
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

MODO_DISENO = 2  # 2 = CNC / Planos (herrería / calderería)
SALIDA = os.path.join(AQUI, "Guia_Puerta_Carga_11.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (Perfil U Plegado e=3 mm)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.50, 0.53, 0.57),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("l_guia",         "Longitud vertical total de la guía (2 * l_boca_carga)", "800.0 mm", "L", None, "usuario", "Prototipo ensamblaje3 Pad011 (l_boca_carga*2)"),
    ("luz_guia",       "Ancho interior del canal U (e_acero + 1 en prototipo)", "21.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Sketch032 C[8]=21 mm"),
    ("ala_guia",       "Profundidad libre interior de las alas",                "15.0 mm",  "L", None, "usuario", "Prototipo ensamblaje3 Sketch032 C[0]=15 mm"),
    ("e_guia",         "Espesor de pared del perfil U",                         "3.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Sketch032 (2*1.5 mm)"),
    ("e_tope",         "Espesor de la tapa/tope inferior soldada",              "5.0 mm",   "L", None, "usuario", "Prototipo ensamblaje3 Pad012 (Length=5 mm)"),
    ("ver_alias_cota", "0=valor cota | 1=nombre parámetro en plano",            "0",        "N", None, "usuario", "Conmutador plano IRAM"),
]

pz = Pieza("Guia_Puerta_Carga_11", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

# Perfil U vertical (espalda en X in [0, e_guia], alas hacia +X hasta e_guia+ala_guia, centrado en Y)
ancho_ext = f"({p('luz_guia')} + 2 * {p('e_guia')})"
prof_ext = f"({p('ala_guia')} + {p('e_guia')})"

bloque_ext = pz.caja(
    "Perfil_U_Ext",
    prof_ext,
    ancho_ext,
    p("l_guia"),
    x="0 mm",
    y=f"-({ancho_ext} / 2)",
    z="0 mm",
)

# Canal interior abierto hacia +X y +Z (arranca en Z = e_tope para dejar el tope inferior integrado de 5 mm)
canal_int = pz.caja(
    "Perfil_U_Canal_Corte",
    f"({p('ala_guia')} + 10 mm)",
    p("luz_guia"),
    f"({p('l_guia')} - {p('e_tope')} + 10 mm)",
    x=p("e_guia"),
    y=f"-({p('luz_guia')} / 2)",
    z=p("e_tope"),
)

solido = pz.corte("Guia_Puerta_Carga_11_Solido", bloque_ext, canal_int)

for aux in (bloque_ext, canal_int):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular (2 unidades simétricas a ambos lados de la boca de carga)
pz.lcs("LCS_Origen")
pz.lcs("LCS_Base_Inferior", x="0 mm", y="0 mm", z="0 mm")
pz.lcs("LCS_Centro_Canal", x=f"({p('e_guia')} + {p('ala_guia')} / 2)", y="0 mm", z=p("e_tope"))
pz.lcs("LCS_Extremo_Superior", x="0 mm", y="0 mm", z=p("l_guia"))

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Guia_Puerta_Carga_11_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_11_Guia_Puerta_Carga")
page.Label = "Plano_11_Guia_Puerta_Carga"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_11_Guia_Puerta_Carga")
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
    "TITULO": "Guía Vertical de Puerta de Carga",
    "NUM_PLANO": "HC-11 - Pieza N° 11",
    "ESCALA": "1:5 (2:1)",
    "HOJA": "11/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 (Perfil U e=3 mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Frente (desde -Y hacia +Y: muestra longitud 800 mm y profundidad 18 mm)
v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_11_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 0.20  # 1:5 -> 800 mm = 160 mm alto
v_frente.X = 78.0
v_frente.Y = 175.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

# Vista Lateral (desde +X hacia -X: mira dentro del canal U de 27 mm × 800 mm)
v_lat = doc_p.addObject("TechDraw::DrawViewPart", "VP_11_Lateral")
page.addView(v_lat)
v_lat.Source = [sol_doc]
v_lat.Direction = App.Vector(1, 0, 0)
v_lat.XDirection = App.Vector(0, 1, 0)
v_lat.ScaleType = "Custom"
v_lat.Scale = 0.20  # 1:5
v_lat.X = 148.0
v_lat.Y = 175.0
v_lat.Caption = ""
estilizar_vista_iram(v_lat, mostrar_ocultas=False, mostrar_centros=False)

# Vista Planta ampliada (escala 2:1 -> sección U 27 × 18 mm se dibuja a 54 × 36 mm, ultra legible!)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_11_Seccion_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 2.0  # 2:1
v_planta.X = 240.0
v_planta.Y = 185.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

t_pl = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_11_Planta")
page.addView(t_pl)
t_pl.Text = ["SECCIÓN SUPERIOR (2:1)"]
t_pl.Font = "osifont"
t_pl.TextSize = 3.5
t_pl.X = 240.0
t_pl.Y = 236.0

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_11_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.5)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.18
v_iso.X = 345.0
v_iso.Y = 188.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_11_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 345.0
t_iso.Y = 266.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_11_Cuadro_Cotas",
    [
        ("Cantidad", "2 unidades por cubilote (izquierda y derecha)"),
        ("Sección", "Perfil U plegado Acero F-24: luz 21 × ala 15 × e=3 mm + tope e=5 mm"),
        ("Montaje", "A ambos lados de boca de carga (Z=1600..2400 recomendado)"),
        ("Estado prototipo", "Fiel a Body014 — Futuro Subensamblaje_Boca_Carga con polea"),
    ],
    notas_taller=[
        "Desbarbar interior del canal U. En rediseño integrar al Subensamblaje_Boca_Carga.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_frente, 10.0)
_esperar_hlr_vista(doc_p, v_lat, 10.0)
_esperar_hlr_vista(doc_p, v_planta, 10.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=False, dx_ext=5.0, dy_ext=4.0, eje_h=True, eje_v=False)

l_g = float(ss.get("l_guia").Value)
luz = float(ss.get("luz_guia").Value)
ala = float(ss.get("ala_guia").Value)
e_g = float(ss.get("e_guia").Value)
an_e = luz + 2.0 * e_g
pr_e = ala + e_g
xc_pl = 0.5 * pr_e
zc_fr = 0.5 * l_g

# Cota longitud total en VP_11_Frente
dim_l = acotar_distancia_coords_iram(
    doc_p, page, v_frente, "Cota_11_Largo",
    (-xc_pl, -zc_fr), (-xc_pl, l_g - zc_fr),
    tipo="DistanceY", offset_x=-14.0, offset_y=0.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=12.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_l, "l_guia")

# Cotas de sección en VP_11_Seccion_Planta (2:1, X = x - xc_pl, Y = y)
cotas_pl = [
    ("Cota_11_AnchoExt", (-xc_pl, -an_e / 2.0),           (-xc_pl,  an_e / 2.0),           "DistanceY", -14.0,  0.0, "", "luz_guia+2*e_guia"),
    ("Cota_11_Luz",      (pr_e - xc_pl, -luz / 2.0),      (pr_e - xc_pl,  luz / 2.0),      "DistanceY",  12.0,  0.0, "", "luz_guia"),
    ("Cota_11_ProfExt",  (-xc_pl, -an_e / 2.0),           (pr_e - xc_pl, -an_e / 2.0),     "DistanceX",   0.0, -14.0, "", "ala_guia+e_guia"),
    ("Cota_11_Ala",      (e_g - xc_pl,  luz / 2.0),       (pr_e - xc_pl,  luz / 2.0),      "DistanceX",   0.0,  14.0, "", "ala_guia"),
    ("Cota_11_Espesor",  (-xc_pl,  an_e / 2.0),           (e_g - xc_pl,   an_e / 2.0),     "DistanceX", -10.0,  14.0, "", "e_guia"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_pl:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_planta, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=3.0, permitir_cosmetico=True, despejar_colisiones=True,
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
