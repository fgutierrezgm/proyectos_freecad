# fc_helpers.py - utilidades comunes para generar piezas paramétricas en FreeCAD.
# Cada script de pieza hace:  from fc_helpers import Pieza
import os
import FreeCAD as App

ORIGENES = ("plano", "usuario", "norma", "calculado", "supuesto")

# Biblioteca base de materiales físicos y apariencias visuales
MATERIALES_BASE = {
    "Acero_Inoxidable": {
        "nombre": "Acero Inoxidable AISI 304/316L",
        "densidad_num": "0.00000790",
        "densidad_desc": "7.90 g / cm^3 (kg / mm^3)",
        "color": (0.75, 0.76, 0.78),
        "transparencia": 0,
    },
    "Acero_Inox_430": {
        "nombre": "Acero Inoxidable Ferrítico AISI 430 (Ferromagnético)",
        "densidad_num": "0.00000770",
        "densidad_desc": "7.70 g / cm^3 (kg / mm^3)",
        "color": (0.70, 0.72, 0.75),
        "transparencia": 0,
    },
    "Delrin": {
        "nombre": "Delrin POM-C",
        "densidad_num": "0.00000141",
        "densidad_desc": "1.41 g / cm^3 (kg / mm^3)",
        "color": (0.15, 0.15, 0.15),
        "transparencia": 0,
    },
    "Vidrio_Borosilicato": {
        "nombre": "Vidrio Borosilicato",
        "densidad_num": "0.00000223",
        "densidad_desc": "2.23 g / cm^3 (kg / mm^3)",
        "color": (0.85, 0.95, 1.00),
        "transparencia": 75,
    },
    "Vidrio_Sodocalcico": {
        "nombre": "Vidrio Sodocálcico",
        "densidad_num": "0.00000250",
        "densidad_desc": "2.50 g / cm^3 (kg / mm^3)",
        "color": (0.80, 0.90, 0.88),
        "transparencia": 80,
    },
    "Laton": {
        "nombre": "Latón",
        "densidad_num": "0.00000850",
        "densidad_desc": "8.50 g / cm^3 (kg / mm^3)",
        "color": (0.85, 0.65, 0.20),
        "transparencia": 0,
    },
    "Aluminio": {
        "nombre": "Aluminio 6061",
        "densidad_num": "0.00000270",
        "densidad_desc": "2.70 g / cm^3 (kg / mm^3)",
        "color": (0.82, 0.82, 0.84),
        "transparencia": 0,
    },
    "PVC_Rigido": {
        "nombre": "PVC Rígido",
        "densidad_num": "0.00000140",
        "densidad_desc": "1.40 g / cm^3 (kg / mm^3)",
        "color": (0.35, 0.40, 0.45),
        "transparencia": 0,
    },
    "Caucho_NBR": {
        "nombre": "Elastómero NBR / Viton (FKM)",
        "densidad_num": "0.00000125",
        "densidad_desc": "1.25 g / cm^3 (kg / mm^3)",
        "color": (0.12, 0.12, 0.14),
        "transparencia": 0,
    },
    "Bronce": {
        "nombre": "Bronce Sinterizado SAE 841 / DIN 1850",
        "densidad_num": "0.00000680",
        "densidad_desc": "6.80 g / cm^3 (kg / mm^3)",
        "color": (0.76, 0.52, 0.22),
        "transparencia": 0,
    },
    "PLA_Estructural": {
        "nombre": "PLA+ / PETG Estructural (Impresión 3D)",
        "densidad_num": "0.00000124",
        "densidad_desc": "1.24 g / cm^3 (kg / mm^3)",
        "color": (0.20, 0.48, 0.75),
        "transparencia": 0,
    },
    "Acrilico_PMMA": {
        "nombre": "Acrílico Transparente PMMA",
        "densidad_num": "0.00000119",
        "densidad_desc": "1.19 g / cm^3 (kg / mm^3)",
        "color": (0.78, 0.92, 0.98),
        "transparencia": 75,
    },
    "Acero_1045": {
        "nombre": "Acero SAE 1045",
        "densidad_num": "0.00000785",
        "densidad_desc": "7.85 g / cm^3 (kg / mm^3)",
        "color": (0.50, 0.52, 0.56),
        "transparencia": 0,
    },
    "AISI_304": {
        "nombre": "Acero Inoxidable AISI 304/316L",
        "densidad_num": "0.00000790",
        "densidad_desc": "7.90 g / cm^3 (kg / mm^3)",
        "color": (0.76, 0.78, 0.80),
        "transparencia": 0,
    },
    "AISI_430": {
        "nombre": "Acero Inoxidable Ferrítico AISI 430 (Ferromagnético)",
        "densidad_num": "0.00000770",
        "densidad_desc": "7.70 g / cm^3 (kg / mm^3)",
        "color": (0.65, 0.68, 0.72),
        "transparencia": 0,
    },
}

# tipo de parámetro -> fórmula de la columna B (valor efectivo). D = nominal, E = mecha
#   L lineal (escala) | H hueco, diámetro (+holgura) | S saliente, diámetro (-holgura)
#   R rosca (nominal; mecha en Modo 2; sin escala ni holgura) | N sin transformar (ángulos, conteos)
FORMULA = {
    "L": "=D{r} * esc",
    "H": "=D{r} * esc + holgura * 2",
    "S": "=D{r} * esc - holgura * 2",
    "R": "=modo_diseno == 2 ? E{r} : D{r}",
    "N": "=D{r}",
}


def _q_val(val_str):
    """Extrae el valor numérico flotante de una cantidad FreeCAD (p. ej. '15.00 mm' -> 15.0)."""
    if val_str is None:
        return None
    s = str(val_str).strip().lstrip("=")
    if not s:
        return None
    try:
        return float(App.Units.Quantity(s).Value)
    except Exception:
        try:
            return float(s)
        except Exception:
            return s


def _q_diff(a, b, tol=1e-4):
    """Devuelve True si dos cantidades difieren numéricamente más que tol."""
    va, vb = _q_val(a), _q_val(b)
    if isinstance(va, float) and isinstance(vb, float):
        return abs(va - vb) > tol
    return str(a).strip() != str(b).strip()


def _formatear_cantidad(val_prev, plantilla_nominal):
    """Formatea un valor leído de Spreadsheet conservando la unidad del nominal original."""
    s_prev = str(val_prev).strip().lstrip("=")
    v_num = _q_val(s_prev)
    if not isinstance(v_num, float):
        return s_prev
    s_nom = str(plantilla_nominal).strip()
    if "deg" in s_nom:
        return f"{v_num:g} deg"
    if "mm" in s_nom:
        return f"{v_num:.2f} mm"
    return f"{v_num:g}"


