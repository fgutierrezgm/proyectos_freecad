# Caja de Viento Toroidal, Entrada Tangencial y Corona de Toberas — Pieza 09 — 100% Paramétrico (SSOT Marimo + Plano IRAM)
# Ejecución: /snap/bin/freecad.cmd proyectos/horno_cubilote/piezas/generar_caja_viento_toberas_09.py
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
    agregar_ejes_simetria_iram,
    agregar_simbolo_soldadura_iram,
    crear_cuadro_cotas_editable_iram,
    vincular_alias_cota_iram,
    resetear_colisiones_pagina,
    _esperar_hlr_vista,
)

MODO_DISENO = 2  # 2 = CNC / Planos (calderería)
SALIDA = os.path.join(AQUI, "Caja_Viento_Toberas_09.FCStd")

MATERIAL_ACERO_F24 = {
    "nombre": "Acero Estructural F-24 / SAE 1010 (Chapa y Caños Sch 40)",
    "densidad_num": "0.00000785",
    "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
    "color": (0.28, 0.36, 0.46),
    "transparencia": 0,
}

# (alias, descripción, nominal, tipo, mecha, origen, fuente)
DIMS = [
    ("d_ext_virola",    "Diámetro exterior de la virola (asiento toberas)",         "454.40 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[comparativa-cubilotes-didacticos-construidos]]"),
    ("l_tobera",        "Longitud libre de cada caño de tobera",                    "120.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[altura-y-distribucion-toberas]]"),
    ("d_int_tobera",    "Diámetro interior efectivo de cada tobera (Sch 40)",       "62.70 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[relacion-area-toberas]]"),
    ("d_ext_tobera",    "Diámetro exterior de cada caño de tobera (Sch 40)",        "73.00 mm",  "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[relacion-area-toberas]]"),
    ("n_toberas",       "Cantidad de toberas en corona circular (orientadas 45°)",  "4",         "N", None, "calculado", "MC_01_Demo_Integral_Cubilote [[relacion-area-toberas]]"),
    ("a_caja_viento",   "Sección transversal caja de viento [cm^2] (2.15*A_tob)",   "265.536",   "N", None, "calculado", "MC_01_Demo_Integral_Cubilote [[fuente-cubilote-ingenieria-quimica]]"),
    ("d_conducto_aire", "Diámetro interior conducto tangencial entrada de aire",    "134.48 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[fuente-cubilote-ingenieria-mecanica]]"),
    ("e_caja_viento",   "Espesor de pared del colector y conducto de entrada",      "3.20 mm",   "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[fuente-cubilote-ingenieria-quimica]]"),
    ("p_soplador_hp",            "Potencia estimada soplador [HP] (referencia Chicago Bl.)",      "1.41",      "N", None, "calculado", "MC_01_Demo_Integral_Cubilote [[fuente-catalogo-chicago-blower]]"),
    ("l_boca_aire",              "Longitud del tramo tangencial de entrada de aire (+Y)",         "460.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[fuente-catalogo-chicago-blower]]"),
    ("cateto_soldadura_brida_sec","Cateto z soldadura perimetral Brida_Entrada_Aire_14 (IRAM 4536)","4.00 mm", "L", None, "calculado", "MC_01_Demo_Integral_Cubilote [[dudas-abiertas-diseno-mecanico-y-proceso]]"),
    ("ver_alias_cota",           "0=valor cota | 1=nombre parámetro en plano",                    "0",         "N", None, "usuario",   "Conmutador plano IRAM"),
]

pz = Pieza("Caja_Viento_Toberas_09", ruta_salida=SALIDA, ruta_script=os.path.abspath(__file__))
pz.parametros(DIMS, modo=MODO_DISENO, escala="1.0", holgura_fdm="0.20 mm")
pz.materiales(MATERIAL_ACERO_F24, origen="norma")
p = pz.p

# Expresiones derivadas desde SSOT Marimo
r_virola = f"({p('d_ext_virola')} / 2)"
# a_caja_viento está en cm^2 -> multiplicar por 100 para mm^2 -> r2 = sqrt(A_mm2 / pi)
r2_toro = f"(sqrt({p('a_caja_viento')} * 100 / pi) * 1 mm)"
r1_toro = f"({r_virola} + {p('l_tobera')} + {r2_toro} - 10 mm)"
r_tob_int = f"({p('d_int_tobera')} / 2)"
r_tob_ext = f"({p('d_ext_tobera')} / 2)"
l_cano_tot = f"({r1_toro} - {r_virola})"
r_cond_int = f"({p('d_conducto_aire')} / 2)"
r_cond_ext = f"({p('d_conducto_aire')} / 2 + {p('e_caja_viento')})"

