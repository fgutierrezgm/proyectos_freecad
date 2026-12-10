#!/usr/bin/env bash
# Regenera y valida las 11 piezas paramétricas (SSOT Marimo) + ensamblaje en horno_cubilote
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
    "proyectos/horno_cubilote/piezas/generar_bisagra_06a_hoja_fija.py"
    "proyectos/horno_cubilote/piezas/generar_bisagra_06b_hoja_movil.py"
    "proyectos/horno_cubilote/piezas/generar_bisagra_06c_perno.py"
    "proyectos/horno_cubilote/piezas/generar_bisagra_06d_arandela_bronce.py"
    "proyectos/horno_cubilote/piezas/generar_canal_colada_07.py"
    "proyectos/horno_cubilote/piezas/generar_canal_escoriadero_08.py"
    "proyectos/horno_cubilote/piezas/generar_caja_viento_toberas_09.py"
    "proyectos/horno_cubilote/piezas/generar_tapa_boca_carga_10.py"
    "proyectos/horno_cubilote/piezas/generar_guia_puerta_carga_11.py"
)

ENSAMBLAJE="proyectos/horno_cubilote/ensamblajes/Ensamblaje_Horno_Cubilote.FCStd"

echo "=== 1/4 Verificando sincronización Marimo -> FreeCAD ==="
python3 _herramientas/sincronizar_calculos.py --proyecto horno_cubilote

echo "=== 2/4 Regenerando 11 piezas paramétricas con planos IRAM ==="
for s in "${SCRIPTS_PIEZAS[@]}"; do
    echo "-> ${s}"
    FORZAR=1 "${FC_CMD}" "${s}"
done

echo "=== 3/4 Regenerando subensamblaje bisagra comercial + ensamblaje principal ==="
FORZAR=1 "${FC_CMD}" "proyectos/horno_cubilote/ensamblajes/generar_subensamblaje_bisagra_06.py"
FORZAR=1 "${FC_CMD}" "proyectos/horno_cubilote/ensamblajes/generar_ensamblaje_cubilote.py"

echo "=== 4/4 Validando sólidos, planos IRAM e interfaces ==="
for f in proyectos/horno_cubilote/piezas/*.FCStd "${ENSAMBLAJE}"; do
    FCSTD="${f}" "${FC_CMD}" "_herramientas/validar_fcstd.py"
done
PROYECTO=horno_cubilote "${FC_CMD}" "_herramientas/auditar_planos.py" --solo-embebidos
FCSTD="${ENSAMBLAJE}" "${FC_CMD}" "_herramientas/verificar_interfaces.py"
PROYECTO=horno_cubilote "${FC_CMD}" "_herramientas/auditar_parametricidad.py"