class Pieza:
    def __init__(self, nombre, ruta_salida=None, ruta_script=None):
        import os
        import sys
        print("FreeCAD", ".".join(App.Version()[:3]))
        self.nombre = nombre

        # Descubrir automáticamente SALIDA y __file__ del script llamador si no se pasan
        caller_globals = {}
        try:
            caller_globals = sys._getframe(1).f_globals
        except Exception:
            pass
        self.ruta_salida = ruta_salida or caller_globals.get("SALIDA")
        self.ruta_script = ruta_script or caller_globals.get("__file__")
        if self.ruta_salida:
            self.ruta_salida = os.path.abspath(self.ruta_salida)
        if self.ruta_script and os.path.exists(str(self.ruta_script)):
            self.ruta_script = os.path.abspath(self.ruta_script)
        else:
            self.ruta_script = None

        # Limpiar snapshots en memoria de macros (Movimiento Libre / Aislar) para no inyectar expresiones viejas
        for prefijo_macro in ("_mov_libre_", "_aislado_"):
            attr_m = f"{prefijo_macro}{nombre}"
            if hasattr(App, attr_m):
                delattr(App, attr_m)

        # Recordar documento activo previo en GUI para no robarle el foco al ensamblaje
        self._doc_activo_previo = None
        if App.GuiUp:
            try:
                import FreeCADGui as Gui
                if Gui.activeDocument() and Gui.activeDocument().Document:
                    self._doc_activo_previo = Gui.activeDocument().Document.Name
            except Exception:
                pass

        # Guardia anti-pisado: inspeccionar documento previo (en memoria o en disco) ANTES de cerrarlo
        self._estado_prev = self._capturar_estado_previo()
        self._verificar_operaciones_manuales_arbol()

        if nombre in App.listDocuments():
            self.doc = App.getDocument(nombre)
            self.part = self.doc.getObject(nombre)
            if self.part is None:
                self.part = self.doc.addObject("App::Part", nombre)
            if hasattr(self.part, "Cambios_En_Vivo"):
                try:
                    self.part.Cambios_En_Vivo = "[]"
                except Exception:
                    pass
        else:
            self.doc = App.newDocument(nombre)
            self.part = self.doc.addObject("App::Part", nombre)
        self._usados = set()
        self.hoja = None
        self.hoja_mat = None
        self.filas_actuales = []
        self.cabecera_actual = {}
        self.auxiliares = []      # herramientas y fusiones intermedias (se ocultan en la GUI)

    def _capturar_estado_previo(self):
        """Lee parámetros y objetos del documento existente (en GUI o en disco) antes de regenerar."""
        import json
        import os
        estado = {
            "manifiesto": None,
            "parametros": {},
            "cabecera": {},
            "objetos": {},
            "apariencia": None,
            "estaba_abierto_gui": False,
        }
        doc_prev = None
        cerrar_temp = False

        if self.nombre in App.listDocuments():
            doc_prev = App.getDocument(self.nombre)
            estado["estaba_abierto_gui"] = True
        elif self.ruta_salida and os.path.exists(self.ruta_salida):
            try:
                doc_prev = App.openDocument(self.ruta_salida, True)
                cerrar_temp = True
            except Exception:
                doc_prev = None

        if doc_prev is None:
            return estado

        try:
            mat_prev = doc_prev.getObject("Materiales")
            if mat_prev:
                try:
                    p_val = float(mat_prev.get("apariencia_personalizada"))
                    if p_val > 0.5:
                        estado["apariencia"] = (
                            float(mat_prev.get("color_r")),
                            float(mat_prev.get("color_g")),
                            float(mat_prev.get("color_b")),
                            float(mat_prev.get("transparencia_mat")),
                        )
                except Exception:
                    pass

            part_prev = doc_prev.getObject(self.nombre)
            if part_prev and hasattr(part_prev, "Manifiesto_Script"):
                raw_m = getattr(part_prev, "Manifiesto_Script", "")
                if raw_m:
                    estado["manifiesto"] = json.loads(raw_m)

            ss = doc_prev.getObject("Parametros")
            if ss:
                for clave, celda in (("modo_diseno", "B2"), ("escala", "B3"), ("holgura_fdm", "B4")):
                    try:
                        estado["cabecera"][clave] = str(ss.get(celda))
                    except Exception:
                        pass
                r = 7
                while True:
                    try:
                        alias = ss.get(f"A{r}")
                    except Exception:
                        break
                    if not alias:
                        break
                    alias_s = str(alias).strip()
                    try:
                        nom_val = str(ss.get(f"D{r}"))
                    except Exception:
                        nom_val = ""
                    try:
                        mecha_val = str(ss.get(f"E{r}"))
                    except Exception:
                        mecha_val = None
                    try:
                        orig_val = str(ss.get(f"F{r}")).strip()
                    except Exception:
                        orig_val = "plano"
                    try:
                        fuente_val = str(ss.get(f"G{r}")).strip()
                    except Exception:
                        fuente_val = ""
                    estado["parametros"][alias_s] = {
                        "nominal": nom_val,
                        "mecha": mecha_val,
                        "origen": orig_val,
                        "fuente": fuente_val,
                        "fila": r,
                    }
                    r += 1

            for o in doc_prev.Objects:
                if o.TypeId in ("App::Origin", "App::Plane", "App::Line"):
                    continue
                plc = None
                if hasattr(o, "Placement"):
                    b = o.Placement.Base
                    rot = o.Placement.Rotation.Q
                    plc = [round(b.x, 4), round(b.y, 4), round(b.z, 4),
                           round(rot[0], 4), round(rot[1], 4), round(rot[2], 4), round(rot[3], 4)]
                exprs = {}
                if hasattr(o, "ExpressionEngine"):
                    exprs = {k: v for k, v in o.ExpressionEngine}
                estado["objetos"][o.Name] = {
                    "TypeId": o.TypeId,
                    "Label": o.Label,
                    "Placement": plc,
                    "Expresiones": exprs,
                }
        except Exception:
            pass
        finally:
            if cerrar_temp and doc_prev:
                try:
                    App.closeDocument(doc_prev.Name)
                except Exception:
                    pass
        return estado

    def _verificar_operaciones_manuales_arbol(self):
        """Si hay objetos nuevos o expresiones/posiciones editadas a mano en el árbol, detiene la regeneración."""
        import os
        if os.environ.get("FORZAR") == "1" or getattr(App, "_forzar_regeneracion", False):
            return
        manif = self._estado_prev.get("manifiesto")
        if not manif:
            return
        objs_manif = manif.get("objetos", {})
        objs_prev = self._estado_prev.get("objetos", {})

        texto_script = ""
        if self.ruta_script and os.path.exists(self.ruta_script):
            try:
                with open(self.ruta_script, "r", encoding="utf-8") as f:
                    texto_script = f.read()
            except Exception:
                texto_script = ""

        # ¿Cambió algún parámetro en la hoja Parametros respecto del manifiesto?
        params_manif = manif.get("parametros", {})
        params_prev = self._estado_prev.get("parametros", {})
        hubo_cambio_param = any(
            alias in params_manif and _q_diff(info["nominal"], params_manif[alias].get("nominal"))
            for alias, info in params_prev.items()
        )

        nuevos = [
            f"{nombre_obj} ({info['TypeId']}, Label='{info['Label']}')"
            for nombre_obj, info in objs_prev.items()
            if nombre_obj not in objs_manif
            and not (texto_script and (nombre_obj in texto_script or info.get("Label", "") in texto_script))
        ]
        modificados = []
        for nombre_obj, info in objs_prev.items():
            if nombre_obj not in objs_manif:
                continue
            m_info = objs_manif[nombre_obj]
            if info["Expresiones"] != m_info.get("Expresiones", {}):
                # Si todas las expresiones nuevas ya están en el script .py, ya fue consolidado
                exprs_vals = list(info["Expresiones"].values())
                if texto_script and exprs_vals and all(str(ev) in texto_script for ev in exprs_vals):
                    continue
                modificados.append(
                    f"{nombre_obj}: expresiones cambiaron de {m_info.get('Expresiones')} a {info['Expresiones']}"
                )
            elif not hubo_cambio_param and info["Placement"] != m_info.get("Placement"):
                modificados.append(
                    f"{nombre_obj}: Placement cambió manualmente de {m_info.get('Placement')} a {info['Placement']}"
                )

        if nuevos or modificados:
            lineas = [
                f"[GUARDIA ANTI-PISADO] Se abortó la regeneración de '{self.nombre}' para no perder cambios manuales en el árbol:"
            ]
            if nuevos:
                lineas.append("  - Objetos agregados manualmente: " + ", ".join(nuevos))
            if modificados:
                for m in modificados:
                    lineas.append("  - " + m)
            lineas.append("  -> Pasa estos cambios al script .py antes de regenerar, o ejecuta con FORZAR=1.")
            raise RuntimeError("\n".join(lineas))

    def _sincronizar_parametros_con_script(self, filas):
        """Si el usuario editó valores en la hoja Parametros del .FCStd, actualiza filas y el archivo .py."""
        import os
        import re
        if os.environ.get("FORZAR") == "1":
            return list(filas)
        params_prev = self._estado_prev.get("parametros", {})
        if not params_prev:
            return list(filas)
        manif = self._estado_prev.get("manifiesto")
        params_manif = manif.get("parametros", {}) if manif else {}

        filas_nuevas = []
        cambios_script = []
        for item in filas:
            if len(item) >= 7:
                alias, desc, nominal, tipo, mecha, origen, fuente = item[:7]
            else:
                alias, desc, nominal, tipo, mecha, origen = item
                fuente = None
            if alias in params_prev:
                p_prev = params_prev[alias]
                editado_en_fcstd = False
                if alias in params_manif:
                    if _q_diff(p_prev["nominal"], params_manif[alias].get("nominal")):
                        editado_en_fcstd = True
                    elif mecha and p_prev.get("mecha") and _q_diff(p_prev["mecha"], params_manif[alias].get("mecha")):
                        editado_en_fcstd = True
                elif p_prev.get("origen") == "usuario" and _q_diff(p_prev["nominal"], nominal):
                    editado_en_fcstd = True

                if editado_en_fcstd and _q_diff(p_prev["nominal"], nominal):
                    nuevo_nom = _formatear_cantidad(p_prev["nominal"], nominal)
                    nueva_mecha = (
                        _formatear_cantidad(p_prev["mecha"], mecha)
                        if (mecha and p_prev.get("mecha"))
                        else mecha
                    )
                    cambios_script.append((alias, nominal, nuevo_nom, origen))
                    if fuente is not None:
                        filas_nuevas.append((alias, desc, nuevo_nom, tipo, nueva_mecha, "usuario", fuente))
                    else:
                        filas_nuevas.append((alias, desc, nuevo_nom, tipo, nueva_mecha, "usuario"))
                    continue
            filas_nuevas.append(item)

        if cambios_script and self.ruta_script and os.path.exists(self.ruta_script):
            try:
                with open(self.ruta_script, "r", encoding="utf-8") as f:
                    texto = f.read()
                for alias, nom_viejo, nom_nuevo, orig_viejo in cambios_script:
                    patron = rf'(\(\s*"{re.escape(alias)}"\s*,\s*"[^"]*"\s*,\s*"){re.escape(nom_viejo)}(".*?)"{re.escape(orig_viejo)}"(\s*\)\s*,?)'
                    reemplazo = (
                        rf'\g<1>{nom_nuevo}\g<2>"usuario"\g<3>  # sync desde .FCStd (antes: {nom_viejo})'
                    )
                    texto_nuevo, n_sub = re.subn(patron, reemplazo, texto, count=1)
                    if n_sub > 0:
                        texto = texto_nuevo
                    print(
                        f"[GUARDIA ANTI-PISADO] Sincronizado '{alias}' desde .FCStd -> {os.path.basename(self.ruta_script)}: "
                        f"{nom_viejo} -> {nom_nuevo} (origen: usuario)"
                    )
                with open(self.ruta_script, "w", encoding="utf-8") as f:
                    f.write(texto)
            except Exception as e:
                print(f"[GUARDIA ANTI-PISADO] Aviso al escribir {self.ruta_script}: {e}")

        return filas_nuevas

    def _guardar_manifiesto(self):
        """Guarda en el App::Part el manifiesto JSON de parámetros y objetos generados por el script."""
        import json
        manifiesto = {
            "cabecera": self.cabecera_actual,
            "parametros": {
                it[0]: {
                    "nominal": it[2],
                    "mecha": it[4],
                    "origen": it[5],
                    **({"fuente": it[6]} if len(it) >= 7 and it[6] else {}),
                }
                for it in self.filas_actuales
            },
            "objetos": {},
        }
        for o in self.doc.Objects:
            if o.TypeId in ("App::Origin", "App::Plane", "App::Line"):
                continue
            plc = None
            if hasattr(o, "Placement"):
                b = o.Placement.Base
                rot = o.Placement.Rotation.Q
                plc = [round(b.x, 4), round(b.y, 4), round(b.z, 4),
                       round(rot[0], 4), round(rot[1], 4), round(rot[2], 4), round(rot[3], 4)]
            exprs = {}
            if hasattr(o, "ExpressionEngine"):
                exprs = {k: v for k, v in o.ExpressionEngine}
            manifiesto["objetos"][o.Name] = {
                "TypeId": o.TypeId,
                "Label": o.Label,
                "Placement": plc,
                "Expresiones": exprs,
            }
        if not hasattr(self.part, "Manifiesto_Script"):
            self.part.addProperty(
                "App::PropertyString", "Manifiesto_Script", "_Control_IA",
                "Manifiesto JSON para la guardia anti-pisado", 4
            )
        self.part.Manifiesto_Script = json.dumps(manifiesto, ensure_ascii=False)

    # -- utilidades de expresiones -------------------------------------------
    def p(self, alias):
        """Referencia a un alias de la hoja Parametros, para usar dentro de expresiones."""
        return f"<<Parametros>>.{alias}"

    def nuevo(self, tipo, nombre):
        """Crea o reutiliza el objeto DENTRO del App::Part sin destruir punteros vivos en App::Link."""
        ex = self.doc.getObject(nombre)
        if ex is not None:
            if ex.TypeId == tipo:
                if hasattr(ex, "ExpressionEngine"):
                    for prop, _ in list(ex.ExpressionEngine):
                        try:
                            ex.setExpression(prop, None)
                        except Exception:
                            pass
                if tipo == "Spreadsheet::Sheet" and hasattr(ex, "clearAll"):
                    try:
                        ex.clearAll()
                    except Exception:
                        pass
                if hasattr(ex, "Placement"):
                    ex.Placement = App.Placement()
                if self.part and ex not in self.part.Group and ex != self.part:
                    try:
                        self.part.addObject(ex)
                    except Exception:
                        pass
                self._usados.add(ex.Name)
                return ex
            else:
                try:
                    self.doc.removeObject(nombre)
                except Exception:
                    pass
        o = self.part.newObject(tipo, nombre)
        self._usados.add(o.Name)
        return o

    def _aplicar_parametros_marimo(self, filas):
        """Superpone valores vigentes desde calculos/parametros_calculados.json para filas origen='calculado'."""
        import json

        if os.environ.get("IGNORA_MARIMO") == "1" or not self.ruta_script:
            return filas
        dir_proy = os.path.dirname(os.path.dirname(os.path.abspath(self.ruta_script)))
        ruta_json = os.path.join(dir_proy, "calculos", "parametros_calculados.json")
        if not os.path.isfile(ruta_json):
            return filas
        try:
            with open(ruta_json, "r", encoding="utf-8") as f:
                params_m = json.load(f).get("parametros", {})
        except Exception:
            return filas
        if not params_m:
            return filas
        salida = []
        for item in filas:
            if len(item) >= 7:
                alias, desc, nominal, tipo, mecha, origen, fuente = item[:7]
            else:
                alias, desc, nominal, tipo, mecha, origen = item
                fuente = None
            if origen == "calculado" and alias in params_m:
                info = params_m[alias]
                nom_m = str(info.get("nominal_freecad", nominal))
                fte_m = str(info.get("fuente_columna_g", fuente or ""))
                salida.append((alias, desc, nom_m, tipo, mecha, origen, fte_m))
            else:
                salida.append(item)
        return salida

    # -- hoja de parámetros ---------------------------------------------------
    def parametros(self, filas, modo=2, escala="1.0", holgura_fdm="0.20 mm"):
        """filas: (alias, descripción, nominal, tipo, mecha|None, origen[, fuente])."""
        filas_marimo = self._aplicar_parametros_marimo(filas)
        filas_sync = self._sincronizar_parametros_con_script(filas_marimo)
        self.filas_actuales = list(filas_sync)
        self.cabecera_actual = {
            "modo_diseno": str(modo),
            "escala": str(escala),
            "holgura_fdm": str(holgura_fdm),
        }
        ss = self.hoja = self.nuevo("Spreadsheet::Sheet", "Parametros")
        for celda, txt in (("A1", "PARÁMETRO"), ("B1", "VALOR EFECTIVO"), ("C1", "DESCRIPCIÓN"),
                           ("D1", "NOMINAL"), ("E1", "MECHA (solo Modo 2)"), ("F1", "ORIGEN"),
                           ("G1", "FUENTE / NOTA")):
            ss.set(celda, txt)
        # Cabecera de control (el orden importa: cada alias debe existir antes de usarse)
        ss.set("A2", "Modo de diseño"); ss.set("B2", str(modo)); ss.setAlias("B2", "modo_diseno")
        ss.set("C2", "1 = Impresión 3D | 2 = CNC y Planos | 3 = Render")
        ss.set("A3", "Escala"); ss.set("B3", escala); ss.setAlias("B3", "escala")
        ss.set("C3", "Factor de escala (solo se aplica en Modo 1)")
        ss.set("A4", "Holgura FDM"); ss.set("B4", holgura_fdm); ss.setAlias("B4", "holgura_fdm")
        ss.set("C4", "Holgura configurada de la impresora")
        ss.set("A5", "Escala efectiva"); ss.set("B5", "=modo_diseno == 1 ? escala : 1")
        ss.setAlias("B5", "esc")
        ss.set("A6", "Holgura efectiva"); ss.set("B6", "=modo_diseno == 1 ? holgura_fdm : 0 mm")
        ss.setAlias("B6", "holgura"); ss.set("C6", "0 fuera del Modo 1")
        for r, item in enumerate(filas_sync, start=7):
            if len(item) >= 7:
                alias, desc, nominal, tipo, mecha, origen, fuente = item[:7]
            else:
                alias, desc, nominal, tipo, mecha, origen = item
                fuente = None
            if origen not in ORIGENES:
                raise ValueError(f"{alias}: origen '{origen}' inválido, usar {ORIGENES}")
            ss.set(f"A{r}", alias)
            ss.set(f"C{r}", desc)
            ss.set(f"D{r}", nominal)
            if mecha:
                ss.set(f"E{r}", mecha)
            ss.set(f"F{r}", origen)
            if fuente:
                ss.set(f"G{r}", str(fuente))
            ss.set(f"B{r}", FORMULA[tipo].format(r=r))
            ss.setAlias(f"B{r}", alias)
            if origen == "supuesto":              # resaltar lo que NO sale del plano/usuario
                try:
                    ss.setBackground(f"A{r}:G{r}", (1.0, 0.85, 0.4, 1.0))
                except Exception:
                    pass
        self.doc.recompute()                      # alias vivos ANTES de vincular el 3D
        return ss

    def materiales(self, clave_o_dict, origen="norma"):
        """Crea y configura la hoja 'Materiales' con propiedades físicas y de apariencia."""
        if isinstance(clave_o_dict, str):
            info = MATERIALES_BASE.get(clave_o_dict, {
                "nombre": clave_o_dict,
                "densidad_num": "0.00000785",
                "densidad_desc": "7.85 g / cm^3",
                "color": (0.75, 0.75, 0.75),
                "transparencia": 0,
            })
        else:
            info = clave_o_dict

        ss = self.hoja_mat = self.nuevo("Spreadsheet::Sheet", "Materiales")
        for celda, txt in (("A1", "PROPIEDAD"), ("B1", "VALOR"), ("C1", "DESCRIPCIÓN"), ("D1", "ORIGEN")):
            ss.set(celda, txt)

        ss.set("A2", "Material"); ss.set("B2", str(info["nombre"])); ss.setAlias("B2", "material_nombre")
        ss.set("C2", "Denominación del material"); ss.set("D2", origen)

        dens_num = info.get("densidad_num", "0.00000785")
        dens_desc = info.get("densidad_desc", f"{dens_num} kg / mm^3")
        ss.set("A3", "Densidad"); ss.set("B3", f"={dens_num}"); ss.setAlias("B3", "densidad_mat")
        ss.set("C3", str(dens_desc)); ss.set("D3", origen)

        c = info.get("color", (0.75, 0.75, 0.75))
        ss.set("A4", "Color_R"); ss.set("B4", f"={c[0]:.3f}"); ss.setAlias("B4", "color_r")
        ss.set("A5", "Color_G"); ss.set("B5", f"={c[1]:.3f}"); ss.setAlias("B5", "color_g")
        ss.set("A6", "Color_B"); ss.set("B6", f"={c[2]:.3f}"); ss.setAlias("B6", "color_b")

        t = info.get("transparencia", 0)
        ss.set("A7", "Transparencia"); ss.set("B7", f"={t}"); ss.setAlias("B7", "transparencia_mat")
        ss.set("C7", "0 a 100%"); ss.set("D7", origen)

        ss.set("A8", "Personalizado"); ss.set("B8", "=0"); ss.setAlias("B8", "apariencia_personalizada")
        ss.set("C8", "1 si el usuario modificó la apariencia en la GUI"); ss.set("D8", "calculado")

        mat_obj = self.nuevo("App::MaterialObjectPython", "Material_Propiedades")
        mat_obj.Material = {
            "Name": str(info["nombre"]),
            "Density": f"{dens_num} kg/mm^3",
            "DiffuseColor": f"({c[0]}, {c[1]}, {c[2]}, 1)",
            "Transparency": str(t),
        }
        self.auxiliares.append(mat_obj)
        self.doc.recompute()
        return ss

    # -- geometría ------------------------------------------------------------
    def cil(self, nombre, radio, altura, x=None, y=None, z=None):
        c = self.nuevo("Part::Cylinder", nombre)
        c.setExpression("Radius", radio)
        c.setExpression("Height", altura)
        for eje, expr in (("x", x), ("y", y), ("z", z)):
            if expr is not None:
                c.setExpression(f".Placement.Base.{eje}", expr)
        self.auxiliares.append(c)
        return c

    def cono(self, nombre, r1, r2, altura, x=None, y=None, z=None):
        c = self.nuevo("Part::Cone", nombre)
        c.setExpression("Radius1", r1)
        c.setExpression("Radius2", r2)
        c.setExpression("Height", altura)
        for eje, expr in (("x", x), ("y", y), ("z", z)):
            if expr is not None:
                c.setExpression(f".Placement.Base.{eje}", expr)
        self.auxiliares.append(c)
        return c

    def caja(self, nombre, largo, ancho, alto, x=None, y=None, z=None):
        b = self.nuevo("Part::Box", nombre)
        b.setExpression("Length", largo)
        b.setExpression("Width", ancho)
        b.setExpression("Height", alto)
        for eje, expr in (("x", x), ("y", y), ("z", z)):
            if expr is not None:
                b.setExpression(f".Placement.Base.{eje}", expr)
        self.auxiliares.append(b)
        return b

    def cil_x(self, nombre, radio, largo, x=None, y=None, z=None):
        """Cilindro con eje a lo largo de +X (para pasadores o agujeros transversales)."""
        c = self.cil(nombre, radio, largo, x=x, y=y, z=z)
        c.Placement.Rotation = App.Rotation(App.Vector(0, 1, 0), 90)
        return c

    def fusion(self, nombre, objetos):
        f = self.nuevo("Part::MultiFuse", nombre)
        f.Shapes, f.Refine = list(objetos), True
        self.auxiliares.append(f)
        return f

    def corte(self, nombre, base, herramienta):
        c = self.nuevo("Part::Cut", nombre)
        c.Base, c.Tool, c.Refine = base, herramienta, True
        self.auxiliares.append(c)
        return c

    def interseccion(self, nombre, base, herramienta):
        """Intersección booleana paramétrica (Part::Common)."""
        cm = self.nuevo("Part::Common", nombre)
        cm.Base, cm.Tool, cm.Refine = base, herramienta, True
        self.auxiliares.append(cm)
        return cm

    def lcs(self, nombre, x=None, y=None, z=None, visible=False):
        o = self.nuevo("PartDesign::CoordinateSystem", nombre)
        for eje, expr in (("x", x), ("y", y), ("z", z)):
            if expr is not None:
                o.setExpression(f".Placement.Base.{eje}", expr)
        o.Visibility = visible                    # oculto por defecto en el 3D
        return o

    # -- reporte y cierre -----------------------------------------------------
    def reporte_fisico(self, solido, materiales=None):
        """Genera la hoja Reporte_Fisico calculando volumen y masa sin riesgo de ciclos DAG."""
        rep = self.nuevo("Spreadsheet::Sheet", "Reporte_Fisico")
        rep.set("A1", "PROPIEDAD"); rep.set("B1", "VALOR")
        rep.set("A2", "Volumen (mm^3)"); rep.set("B2", f"={solido.Name}.Shape.Volume")
        fila = 3
        if self.hoja_mat:
            rep.set(f"A{fila}", "Masa nominal (kg)")
            rep.set(f"B{fila}", f"={solido.Name}.Shape.Volume * <<Materiales>>.densidad_mat * 1 kg")
            fila += 1
        if materiales:
            for nombre, dens in materiales.items():
                rep.set(f"A{fila}", nombre)
                rep.set(f"B{fila}", f"={solido.Name}.Shape.Volume * {dens}")
                fila += 1
        return rep

    def cerrar(self, solido, ruta):
        import os
        # 1. Preservación automática de apariencia personalizada de archivo previo
        es_personalizado = False
        r_col, g_col, b_col, transp = None, None, None, None

        ap_prev = self._estado_prev.get("apariencia")
        if ap_prev is not None:
            r_col, g_col, b_col, transp = ap_prev
            es_personalizado = True
        elif (
            os.path.exists(ruta)
            and os.path.abspath(getattr(self.doc, "FileName", "") or "") != os.path.abspath(ruta)
            and self.nombre not in App.listDocuments()
        ):
            try:
                doc_prev = App.openDocument(ruta, True)
                mat_prev = doc_prev.getObject("Materiales")
                if mat_prev:
                    try:
                        p_val = float(mat_prev.get("apariencia_personalizada"))
                        if p_val > 0.5:
                            r_col = float(mat_prev.get("color_r"))
                            g_col = float(mat_prev.get("color_g"))
                            b_col = float(mat_prev.get("color_b"))
                            transp = float(mat_prev.get("transparencia_mat"))
                            es_personalizado = True
                    except Exception:
                        pass
                if doc_prev != self.doc:
                    App.closeDocument(doc_prev.Name)
            except Exception:
                pass

        if es_personalizado and self.hoja_mat:
            self.hoja_mat.set("B4", f"{r_col:.3f}")
            self.hoja_mat.set("B5", f"{g_col:.3f}")
            self.hoja_mat.set("B6", f"{b_col:.3f}")
            self.hoja_mat.set("B7", f"{transp:.1f}")
            self.hoja_mat.set("B8", "1")

        # 2. Aplicar apariencia al objeto nativo y ViewObject
        if self.hoja_mat:
            try:
                r = float(self.hoja_mat.get("color_r"))
                g = float(self.hoja_mat.get("color_g"))
                b = float(self.hoja_mat.get("color_b"))
                t = int(float(self.hoja_mat.get("transparencia_mat")))

                mat_obj = self.doc.getObject("Material_Propiedades")
                if mat_obj:
                    d = dict(mat_obj.Material)
                    d["DiffuseColor"] = f"({r}, {g}, {b}, 1)"
                    d["Transparency"] = str(t)
                    mat_obj.Material = d

                if App.GuiUp and hasattr(solido, "ViewObject") and solido.ViewObject:
                    solido.ViewObject.ShapeColor = (r, g, b)
                    solido.ViewObject.Transparency = t
            except Exception:
                pass

        # 3. Limpiar objetos viejos no usados en esta corrida (sin haber destruido nunca solido/Parametros)
        for o in list(self.doc.Objects):
            if (
                o == self.part
                or o.Name in self._usados
                or o.TypeId in ("App::Origin", "App::Plane", "App::Line", "App::Point")
            ):
                continue
            try:
                self.doc.removeObject(o.Name)
            except Exception:
                pass

        # 4. Ocultar auxiliares y orígenes ANTES de guardar (funciona también en freecadcmd)
        for o in self.auxiliares:
            o.Visibility = False
        for o in self.doc.Objects:
            if o.TypeId in ("App::Origin", "App::Plane", "App::Line", "App::Point") or o.isDerivedFrom("Part::Datum"):
                o.Visibility = False
        solido.Visibility = True
        self.part.Visibility = True

        self.doc.recompute()
        for d in App.listDocuments().values():
            if d != self.doc and any(
                o.TypeId == "App::Link" and getattr(o, "LinkedObject", None) == self.part for o in d.Objects
            ):
                try:
                    d.recompute()
                except Exception:
                    pass
        self._guardar_manifiesto()
        os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        self.doc.saveAs(ruta)
        print("Guardado:", ruta)
        if App.GuiUp:
            import FreeCADGui as Gui
            if (
                self._doc_activo_previo
                and self._doc_activo_previo != self.doc.Name
                and self._doc_activo_previo in App.listDocuments()
            ):
                try:
                    App.setActiveDocument(self._doc_activo_previo)
                    Gui.setActiveDocument(self._doc_activo_previo)
                except Exception:
                    pass
            elif not self._estado_prev.get("estaba_abierto_gui"):
                if Gui.activeDocument() and Gui.activeDocument().activeView():
                    Gui.activeDocument().activeView().viewIsometric()
                    Gui.SendMsgToActiveView("ViewFit")