# --- 1. Toroide exterior e interior (colector de aire, Z=0 local)
toro_ext = pz.nuevo("Part::Torus", "Toroide_Ext")
toro_ext.setExpression("Radius1", r1_toro)
toro_ext.setExpression("Radius2", r2_toro)

toro_int = pz.nuevo("Part::Torus", "Toroide_Int_Corte")
toro_int.setExpression("Radius1", r1_toro)
toro_int.setExpression("Radius2", f"({r2_toro} - {p('e_caja_viento')})")

# --- 2. Corona de caños de tobera (desfasados 180/n_toberas = 45° para n=4, coaxiales con Cuerpo_Cubilote_01)
cano_ext_0 = pz.cil("Cano_Tobera_Ext_Base", r_tob_ext, l_cano_tot, y=f"-({r_virola})")
cano_ext_0.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)
cano_ext_0.Visibility = False

n_tob_val = int(round(float(pz.hoja.get("n_toberas"))))
corona_ext = Draft.make_polar_array(
    cano_ext_0, number=n_tob_val, angle=360.0, center=App.Vector(0, 0, 0), use_link=False
)
corona_ext.Label = "Corona_Canos_Ext"
corona_ext.Fuse = False
corona_ext.setExpression("NumberPolar", p("n_toberas"))
corona_ext.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), 180.0 / max(1, n_tob_val))
corona_ext.setExpression("Placement.Rotation.Angle", f"(180 deg / {p('n_toberas')})")
pz.part.addObject(corona_ext)
pz._usados.add(corona_ext.Name)
corona_ext.Visibility = False

cano_int_0 = pz.cil("Cano_Tobera_Int_Base", r_tob_int, f"({l_cano_tot} + 10 mm)", y=f"-({r_virola} - 10 mm)")
cano_int_0.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), 90)
cano_int_0.Visibility = False

corona_int = Draft.make_polar_array(
    cano_int_0, number=n_tob_val, angle=360.0, center=App.Vector(0, 0, 0), use_link=False
)
corona_int.Label = "Corona_Canos_Int_Corte"
corona_int.Fuse = False
corona_int.setExpression("NumberPolar", p("n_toberas"))
corona_int.Placement.Rotation = App.Rotation(App.Vector(0, 0, 1), 180.0 / max(1, n_tob_val))
corona_int.setExpression("Placement.Rotation.Angle", f"(180 deg / {p('n_toberas')})")
pz.part.addObject(corona_int)
pz._usados.add(corona_int.Name)
corona_int.Visibility = False

# --- 3. Boca tangencial de entrada de aire desde soplador (en X = -r1_toro, apuntando hacia +Y, lado trasero)
boca_ext = pz.cil("Boca_Aire_Ext", r_cond_ext, p("l_boca_aire"), x=f"-({r1_toro})", y="0 mm", z="0 mm")
boca_ext.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

boca_int = pz.cil(
    "Boca_Aire_Int_Corte",
    r_cond_int,
    f"({p('l_boca_aire')} + 20 mm)",
    x=f"-({r1_toro})",
    y="-10 mm",
    z="0 mm",
)
boca_int.Placement.Rotation = App.Rotation(App.Vector(1, 0, 0), -90)

# --- 4. Fusión exterior + vaciado interior completo
ext_unido = pz.fusion("Caja_Viento_Ext_Unida", [toro_ext, corona_ext, boca_ext])
c1 = pz.corte("Caja_Viento_Sin_ToroInt", ext_unido, toro_int)
c2 = pz.corte("Caja_Viento_Sin_CanosInt", c1, corona_int)
solido = pz.corte("Caja_Viento_Toberas_09_Solido", c2, boca_int)

for aux in (toro_ext, toro_int, cano_ext_0, corona_ext, cano_int_0, corona_int, boca_ext, boca_int, ext_unido, c1, c2):
    aux.Visibility = False

# Conectores LCS para ensamblaje modular
pz.lcs("LCS_Origen")
pz.lcs("LCS_Centro_Toberas", z="0 mm")
pz.lcs("LCS_Entrada_Aire", x=f"-({r1_toro})", y=p("l_boca_aire"), z="0 mm")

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

