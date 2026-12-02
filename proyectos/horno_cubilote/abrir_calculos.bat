@echo off
REM Lanzador inteligente para Windows (doble clic o consola) para memorias en Marimo.
setlocal

set "DIR_ACTUAL=%~dp0"
if exist "%DIR_ACTUAL%calculos\" (
    set "DIR_CALCULOS=%DIR_ACTUAL%calculos"
    set "DIR_RAIZ=%DIR_ACTUAL%"
) else if exist "%DIR_ACTUAL%proyectos\horno_cubilote\calculos\" (
    set "DIR_CALCULOS=%DIR_ACTUAL%proyectos\horno_cubilote\calculos"
    set "DIR_RAIZ=%DIR_ACTUAL%"
) else (
    set "DIR_CALCULOS=%DIR_ACTUAL%"
    set "DIR_RAIZ=%DIR_ACTUAL%"
)

set "OBJETIVO=%~1"
if "%OBJETIVO%"=="" set "OBJETIVO=%DIR_CALCULOS%"

where uv >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo [Marimo] Usando gestor rapido 'uv'...
    uv run --with marimo --with pint --with matplotlib --with numpy --with sympy --with segno marimo edit "%OBJETIVO%"
    goto :eof
)

set "VENV_DIR=%DIR_RAIZ%.venv_calculos"
if not exist "%VENV_DIR%\Scripts\marimo.exe" (
    echo [Marimo] Primera ejecucion: creando entorno local en %VENV_DIR%...
    py -3 -m venv "%VENV_DIR%" 2>nul || python -m venv "%VENV_DIR%"
    "%VENV_DIR%\Scripts\pip.exe" install --upgrade pip
    if exist "%DIR_CALCULOS%\requirements.txt" (
        "%VENV_DIR%\Scripts\pip.exe" install -r "%DIR_CALCULOS%\requirements.txt"
    ) else (
        "%VENV_DIR%\Scripts\pip.exe" install marimo pint matplotlib numpy sympy
    )
)

echo [Marimo] Abriendo memorias en %OBJETIVO%...
"%VENV_DIR%\Scripts\marimo.exe" edit "%OBJETIVO%"