class Ensamblaje:
    def __init__(self, nombre, ruta_salida, explosion_inicial="0.0"):
        import os
        print("FreeCAD", ".".join(App.Version()[:3]))
        self.nombre = nombre
        self.ruta = os.path.abspath(ruta_salida)
        os.makedirs(os.path.dirname(self.ruta), exist_ok=True)

        # 1. Preservar personalizaciones previas (colores, TRANSP_INSP, PERSONALIZADO)
        self.custom_prev = {}
        doc_previo = None
        cerrar_previo = False
        if nombre in App.listDocuments():
            doc_previo = App.getDocument(nombre)
        elif os.path.exists(self.ruta):
            try:
                doc_previo = App.openDocument(self.ruta, True)
                cerrar_previo = True
            except Exception:
                doc_previo = None

        if doc_previo:
            try:
                mg_prev = doc_previo.getObject("Materiales_Generales")
                if mg_prev:
                    r = 2
                    while True:
                        try:
                            inst = mg_prev.get(f"A{r}")
                        except Exception:
                            break
                        if not inst:
                            break
                        inst_str = str(inst)
                        try:
                            r_c = float(mg_prev.get(f"D{r}"))
                            g_c = float(mg_prev.get(f"E{r}"))
                            b_c = float(mg_prev.get(f"F{r}"))
                            tr_base = float(mg_prev.get(f"G{r}"))
                            tr_insp = float(mg_prev.get(f"H{r}"))
                            pers_flag = int(float(mg_prev.get(f"I{r}")))
                            if r_c > 1.0 or g_c > 1.0 or b_c > 1.0:
                                r_c, g_c, b_c = r_c / 255.0, g_c / 255.0, b_c / 255.0
                            r_c = max(0.0, min(1.0, r_c))
                            g_c = max(0.0, min(1.0, g_c))
                            b_c = max(0.0, min(1.0, b_c))
                            self.custom_prev[inst_str] = {
                                "color": (r_c, g_c, b_c),
                                "transp_base": tr_base,
                                "transp_insp": tr_insp,
                                "personalizado": (pers_flag == 1),
                            }
                        except Exception:
                            pass
                        r += 1
            except Exception:
                pass
            finally:
                if cerrar_previo and doc_previo:
                    App.closeDocument(doc_previo.Name)

        # Limpiar snapshots en memoria de macros (Movimiento Libre / Aislar) para no inyectar expresiones viejas
        for prefijo_macro in ("_mov_libre_", "_aislado_"):
            attr_m = f"{prefijo_macro}{nombre}"
            if hasattr(App, attr_m):
                delattr(App, attr_m)

        if nombre in App.listDocuments():
            self.doc = App.getDocument(nombre)
            self.asm = self.doc.getObject(nombre)
            if self.asm is None:
                self.asm = self.doc.addObject("App::Part", nombre)
            for o in list(self.doc.Objects):
                if o == self.asm or o.TypeId in ("App::Origin", "App::Plane", "App::Line"):
                    continue
                try:
                    self.doc.removeObject(o.Name)
                except Exception:
                    pass
        else:
            self.doc = App.newDocument(nombre)
            # Guardar antes de crear vínculos para que FreeCAD almacene rutas relativas en App::Link
            self.doc.saveAs(self.ruta)
            self.asm = self.doc.addObject("App::Part", nombre)
        self.pos_armadas = {}      # nombre_instancia -> Placement sin explotar
        self.conteo_bom = {}       # archivo -> [etiqueta, cantidad]
        self.componentes_inst = [] # metadatos de instancias para Materiales_Generales y Reporte_Fisico
        self.interfaces = []       # interfaces coaxiales declaradas para verificar_interfaces.py
        self.pares_rosca_ajuste = [] # pares (inst1, inst2) con interferencia intencional (rosca/ajuste)
        self.interferencias_plano = [] # interferencias del plano original documentadas en FICHA (AVISO)
        self.hoja = self._crear_hoja_maestra(explosion_inicial)

    def _crear_hoja_maestra(self, explosion_inicial):
        ss = self.asm.newObject("Spreadsheet::Sheet", "Parametros_Generales")
        ss.set("A1", "PARÁMETRO"); ss.set("B1", "VALOR"); ss.set("C1", "DESCRIPCIÓN"); ss.set("F1", "ORIGEN")
        ss.set("A2", "Factor de explosión"); ss.set("B2", str(explosion_inicial))
        ss.setAlias("B2", "explosion")
        ss.set("C2", "0.0 = Ensamblado | 1.0 = Vista Explotada (admite valores intermedios)")
        ss.set("F2", "usuario")
        ss.set("A3", "Modo de diseño global"); ss.set("B3", "3")
        ss.setAlias("B3", "modo_diseno_global")
        ss.set("C3", "1 = Impresión 3D | 2 = CNC/Planos | 3 = Render (sincroniza todas las piezas)")
        ss.set("F3", "usuario")
        self.doc.recompute()
        return ss

    def sincronizar_modo_diseno_piezas(self):
        try:
            val_raw = self.hoja.get("modo_diseno_global")
            if val_raw is None:
                return
            modo_global = int(float(str(val_raw).strip()))
        except Exception:
            return

        docs_hijos = set()
        for o in getattr(self.doc, "Objects", []):
            if o.TypeId == "App::Link" and getattr(o, "LinkedObject", None):
                lo = o.LinkedObject
                dh = getattr(lo, "Document", None)
                if dh and dh != self.doc:
                    docs_hijos.add(dh)

        for dh in docs_hijos:
            sp = dh.getObject("Parametros")
            if sp and hasattr(sp, "getAlias") and sp.getAlias("B2") == "modo_diseno":
                try:
                    cur = int(float(str(sp.get("B2")).strip()))
                except Exception:
                    cur = None
                if cur != modo_global:
                    sp.set("B2", str(modo_global))
                    dh.recompute()
        self.doc.recompute()

    def parametro_global(self, fila, alias, valor, descripcion="", origen="usuario"):
        ss = self.hoja
        ss.set(f"A{fila}", alias)
        ss.set(f"B{fila}", str(valor))
        ss.set(f"C{fila}", descripcion)
        ss.set(f"F{fila}", origen)
        ss.setAlias(f"B{fila}", alias)
        self.doc.recompute()

    def _leer_material_hijo(self, doc_hijo):
        mat_info = {
            "nombre": "Material Estándar",
            "densidad_num": "0.00000785",
            "color": (0.75, 0.75, 0.75),
            "transparencia": 0.0,
        }
        hm = doc_hijo.getObject("Materiales")
        if hm:
            try:
                mat_info["nombre"] = str(hm.get("material_nombre"))
                dens_val = hm.get("densidad_mat")
                mat_info["densidad_num"] = f"{float(dens_val):.10f}"
                mat_info["color"] = (float(hm.get("color_r")), float(hm.get("color_g")), float(hm.get("color_b")))
                mat_info["transparencia"] = float(hm.get("transparencia_mat"))
            except Exception:
                pass
        return mat_info

    def _aplicar_apariencia_link(self, link, sol_hijo, r_c, g_c, b_c, tr_efectiva):
        if not App.GuiUp:
            return
        try:
            if hasattr(link, "ViewObject") and link.ViewObject:
                vo = link.ViewObject
                vo.OverrideMaterial = True
                mat = App.Material()
                mat.DiffuseColor = (float(r_c), float(g_c), float(b_c))
                mat.Transparency = float(tr_efectiva) / 100.0
                if hasattr(vo, "ShapeAppearance"):
                    vo.ShapeAppearance = (mat,)
                elif hasattr(vo, "ShapeMaterial"):
                    vo.ShapeMaterial = mat
        except Exception:
            pass

    def insertar(self, ruta_fcstd, nombre_instancia, lcs_pieza="LCS_Origen",
                 en_instancia=None, lcs_destino="LCS_Origen",
                 offset=(0, 0, 0), rot_grados=(0, 0, 0), explosion_vec=(0, 0, 0),
                 expr_base=None):
        """
        Inserta un App::Link real apuntando al App::Part de ruta_fcstd,
        alinea 'lcs_pieza' con 'lcs_destino' de 'en_instancia' (o el origen global)
        y vincula el vector de desarme explosion_vec a <<Parametros_Generales>>.explosion.
        """
        import os
        ruta_abs = os.path.abspath(ruta_fcstd)
        if not os.path.exists(ruta_abs):
            raise FileNotFoundError(f"No existe la pieza a vincular: {ruta_abs}")

        doc_hijo = next((d for d in App.listDocuments().values()
                         if os.path.abspath(d.FileName) == ruta_abs), None)
        if doc_hijo is None:
            # Cargar en segundo plano (hidden=True) para no abrir 20+ pestañas en la GUI
            doc_hijo = App.openDocument(ruta_abs, True)

        # Asegurar que los objetos auxiliares del hijo estén ocultos
        for o in doc_hijo.Objects:
            if o.TypeId in ("App::Origin", "App::Plane", "App::Line") or o.isDerivedFrom("Part::Datum"):
                o.Visibility = False

        part_hijo = next((o for o in doc_hijo.Objects if o.TypeId == "App::Part"), None)
        if part_hijo is None:
            raise ValueError(f"No se encontró contenedor App::Part en {ruta_fcstd}")

        # Encontrar sólido final del hijo para volumen y color
        cands_sol = [o for o in doc_hijo.Objects
                     if o.isDerivedFrom("Part::Feature") and not o.isDerivedFrom("Part::Datum")
                     and getattr(o, "Shape", None) and o.Shape.Solids
                     and not any(p.isDerivedFrom("Part::Feature") and not p.isDerivedFrom("Part::Datum") for p in o.InList)]
        sol_hijo = cands_sol[-1] if cands_sol else None

        mat_info = self._leer_material_hijo(doc_hijo)
        if App.GuiUp and sol_hijo and hasattr(sol_hijo, "ViewObject") and sol_hijo.ViewObject:
            try:
                sol_hijo.ViewObject.ShapeColor = mat_info["color"]
                sol_hijo.ViewObject.Transparency = int(mat_info["transparencia"])
            except Exception:
                pass

        App.setActiveDocument(self.doc.Name)
        link = self.asm.newObject("App::Link", nombre_instancia)
        link.LinkedObject = part_hijo

        o_lcs_hijo = next((o for o in doc_hijo.Objects if o.Label == lcs_pieza or o.Name == lcs_pieza), None)
        p_hijo = o_lcs_hijo.Placement if o_lcs_hijo else App.Placement()

        if en_instancia is not None:
            doc_base = en_instancia.LinkedObject.Document
            o_lcs_dest = next((o for o in doc_base.Objects if o.Label == lcs_destino or o.Name == lcs_destino), None)
            p_local_dest = o_lcs_dest.Placement if o_lcs_dest else App.Placement()
            p_base = self.pos_armadas.get(en_instancia.Name, en_instancia.Placement)
            p_destino = p_base.multiply(p_local_dest)
        else:
            p_destino = App.Placement()

        p_off = App.Placement(App.Vector(*offset), App.Rotation(*rot_grados))
        p_final = p_destino.multiply(p_off).multiply(p_hijo.inverse())
        link.Placement = p_final
        self.pos_armadas[link.Name] = p_final

        ex, ey, ez = explosion_vec
        expr_dict = expr_base or {}
        if any(v != 0 for v in explosion_vec) or expr_dict:
            bx = expr_dict.get("x", f"{p_final.Base.x:.4f} mm")
            by = expr_dict.get("y", f"{p_final.Base.y:.4f} mm")
            bz = expr_dict.get("z", f"{p_final.Base.z:.4f} mm")
            if ex != 0 or "x" in expr_dict:
                link.setExpression(".Placement.Base.x", f"{bx} + ({ex} mm) * <<Parametros_Generales>>.explosion")
            if ey != 0 or "y" in expr_dict:
                link.setExpression(".Placement.Base.y", f"{by} + ({ey} mm) * <<Parametros_Generales>>.explosion")
            if ez != 0 or "z" in expr_dict:
                link.setExpression(".Placement.Base.z", f"{bz} + ({ez} mm) * <<Parametros_Generales>>.explosion")

        # Determinar color y transparencia (base vs personalizado/TRANSP_INSP preservado)
        def_r, def_g, def_b = mat_info["color"]
        tr_base = float(mat_info["transparencia"])
        if nombre_instancia in self.custom_prev:
            prev = self.custom_prev[nombre_instancia]
            r_c, g_c, b_c = prev["color"]
            tr_insp = prev["transp_insp"]
            es_pers = prev["personalizado"] or (
                abs(r_c - def_r) > 0.01 or abs(g_c - def_g) > 0.01 or abs(b_c - def_b) > 0.01
            )
            if not es_pers:
                r_c, g_c, b_c = def_r, def_g, def_b
        else:
            r_c, g_c, b_c = def_r, def_g, def_b
            tr_insp = 0.0
            es_pers = False

        tr_efectiva = int(tr_insp if tr_insp > 0 else tr_base)
        self._aplicar_apariencia_link(link, sol_hijo, r_c, g_c, b_c, tr_efectiva)

        clave = os.path.basename(ruta_abs)
        self.conteo_bom[clave] = [part_hijo.Label, self.conteo_bom.get(clave, [part_hijo.Label, 0])[1] + 1]
        self.componentes_inst.append({
            "nombre": nombre_instancia,
            "link": link,
            "doc_hijo": doc_hijo,
            "sol_hijo": sol_hijo,
            "material": mat_info["nombre"],
            "densidad": mat_info["densidad_num"],
            "color": (r_c, g_c, b_c),
            "transp_base": tr_base,
            "transp_insp": tr_insp,
            "personalizado": 1 if es_pers else 0,
        })
        return link

    def interfaz_coaxial(self, ref1, ref2, descripcion="", tol_mm=0.05):
        """
        Registra un par de patrones o cilindros que deben ser coaxiales en el ensamblaje armado.
        Formato de ref: 'NombreInstancia:PatronCilindro' (admite comodín '*', p. ej. 'Tapa_Interior_16b:M3_Guia_1_*').
        """
        self.interfaces.append({
            "ref1": ref1,
            "ref2": ref2,
            "descripcion": descripcion,
            "tol_mm": float(tol_mm),
        })

    def par_roscado(self, inst1, inst2):
        """Declara que entre inst1 e inst2 existe contacto roscado o ajuste (exento de reporte de colisión)."""
        n1 = inst1.Name if hasattr(inst1, "Name") else str(inst1)
        n2 = inst2.Name if hasattr(inst2, "Name") else str(inst2)
        self.pares_rosca_ajuste.append([n1, n2])

    def interferencia_plano_conocida(self, inst1, inst2, motivo=""):
        """Declara una interferencia propia de las cotas del plano original (se reporta como AVISO, no ERROR)."""
        n1 = inst1.Name if hasattr(inst1, "Name") else str(inst1)
        n2 = inst2.Name if hasattr(inst2, "Name") else str(inst2)
        self.interferencias_plano.append({"par": [n1, n2], "motivo": motivo})

    def cerrar(self):
        import json
        if not hasattr(self.asm, "Interfaces_Declaradas"):
            self.asm.addProperty(
                "App::PropertyString", "Interfaces_Declaradas", "_Control_IA",
                "Interfaces coaxiales y pares roscados declarados", 4
            )
        self.asm.Interfaces_Declaradas = json.dumps({
            "coaxiales": self.interfaces,
            "pares_rosca_ajuste": self.pares_rosca_ajuste,
            "interferencias_plano": self.interferencias_plano,
        }, ensure_ascii=False)
        # 1. Hoja Lista_de_Materiales (BOM)
        bom = self.asm.newObject("Spreadsheet::Sheet", "Lista_de_Materiales")
        bom.set("A1", "ARCHIVO"); bom.set("B1", "PIEZA"); bom.set("C1", "CANTIDAD")
        for idx, (arch, (etiqueta, cant)) in enumerate(self.conteo_bom.items(), start=2):
            bom.set(f"A{idx}", arch); bom.set(f"B{idx}", etiqueta); bom.set(f"C{idx}", str(cant))

        # 2. Hoja Materiales_Generales (con soporte de TRANSP_INSP y PERSONALIZADO)
        hmg = self.asm.newObject("Spreadsheet::Sheet", "Materiales_Generales")
        for celda, txt in (("A1", "COMPONENTE"), ("B1", "MATERIAL"), ("C1", "DENSIDAD"),
                           ("D1", "COLOR_R"), ("E1", "COLOR_G"), ("F1", "COLOR_B"),
                           ("G1", "TRANSP_BASE"), ("H1", "TRANSP_INSP"), ("I1", "PERSONALIZADO")):
            hmg.set(celda, txt)

        for r, info in enumerate(self.componentes_inst, start=2):
            hmg.set(f"A{r}", info["nombre"])
            hmg.set(f"B{r}", info["material"])
            hmg.set(f"C{r}", f"={info['densidad']}")
            hmg.set(f"D{r}", f"{info['color'][0]:.3f}")
            hmg.set(f"E{r}", f"{info['color'][1]:.3f}")
            hmg.set(f"F{r}", f"{info['color'][2]:.3f}")
            hmg.set(f"G{r}", f"{info['transp_base']:.1f}")
            hmg.set(f"H{r}", f"{info['transp_insp']:.1f}")
            hmg.set(f"I{r}", str(info["personalizado"]))

        # 3. Hoja Reporte_Fisico (Volumen vinculado al sólido hijo y Masa en kg)
        rep = self.asm.newObject("Spreadsheet::Sheet", "Reporte_Fisico")
        for celda, txt in (("A1", "COMPONENTE"), ("B1", "MATERIAL"), ("C1", "VOLUMEN (mm^3)"),
                           ("D1", "DENSIDAD (kg/mm^3)"), ("E1", "MASA (kg)")):
            rep.set(celda, txt)

        for r, info in enumerate(self.componentes_inst, start=2):
            rep.set(f"A{r}", info["nombre"])
            rep.set(f"B{r}", f"=<<Materiales_Generales>>.B{r}")
            if info["sol_hijo"] is not None:
                vol_expr = f"={info['doc_hijo'].Name}#{info['sol_hijo'].Name}.Shape.Volume"
            else:
                vol_expr = "=0"
            rep.set(f"C{r}", vol_expr)
            rep.set(f"D{r}", f"=<<Materiales_Generales>>.C{r}")
            rep.set(f"E{r}", f"=C{r} * D{r} * 1 kg")

        n_total = len(self.componentes_inst) + 2
        rep.set(f"A{n_total}", "MASA TOTAL ENSAMBLAJE")
        rep.set(f"E{n_total}", f"=sum(E2:E{n_total - 1})")

        # 4. Ocultar orígenes, planos y datums
        for o in self.doc.Objects:
            if o.TypeId in ("App::Origin", "App::Plane", "App::Line") or o.isDerivedFrom("Part::Datum"):
                o.Visibility = False
        self.asm.Visibility = True
        self.sincronizar_modo_diseno_piezas()
        self.doc.recompute()

        # Re-aplicar apariencia visual tras recompute si estamos en GUI
        for info in self.componentes_inst:
            tr_ef = int(info["transp_insp"] if info["transp_insp"] > 0 else info["transp_base"])
            self._aplicar_apariencia_link(
                info["link"], info["sol_hijo"],
                info["color"][0], info["color"][1], info["color"][2], tr_ef
            )

        self.doc.saveAs(self.ruta)
        print("Ensamblaje guardado:", self.ruta)
        if App.GuiUp:
            import FreeCADGui as Gui
            App.setActiveDocument(self.doc.Name)
            Gui.setActiveDocument(self.doc.Name)
            if Gui.activeDocument() and Gui.activeDocument().activeView():
                Gui.activeDocument().activeView().viewIsometric()
                Gui.SendMsgToActiveView("ViewFit")
            if hasattr(App, "_material_sync_observer") and App._material_sync_observer:
                try:
                    App._material_sync_observer.sync_document(self.doc)
                except Exception:
                    pass


