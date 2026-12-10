#!/usr/bin/env bash
# Regenera y valida las 7 piezas modificadas + el ensamblaje en la rama prueba/aro-cuadrado-diametro-ext-800
set -euo pipefail

DIR_SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "${DIR_SCRIPT}/../.." && pwd)"
cd "${RAIZ}"

FC_CMD="${FREECAD_CMD:-/snap/bin/freecad.cmd}"
if ! command -v "${FC_CMD}" >/dev/null 2>&1; then
    FC_CMD="$(command -v freecadcmd || command -v freecad.cmd || echo /snap/bin/freecad.cmd)"
fi

SCRIPTS_PIEZAS=(
    "proyectos/horno_cubilote/piezas/generar_cuerpo_cubilote_01.py"
    "proyectos/horno_cubilote/piezas/generar_campana_chimenea_02.py"
    "proyectos/horno_cubilote/piezas/generar_pata_soporte_03.py"
    "proyectos/horno_cubilote/piezas/generar_aro_fondo_04.py"
    "proyectos/horno_cubilote/piezas/generar_puerta_fondo_05.py"
    "proyectos/horno_cubilote/piezas/generar_caja_viento_toberas_09.py"
    "proyectos/horno_cubilote/piezas/generar_tapa_boca_carga_10.py"
)

PIEZAS_FCSTD=(
    "proyectos/horno_cubilote/piezas/Cuerpo_Cubilote_01.FCStd"
    "proyectos/horno_cubilote/piezas/Campana_Chimenea_02.FCStd"
    "proyectos/horno_cubilote/piezas/Pata_Soporte_03.FCStd"
    "proyectos/horno_cubilote/piezas/Aro_Fondo_04.FCStd"
    "proyectos/horno_cubilote/piezas/Puerta_Fondo_05.FCStd"
    "proyectos/horno_cubilote/piezas/Caja_Viento_Toberas_09.FCStd"
    "proyectos/horno_cubilote/piezas/Tapa_Boca_Carga_10.FCStd"
)

ENSAMBLAJE="proyectos/horno_cubilote/ensamblajes/Ensamblaje_Horno_Cubilote.FCStd"

echo "=== 1/4 Regenerando 7 piezas paramétricas con planos IRAM ==="
for s in "${SCRIPTS_PIEZAS[@]}"; do
    echo "-> ${s}"
    FORZAR=1 "${FC_CMD}" "${s}"
done

echo "=== 2/4 Regenerando ensamblaje nativo ==="
FORZAR=1 "${FC_CMD}" "proyectos/horno_cubilote/ensamblajes/generar_ensamblaje_cubilote.py"

echo "=== 3/4 Validando sólidos, planos IRAM e interfaces ==="
for f in "${PIEZAS_FCSTD[@]}" "${ENSAMBLAJE}"; do
    echo "-> validar_fcstd: ${f}"
    FCSTD="${f}" "${FC_CMD}" "_herramientas/validar_fcstd.py"
done

echo "-> auditar_planos (embebidos)"
PROYECTO=horno_cubilote "${FC_CMD}" "_herramientas/auditar_planos.py" --solo-embebidos

echo "-> verificar_interfaces"
FCSTD="${ENSAMBLAJE}" "${FC_CMD}" "_herramientas/verificar_interfaces.py"

echo "-> auditar_parametricidad"
PROYECTO=horno_cubilote "${FC_CMD}" "_herramientas/auditar_parametricidad.py"

echo "=== 4/4 Listo. Para abrir en FreeCAD GUI: ==="
echo "/snap/bin/freecad \"${RAIZ}/${ENSAMBLAJE}\" \"${RAIZ}/proyectos/horno_cubilote/piezas/Aro_Fondo_04.FCStd\" \"${RAIZ}/proyectos/horno_cubilote/piezas/Puerta_Fondo_05.FCStd\""
