#!/usr/bin/env python3
"""actualizar_cad_rapido.py — Actualizador ultrarrápido Marimo -> FreeCAD (1 solo proceso).

Permite actualizar todas las piezas paramétricas y los ensamblajes desde
`calculos/parametros_calculados.json` en segundos, sin depender de IA.

Modos:
  - Rápido (por defecto): actualiza la hoja `Parametros` de cada `.FCStd` existente,
    recalcula sólidos preservando los planos IRAM embebidos, y re-resuelve los ensamblajes.
    (Si falta algún `.FCStd`, lo genera automáticamente ejecutando su script `generar_*.py`.)
  - Completo (`REGENERAR_PLANOS=1`): regenera desde cero todos los `generar_*.py` + planos IRAM.

Ejecución desde CLI (sin interfaz):
  PROYECTO=horno_cubilote /snap/bin/freecad.cmd _herramientas/actualizar_cad_rapido.py
  PROYECTO=horno_cubilote REGENERAR_PLANOS=1 /snap/bin/freecad.cmd _herramientas/actualizar_cad_rapido.py

También puede importarse y ejecutarse directamente dentro de FreeCAD GUI (con render PNG).
"""
import glob
import json
import os
import runpy
import sys
import time
import FreeCAD as App

# Compatibilidad FreeCAD Snap 27.1+ (expone freecad.deprecation requerido por Draft al abrir piezas con arrays)
try:
    _snap_usr = os.path.dirname(os.path.dirname(App.getResourceDir()))
    for _dp in glob.glob(os.path.join(_snap_usr, "local", "lib", "python*", "dist-packages")):
        if _dp not in sys.path:
            sys.path.insert(0, _dp)
    import freecad as _fc_pkg
    for _d in glob.glob(os.path.join(_snap_usr, "local", "lib", "python*", "dist-packages", "freecad")):
        if _d not in getattr(_fc_pkg, "__path__", []):
            _fc_pkg.__path__.append(_d)
except Exception:
    pass


def _cerrar_todos_los_docs():
    for nm in list(App.listDocuments().keys()):
        try:
            App.closeDocument(nm)
        except Exception:
            pass


def _ocultar_juntas_y_ejes(doc):
    """Oculta joints, grupo Joints y ejes/planos de origen del ensamblaje para mostrar solo los sólidos."""
    for o in doc.Objects:
        es_joint = (
            o.TypeId == "Assembly::JointGroup"
            or hasattr(o, "JointType")
            or o.Name.startswith(("Joint_", "Grounded_"))
            or o.TypeId in ("App::Origin", "App::Line", "App::Plane", "App::Point")
        )
        if es_joint:
            try:
                o.Visibility = False
            except Exception:
                pass
            if getattr(o, "ViewObject", None) is not None:
                try:
                    o.ViewObject.Visibility = False
                except Exception:
                    pass


def _actualizar_parametros_en_fcstd(ruta_fcstd, params_marimo):
    """Actualiza en sitio la hoja `Parametros` de un `.FCStd` solo si algún valor cambió (pausando HLR TechDraw)."""
    doc = App.openDocument(ruta_fcstd)
    ss = doc.getObject("Parametros")
    actualizados = 0
    if ss is not None:
        celdas = ss.getNonEmptyCells() if hasattr(ss, "getNonEmptyCells") else ss.getUsedCells()
        filas = sorted({int(c[1:]) for c in celdas if c.startswith("A") and c[1:].isdigit() and int(c[1:]) >= 7})
        cambios = []
        for r in filas:
            try:
                alias = str(ss.get(f"A{r}")).strip()
            except Exception:
                continue
            try:
                origen = str(ss.get(f"F{r}")).strip()
            except Exception:
                origen = ""
            if origen == "calculado" and alias in params_marimo:
                info = params_marimo[alias]
                nom_m = str(info.get("nominal_freecad", "")).strip()
                fte_m = str(info.get("fuente_columna_g", "")).strip()
                try:
                    val_act_obj = ss.get(f"D{r}")
                    v_act = float(val_act_obj.Value) if hasattr(val_act_obj, "Value") else float(val_act_obj)
                except Exception:
                    v_act = None
                try:
                    v_m = float(info.get("valor_adoptado"))
                except Exception:
                    v_m = None
                cambio_num = (v_act is None or v_m is None) or (abs(v_m - v_act) > 1e-4)
                if nom_m and cambio_num:
                    cambios.append((r, nom_m, fte_m))
        if cambios:
            paginas_td = [o for o in doc.Objects if o.isDerivedFrom("TechDraw::DrawPage")]
            estados_ku = []
            for pg in paginas_td:
                if hasattr(pg, "KeepUpdated"):
                    estados_ku.append((pg, bool(pg.KeepUpdated)))
                    pg.KeepUpdated = False
            for r, nom_m, fte_m in cambios:
                ss.set(f"D{r}", nom_m)
                if fte_m:
                    ss.set(f"G{r}", fte_m)
                actualizados += 1
            doc.recompute()
            for pg, est in estados_ku:
                pg.KeepUpdated = est
            doc.save()
    App.closeDocument(doc.Name)
    return actualizados