# =============================================================================
# MODO DE DISEÑO RÁPIDO EN VIVO (MCP LIVE HELPERS)
# =============================================================================

def inspeccionar_seleccion(imprimir=True):
    """
    Inspecciona la selección actual del mouse en FreeCAD GUI (incluso a través de App::Link
    en ensamblajes) y reporta coordenadas tanto GLOBALES (ensamblaje) como LOCALES (pieza),
    tipo de superficie/curva, radio/diámetro, centro, normal/eje y BoundBox.
    """
    if not App.GuiUp:
        return []
    import FreeCADGui as Gui

    sels = Gui.Selection.getSelectionEx("", 0)
    resultados = []
    for s in sels:
        obj_raiz = s.Object
        doc_raiz = obj_raiz.Document
        sub_names = list(s.SubElementNames) if s.SubElementNames else [""]
        picked_pts = list(s.PickedPoints) if hasattr(s, "PickedPoints") else []

        for idx, sub in enumerate(sub_names):
            partes = [p for p in sub.split(".") if p]
            lnk_inst = None
            solido = None
            leaf = ""
            plc_global = App.Placement()

            if obj_raiz.TypeId == "App::Link":
                lnk_inst = obj_raiz
                plc_global = App.Placement(lnk_inst.Placement)
            elif partes and doc_raiz.getObject(partes[0]) is not None:
                c0 = doc_raiz.getObject(partes[0])
                if c0.TypeId == "App::Link":
                    lnk_inst = c0
                    plc_global = App.Placement(lnk_inst.Placement)
                    partes = partes[1:]

            doc_pieza = (
                lnk_inst.LinkedObject.Document
                if (lnk_inst and getattr(lnk_inst, "LinkedObject", None))
                else doc_raiz
            )
            part_pieza = (
                lnk_inst.LinkedObject
                if (lnk_inst and getattr(lnk_inst, "LinkedObject", None) and lnk_inst.LinkedObject.TypeId == "App::Part")
                else next((o for o in doc_pieza.Objects if o.TypeId == "App::Part"), None)
            )

            for tok in partes:
                if any(tok.startswith(pref) for pref in ("Face", "Edge", "Vertex")):
                    leaf = tok
                else:
                    cand = doc_pieza.getObject(tok)
                    if cand is not None and hasattr(cand, "Shape"):
                        solido = cand

            if solido is None:
                if hasattr(obj_raiz, "Shape") and obj_raiz.TypeId != "App::Link" and obj_raiz.TypeId != "Assembly::AssemblyObject":
                    solido = obj_raiz
                elif part_pieza is not None:
                    cands = [
                        o for o in part_pieza.Group
                        if getattr(o, "Visibility", False) and hasattr(o, "Shape") and not o.Shape.isNull()
                        and not o.isDerivedFrom("Part::Datum")
                    ]
                    if cands:
                        solido = cands[-1]

            pt_glob = picked_pts[idx] if idx < len(picked_pts) else None
            pt_loc = plc_global.inverse().multVec(pt_glob) if pt_glob is not None else None

            info = {
                "instancia_ensamblaje": lnk_inst.Name if lnk_inst else None,
                "doc_pieza": doc_pieza.Name if doc_pieza else None,
                "part_pieza": part_pieza.Name if part_pieza else None,
                "solido": solido.Name if solido else None,
                "subelemento": leaf or sub,
                "picked_global": tuple(round(v, 4) for v in (pt_glob.x, pt_glob.y, pt_glob.z)) if pt_glob else None,
                "picked_local": tuple(round(v, 4) for v in (pt_loc.x, pt_loc.y, pt_loc.z)) if pt_loc else None,
            }

            if solido is not None and leaf:
                try:
                    so_loc = solido.getSubObject(leaf, 1)
                    if so_loc is not None:
                        bb = so_loc.BoundBox
                        info["bbox_local"] = (
                            round(bb.XMin, 3), round(bb.XMax, 3),
                            round(bb.YMin, 3), round(bb.YMax, 3),
                            round(bb.ZMin, 3), round(bb.ZMax, 3),
                        )
                        surf = getattr(so_loc, "Surface", None)
                        curv = getattr(so_loc, "Curve", None)
                        geom = surf or curv
                        if geom is not None:
                            info["tipo_geom"] = geom.__class__.__name__
                            if hasattr(geom, "Radius"):
                                r_val = float(geom.Radius)
                                info["radio"] = round(r_val, 4)
                                info["diametro"] = round(r_val * 2.0, 4)
                            if hasattr(geom, "Center"):
                                c_loc = geom.Center
                                c_glob = plc_global.multVec(c_loc)
                                info["centro_local"] = (round(c_loc.x, 4), round(c_loc.y, 4), round(c_loc.z, 4))
                                info["centro_global"] = (round(c_glob.x, 4), round(c_glob.y, 4), round(c_glob.z, 4))
                            if hasattr(geom, "Axis"):
                                ax_loc = geom.Axis
                                ax_glob = plc_global.Rotation.multVec(ax_loc)
                                info["eje_local"] = (round(ax_loc.x, 4), round(ax_loc.y, 4), round(ax_loc.z, 4))
                                info["eje_global"] = (round(ax_glob.x, 4), round(ax_glob.y, 4), round(ax_glob.z, 4))
                except Exception:
                    pass

            resultados.append(info)
            if imprimir:
                print(
                    f"[SELECCION] Pieza={info['doc_pieza']} (Inst={info['instancia_ensamblaje']}) "
                    f"Solido={info['solido']} Sub={info['subelemento']} "
                    f"Tipo={info.get('tipo_geom', '-')} D={info.get('diametro', '-')} (R={info.get('radio', '-')})"
                )
                if info.get("centro_local"):
                    print(f"  Centro Local={info['centro_local']} | Global={info['centro_global']}")
                if info.get("picked_local"):
                    print(f"  Picked Local={info['picked_local']} | Global={info['picked_global']}")
                if info.get("bbox_local"):
                    bx = info["bbox_local"]
                    print(f"  BBox Local: X=[{bx[0]},{bx[1]}] Y=[{bx[2]},{bx[3]}] Z=[{bx[4]},{bx[5]}]")
    return resultados