d_vir = float(ss.get("d_ext_virola").Value)
l_tob = float(ss.get("l_tobera").Value)
d_ti = float(ss.get("d_int_tobera").Value)
d_te = float(ss.get("d_ext_tobera").Value)
n_tob = int(round(float(ss.get("n_toberas"))))
a_cv = float(ss.get("a_caja_viento"))
d_cond = float(ss.get("d_conducto_aire").Value)
e_cv = float(ss.get("e_caja_viento").Value)
p_hp = float(ss.get("p_soplador_hp"))
l_boca = float(ss.get("l_boca_aire").Value)
z_sold_aire = float(ss.get("cateto_soldadura_brida_sec").Value)
r2_t = math.sqrt(a_cv * 100.0 / math.pi)
r1_t = d_vir / 2.0 + l_tob + r2_t - 10.0
r_ext_tot = r1_t + r2_t

sc_p = 0.10 if r_ext_tot <= 600.0 else (1.0 / 15.0)
masa_kg = sol_doc.Shape.Volume * 0.00000785
masa_txt = f"{masa_kg:.1f} kg".replace(".", ",")
tpl.EditableTexts = {
    "INSTITUCION": "Facultad de Ciencias Aplicadas a la Industria - UNCUYO",
    "CARRERA": "Ingeniería Mecánica",
    "CATEDRA": "Ciencia y Tecnología de los Materiales",
    "CURSO": "Proyecto Didáctico - Horno de Cubilote",
    "PROFESOR": "Cátedra CyTM",
    "PROYECTO": "Horno de Cubilote Didáctico (SSOT Marimo)",
    "TITULO": "Caja de Viento y Corona de Toberas",
    "NUM_PLANO": "HC-09 - Pieza N° 09",
    "ESCALA": "1:10" if sc_p >= 0.09 else "1:15",
    "HOJA": "9/11",
    "FECHA": "10/12/2026",
    "MATERIAL": f"Acero F-24 (e={e_cv:.1f} mm / Sch 40)",
    "TOL_GRAL": "ISO 2768-cK",
    "MASA": masa_txt,
    "AUTOR": "Dib.: F. Gutiérrez",
    "APROBADO": "Rev.: Marimo",
}

resetear_colisiones_pagina(page.Name)

v_planta = doc_p.addObject("TechDraw::DrawViewPart", "VP_09_Planta")
page.addView(v_planta)
v_planta.Source = [sol_doc]
v_planta.Direction = App.Vector(0, 0, 1)
v_planta.XDirection = App.Vector(1, 0, 0)
v_planta.ScaleType = "Custom"
v_planta.Scale = sc_p
v_planta.X = 120.0
v_planta.Y = 122.0
v_planta.Caption = ""
estilizar_vista_iram(v_planta, mostrar_ocultas=False, mostrar_centros=False)

v_frente = doc_p.addObject("TechDraw::DrawViewPart", "VP_09_Frente")
page.addView(v_frente)
v_frente.Source = [sol_doc]
v_frente.Direction = App.Vector(0, -1, 0)
v_frente.XDirection = App.Vector(1, 0, 0)
v_frente.ScaleType = "Custom"
v_frente.Scale = sc_p
v_frente.X = 120.0
v_frente.Y = 238.0
v_frente.Caption = ""
estilizar_vista_iram(v_frente, mostrar_ocultas=False, mostrar_centros=False)

v_iso = doc_p.addObject("TechDraw::DrawViewPart", "VP_09_Iso")
page.addView(v_iso)
v_iso.Source = [sol_doc]
v_iso.Direction = App.Vector(1, -1, 0.9)
v_iso.XDirection = App.Vector(1, 1, 0)
v_iso.ScaleType = "Custom"
v_iso.Scale = sc_p * 0.78
v_iso.X = 325.0
v_iso.Y = 200.0
v_iso.Caption = ""
estilizar_vista_iram(v_iso, mostrar_ocultas=False, mostrar_centros=False)

t_iso = doc_p.addObject("TechDraw::DrawViewAnnotation", "Txt_09_Iso")
page.addView(t_iso)
t_iso.Text = ["PERSPECTIVA ISOMÉTRICA"]
t_iso.Font = "osifont"
t_iso.TextSize = 3.5
t_iso.X = 325.0
t_iso.Y = 262.0

