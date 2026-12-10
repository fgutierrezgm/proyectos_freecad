# Canal de Colada (Piquera) — Pieza 07 — 100% Paramétrico (Sólido + Plano IRAM embebido)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_canal_colada_07.py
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
SALIDA = os.path.join(AQUI, "Canal_Colada_07.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 (Caño / Chapa e=5 mm)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.45, 0.38, 0.34),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("d_colada",       "Diámetro interior de la media caña",           "30.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dec-orificio-sangrado-20-40mm]]"),
    ("e_canal",        "Espesor radial de pared del canal",            "4.00 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dec-orificio-sangrado-20-40mm]]"),
    ("l_canal_colada", "Longitud inclinada del canal de colada",       "150.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dec-orificio-sangrado-20-40mm]]"),
    ("angulo_colada",  "Inclinación descendente del canal (grados)",   "10",        "N", None, "calculado", "MC_01_Demo_Integral_Cubilote [[geometria-solera-cama-arena]]"),
    ("ver_alias_cota", "0=valor cota | 1=nombre parámetro en plano",   "0",         "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Canal_Colada_07", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

r_int_expr = f"({p('d_colada')} / 2)"
r_ext_expr = f"({p('d_colada')} / 2 + {p('e_canal')})"
ang_rot_expr = f"(90 deg + {p('angulo_colada')} * 1 deg)"

# Tubo base inclinado hacia -Y descendiendo en -Z a angulo_colada
# Eje local +Z rotado +(90 + ang) alrededor de +X apunta a (0, -cos(ang), -sin(ang))
cil_ext = pz.cil("Canal_Ext", r_ext_expr, p("l_canal_colada"))
cil_ext.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 100.0)
cil_ext.setExpression("Placement.Rotation.Angle", ang_rot_expr)

# Cilindro interior de corte extendido 10 mm en cada extremo a lo largo del eje inclinado
cil_int = pz.cil(
    "Canal_Int_Corte",
    r_int_expr,
    f"({p('l_canal_colada')} + 20 mm)",
    y=f"(10 mm * cos({p('angulo_colada')} * 1 deg))",
    z=f"(10 mm * sin({p('angulo_colada')} * 1 deg))",
)
cil_int.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 100.0)
cil_int.setExpression("Placement.Rotation.Angle", ang_rot_expr)

tubo = pz.corte("Canal_Tubo", cil_ext, cil_int)

# Caja de corte de la mitad superior para obtener media caña (en el sistema rotado del tubo:
# +Y_local rotado +(90+ang) en +X apunta a (0, -sin(ang), +cos(ang)), o sea HACIA ARRIBA!)
corte_mitad_sup = pz.caja(
    "Corte_Mitad_Superior",
    f"(2 * {r_ext_expr} + 20 mm)",
    f"({r_ext_expr} + 20 mm)",
    f"({p('l_canal_colada')} + 20 mm)",
    x=f"-({r_ext_expr} + 10 mm)",
    y=f"(10 mm * cos({p('angulo_colada')} * 1 deg))",
    z=f"(10 mm * sin({p('angulo_colada')} * 1 deg))",
)
corte_mitad_sup.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 100.0)
corte_mitad_sup.setExpression("Placement.Rotation.Angle", ang_rot_expr)

solido = pz.corte("Canal_Colada_07_Solido", tubo, corte_mitad_sup)

for aux in (cil_ext, cil_int, tubo, corte_mitad_sup):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular (LCS_Acople_Virola acopla con Cuerpo_Cubilote_01.LCS_Boca_Colada)
pz.lcs("LCS_Origen")
pz.lcs("LCS_Acople_Virola", x="0 mm", y="0 mm", z="0 mm")
pz.lcs(
    "LCS_Punta_Descarga",
    x="0 mm",
    y=f"-({p('l_canal_colada')} * cos({p('angulo_colada')} * 1 deg))",
    z=f"-({p('l_canal_colada')} * sin({p('angulo_colada')} * 1 deg))",
)

pz.reporte_fisico(solido)
pz.cerrar(solido, SALIDA)

# --- Plano TechDraw paramétrico IRAM embebido en el mismo .FCStd
configurar_preferencias_techdraw_iram()
doc_p = App.openDocument(SALIDA)
sol_doc = doc_p.getObject("Canal_Colada_07_Solido")
ss = doc_p.getObject("Parametros")

dir_plantillas = os.path.join(RAIZ, "_plantillas")
rutas_tpl = asegurar_plantillas_iram(dir_plantillas)

page = doc_p.addObject("TechDraw::DrawPage", "Plano_07_Canal_Colada")
page.Label = "Plano_07_Canal_Colada"
page.ProjectionType = "First angle"
tpl = doc_p.addObject("TechDraw::DrawSVGTemplate", "Template_Plano_07_Canal_Colada")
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
    "TITULO": "Canal de Colada (Piquera)",
    "NUM_PLANO": "HC-07 - Pieza N° 07",
    "ESCALA": "1:1",
    "HOJA": "7/11",
    "FECHA": "03/12/2026",
    "MATERIAL": "Acero F-24 (e=5 mm)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Pendiente",
}