class EdicionViva:
    """
    Edición incremental ultrarrápida en memoria sobre una pieza ya abierta en FreeCAD.
    Permite modificar parámetros o agregar/editar/eliminar operaciones individuales sin
    destruir ni reconstruir todo el árbol CSG, preservando la cámara y pestaña activa.
    """
    def __init__(self, nombre_pieza=None, ruta_fcstd=None):
        import os
        if nombre_pieza is None and App.GuiUp:
            sel = inspeccionar_seleccion(imprimir=False)
            if sel and sel[0].get("doc_pieza"):
                nombre_pieza = sel[0]["doc_pieza"]
            else:
                import FreeCADGui as Gui
                if Gui.activeDocument() and Gui.activeDocument().Document:
                    nombre_pieza = Gui.activeDocument().Document.Name

        self.nombre = nombre_pieza
        if nombre_pieza in App.listDocuments():
            self.doc = App.getDocument(nombre_pieza)
        elif ruta_fcstd and os.path.exists(ruta_fcstd):
            self.doc = App.openDocument(os.path.abspath(ruta_fcstd), True)
        else:
            raise ValueError(f"Pieza '{nombre_pieza}' no está abierta en memoria ni se indicó ruta_fcstd válida.")

        self.part = self.doc.getObject(self.nombre) or next(
            (o for o in self.doc.Objects if o.TypeId == "App::Part"), None
        )
        self.hoja = self.doc.getObject("Parametros")
        self.solido = self._detectar_solido_actual()
        self._ops_sesion = []

    def _detectar_solido_actual(self):
        if self.part:
            vis = [
                o for o in self.part.Group
                if getattr(o, "Visibility", False)
                and hasattr(o, "Shape") and not o.Shape.isNull()
                and not o.isDerivedFrom("Part::Datum")
                and o.TypeId not in ("App::Origin", "App::Plane", "App::Line")
            ]
            if vis:
                return vis[-1]
        cand = self.doc.getObject(f"{self.nombre}_Solido")
        return cand

    def _registrar_cambio(self, accion, detalle):
        import json
        self._ops_sesion.append({"accion": accion, "detalle": detalle})
        if self.part is not None:
            if not hasattr(self.part, "Cambios_En_Vivo"):
                self.part.addProperty(
                    "App::PropertyString", "Cambios_En_Vivo", "_Control_IA",
                    "Historial de ediciones rápidas en vivo pendientes de consolidar en .py", 4
                )
            prev = []
            try:
                raw = getattr(self.part, "Cambios_En_Vivo", "")
                if raw:
                    prev = json.loads(raw)
            except Exception:
                prev = []
            prev.append({"accion": accion, "detalle": detalle})
            self.part.Cambios_En_Vivo = json.dumps(prev, ensure_ascii=False)

    def p(self, alias):
        return f"<<Parametros>>.{alias}"

    def set_param(self, alias, nominal, desc="", tipo="L", mecha="", origen="usuario"):
        """Actualiza un parámetro existente en la hoja Parametros o lo agrega si no existe."""
        ss = self.hoja
        if ss is None:
            raise RuntimeError(f"La pieza '{self.nombre}' no tiene hoja 'Parametros'.")
        r = 7
        fila_encontrada = None
        while True:
            try:
                val_a = ss.get(f"A{r}")
            except Exception:
                val_a = None
            if not val_a:
                break
            if str(val_a).strip() == alias:
                fila_encontrada = r
                break
            r += 1

        if fila_encontrada is not None:
            ss.set(f"D{fila_encontrada}", str(nominal))
            if desc:
                ss.set(f"C{fila_encontrada}", str(desc))
            if mecha:
                ss.set(f"E{fila_encontrada}", str(mecha))
            ss.set(f"F{fila_encontrada}", str(origen))
            self._registrar_cambio("modificar_param", {"alias": alias, "nominal": str(nominal), "fila": fila_encontrada})
        else:
            ss.set(f"A{r}", alias)
            ss.set(f"C{r}", desc or alias)
            ss.set(f"D{r}", str(nominal))
            if mecha:
                ss.set(f"E{r}", str(mecha))
            ss.set(f"F{r}", str(origen))
            ss.set(f"B{r}", FORMULA[tipo].format(r=r))
            ss.setAlias(f"B{r}", alias)
            self._registrar_cambio("agregar_param", {
                "alias": alias, "desc": desc or alias, "nominal": str(nominal),
                "tipo": tipo, "mecha": str(mecha), "origen": str(origen), "fila": r,
            })
        ss.recompute()
        return self.p(alias)

    def _asegurar_obj(self, type_id, nombre):
        o = self.doc.getObject(nombre)
        if o is None:
            o = self.part.newObject(type_id, nombre) if self.part else self.doc.addObject(type_id, nombre)
        o.Visibility = False
        return o

    def cil(self, nombre, radio, altura, x=None, y=None, z=None):
        c = self._asegurar_obj("Part::Cylinder", nombre)
        c.setExpression("Radius", str(radio))
        c.setExpression("Height", str(altura))
        for eje, expr in (("x", x), ("y", y), ("z", z)):
            c.setExpression(f".Placement.Base.{eje}", str(expr) if expr is not None else None)
        self._registrar_cambio("cil", {"nombre": nombre, "radio": radio, "altura": altura, "x": x, "y": y, "z": z})
        return c

    def cil_x(self, nombre, radio, largo, x=None, y=None, z=None):
        c = self.cil(nombre, radio, largo, x=x, y=y, z=z)
        c.Placement.Rotation = App.Rotation(App.Vector(0, 1, 0), 90)
        return c

    def cono(self, nombre, r1, r2, altura, x=None, y=None, z=None):
        c = self._asegurar_obj("Part::Cone", nombre)
        c.setExpression("Radius1", str(r1))
        c.setExpression("Radius2", str(r2))
        c.setExpression("Height", str(altura))
        for eje, expr in (("x", x), ("y", y), ("z", z)):
            c.setExpression(f".Placement.Base.{eje}", str(expr) if expr is not None else None)
        self._registrar_cambio("cono", {"nombre": nombre, "r1": r1, "r2": r2, "altura": altura, "x": x, "y": y, "z": z})
        return c

    def caja(self, nombre, largo, ancho, alto, x=None, y=None, z=None):
        b = self._asegurar_obj("Part::Box", nombre)
        b.setExpression("Length", str(largo))
        b.setExpression("Width", str(ancho))
        b.setExpression("Height", str(alto))
        for eje, expr in (("x", x), ("y", y), ("z", z)):
            b.setExpression(f".Placement.Base.{eje}", str(expr) if expr is not None else None)
        self._registrar_cambio("caja", {"nombre": nombre, "largo": largo, "ancho": ancho, "alto": alto, "x": x, "y": y, "z": z})
        return b

    def lcs(self, nombre, x=None, y=None, z=None, visible=False):
        o = self._asegurar_obj("PartDesign::CoordinateSystem", nombre)
        for eje, expr in (("x", x), ("y", y), ("z", z)):
            o.setExpression(f".Placement.Base.{eje}", str(expr) if expr is not None else None)
        o.Visibility = visible
        self._registrar_cambio("lcs", {"nombre": nombre, "x": x, "y": y, "z": z})
        return o

    def _copiar_apariencia_vista(self, origen, destino):
        if not App.GuiUp:
            return
        try:
            vo_orig = getattr(origen, "ViewObject", None)
            vo_dest = getattr(destino, "ViewObject", None)
            if vo_orig and vo_dest:
                if hasattr(vo_orig, "ShapeColor"):
                    vo_dest.ShapeColor = vo_orig.ShapeColor
                if hasattr(vo_orig, "Transparency"):
                    vo_dest.Transparency = vo_orig.Transparency
                if hasattr(vo_orig, "ShapeAppearance") and vo_orig.ShapeAppearance:
                    vo_dest.ShapeAppearance = vo_orig.ShapeAppearance
        except Exception:
            pass

    def cortar(self, nombre_op, herramienta, base=None):
        """
        Agrega o actualiza una operación de corte booleano.
        Si base es el sólido raíz (<Pieza>_Solido) y es Part::Cut, inserta la operación
        debajo sin destruir ni ocultar <Pieza>_Solido para no invalidar punteros en App::Link.
        """
        sol_raiz = self.doc.getObject(f"{self.nombre}_Solido")
        if base is None and sol_raiz is not None and sol_raiz.TypeId == "Part::Cut" and nombre_op != sol_raiz.Name:
            op = self.doc.getObject(nombre_op)
            if op is None:
                op = self.part.newObject("Part::Cut", nombre_op) if self.part else self.doc.addObject("Part::Cut", nombre_op)
                op.Base = sol_raiz.Base
                op.Tool = sol_raiz.Tool
                op.Refine = True
                op.Visibility = False
                sol_raiz.Base = op
            sol_raiz.Tool = herramienta
            sol_raiz.Refine = True
            herramienta.Visibility = False
            sol_raiz.Visibility = True
            self.solido = sol_raiz
            self._registrar_cambio("cortar", {"nombre_op": nombre_op, "tool": herramienta.Name})
            return sol_raiz

        base_obj = base or self.solido
        op = self.doc.getObject(nombre_op)
        if op is None:
            op = self.part.newObject("Part::Cut", nombre_op) if self.part else self.doc.addObject("Part::Cut", nombre_op)
            if base_obj is not None:
                op.Base = base_obj
                base_obj.Visibility = False
                self._copiar_apariencia_vista(base_obj, op)
        elif base is not None:
            op.Base = base_obj
            base_obj.Visibility = False
        op.Tool = herramienta
        op.Refine = True
        herramienta.Visibility = False
        op.Visibility = True
        self.solido = op
        self._registrar_cambio("cortar", {"nombre_op": nombre_op, "base": op.Base.Name if op.Base else None, "tool": herramienta.Name})
        return op

    def fusionar(self, nombre_op, herramienta, base=None):
        """
        Agrega o actualiza una unión booleana.
        Si base es None y existe <Pieza>_Solido (Part::Cut), inserta la unión en su Base
        sin destruir el objeto raíz <Pieza>_Solido.
        """
        herrs = list(herramienta) if isinstance(herramienta, (list, tuple)) else [herramienta]
        sol_raiz = self.doc.getObject(f"{self.nombre}_Solido")
        if base is None and sol_raiz is not None and sol_raiz.TypeId == "Part::Cut" and nombre_op != sol_raiz.Name:
            op = self.doc.getObject(nombre_op)
            if op is None:
                op = self.part.newObject("Part::MultiFuse", nombre_op) if self.part else self.doc.addObject("Part::MultiFuse", nombre_op)
                op.Shapes = ([sol_raiz.Base] if sol_raiz.Base else []) + herrs
                op.Refine = True
                op.Visibility = False
                sol_raiz.Base = op
            else:
                actuales = list(op.Shapes)
                for h in herrs:
                    if h not in actuales:
                        actuales.append(h)
                op.Shapes = actuales
                op.Refine = True
            for h in herrs:
                h.Visibility = False
            sol_raiz.Visibility = True
            self.solido = sol_raiz
            self._registrar_cambio("fusionar", {"nombre_op": nombre_op, "shapes": [s.Name for s in op.Shapes]})
            return sol_raiz

        base_obj = base or self.solido
        op = self.doc.getObject(nombre_op)
        if op is None:
            op = self.part.newObject("Part::MultiFuse", nombre_op) if self.part else self.doc.addObject("Part::MultiFuse", nombre_op)
            shapes = ([base_obj] if base_obj is not None else []) + herrs
            op.Shapes = shapes
            if base_obj is not None:
                base_obj.Visibility = False
                self._copiar_apariencia_vista(base_obj, op)
        else:
            actuales = list(op.Shapes)
            for h in herrs:
                if h not in actuales:
                    actuales.append(h)
            op.Shapes = actuales
        op.Refine = True
        for h in herrs:
            h.Visibility = False
        op.Visibility = True
        self.solido = op
        self._registrar_cambio("fusionar", {"nombre_op": nombre_op, "shapes": [s.Name for s in op.Shapes]})
        return op

    def eliminar(self, nombre_op, eliminar_herramientas=True):
        """
        Elimina una operación o primitiva existente del árbol (sea en la punta del sólido
        o dentro de un MultiFuse / Cut intermedio) restaurando la visibilidad de la base.
        """
        op = self.doc.getObject(nombre_op)
        if op is None:
            return False

        # Si algún MultiFuse o Cut padre lo referencia, desengancharlo primero
        for parent in list(op.InList):
            if parent.TypeId == "Part::MultiFuse" and hasattr(parent, "Shapes"):
                nuevas = [s for s in parent.Shapes if s != op]
                parent.Shapes = nuevas
            elif parent.TypeId == "Part::Cut":
                if getattr(parent, "Tool", None) == op:
                    base_p = getattr(parent, "Base", None)
                    for gp in list(parent.InList):
                        if gp.TypeId == "Part::MultiFuse":
                            gp.Shapes = [base_p if s == parent else s for s in gp.Shapes if (base_p or s != parent)]
                        elif gp.TypeId == "Part::Cut":
                            if gp.Base == parent:
                                gp.Base = base_p
                            elif gp.Tool == parent:
                                gp.Tool = base_p
                    if getattr(parent, "Visibility", False) and base_p is not None:
                        base_p.Visibility = True
                        self.solido = base_p
                    self.doc.removeObject(parent.Name)

        # Si op era el sólido visible actual (punta del árbol), restaurar su Base
        if getattr(op, "Visibility", False):
            base_ant = getattr(op, "Base", None)
            if base_ant is None and hasattr(op, "Shapes") and op.Shapes:
                base_ant = op.Shapes[0]
            if base_ant is not None:
                base_ant.Visibility = True
                self.solido = base_ant

        tools_huerfanas = []
        if eliminar_herramientas:
            if hasattr(op, "Tool") and op.Tool is not None:
                tools_huerfanas.append(op.Tool)
            elif hasattr(op, "Shapes") and len(op.Shapes) > 1:
                tools_huerfanas.extend(op.Shapes[1:])

        if self.doc.getObject(op.Name) is not None:
            self.doc.removeObject(op.Name)

        for t in tools_huerfanas:
            try:
                if t and self.doc.getObject(t.Name) is not None and not [p for p in t.InList if p.TypeId != "App::Part"]:
                    self.doc.removeObject(t.Name)
            except Exception:
                pass

        self._registrar_cambio("eliminar", {"nombre_op": nombre_op})
        return True

    def aplicar(self, guardar=False):
        """
        Recomputa la pieza y actualiza en vivo cualquier ensamblaje abierto que la vincule,
        sin mover la cámara ni cambiar la pestaña activa del usuario.
        """
        self.doc.recompute()
        for d in App.listDocuments().values():
            if d == self.doc:
                continue
            usa_pieza = any(
                o.TypeId == "App::Link" and getattr(o, "LinkedObject", None) == self.part
                for o in d.Objects
            )
            if usa_pieza:
                d.recompute()
        if guardar and getattr(self.doc, "FileName", ""):
            self.doc.save()
        if App.GuiUp:
            import FreeCADGui as Gui
            Gui.updateGui()
        return self.solido