crear_cuadro_cotas_editable_iram(
    doc_p,
    page,
    "VP_09_Cuadro_Cotas",
    [
        ("Cantidad", f"1 conjunto soldado (colector + {n_tob} toberas + boca aire)"),
        ("Colector", f"A={a_cv:.1f} cm² (R1={r1_t:.1f}, Øsec={2*r2_t:.1f} mm, e={e_cv:.2f} mm)"),
        ("Toberas", f"{n_tob}× Caño Ø{d_te:.1f}/Ø{d_ti:.1f} mm (2 1/2\" Sch 40) a 45°, asiento Ø{d_vir:.1f}"),
        ("Entrada aire", f"Tangencial Ø{d_cond:.1f} × L={l_boca:.0f} mm (+Y en -X) | Soplador ~{p_hp:.2f} HP ≤ 2 HP"),
        ("BRIDA ENTRADA", f"SOLDAR Brida_Entrada_Aire_14 en extremo conducto (+Y): filete z={z_sold_aire:.0f} mm (IRAM 4536)"),
    ],
    notas_taller=[
        "Sincronizado con Marimo (MC_01). Soldar Brida_Entrada_Aire_14 enrasada en extremo +Y para acople desmontable.",
        "Prever mirillas de inspección Pyrex frente a cada tobera.",
    ],
    y_base_min=64.5,
)

doc_p.recompute()
_esperar_hlr_vista(doc_p, v_planta, 12.0)
_esperar_hlr_vista(doc_p, v_frente, 12.0)

agregar_ejes_simetria_iram(v_planta, es_revolucion=True, dx_ext=5.0, dy_ext=5.0, eje_h=True, eje_v=True)
agregar_ejes_simetria_iram(v_frente, es_revolucion=False, dx_ext=5.0, dy_ext=4.0, eje_h=True, eje_v=True)

# Cotas sobre VP_09_Planta
bb = sol_doc.Shape.BoundBox
xc_p = 0.5 * (bb.XMin + bb.XMax)
yc_p = 0.5 * (bb.YMin + bb.YMax)

# Símbolo normativo IRAM 4536 indicando soldadura de Brida_Entrada_Aire_14 en el extremo +Y del conducto
agregar_simbolo_soldadura_iram(
    doc_p,
    page,
    v_planta,
    "09_Brida_Aire",
    pt_ancla_2d=(-r1_t - xc_p, l_boca - yc_p),
    dx_codo_mm=-14.0,
    dy_codo_mm=14.0,
    largo_ref_mm=22.0,
    lado_flecha={"tipo": "fillet", "izq": f"z{z_sold_aire:.0f}"},
    lado_opuesto={"tipo": "bead", "izq": "sello"},
    perimetral=True,
    cola_txt="SOLDAR Brida_Entrada_Aire_14",
)
cotas_pl = [
    ("Cota_09_DextTot", (-r_ext_tot - xc_p, -yc_p), (r_ext_tot - xc_p, -yc_p), "DistanceX", 0.0,  62.0, "⌀", "2*(r1+r2)"),
    ("Cota_09_DintAs",  (-d_vir / 2.0 - xc_p, -yc_p), (d_vir / 2.0 - xc_p, -yc_p), "DistanceX", 0.0, -60.0, "⌀", "d_ext_virola"),
]
for nm_c, p1_2d, p2_2d, tipo_c, ox_c, oy_c, pref_c, alias_c in cotas_pl:
    dim_c = acotar_distancia_coords_iram(
        doc_p, page, v_planta, nm_c,
        p1_2d, p2_2d, tipo=tipo_c,
        offset_x=ox_c, offset_y=oy_c,
        prefijo_txt=pref_c, fmt="%.1f",
        tol_busqueda=20.0, permitir_cosmetico=True, despejar_colisiones=True,
    )
    vincular_alias_cota_iram(dim_c, alias_c)

# Cota altura del toroide (2*r2) en VP_09_Frente
dim_h = acotar_distancia_coords_iram(
    doc_p, page, v_frente, "Cota_09_D_SeccToro",
    (r_ext_tot - xc_p, -r2_t), (r_ext_tot - xc_p, r2_t),
    tipo="DistanceY", offset_x=16.0, offset_y=0.0,
    prefijo_txt="⌀", fmt="%.1f",
    tol_busqueda=20.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_h, "2*sqrt(a_caja_viento*100/pi)")

# Cota diámetro exterior entrada de aire en VP_09_Frente (X = -r1_toro, centro en Z=0)
dim_air = acotar_distancia_coords_iram(
    doc_p, page, v_frente, "Cota_09_D_Conducto",
    (-r1_t - xc_p, -(d_cond / 2.0)), (-r1_t - xc_p, (d_cond / 2.0)),
    tipo="DistanceY", offset_x=-26.0, offset_y=0.0,
    prefijo_txt="⌀", fmt="%.1f",
    tol_busqueda=15.0, permitir_cosmetico=True, despejar_colisiones=True,
)
vincular_alias_cota_iram(dim_air, "d_conducto_aire")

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
