#!/usr/bin/env python3
"""empaquetar_proyecto.py — Prepara un proyecto para ser 100% autocontenido.

Copia dentro de `proyectos/<proyecto>/_herramientas/` y `_plantillas/` las utilidades
transversales del repositorio y actualiza los lanzadores, de modo que cualquier persona
pueda descargar únicamente la carpeta del proyecto y seguir trabajando sin dependencias externas.

Uso:
  PROYECTO=horno_cubilote python3 _herramientas/empaquetar_proyecto.py
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

ARCHIVOS_HERRAMIENTAS = [
    "fc_helpers.py",
    "mc_helpers.py",
    "tema_oceano_oscuro.css",
    "planos_iram.py",
    "validar_fcstd.py",
    "verificar_interfaces.py",
    "auditar_planos.py",
    "auditar_parametricidad.py",
    "sincronizar_calculos.py",
]


def empaquetar(nombre_proyecto: str) -> None:
    raiz = Path(__file__).resolve().parent.parent
    dir_proy = raiz / "proyectos" / nombre_proyecto
    if not dir_proy.is_dir():
        sys.exit(f"Error: no existe {dir_proy}")

    dest_herr = dir_proy / "_herramientas"
    dest_plant = dir_proy / "_plantillas"
    dest_herr.mkdir(parents=True, exist_ok=True)
    dest_plant.mkdir(parents=True, exist_ok=True)

    copiados = 0
    for nombre in ARCHIVOS_HERRAMIENTAS:
        orig = raiz / "_herramientas" / nombre
        if orig.exists():
            shutil.copy2(orig, dest_herr / nombre)
            copiados += 1

    orig_plant = raiz / "_plantillas"
    if orig_plant.is_dir():
        for item in orig_plant.iterdir():
            if item.is_file():
                shutil.copy2(item, dest_plant / item.name)

    for lanzador in ("abrir_calculos.sh", "abrir_calculos.bat"):
        orig_l = raiz / lanzador
        if orig_l.exists():
            dest_l = dir_proy / lanzador
            shutil.copy2(orig_l, dest_l)
            if lanzador.endswith(".sh"):
                dest_l.chmod(0o755)

    print(
        f"EMPAQUETADO AUTOCONTENIDO OK: '{nombre_proyecto}' "
        f"({copiados} herramientas + plantillas + lanzadores sincronizados en {dir_proy})"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Empaqueta herramientas transversales dentro de un proyecto.")
    parser.add_argument("--proyecto", default=os.environ.get("PROYECTO"), help="Nombre del proyecto")
    args = parser.parse_args()
    if not args.proyecto:
        sys.exit("Uso: PROYECTO=<nombre> python3 _herramientas/empaquetar_proyecto.py")
    empaquetar(args.proyecto)


if __name__ == "__main__":
    main()