def _resolver_doc_ensamblaje(doc_asm=None):
    """
    Resuelve dinámicamente el documento de ensamblaje activo o abierto sin depender
    de nombres de proyecto fijos:
    1) Usa doc_asm si se pasa explícitamente.
    2) Usa App.ActiveDocument si contiene un Assembly::AssemblyObject o vínculos App::Link.
    3) Busca cualquier documento abierto con Assembly::AssemblyObject, luego con App::Link.
    """
    if doc_asm is not None:
        return doc_asm
    act = App.ActiveDocument
    if act is not None and any(
        o.TypeId in ("Assembly::AssemblyObject", "App::Link") for o in getattr(act, "Objects", [])
    ):
        return act
    for d in App.listDocuments().values():
        if any(o.TypeId == "Assembly::AssemblyObject" for o in getattr(d, "Objects", [])):
            return d
    for d in App.listDocuments().values():
        if any(o.TypeId == "App::Link" for o in getattr(d, "Objects", [])):
            return d
    return act


def mover_en_ensamblaje(nombre_inst_o_junta, x=None, y=None, z=None, rot=None, doc_asm=None, resolver=True):
    """
    Ajusta rápidamente en memoria el Offset1 de una junta (o instancia vinculada) en un ensamblaje
    nativo Assembly::AssemblyObject sin regenerar hojas ni mover la cámara.
    """
    doc = _resolver_doc_ensamblaje(doc_asm)
    if doc is None:
        raise RuntimeError("No se encontró documento de ensamblaje abierto.")

    junta = doc.getObject(nombre_inst_o_junta)
    if junta is None or not hasattr(junta, "Offset1"):
        junta = next(
            (
                o for o in doc.Objects
                if hasattr(o, "Reference2") and o.Reference2 and getattr(o.Reference2[0], "Name", "") == nombre_inst_o_junta
            ),
            None,
        )
    if junta is None:
        raise ValueError(f"No se encontró junta para '{nombre_inst_o_junta}' en '{doc.Name}'.")

    off = App.Placement(junta.Offset1)
    if x is not None:
        off.Base.x = float(x)
    if y is not None:
        off.Base.y = float(y)
    if z is not None:
        off.Base.z = float(z)
    if rot is not None:
        off.Rotation = rot
    junta.Offset1 = off

    # Actualizar Placement inicial de Reference2 antes del solve para convergencia instantánea
    try:
        lnk1, sub1 = junta.Reference1[0], junta.Reference1[1][0].rstrip(".")
        lnk2, sub2 = junta.Reference2[0], junta.Reference2[1][0].rstrip(".")
        o1 = next((o for o in lnk1.LinkedObject.Group if o.Name == sub1 or o.Label == sub1), None)
        o2 = next((o for o in lnk2.LinkedObject.Group if o.Name == sub2 or o.Label == sub2), None)
        p1 = o1.Placement if o1 else App.Placement()
        p2 = o2.Placement if o2 else App.Placement()
        lnk2.Placement = (lnk1.Placement * p1 * off) * (p2 * junta.Offset2).inverse()
    except Exception:
        pass

    doc.recompute()
    asm = next((o for o in doc.Objects if o.TypeId == "Assembly::AssemblyObject"), None)
    res = asm.solve() if (resolver and asm and hasattr(asm, "solve")) else 0
    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.updateGui()
    return junta, res


