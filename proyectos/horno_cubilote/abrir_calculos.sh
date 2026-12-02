#!/usr/bin/env bash
# Lanzador inteligente multiplataforma (Linux / macOS) para memorias en Marimo.
# Funciona tanto desde la raíz de proyectos_freecad como desde la carpeta de un proyecto individual.
set -euo pipefail

DIR_ACTUAL="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -d "${DIR_ACTUAL}/calculos" ]]; then
    DIR_CALCULOS="${DIR_ACTUAL}/calculos"
    DIR_RAIZ="${DIR_ACTUAL}"
elif [[ -d "${DIR_ACTUAL}/proyectos/horno_cubilote/calculos" ]]; then
    PROY="${PROYECTO:-horno_cubilote}"
    DIR_CALCULOS="${DIR_ACTUAL}/proyectos/${PROY}/calculos"
    DIR_RAIZ="${DIR_ACTUAL}"
else
    DIR_CALCULOS="${DIR_ACTUAL}"
    DIR_RAIZ="${DIR_ACTUAL}"
fi

OBJETIVO="${1:-${DIR_CALCULOS}}"

if command -v uv >/dev/null 2>&1; then
    echo "[Marimo] Usando gestor rápido 'uv' (PEP 723 aislado)..."
    exec uv run --with marimo --with pint --with matplotlib --with numpy --with sympy --with segno marimo edit "${OBJETIVO}"
fi

VENV_DIR="${DIR_RAIZ}/.venv_calculos"
if [[ ! -x "${VENV_DIR}/bin/marimo" ]]; then
    echo "[Marimo] Primera ejecución sin 'uv': preparando entorno local en ${VENV_DIR}..."
    python3 -m venv "${VENV_DIR}"
    "${VENV_DIR}/bin/pip" install --upgrade pip
    if [[ -f "${DIR_CALCULOS}/requirements.txt" ]]; then
        "${VENV_DIR}/bin/pip" install -r "${DIR_CALCULOS}/requirements.txt"
    else
        "${VENV_DIR}/bin/pip" install marimo pint matplotlib numpy sympy
    fi
fi

echo "[Marimo] Abriendo memorias en ${OBJETIVO}..."
exec "${VENV_DIR}/bin/marimo" edit "${OBJETIVO}"
