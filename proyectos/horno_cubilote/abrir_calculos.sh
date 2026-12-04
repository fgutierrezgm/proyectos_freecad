#!/usr/bin/env bash
# Lanzador inteligente multiplataforma (Linux / macOS) para memorias en Marimo.
# Funciona tanto desde la raíz de proyectos_freecad como desde la carpeta de un proyecto individual.
set -euo pipefail

DIR_ACTUAL="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -d "${DIR_ACTUAL}/calculos" ]]; then
    DIR_CALCULOS="${DIR_ACTUAL}/calculos"
elif [[ -d "${DIR_ACTUAL}/proyectos/horno_cubilote/calculos" ]]; then
    PROY="${PROYECTO:-horno_cubilote}"
    DIR_CALCULOS="${DIR_ACTUAL}/proyectos/${PROY}/calculos"
else
    DIR_CALCULOS="${DIR_ACTUAL}"
fi

# Si no se pasó argumento y hay exactamente una memoria numerada, abrirla directo
if [[ $# -ge 1 ]]; then
    OBJETIVO="$1"
else
    shopt -s nullglob
    MEMORIAS=("${DIR_CALCULOS}"/[0-9]*.py)
    shopt -u nullglob
    if [[ ${#MEMORIAS[@]} -eq 1 ]]; then
        OBJETIVO="${MEMORIAS[0]}"
    else
        OBJETIVO="${DIR_CALCULOS}"
    fi
fi

# Buscar .venv_calculos existente en el proyecto o en la raíz del repositorio (2 niveles arriba)
VENV_DIR=""
for CAND in "${DIR_ACTUAL}/.venv_calculos" "${DIR_ACTUAL}/../.venv_calculos" "${DIR_ACTUAL}/../../.venv_calculos"; do
    if [[ -x "${CAND}/bin/marimo" ]]; then
        VENV_DIR="$(cd "${CAND}" && pwd)"
        break
    fi
done

if [[ -n "${VENV_DIR}" ]]; then
    echo "[Marimo] Usando entorno virtual: ${VENV_DIR}"
    exec "${VENV_DIR}/bin/marimo" edit "${OBJETIVO}"
fi

if command -v uv >/dev/null 2>&1; then
    echo "[Marimo] Usando gestor rápido 'uv' (PEP 723 aislado)..."
    exec uv run --with marimo --with pint --with matplotlib --with numpy --with sympy --with segno --with pyyaml marimo edit "${OBJETIVO}"
fi

VENV_DIR="${DIR_ACTUAL}/.venv_calculos"
echo "[Marimo] Primera ejecución: preparando entorno local en ${VENV_DIR}..."
python3 -m venv "${VENV_DIR}"
"${VENV_DIR}/bin/pip" install --upgrade pip
if [[ -f "${DIR_CALCULOS}/requirements.txt" ]]; then
    "${VENV_DIR}/bin/pip" install -r "${DIR_CALCULOS}/requirements.txt"
else
    "${VENV_DIR}/bin/pip" install marimo pint matplotlib numpy sympy segno pyyaml
fi

echo "[Marimo] Abriendo memoria en ${OBJETIVO}..."
exec "${VENV_DIR}/bin/marimo" edit "${OBJETIVO}"