def verificar_colision_rapida(nombres_instancias=None, doc_asm=None, tol_vol=0.05):
    """
    Verificación booleana ultrarrápida (<0.1 s) filtrada por BoundBox únicamente para las
    instancias recién editadas o movidas durante el diseño en vivo.
    """
    import json
    doc = _resolver_doc_ensamblaje(doc_asm)
    if doc is None:
        return []

    asm = next((o for o in doc.Objects if o.TypeId in ("Assembly::AssemblyObject", "App::Part")), None)
    pares_exentos = set()
    if asm and hasattr(asm, "Interfaces_Declaradas"):
        try:
            data = json.loads(asm.Interfaces_Declaradas or "{}")
            for p in data.get("pares_rosca_ajuste", []):
                pares_exentos.add(tuple(sorted(p)))
            for it in data.get("interferencias_plano", []):
                if "par" in it:
                    pares_exentos.add(tuple(sorted(it["par"])))
        except Exception:
            pass

    links = [
        o for o in doc.Objects
        if o.TypeId == "App::Link" and getattr(o, "Visibility", True) and hasattr(o, "Shape") and not o.Shape.isNull()
    ]
    if isinstance(nombres_instancias, str):
        nombres_instancias = [nombres_instancias]
    objetivo_set = set(nombres_instancias) if nombres_instancias else {o.Name for o in links}

    colisiones = []
    for i, l1 in enumerate(links):
        for l2 in links[i + 1:]:
            if l1.Name not in objetivo_set and l2.Name not in objetivo_set:
                continue
            par_key = tuple(sorted((l1.Name, l2.Name)))
            if par_key in pares_exentos:
                continue
            bb1, bb2 = l1.Shape.BoundBox, l2.Shape.BoundBox
            if not bb1.intersect(bb2):
                continue
            try:
                vol = l1.Shape.common(l2.Shape).Volume
                if vol > tol_vol:
                    colisiones.append((l1.Name, l2.Name, round(vol, 3)))
                    print(f"[COLISION VIVA] {l1.Name} <-> {l2.Name}: {vol:.3f} mm^3")
            except Exception:
                pass
    if not colisiones:
        print("[COLISION VIVA] OK (0 interferencias en las piezas verificadas)")
    return colisiones


def listar_cambios_vivos(imprimir=True):
    """
    Audita todos los documentos abiertos en FreeCAD comparándolos con su Manifiesto_Script
    y su historial Cambios_En_Vivo para consolidar todo al finalizar la sesión de diseño rápido.
    """
    import json
    reporte = {}
    for nombre_doc, doc in App.listDocuments().items():
        part = doc.getObject(nombre_doc) or next((o for o in doc.Objects if o.TypeId == "App::Part"), None)
        if part is None:
            continue
        cambios_doc = {"cambios_en_vivo": [], "parametros_modificados": [], "objetos_nuevos": [], "objetos_eliminados": []}
        if hasattr(part, "Cambios_En_Vivo") and part.Cambios_En_Vivo:
            try:
                cambios_doc["cambios_en_vivo"] = json.loads(part.Cambios_En_Vivo)
            except Exception:
                pass
        if hasattr(part, "Manifiesto_Script") and part.Manifiesto_Script:
            try:
                manif = json.loads(part.Manifiesto_Script)
                params_m = manif.get("parametros", {})
                ss = doc.getObject("Parametros")
                if ss:
                    r = 7
                    while True:
                        try:
                            al = ss.get(f"A{r}")
                        except Exception:
                            al = None
                        if not al:
                            break
                        al_s = str(al).strip()
                        nom_actual = str(ss.get(f"D{r}"))
                        if al_s not in params_m:
                            cambios_doc["parametros_modificados"].append((al_s, None, nom_actual))
                        elif _q_diff(nom_actual, params_m[al_s].get("nominal")):
                            cambios_doc["parametros_modificados"].append((al_s, params_m[al_s].get("nominal"), nom_actual))
                        r += 1
                objs_m = set(manif.get("objetos", {}).keys())
                objs_act = {
                    o.Name for o in doc.Objects
                    if o.TypeId not in ("App::Origin", "App::Plane", "App::Line")
                }
                cambios_doc["objetos_nuevos"] = sorted(objs_act - objs_m)
                cambios_doc["objetos_eliminados"] = sorted(objs_m - objs_act)
            except Exception:
                pass
        if any(cambios_doc.values()):
            reporte[nombre_doc] = cambios_doc
            if imprimir:
                print(f"[PENDIENTE CONSOLIDAR] {nombre_doc}: {cambios_doc}")
    if imprimir and not reporte:
        print("[PENDIENTE CONSOLIDAR] Ningún cambio pendiente (todo sincronizado con scripts .py)")
    return reporte