resetear_colisiones_pagina(page.Name)

# Vista Lateral (desde +X hacia -X: verdadera magnitud del largo 150 mm e inclinación 10°)
v_lat = doc_p.addObject("TechDraw::DrawViewPart", "VP_07_Lateral")
page.addView(v_lat)
v_lat.Source = [sol_doc]
v_lat.Direction = App.Vector(1, 0, 0)
v_lat.XDirection = App.Vector(0, 1, 0)
v_lat.ScaleType = "Custom"
v_lat.Scale = 1.0  # 1:1 -> 150 mm
v_lat.X = 120.0
v_lat.Y = 205.0
v_lat.Caption = ""
estilizar_vista_iram(v_lat, mostrar_ocultas=False, mostrar_centros=False)

# Vista Frente (desde -Y hacia +Y: muestra la sección semicircular Ø40/Ø50)
v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_07_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = 1.0  # 1:1 -> 50 mm ancho
v_frente.X = 248.0
v_frente.Y = 205.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

# Vista Planta (desde +Z)
v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_07_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(0, 1, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = 1.0  # 1:1 -> 150 x 50 mm
v_planta.X = 120.0
v_planta.Y = 98.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

# Vista Isométrica
v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_07_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.8)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = 0.75
v_iso.X = 340.0
v_iso.Y = 205.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_07_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 340.0
t_iso.Y = 258.0

d_c = float(ss.get("d_colada").Value)
e_c = float(ss.get("e_canal").Value)
l_c = float(ss.get("l_canal_colada").Value)
ang_deg = float(ss.get("angulo_colada"))
ang = math.radians(ang_deg)
r_i = d_c / 2.0
r_e = r_i + e_c

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_07_Cuadro_Cotas",
    [
        ("Cantidad", "1 unidad"),
        ("Fabricación", f"Medio caño Acero F-24 Ø{d_c+2*e_c:.0f}×{e_c:.0f} mm (Øint {d_c:.0f}), largo {l_c:.0f} mm, {ang_deg:.0f}°"),
        ("Acople", "Boca de colada (-Y) de Cuerpo_Cubilote_01 (frente despejado de patas)"),
        ("Sincronización", "SSOT Marimo (MC_01) — rango 20–40 mm según wiki"),
    ],
    notas_taller=[
        f"Inclinación descendente {ang_deg:.0f}° hacia la cuchara. Revestir con barro refractario en operación.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_lat, 10.0)
_esperar_hlr_vista(doc_p, v_frente, 10.0)
_esperar_hlr_vista(doc_p, v_planta, 10.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=False, dx_ext=5.0, dy_ext=4.0, eje_h=True, eje_v=False)

# BoundBox del sólido para centrar coords 2D en vistas
bb = sol_doc.Shape.BoundBox
yc = 0.5 * (bb.YMin + bb.YMax)
zc = 0.5 * (bb.ZMin + bb.ZMax)

# Extremos del borde superior del canal en plano YZ
y_ini, z_ini = 0.0, 0.0
y_fin, z_fin = -l_c * math.cos(ang), -l_c * math.sin(ang)

# Cotas sobre VP_07_Lateral (X = y - yc, Y = z - zc)
cotas_lat = [
    ("Cota_07_Largo",    (y_fin - yc, z_fin - zc), (y_ini - yc, z_ini - zc), "Distance",   0.0,  14.0, "", "l_canal_colada"),
    ("Cota_07_Descenso", (y_fin - yc, z_fin - zc), (y_ini - yc, z_ini - zc), "DistanceY", 14.0,   0.0, "", "l_canal_colada*sin(angulo_colada)"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_lat:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_lat, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.1f",
        tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Cotas sobre VP_07_Planta (X = y - yc, Y = -x)
cotas_pl = [
    ("Cota_07_Dext",  (y_ini - yc, -r_e), (y_ini - yc,  r_e), "DistanceY",  14.0, 0.0, "", "d_colada+2*e_canal"),
    ("Cota_07_Dint",  (y_fin - yc, -r_i), (y_fin - yc,  r_i), "DistanceY", -14.0, 0.0, "", "d_colada"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_pl:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_planta, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.0f",
        tol_busqueda=10.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Cota de espesor en VP_07_Frente (X = x, Y = z - zc)
dim_ep = acotar_distancia_coords_iram(
    doc_p, page, v_frente, "Cota_07_Espesor",
    (r_i, z_ini - zc), (r_e, z_ini - zc),
    tipo="DistanceX", offset_x=10.0, offset_y=12.0,
    prefijo_txt="", fmt="%.0f",
    tol_busqueda=2.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_ep, "e_canal")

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
