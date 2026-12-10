@echo off
REM Lanzador inteligente para Windows (doble clic, Obsidian o consola) para memorias en Marimo.
setlocal EnableDelayedExpansion

set "DIR_ACTUAL=%~dp0"
if exist "%DIR_ACTUAL%calculos\" (
    set "DIR_CALCULOS=%DIR_ACTUAL%calculos"
) else if exist "%DIR_ACTUAL%proyectos\horno_cubilote\calculos\" (
    set "DIR_CALCULOS=%DIR_ACTUAL%proyectos\horno_cubilote\calculos"
) else (
    set "DIR_CALCULOS=%DIR_ACTUAL%"
)

set "OBJETIVO=%~1"
if "%OBJETIVO%"=="" (
    if exist "%DIR_CALCULOS%\01_demo_integral_cubilote.py" (
        set "OBJETIVO=%DIR_CALCULOS%\01_demo_integral_cubilote.py"
    ) else (
        set "OBJETIVO=%DIR_CALCULOS%"
    )
)

REM Buscar .venv_calculos existente en carpeta actual o en raiz del repositorio (usa python -m marimo, inmune a renombres)
for %%C in ("%DIR_ACTUAL%.venv_calculos" "%DIR_ACTUAL%..\.venv_calculos" "%DIR_ACTUAL%..\..\.venv_calculos") do (
    if exist "%%~fC\Scripts\python.exe" (
        echo [Marimo] Usando entorno virtual: %%~fC
        "%%~fC\Scripts\python.exe" -m marimo edit "%OBJETIVO%"
        goto :eof
    )
)

where uv >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo [Marimo] Usando gestor rapido 'uv'...
    uv run --with marimo --with pint --with matplotlib --with numpy --with sympy --with segno --with pyyaml marimo edit "%OBJETIVO%"
    goto :eof
)

set "VENV_DIR=%DIR_ACTUAL%.venv_calculos"
echo [Marimo] Primera ejecucion: creando entorno local en %VENV_DIR%...
py -3 -m venv "%VENV_DIR%" 2>nul || python -m venv "%VENV_DIR%"
"%VENV_DIR%\Scripts\pip.exe" install --upgrade pip
if exist "%DIR_CALCULOS%\requirements.txt" (
    "%VENV_DIR%\Scripts\pip.exe" install -r "%DIR_CALCULOS%\requirements.txt"
) else (
    "%VENV_DIR%\Scripts\pip.exe" install marimo pint matplotlib numpy sympy segno pyyaml
)

echo [Marimo] Abriendo memoria en %OBJETIVO%...
"%VENV_DIR%\Scripts\marimo.exe" edit "%OBJETIVO%"