# =========================================================================
# ENSAMBLAJE NATIVO (Assembly::AssemblyObject + Solver MbD) REUTILIZABLE
# =========================================================================
class EnsamblajeNativo:
    """
    Abstracción multi-proyecto para ensamblajes nativos `Assembly::AssemblyObject`
    (Solver Ondsel MbD) con gestión unificada de:
    - Vínculos reales `App::Link` y subcarpetas organizadoras (p. ej. `Piezas_Comerciales`)
    - Juntas cinemáticas (`GroundedJoint`, `Fixed`, `Slider`, `Revolute`, `Cylindrical`, ...)
      pre-alineadas desde conectores `LCS_*` y con límites opcionales de carrera
    - `Parametros_Generales` (`explosion` y `modo_diseno_global` sincronizable a hijos)
    - `Interfaces_Declaradas` para `verificar_interfaces.py`
    - `Materiales_Generales` (con `TRANSP_INSP` y preservación de `PERSONALIZADO = 1`),
      `Lista_de_Materiales` (BOM) y `Reporte_Fisico` apuntando siempre al sólido activo `*_Solido`.
    """

    def __init__(
        self,
        nombre_doc,
        ruta_salida,
        modo_diseno_global=1,
        desc_modo=None,
        incremental=False,
        forzar=None,
    ):
        import UtilsAssembly

        print("FreeCAD", ".".join(App.Version()[:3]))
        self.nombre_doc = nombre_doc
        self.ruta_salida = os.path.abspath(ruta_salida)
        os.makedirs(os.path.dirname(self.ruta_salida), exist_ok=True)
        if forzar is None:
            forzar = os.environ.get("FORZAR", "0") == "1"

        if incremental and os.path.exists(self.ruta_salida) and not forzar:
            doc = next(
                (
                    d
                    for d in App.listDocuments().values()
                    if os.path.abspath(getattr(d, "FileName", "")) == self.ruta_salida
                ),
                None,
            )
            if doc is None:
                doc = App.openDocument(self.ruta_salida)
            print(f"ACTUALIZACIÓN INCREMENTAL: preservando juntas manuales en {self.ruta_salida}")
        else:
            if nombre_doc in App.listDocuments():
                App.closeDocument(nombre_doc)
            doc = App.newDocument(nombre_doc)
            doc.saveAs(self.ruta_salida)

        self.doc = doc
        asm = doc.getObject(nombre_doc)
        if asm is None:
            asm = doc.addObject("Assembly::AssemblyObject", nombre_doc)
            asm.Label = nombre_doc
        self.asm = asm
        self.jg = UtilsAssembly.getJointGroup(asm)
        self.pg = self.asegurar_parametros_generales(modo_diseno_global, desc_modo)
        self.grupo_raiz_com = None
        self.sub_carpetas = {}

    def asegurar_parametros_generales(self, modo=1, desc_modo=None):
        pg = self.doc.getObject("Parametros_Generales")
        if pg is None:
            pg = self.asm.newObject("Spreadsheet::Sheet", "Parametros_Generales")
            pg.set("A1", "PARÁMETRO")
            pg.set("B1", "VALOR")
            pg.set("C1", "DESCRIPCIÓN")
            pg.set("A2", "Factor de explosión")
            pg.set("B2", "0.0")
            pg.setAlias("B2", "explosion")
            pg.set("C2", "0.0 = Ensamblado | 1.0 = Vista Explotada")

            pg.set("A3", "Modo de diseño global")
            pg.set("B3", str(int(modo)))
            pg.setAlias("B3", "modo_diseno_global")
            pg.set(
                "C3",
                desc_modo
                or "1 = Impresión 3D | 2 = CNC/Planos | 3 = Render (sincroniza piezas vinculadas)",
            )
        return pg

    def asegurar_carpetas(self, subcarpetas, nombre_raiz="Piezas_Comerciales"):
        grp_raiz = self.doc.getObject(nombre_raiz)
        if grp_raiz is None:
            grp_raiz = self.asm.newObject("App::DocumentObjectGroup", nombre_raiz)
            grp_raiz.Label = nombre_raiz
        elif grp_raiz not in self.asm.Group:
            self.asm.addObject(grp_raiz)
        self.grupo_raiz_com = grp_raiz

        for sub in subcarpetas:
            g = self.doc.getObject(sub)
            if g is None:
                g = self.doc.addObject("App::DocumentObjectGroup", sub)
                g.Label = sub
            if g not in grp_raiz.Group:
                grp_raiz.addObject(g)
            self.sub_carpetas[sub] = g
        return grp_raiz, self.sub_carpetas

    @staticmethod
    def abrir_part(ruta_fcstd):
        ruta_abs = os.path.abspath(ruta_fcstd)
        if not os.path.exists(ruta_abs):
            raise FileNotFoundError(f"No existe la pieza: {ruta_abs}")
        doc_h = next(
            (
                d
                for d in App.listDocuments().values()
                if os.path.abspath(getattr(d, "FileName", "")) == ruta_abs
            ),
            None,
        )
        if doc_h is None:
            doc_h = App.openDocument(ruta_abs, True)
        # Aceptar tanto piezas individuales (App::Part) como subensamblajes (Assembly::AssemblyObject)
        part_h = next((o for o in doc_h.Objects if o.TypeId == "Assembly::AssemblyObject"), None)
        if part_h is None:
            part_h = next((o for o in doc_h.Objects if o.TypeId == "App::Part"), None)
        if part_h is None:
            part_h = next((o for o in doc_h.Objects if o.isDerivedFrom("App::Part")), None)
        if part_h is None:
            raise RuntimeError(f"{ruta_abs} no tiene contenedor App::Part ni Assembly::AssemblyObject")
        return doc_h, part_h

    def agregar_lcs(self, nombre, x=0.0, y=0.0, z=0.0, rot=None):
        """Agrega un conector LCS_* público directamente dentro del AssemblyObject (para vincularlo como subensamblaje)."""
        ex = self.doc.getObject(nombre)
        if ex is not None:
            lcs = ex
        else:
            lcs = self.asm.newObject("PartDesign::CoordinateSystem", nombre)
            lcs.Label = nombre
        lcs.Placement = App.Placement(App.Vector(float(x), float(y), float(z)), rot if rot is not None else App.Rotation())
        try:
            lcs.Visibility = False
            if getattr(lcs, "ViewObject", None) is not None:
                lcs.ViewObject.Visibility = False
        except Exception:
            pass
        return lcs

    @staticmethod
    def lcs_placement(part_h, nombre_lcs, estricto=False):
        if not nombre_lcs or nombre_lcs == "Origin":
            return App.Placement()
        for o in part_h.Group:
            if o.Name == nombre_lcs or o.Label == nombre_lcs:
                return App.Placement(o.Placement)
        if estricto:
            raise RuntimeError(f"Conector '{nombre_lcs}' no encontrado en '{part_h.Label}'")
        return App.Placement()

    def asegurar_link(self, ruta_fcstd, nombre_inst, carpeta_grupo=None, plc_inicial=None):
        _, part_h = self.abrir_part(ruta_fcstd)
        ex = self.doc.getObject(nombre_inst)
        if ex is not None and ex.TypeId == "App::Link":
            lnk = ex
            if lnk.LinkedObject != part_h:
                lnk.LinkedObject = part_h
        else:
            lnk = self.asm.newObject("App::Link", nombre_inst)
            lnk.Label = nombre_inst
            lnk.LinkedObject = part_h
            if plc_inicial is not None:
                lnk.Placement = plc_inicial
        if isinstance(carpeta_grupo, str):
            carpeta_grupo = self.sub_carpetas.get(carpeta_grupo)
        if carpeta_grupo is not None and lnk not in carpeta_grupo.Group:
            carpeta_grupo.addObject(lnk)
        return lnk

    def asegurar_link_com(self, dir_comerciales, subcarpeta, archivo, nombre_inst):
        ruta = os.path.join(dir_comerciales, subcarpeta, archivo)
        return self.asegurar_link(ruta, nombre_inst, carpeta_grupo=self.sub_carpetas.get(subcarpeta))

    def asegurar_grounded(self, link_fijo, nombre="Grounded_Base"):
        import JointObject

        for o in self.jg.Group:
            if o.Name == nombre or (hasattr(o, "ObjectToGround") and o.ObjectToGround == link_fijo):
                if App.GuiUp and getattr(o, "ViewObject", None) is not None:
                    vp = getattr(o.ViewObject, "Proxy", None)
                    if not isinstance(vp, JointObject.ViewProviderGroundedJoint) or not hasattr(vp, "app_obj"):
                        vp = JointObject.ViewProviderGroundedJoint(o.ViewObject)
                        vp.app_obj = o
                        vp.attach(o.ViewObject)
                return o
        g = self.jg.newObject("App::FeaturePython", nombre)
        JointObject.GroundedJoint(g, link_fijo)
        if App.GuiUp and getattr(g, "ViewObject", None) is not None:
            vp = JointObject.ViewProviderGroundedJoint(g.ViewObject)
            vp.app_obj = g
            vp.attach(g.ViewObject)
        return g

    def asegurar_junta(
        self,
        nombre,
        tipo,
        lnk1,
        lcs1,
        lnk2,
        lcs2,
        off1=None,
        off2=None,
        pre_alinear=True,
        sobrescribir=True,
        propiedades_extra=None,
        min_len=None,
        max_len=None,
    ):
        import JointObject

        ex = self.doc.getObject(nombre)
        if ex is not None and not sobrescribir:
            if App.GuiUp and getattr(ex, "ViewObject", None) is not None:
                vp = getattr(ex.ViewObject, "Proxy", None)
                if not isinstance(vp, JointObject.ViewProviderJoint) or not hasattr(vp, "app_obj"):
                    vp = JointObject.ViewProviderJoint(ex.ViewObject)
                    vp.app_obj = ex
                    vp.attach(ex.ViewObject)
            return ex

        off1 = off1 if off1 is not None else App.Placement()
        off2 = off2 if off2 is not None else App.Placement()

        if pre_alinear:
            p1 = self.lcs_placement(lnk1.LinkedObject, lcs1)
            p2 = self.lcs_placement(lnk2.LinkedObject, lcs2)
            lnk2.Placement = (lnk1.Placement * p1 * off1) * (p2 * off2).inverse()

        if ex is not None:
            j = ex
        else:
            j = self.jg.newObject("App::FeaturePython", nombre)
            idx_tipo = JointObject.JointTypes.index(tipo)
            JointObject.Joint(j, idx_tipo)
            if App.GuiUp and getattr(j, "ViewObject", None) is not None:
                vp = JointObject.ViewProviderJoint(j.ViewObject)
                vp.app_obj = j
                vp.attach(j.ViewObject)

        s1 = f"{lcs1}." if lcs1 and lcs1 != "Origin" else ""
        s2 = f"{lcs2}." if lcs2 and lcs2 != "Origin" else ""
        j.Reference1 = [lnk1, [s1, s1]] if s1 else [lnk1, ["", ""]]
        j.Reference2 = [lnk2, [s2, s2]] if s2 else [lnk2, ["", ""]]
        j.Offset1 = off1
        j.Offset2 = off2

        extras = dict(propiedades_extra or {})
        if min_len is not None:
            extras["EnableLengthMin"] = True
            extras["LengthMin"] = float(min_len)
        if max_len is not None:
            extras["EnableLengthMax"] = True
            extras["LengthMax"] = float(max_len)
        for k, v in extras.items():
            if hasattr(j, k):
                setattr(j, k, v)

        if hasattr(j, "Proxy") and j.Proxy and hasattr(j.Proxy, "updateJCSPlacements"):
            j.Proxy.updateJCSPlacements(j)
        return j

    def eliminar_si_existe(self, *nombres):
        for n in nombres:
            if self.doc.getObject(n) is not None:
                self.doc.removeObject(n)

    def declarar_interfaces(self, pares_rosca_ajuste=None, interferencias_plano=None, extras=None):
        import json

        data = {
            "pares_rosca_ajuste": list(pares_rosca_ajuste or []),
            "interferencias_plano": list(interferencias_plano or []),
        }
        if extras:
            data.update(extras)
        if not hasattr(self.asm, "Interfaces_Declaradas"):
            self.asm.addProperty(
                "App::PropertyString",
                "Interfaces_Declaradas",
                "Ingenieria",
                "Interfaces coaxiales, pares de rosca y sellos declarados",
            )
        self.asm.Interfaces_Declaradas = json.dumps(data, ensure_ascii=False)

    @staticmethod
    def leer_material_pieza(dh):
        hm = dh.getObject("Materiales")
        mat_nombre = ""
        dens = 0.0
        rgb = (0.72, 0.74, 0.76)
        tr = 0
        if hm is not None:
            for alias in ("material_nombre", "material", "B2"):
                try:
                    val = str(hm.get(alias)).strip()
                    if val:
                        mat_nombre = val
                        break
                except Exception:
                    pass
            for alias in ("densidad_mat", "densidad", "B3"):
                try:
                    dens = float(hm.get(alias))
                    if dens > 0:
                        break
                except Exception:
                    pass
            try:
                r, g, b = float(hm.get("color_r")), float(hm.get("color_g")), float(hm.get("color_b"))
                if r > 1 or g > 1 or b > 1:
                    r, g, b = r / 255.0, g / 255.0, b / 255.0
                rgb = (r, g, b)
            except Exception:
                pass
            for alias in ("transparencia_mat", "B7"):
                try:
                    tr = int(round(float(hm.get(alias))))
                    break
                except Exception:
                    pass
        if not mat_nombre or dens <= 0:
            nl = dh.Name.lower()
            for k, meta in MATERIALES_BASE.items():
                if k.lower() in nl:
                    mat_nombre = meta["nombre"]
                    dens = float(meta.get("densidad_num", meta.get("densidad", 7.85e-6)))
                    rgb = meta["color"]
                    tr = int(meta.get("transparencia", 0))
                    break
        if not mat_nombre or dens <= 0:
            nl = dh.Name.lower()
            if any(w in nl for w in ("tornillo", "tuerca", "arandela", "esparrago")):
                meta = MATERIALES_BASE["Acero_Inoxidable"]
                mat_nombre = meta["nombre"]
                dens = float(meta["densidad_num"])
                rgb = meta["color"]
                tr = int(meta.get("transparencia", 0))
            else:
                mat_nombre = mat_nombre or "Acero / Genérico"
                dens = dens if dens > 0 else 7.85e-6
        return mat_nombre, dens, rgb, tr

    @staticmethod
    def solido_principal_part(part_h):
        for o in part_h.Group:
            if (
                getattr(o, "Visibility", False)
                and not o.isDerivedFrom("Part::Datum")
                and not o.isDerivedFrom("PartDesign::CoordinateSystem")
                and hasattr(o, "Shape")
                and not o.Shape.isNull()
                and getattr(o.Shape, "Solids", None)
            ):
                return o
        for o in part_h.Group:
            if (
                not o.isDerivedFrom("Part::Datum")
                and not o.isDerivedFrom("PartDesign::CoordinateSystem")
                and hasattr(o, "Shape")
                and not o.Shape.isNull()
            ):
                return o
        return None

    def obtener_links(self):
        vistos = set()
        res = []
        for o in list(self.asm.Group) + list(self.doc.Objects):
            if o.TypeId == "App::Link" and getattr(o, "LinkedObject", None) and o.Name not in vistos:
                vistos.add(o.Name)
                res.append(o)
        return res

    def generar_hojas_materiales_y_bom(self, transp_insp_map=None):
        transp_insp_map = transp_insp_map or {}
        links = self.obtener_links()

        mg_old = self.doc.getObject("Materiales_Generales")
        preservados = {}
        if mg_old is not None:
            r = 2
            while True:
                try:
                    comp = str(mg_old.get(f"A{r}")).strip()
                except Exception:
                    break
                if not comp:
                    break
                try:
                    pers = int(float(mg_old.get(f"I{r}")))
                except Exception:
                    pers = 0
                if pers == 1:
                    preservados[comp] = (
                        str(mg_old.get(f"B{r}")),
                        float(mg_old.get(f"C{r}")),
                        float(mg_old.get(f"D{r}")),
                        float(mg_old.get(f"E{r}")),
                        float(mg_old.get(f"F{r}")),
                        int(round(float(mg_old.get(f"G{r}")))),
                        int(round(float(mg_old.get(f"H{r}")))),
                        1,
                    )
                r += 1
            self.doc.removeObject("Materiales_Generales")

        mg = self.doc.addObject("Spreadsheet::Sheet", "Materiales_Generales")
        headers_mg = [
            "COMPONENTE", "MATERIAL", "DENSIDAD",
            "COLOR_R", "COLOR_G", "COLOR_B",
            "TRANSP_BASE", "TRANSP_INSP", "PERSONALIZADO",
        ]
        for idx_c, txt in enumerate(headers_mg):
            mg.set(f"{chr(ord('A') + idx_c)}1", txt)

        bom_conteo = {}
        for idx, lnk in enumerate(links, start=2):
            dh = lnk.LinkedObject.Document
            mat_nombre, dens, rgb, tr_base = self.leer_material_pieza(dh)
            tr_insp = int(transp_insp_map.get(lnk.Name, 0))

            if lnk.Name in preservados:
                mat_nombre, dens, rr, gg, bb, tr_base, tr_insp, pers = preservados[lnk.Name]
                rgb = (rr, gg, bb)
            else:
                pers = 0

            mg.set(f"A{idx}", lnk.Name)
            mg.set(f"B{idx}", mat_nombre)
            mg.set(f"C{idx}", f"{dens:.8g}")
            mg.set(f"D{idx}", f"{rgb[0]:.3f}")
            mg.set(f"E{idx}", f"{rgb[1]:.3f}")
            mg.set(f"F{idx}", f"{rgb[2]:.3f}")
            mg.set(f"G{idx}", str(int(tr_base)))
            mg.set(f"H{idx}", str(int(tr_insp)))
            mg.set(f"I{idx}", str(pers))

            archivo = os.path.basename(getattr(dh, "FileName", "") or f"{dh.Name}.FCStd")
            clave_bom = (archivo, dh.Name, mat_nombre)
            bom_conteo[clave_bom] = bom_conteo.get(clave_bom, 0) + 1

            if App.GuiUp and hasattr(lnk, "ViewObject") and lnk.ViewObject:
                try:
                    tr_ef = max(0.0, min(1.0, (tr_insp if tr_insp > 0 else tr_base) / 100.0))
                    mat = App.Material()
                    mat.DiffuseColor = rgb
                    mat.Transparency = tr_ef
                    lnk.ViewObject.OverrideMaterial = True
                    if hasattr(lnk.ViewObject, "ShapeAppearance"):
                        lnk.ViewObject.ShapeAppearance = (mat,)
                    elif hasattr(lnk.ViewObject, "ShapeMaterial"):
                        lnk.ViewObject.ShapeMaterial = mat
                except Exception:
                    pass

        if self.doc.getObject("Lista_de_Materiales"):
            self.doc.removeObject("Lista_de_Materiales")
        bom = self.doc.addObject("Spreadsheet::Sheet", "Lista_de_Materiales")
        for col, txt in (("A", "ARCHIVO"), ("B", "PIEZA"), ("C", "CANTIDAD"), ("D", "MATERIAL")):
            bom.set(f"{col}1", txt)
        for idx, ((archivo, pieza, mat_n), cant) in enumerate(sorted(bom_conteo.items()), start=2):
            bom.set(f"A{idx}", archivo)
            bom.set(f"B{idx}", pieza)
            bom.set(f"C{idx}", str(cant))
            bom.set(f"D{idx}", mat_n)

        if self.doc.getObject("Reporte_Fisico"):
            self.doc.removeObject("Reporte_Fisico")
        rf = self.doc.addObject("Spreadsheet::Sheet", "Reporte_Fisico")
        for col, txt in (
            ("A", "COMPONENTE"),
            ("B", "MATERIAL"),
            ("C", "VOLUMEN (mm^3)"),
            ("D", "DENSIDAD (kg/mm^3)"),
            ("E", "MASA (kg)"),
        ):
            rf.set(f"{col}1", txt)

        for idx, lnk in enumerate(links, start=2):
            dh = lnk.LinkedObject.Document
            es_subasm = lnk.LinkedObject.isDerivedFrom("Assembly::AssemblyObject")
            rf.set(f"A{idx}", lnk.Name)
            if es_subasm:
                rf.set(f"B{idx}", "Subensamblaje modular")
                rf.set(f"C{idx}", "0")
                rf.set(f"D{idx}", "0")
                if dh.getObject("Reporte_Fisico") is not None:
                    rf.set(f"E{idx}", f"={dh.Name}#Reporte_Fisico.masa_total_ensamblaje")
                else:
                    rf.set(f"E{idx}", "0 kg")
            else:
                sol = self.solido_principal_part(lnk.LinkedObject)
                rf.set(f"B{idx}", f"=<<Materiales_Generales>>.B{idx}")
                if sol is not None:
                    rf.set(f"C{idx}", f"={dh.Name}#{sol.Name}.Shape.Volume")
                else:
                    rf.set(f"C{idx}", "0")
                rf.set(f"D{idx}", f"=<<Materiales_Generales>>.C{idx}")
                rf.set(f"E{idx}", f"=C{idx} * D{idx} * 1 kg")

        fila_tot = len(links) + 2
        rf.set(f"A{fila_tot}", "MASA TOTAL ENSAMBLAJE")
        rf.set(f"E{fila_tot}", f"=sum(E2:E{max(2, fila_tot - 1)})")
        rf.setAlias(f"E{fila_tot}", "masa_total_ensamblaje")
        return mg, bom, rf

    def sincronizar_modo_diseno_hijos(self):
        if self.pg is None:
            return
        try:
            val_raw = self.pg.get("modo_diseno_global")
            if val_raw is None:
                return
            modo_global = int(float(str(val_raw).strip()))
        except Exception:
            return

        docs_hijos = set()
        for lnk in self.obtener_links():
            dh = getattr(lnk.LinkedObject, "Document", None)
            if dh and dh != self.doc:
                docs_hijos.add(dh)

        for dh in docs_hijos:
            sp = dh.getObject("Parametros")
            if sp and hasattr(sp, "getAlias") and sp.getAlias("B2") == "modo_diseno":
                try:
                    cur = int(float(str(sp.get("B2")).strip()))
                except Exception:
                    cur = None
                if cur != modo_global:
                    sp.set("B2", str(modo_global))
                    dh.recompute()

    def ocultar_juntas(self):
        """Oculta el grupo de joints y cada junta individual para una vista 3D limpia."""
        objetos = []
        if self.jg is not None:
            objetos.append(self.jg)
            objetos.extend(list(getattr(self.jg, "Group", [])))
        for o in self.doc.Objects:
            if (
                o.TypeId == "Assembly::JointGroup"
                or hasattr(o, "JointType")
                or o.Name.startswith(("Joint_", "Grounded_"))
            ):
                objetos.append(o)
        for o in objetos:
            try:
                o.Visibility = False
            except Exception:
                pass
            if getattr(o, "ViewObject", None) is not None:
                try:
                    o.ViewObject.Visibility = False
                except Exception:
                    pass

    def resolver_y_guardar(self, transp_insp_map=None, sincronizar_modo_hijos=False):
        self.doc.recompute()
        res = self.asm.solve()
        print(f"Solver Assembly (0 = OK): {res}")
        self.generar_hojas_materiales_y_bom(transp_insp_map=transp_insp_map)
        if sincronizar_modo_hijos:
            self.sincronizar_modo_diseno_hijos()
        self.ocultar_juntas()
        self.doc.recompute()
        self.doc.saveAs(self.ruta_salida)
        print("Guardado ensamblaje nativo:", self.ruta_salida)
        return res

