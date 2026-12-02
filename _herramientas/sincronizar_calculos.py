#!/usr/bin/env python3
"""sincronizar_calculos.py — Sincronización en DOS PASOS entre Marimo y FreeCAD.

Uso:
  # Paso 1 (por defecto, solo muestra la tabla de diferencias sin tocar nada):
  PROYECTO=horno_cubilote python3 _herramientas/sincronizar_calculos.py

  # Paso 2 (aplica los valores calculados a generar_<pieza>.py + columna G FUENTE):
  PROYECTO=horno_cubilote python3 _herramientas/sincronizar_calculos.py --aplicar

  # Paso 2 + regenerar automáticamente los .FCStd afectados:
  PROYECTO=horno_cubilote python3 _herramientas/sincronizar_calculos.py --aplicar --regenerar-3d
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PATRON_DIMS_FILA = re.compile(
    r'(\(\s*"(?P<alias>[^"]+)"\s*,\s*"(?P<desc>[^"]*)"\s*,\s*")(?P<nom>[^"]+)("\s*,\s*"(?P<tipo>[^"]+)"\s*,\s*(?P<mecha>None|"[^"]*")\s*,\s*")(?P<origen>[^"]+)("(?:\s*,\s*"(?P<fuente>[^"]*)")?\s*\))'
)


def _extraer_num(s: str) -> float | None:
    m = re.search(r"[-+]?\d*\.?\d+", str(s))
    return float(m.group(0)) if m else None


def _resolver_dir_proyecto(proyecto_arg: str | None) -> Path:
    raiz = Path(__file__).resolve().parent.parent
    # Soporte modo autocontenido (cuando _herramientas vive dentro de proyectos/<proyecto>/_herramientas)
    if (raiz / "calculos").is_dir() and (raiz / "piezas").is_dir():
        return raiz
    proy = proyecto_arg or os.environ.get("PROYECTO")
    if not proy:
        sys.exit("Error: indicá PROYECTO=<nombre> o pasá --proyecto <nombre>.")
    ruta = raiz / "proyectos" / proy
    if not ruta.is_dir():
        sys.exit(f"Error: no existe el directorio de proyecto {ruta}")
    return ruta


def analizar_y_sincronizar(
    dir_proyecto: Path,
    aplicar: bool = False,
    forzar_usuario: bool = False,
    regenerar_3d: bool = False,
) -> int:
    ruta_json = dir_proyecto / "calculos" / "parametros_calculados.json"
    if not ruta_json.exists():
        print(f"No se encontró {ruta_json}. Exportá primero desde Marimo.")
        return 1

    datos = json.loads(ruta_json.read_text(encoding="utf-8"))
    params_calc: dict[str, dict] = datos.get("parametros", {})
    if not params_calc:
        print("El archivo parametros_calculados.json no contiene parámetros registrados.")
        return 0

    dir_piezas = dir_proyecto / "piezas"
    scripts = sorted(dir_piezas.glob("generar_*.py")) if dir_piezas.is_dir() else []

    diferencias = []
    scripts_modificados: list[Path] = []

    for script in scripts:
        texto_orig = script.read_text(encoding="utf-8")
        hubo_cambio_script = False

        def reemplazar_fila(m: re.Match) -> str:
            nonlocal hubo_cambio_script
            alias = m.group("alias")
            if alias not in params_calc:
                return m.group(0)

            info_c = params_calc[alias]
            nom_actual = m.group("nom")
            origen_actual = m.group("origen")
            fuente_actual = m.group("fuente") or ""

            nom_nuevo = str(info_c.get("nominal_freecad", nom_actual))
            fuente_nueva = str(info_c.get("fuente_columna_g", "")).replace('"', "'")

            v_act = _extraer_num(nom_actual)
            v_nvo = _extraer_num(nom_nuevo)
            cambia_num = (v_act is not None and v_nvo is not None and abs(v_nvo - v_act) > 1e-4) or (
                nom_actual.strip() != nom_nuevo.strip()
            )
            cambia_fuente = bool(fuente_nueva and fuente_nueva != fuente_actual)
            protegido_usuario = origen_actual == "usuario" and not forzar_usuario

            delta = (v_nvo - v_act) if (v_act is not None and v_nvo is not None) else None
            diferencias.append(
                {
                    "script": script.name,
                    "alias": alias,
                    "cad_actual": nom_actual,
                    "origen_actual": origen_actual,
                    "nuevo_marimo": nom_nuevo,
                    "delta": delta,
                    "fuente": fuente_nueva,
                    "cambia": cambia_num or cambia_fuente,
                    "protegido": protegido_usuario,
                }
            )

            if not aplicar or protegido_usuario or not (cambia_num or cambia_fuente):
                return m.group(0)

            hubo_cambio_script = True
            sufijo_fuente = f', "{fuente_nueva}")' if fuente_nueva else ")"
            return f'{m.group(1)}{nom_nuevo}{m.group(4)}calculado"{sufijo_fuente}'

        texto_nuevo = PATRON_DIMS_FILA.sub(reemplazar_fila, texto_orig)
        if aplicar and hubo_cambio_script and texto_nuevo != texto_orig:
            script.write_text(texto_nuevo, encoding="utf-8")
            scripts_modificados.append(script)

    print(f"\n=== SINCRONIZACIÓN MARIMO -> FREECAD ({dir_proyecto.name}) ===")
    if not diferencias:
        print("Aún no hay scripts generar_*.py en piezas/ que consuman los alias exportados:")
        for alias, p in params_calc.items():
            print(f"  - {alias:<18} = {p.get('nominal_freecad'):<12}  [{p.get('fuente_columna_g', '')}]")
        return 0

    encabezado = f"{'ALIAS':<18} | {'PIEZA':<28} | {'CAD ACTUAL':<12} | {'MARIMO':<12} | {'DELTA':<9} | {'ESTADO'}"
    print(encabezado)
    print("-" * len(encabezado))
    pendientes = 0
    for d in diferencias:
        delta_s = f"{d['delta']:+.2f}" if d["delta"] is not None else "—"
        if d["protegido"] and d["cambia"]:
            est = "PROTEGIDO (origen=usuario)"
        elif d["cambia"] and aplicar:
            est = "APLICADO -> calculado"
        elif d["cambia"]:
            est = "PENDIENTE DE CONFIRMAR"
            pendientes += 1
        else:
            est = "OK (sin cambios)"
        print(
            f"{d['alias']:<18} | {d['script']:<28} | {d['cad_actual']:<12} | "
            f"{d['nuevo_marimo']:<12} | {delta_s:<9} | {est}"
        )

    if not aplicar:
        if pendientes > 0:
            print(
                f"\n[PASO 1 COMPLETADO] Hay {pendientes} cambio(s) listos. "
                "Revisá la tabla y confirmá con --aplicar (y opcionalmente --regenerar-3d)."
            )
        else:
            print("\nSINCRONIZACION_CALCULOS: OK (0 diferencias pendientes)")
    else:
        print(f"\n[PASO 2 COMPLETADO] Scripts actualizados: {len(scripts_modificados)}")
        if regenerar_3d and scripts_modificados:
            fc_cmd = shutil.which("freecadcmd") or "/snap/bin/freecad.cmd"
            for sc in scripts_modificados:
                print(f"  -> Regenerando 3D: {sc.name} ...")
                subprocess.run([fc_cmd, str(sc)], check=True)

    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Sincronizador en 2 pasos Marimo -> FreeCAD.")
    parser.add_argument("--proyecto", help="Nombre de la carpeta dentro de proyectos/")
    parser.add_argument("--aplicar", action="store_true", help="Paso 2: aplica los cambios confirmados en generar_*.py")
    parser.add_argument("--forzar-usuario", action="store_true", help="Sobrescribe también cotas marcadas como 'usuario'")
    parser.add_argument("--regenerar-3d", action="store_true", help="Ejecuta freecadcmd sobre los scripts actualizados")
    args = parser.parse_args()

    dir_proy = _resolver_dir_proyecto(args.proyecto)
    sys.exit(
        analizar_y_sincronizar(
            dir_proy,
            aplicar=args.aplicar,
            forzar_usuario=args.forzar_usuario,
            regenerar_3d=args.regenerar_3d,
        )
    )


if __name__ == "__main__":
    main()