def actualizar_proyecto_cad(
    dir_proyecto,
    regenerar_planos=False,
    capturar_preview_png=None,
    abrir_en_gui=False,
    abrir_subensamblaje=False,
):
    """Actualiza piezas y ensamblajes de un proyecto desde `calculos/parametros_calculados.json`."""
    t_ini = time.time()
    dir_proyecto = os.path.abspath(dir_proyecto)
    ruta_json = os.path.join(dir_proyecto, "calculos", "parametros_calculados.json")
    if not os.path.isfile(ruta_json):
        raise FileNotFoundError(f"No se encontró {ruta_json}. Guardá primero los parámetros desde Marimo.")

    with open(ruta_json, "r", encoding="utf-8") as f:
        datos = json.load(f)
    params_marimo = datos.get("parametros", {})

    dir_piezas = os.path.join(dir_proyecto, "piezas")
    dir_ens = os.path.join(dir_proyecto, "ensamblajes")

    _cerrar_todos_los_docs()

    # Descubrir scripts de piezas activos (excluyendo el legacy Bisagra_Fondo_06 si ya existen 06A..06D)
    scripts_piezas = sorted(glob.glob(os.path.join(dir_piezas, "generar_*.py")))
    tiene_bisagra_comercial = any("generar_bisagra_06a_" in os.path.basename(s) for s in scripts_piezas)
    if tiene_bisagra_comercial:
        scripts_piezas = [s for s in scripts_piezas if os.path.basename(s) != "generar_bisagra_fondo_06.py"]

    os.environ["FORZAR"] = "1"
    n_piezas_ok = 0
    n_params_sync = 0

    if regenerar_planos:
        for sc in scripts_piezas:
            runpy.run_path(sc, run_name="__main__")
            n_piezas_ok += 1
    else:
        # Modo rápido: actualiza hoja Parametros en sitio si el .FCStd ya existe; si falta, ejecuta su script
        mapa_scripts = {}
        scripts_sin_salida = []
        for sc in scripts_piezas:
            txt = open(sc, encoding="utf-8").read()
            import re
            m = re.search(r'SALIDA\s*=\s*os\.path\.join\([^,]+,\s*"([^"]+\.FCStd)"\)', txt)
            if m:
                mapa_scripts[os.path.join(dir_piezas, m.group(1))] = sc
            else:
                scripts_sin_salida.append(sc)
        for ruta_fcstd, sc in mapa_scripts.items():
            if os.path.isfile(ruta_fcstd):
                n_params_sync += _actualizar_parametros_en_fcstd(ruta_fcstd, params_marimo)
            else:
                runpy.run_path(sc, run_name="__main__")
            n_piezas_ok += 1
        for sc in scripts_sin_salida:
            runpy.run_path(sc, run_name="__main__")
            n_piezas_ok += 1

    # Activar AssemblyWorkbench si hay GUI para conservar ViewProviderJoint interactivo
    if App.GuiUp:
        try:
            import FreeCADGui as Gui
            Gui.activateWorkbench("AssemblyWorkbench")
        except Exception:
            pass

    # Regenerar subensamblajes primero y luego el ensamblaje principal
    scripts_ens = sorted(glob.glob(os.path.join(dir_ens, "generar_*.py")))
    scripts_sub = [s for s in scripts_ens if "subensamblaje" in os.path.basename(s).lower()]
    scripts_main = [s for s in scripts_ens if s not in scripts_sub]

    for sc in scripts_sub + scripts_main:
        _cerrar_todos_los_docs()
        runpy.run_path(sc, run_name="__main__")

    # Identificar ensamblaje principal y subensamblaje de bisagra
    ens_principal = os.path.join(dir_ens, "Ensamblaje_Horno_Cubilote.FCStd")
    if not os.path.isfile(ens_principal):
        cands = sorted(glob.glob(os.path.join(dir_ens, "Ensamblaje_*.FCStd")))
        ens_principal = cands[0] if cands else ""
    sub_bisagra = os.path.join(dir_ens, "Subensamblaje_Bisagra_Comercial_06.FCStd")

    # Calcular masa metálica total y capturar preview PNG si estamos en GUI
    _cerrar_todos_los_docs()
    masa_total_kg = 0.0
    n_instancias = 0
    png_generado = ""

    def _sumar_masa_recursiva(doc_cur):
        m_tot = 0.0
        n_hojas = 0
        for o in doc_cur.Objects:
            if o.TypeId == "App::Link" and getattr(o, "LinkedObject", None):
                lo = o.LinkedObject
                if lo.isDerivedFrom("Assembly::AssemblyObject"):
                    m_sub, n_sub = _sumar_masa_recursiva(lo.Document)
                    m_tot += m_sub
                    n_hojas += n_sub
                elif hasattr(o, "Shape") and o.Shape and not o.Shape.isNull():
                    n_hojas += 1
                    dens = 0.00000680 if "Arandela_Bronce" in o.Name or "06D" in o.Name else 0.00000785
                    m_tot += abs(o.Shape.Volume) * dens
        return m_tot, n_hojas

    if ens_principal and os.path.isfile(ens_principal):
        doc_ens = App.openDocument(ens_principal)
        doc_ens.recompute()
        masa_total_kg, n_instancias = _sumar_masa_recursiva(doc_ens)

        if App.GuiUp:
            import FreeCADGui as Gui
            from PySide import QtWidgets

            _ocultar_juntas_y_ejes(doc_ens)
            lnk_c = doc_ens.getObject("Cuerpo_Cubilote_01") or doc_ens.getObject("Sub_01_Cuerpo_Soldado")
            if lnk_c and lnk_c.ViewObject:
                lnk_c.ViewObject.Transparency = 55

            App.setActiveDocument(doc_ens.Name)
            gd = Gui.getDocument(doc_ens.Name)
            if gd and gd.ActiveView:
                gd.ActiveView.viewIsometric()
                gd.ActiveView.fitAll()
                QtWidgets.QApplication.processEvents()
                if capturar_preview_png:
                    os.makedirs(os.path.dirname(os.path.abspath(capturar_preview_png)), exist_ok=True)
                    gd.ActiveView.saveImage(capturar_preview_png, 960, 640, "Current")
                    if os.path.isfile(capturar_preview_png):
                        png_generado = capturar_preview_png

            if abrir_subensamblaje and os.path.isfile(sub_bisagra):
                doc_sub = App.openDocument(sub_bisagra)
                _ocultar_juntas_y_ejes(doc_sub)
                doc_sub.recompute()
                gd_s = Gui.getDocument(doc_sub.Name)
                if gd_s and gd_s.ActiveView:
                    gd_s.ActiveView.viewIsometric()
                    gd_s.ActiveView.fitAll()
                # Dejar ensamblaje principal activo en primer plano
                mw = Gui.getMainWindow()
                mdi = mw.findChild(QtWidgets.QMdiArea)
                if mdi:
                    for sub in mdi.subWindowList():
                        if doc_ens.Name in sub.windowTitle():
                            mdi.setActiveSubWindow(sub)
                            break
                App.setActiveDocument(doc_ens.Name)
                QtWidgets.QApplication.processEvents()

            if not abrir_en_gui:
                _cerrar_todos_los_docs()
        else:
            _cerrar_todos_los_docs()

    resumen = {
        "ok": True,
        "modo": "completo_con_planos" if regenerar_planos else "rapido_3d",
        "tiempo_s": round(time.time() - t_ini, 2),
        "piezas_actualizadas": n_piezas_ok,
        "parametros_sincronizados": n_params_sync,
        "instancias_ensamblaje": n_instancias,
        "masa_total_kg": round(masa_total_kg, 1),
        "ensamblaje": ens_principal,
        "preview_png": png_generado,
    }
    print("ACTUALIZAR_CAD_RESUMEN:" + json.dumps(resumen, ensure_ascii=False))
    return resumen


def main():
    raiz = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    proy = os.environ.get("PROYECTO", "horno_cubilote").strip()
    dir_proy = os.path.join(raiz, "proyectos", proy)
    reg_planos = os.environ.get("REGENERAR_PLANOS", "0").strip() == "1"
    png = os.environ.get("PREVIEW_PNG", "").strip() or None
    actualizar_proyecto_cad(
        dir_proy,
        regenerar_planos=reg_planos,
        capturar_preview_png=png,
        abrir_en_gui=bool(App.GuiUp),
        abrir_subensamblaje=os.environ.get("ABRIR_SUBENSAMBLAJE", "0").strip() == "1",
    )


if __name__ == "__main__" or (
    __name__ == "actualizar_cad_rapido"
    and any(os.path.basename(str(a)) == "actualizar_cad_rapido.py" for a in sys.argv)
):
    main()
