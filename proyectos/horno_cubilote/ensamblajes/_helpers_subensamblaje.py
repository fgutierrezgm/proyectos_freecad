"""Helpers compartidos para subensamblajes modulares (explotada viva, cordones 3D y planos IRAM)."""
import glob
import json
import os
import sys
import FreeCAD as App
import Part


def activar_compat_snap_draft():
    """Expone freecad.deprecation en FreeCAD Snap 27.1+ para abrir piezas con Draft arrays."""
    try:
        snap_usr = os.path.dirname(os.path.dirname(App.getResourceDir()))
        for dp in glob.glob(os.path.join(snap_usr, "local", "lib", "python*", "dist-packages")):
            if dp not in sys.path:
                sys.path.insert(0, dp)
        import freecad as fc_pkg
        for d in glob.glob(os.path.join(snap_usr, "local", "lib", "python*", "dist-packages", "freecad")):
            if d not in getattr(fc_pkg, "__path__", []):
                fc_pkg.__path__.append(d)
    except Exception:
        pass


def cargar_marimo(ruta_json):
    with open(ruta_json, "r", encoding="utf-8") as f:
        return json.load(f).get("parametros", {})


def m_param(params, alias):
    return float(params[alias]["valor_adoptado"])


def crear_cordon_filete_3d(doc, grupo, nombre, etiqueta, r_tubo, z_base, cateto_z, dir_z=1.0, plc=None):
    """Crea un cordón perimetral de soldadura de filete a 45° en 3D (IRAM 4536)."""
    p0 = App.Vector(float(r_tubo), 0.0, float(z_base))
    p1 = App.Vector(float(r_tubo) + float(cateto_z), 0.0, float(z_base))
    p2 = App.Vector(float(r_tubo), 0.0, float(z_base) + float(dir_z) * float(cateto_z))
    wire = Part.makePolygon([p0, p1, p2, p0])
    cara = Part.Face(wire)
    sol_w = cara.revolve(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 360.0)
    obj_w = doc.addObject("Part::Feature", nombre)
    obj_w.Label = etiqueta
    obj_w.Shape = sol_w
    if plc is not None:
        obj_w.Placement = plc
    if getattr(obj_w, "ViewObject", None) is not None:
        obj_w.ViewObject.ShapeColor = (0.88, 0.56, 0.16)
        obj_w.ViewObject.Transparency = 0
    if grupo is not None:
        grupo.addObject(obj_w)
    return obj_w


def _forma_hoja_link(lnk):
    """Extrae el sólido final de un App::Link transformado a su Placement actual."""
    lo = getattr(lnk, "LinkedObject", None)
    if lo is None:
        return None
    doc_h = lo.Document
    cands = [
        o for o in doc_h.Objects
        if o.isDerivedFrom("Part::Feature")
        and not o.isDerivedFrom("Part::Datum")
        and getattr(o, "Shape", None)
        and o.Shape.Solids
        and not any(p.isDerivedFrom("Part::Feature") and not p.isDerivedFrom("Part::Datum") for p in o.InList)
    ]
    if not cands:
        return None
    sh = cands[-1].Shape.copy()
    sh.Placement = lnk.Placement.multiply(sh.Placement)
    return sh


def capturar_compuesto_estado(doc, nombre_obj, extra_objs=None):
    """Captura todos los sólidos App::Link en su posición actual en un Part::Feature oculto en raíz del doc
    (fuera de AssemblyObject para no interferir con links del ensamblaje maestro ni doble-render en 3D).
    """
    formas = []
    for o in doc.Objects:
        if o.TypeId == "App::Link" and getattr(o, "LinkedObject", None):
            sh = _forma_hoja_link(o)
            if sh is not None and not sh.isNull():
                formas.append(sh)
    for eo in (extra_objs or []):
        if eo is not None and getattr(eo, "Shape", None) and not eo.Shape.isNull():
            sh = eo.Shape.copy()
            formas.append(sh)
    ex = doc.getObject(nombre_obj)
    if ex is not None:
        doc.removeObject(nombre_obj)
    obj = doc.addObject("Part::Feature", nombre_obj)
    obj.Label = nombre_obj
    obj.Shape = Part.makeCompound(formas) if formas else Part.Shape()
    obj.Visibility = False
    if getattr(obj, "ViewObject", None) is not None:
        obj.ViewObject.Visibility = False
    return obj


def establecer_explosion(ens, factor):
    """Cambia Parametros_Generales.explosion, recomputa y resuelve el subensamblaje."""
    ens.pg.set("B2", f"{float(factor):.2f}")
    ens.doc.recompute()
    ens.asm.solve()
    ens.doc.recompute()


def registrar_uniones_soldadas(asm, lista_uniones):
    if not hasattr(asm, "Uniones_Soldadas_IRAM4536"):
        asm.addProperty(
            "App::PropertyString",
            "Uniones_Soldadas_IRAM4536",
            "Fabricacion",
            "Especificación JSON de operaciones de soldadura según IRAM 4536 / ISO 2553",
        )
    asm.Uniones_Soldadas_IRAM4536 = json.dumps(lista_uniones, ensure_ascii=False)
