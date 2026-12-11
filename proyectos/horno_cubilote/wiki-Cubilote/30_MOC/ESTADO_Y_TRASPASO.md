---
id: 20261210-estado-y-traspaso-cubilote
tipo: moc
temas: [cubilote, estado, traspaso, git, marimo, freecad]
estado: activo
actualizado: 2026-12-10
---

# Estado Actual y Traspaso de Contexto — Horno de Cubilote Didáctico

> [!info] Propósito de esta nota
> Documento autocontenido de estado del proyecto (`horno_cubilote`) para retomar el trabajo sin pérdida de contexto en una nueva sesión o por cualquier colaborador. Resume arquitectura, decisiones vigentes, estado exacto de Git, advertencias técnicas y pendientes priorizados.

---

## 1. Entorno, Repositorio y Estado Exacto de Git

- **Carpeta local del repositorio:** `/home/fgutierrez/Antigravity_entorno_trabajo/prueba_freecad` *(renombrada desde `Antigravity entorno trabajo` para eliminar espacios)*.
- **Repositorio remoto:** `https://github.com/fgutierrezgm/proyectos_freecad` (`git@github.com:fgutierrezgm/proyectos_freecad.git`).
- **Vault de Obsidian (wiki):** `proyectos/horno_cubilote/wiki-Cubilote/` *(renombrada localmente desde `wiki/`, cambio aún sin commitear)*.
- **Rama activa (`HEAD`):** `prueba/aro-cuadrado-diametro-ext-800` en commit `7186541`.
- **Rama base del proyecto:** `horno_cubilote` en commit `9642caa`.
- **Historial pendiente de fusionar (`horno_cubilote..HEAD`, 6 commits lineales, sin conflictos):**
  1. `bae642e` — `prueba(horno_cubilote): virola exterior Ø800 (crisol Ø590) y aro/puertas cuadradas 400x400`
  2. `3e8ab10` — `feat(horno_cubilote): conectar Marimo SSOT (Ø290/Ø454.4 + arena 15 mm) a las 11 piezas y ensamblaje`
  3. `2c636d9` — `feat(horno_cubilote): bisagras comerciales 75x75x3 mm con subensamblaje articulado e integracion movil`
  4. `3aa54f9` — `feat(horno_cubilote): 100% calculos en Marimo (83 params) y boton rapido de vista 3D del ensamblaje`
  5. `9f73375` — `fix(horno_cubilote): ocultar joints al guardar y previsualizar ensamblajes`
  6. `7186541` — `fix(marimo): usar python -m marimo en lanzadores (inmune a renombres de carpeta)`

### Cambios sin commitear actualmente en el árbol de trabajo
1. **`.gitignore`** *(recién actualizado, listo para commitear primero)*: protege `proyectos/*/wiki*/Bibliografía/`, `proyectos/*/Bandeja de entrada/`, `*.FCStd[0-9]*`, `Unnamed_*.FCStd`, `proyectos/*/calculos/__marimo__/`, `_tmp_export_*` y `.obsidian/workspace*.json`.
2. **Renombre `proyectos/horno_cubilote/wiki/` → `proyectos/horno_cubilote/wiki-Cubilote/`** + ediciones en:
   - `wiki-Cubilote/30_MOC/MOC_Horno_Cubilote.md` (logging de errores de lanzamiento con `os.tmpdir()` + tabla de estado actualizada)
   - `wiki-Cubilote/30_MOC/ESTADO_Y_TRASPASO.md` *(esta nota)*
   - `wiki-Cubilote/20_Decisiones_Diseno/pendientes-memoria-calculo-marimo.md` (nuevos ítems de variador, caños, `D_int` 1600, bisagra comercial y esfuerzos)
   - `wiki-Cubilote/20_Decisiones_Diseno/dudas-abiertas-diseno-mecanico-y-proceso.md` (ítems Capello p. 206 + verificación/catálogos/esfuerzos de bisagras y seguro)
3. **`_herramientas/fc_helpers.py` (¡CUIDADO!):** contiene mejoras indispensables para el cubilote (`Pieza._aplicar_parametros_marimo()` y `EnsamblajeNativo.ocultar_juntas()`) **mezcladas con ediciones previas sin commitear de `bomba_flujo_cardiaco`**. Separar o auditar el diff antes de commitear; **NO arrastrar** archivos modificados de `proyectos/bomba_flujo_cardiaco/`.

### Acción inmediata solicitada por el usuario (pendiente solo de terminal)
1. Verificar con `git check-ignore -v` que `proyectos/horno_cubilote/wiki-Cubilote/Bibliografía` y `proyectos/horno_cubilote/Bandeja de entrada` están ignorados.
2. Commitear `.gitignore` por separado (`git commit --only -- .gitignore`).
3. Commitear el renombre `wiki/` → `wiki-Cubilote/` + notas actualizadas, verificando con `git diff --cached --stat` que **no entre ningún `.pdf`**.
4. Revisar/commitear de forma limpia las funciones del cubilote en `_herramientas/fc_helpers.py` (dejando intactos/fuera los cambios ajenos de `bomba_flujo_cardiaco`).
5. Fusionar `prueba/aro-cuadrado-diametro-ext-800` en `horno_cubilote` (el usuario ya aprobó esta fusión).

---

## 2. Reglas de Trabajo y Principios Acordados

- **Idioma:** responder siempre en español (rioplatense/técnico claro).
- **Fuente Única de Verdad (SSOT 100 % Marimo → FreeCAD):**
  - **Todo cálculo** (dimensional, aerodinámico, trigonométrico y coordenadas de montaje) vive exclusivamente en `proyectos/horno_cubilote/calculos/01_demo_integral_cubilote.py` y se exporta a `proyectos/horno_cubilote/calculos/parametros_calculados.json` (**83 parámetros**).
  - Los scripts de FreeCAD (`piezas/generar_*.py`, `ensamblajes/generar_*.py`) **no deben hacer cálculos locales ni usar `math.*`**; solo consumen `parametros_calculados.json`.
  - La wiki (`wiki-Cubilote/`) justifica las decisiones y cita fuentes exactas (principios Zettelkasten).
- **Reproducibilidad sin IA:** cualquier colaborador con FreeCAD (`27.1.0`), Python y Marimo debe poder clonar y reproducir el modelo y los planos sin depender de herramientas de IA.
- **Visualización de ensamblajes:** los **joints deben quedar ocultos por defecto** al guardar y al previsualizar en 3D (`ocultar_juntas()`).
- **Higiene Git y seguridad:**
  - Commits chicos y temáticos usando rutas explícitas (`git add -- <rutas>` / `git commit --only -- <rutas>`).
  - **No borrar ni mover archivos sin aprobación previa** (por eso se conservó la pieza legada `piezas/Bisagra_Fondo_06.FCStd` y `generar_bisagra_fondo_06.py`).
  - **Nunca commitear PDFs pesados** (`wiki-Cubilote/Bibliografía/` y `Bandeja de entrada/`); se sincronizarán aparte en Google Drive.
- **Paletas visuales en Marimo (Familia Océano):** `oceano_oscuro`, `oceano_proyector`, `oceano_proyector_oscuro` y `oceano_impresion` (`_herramientas/mc_helpers.py` + `_herramientas/paletas/`).

---

## 3. Estado Técnico Vigente (Iteración Actual en `parametros_calculados.json`)

| Magnitud / Subsistema | Valor vigente | Observación |
|---|---|---|
| Diámetro interno libre (`d_int_crisol`) | **`290,0 mm`** | Escala didáctica compatible con variador `2 HP` |
| Refractario + junta arena + chapa virola | `64,0` + `15,0` + `3,2 mm` | Ladrillo de canto + arena dilatación + chapa LAC 1/8" |
| Diámetro exterior virola (`d_ext_virola`) | **`454,4 mm`** | `D_int + 2·(64 + 15 + 3,2)` (`d_int_virola = 448,0 mm`) |
| Crisol / Altura útil / Virola total | `280` / `1450` / `2200 mm` | Esbeltez `H/D_int = 5,0`; boca de carga a `Z = 1730 mm` (`220×220×6,35 mm`) |
| Toberas (`n_toberas`, caño) | **`4` × `2 1/2" Sch 40`** | `Ø62,7 / Ø73,0 mm`, a `45°/135°/225°/315°` |
| Soplado (`Q`, `v_tob`, `P_eje`) | `9,64 m³/min` · `13,0 m/s` · **`1,41 HP`** | Cumple `≤ 2 HP`; conducto tangencial `Ø134,5 mm` |
| Abertura inferior y puertas de fondo | **`200×200 mm`** (cuadrada) | 2 puertas rectangulares `100×200×12 mm` aprovechadas del recorte del aro |
| Bisagras de fondo (comerciales AR) | **4 × `75×75×3 mm`** (`06A..06D`) | Perno SAE 1045 `Ø8` + 4 arandelas bronce SAE 841; articulación `Revolute -180°..0°` |
| Piquera / Escoriadero / Patas | `Ø30` / `Ø45` (`Z=120`) / `4` patas `1 1/2" Sch 40` | Patas inclinadas `11,31°`, `H = 500 mm`, a `45°/135°/225°/315°` |
| Validación CAD y masa metálica | **`176,9 kg`** · `43` instancias · `0` colisiones | `VALIDACION: OK`, `0` colisiones en `0°/-45°/-90°`, `0` problemas AABB en planos IRAM |

### Archivos clave del proyecto
- **Memoria de cálculo Marimo:** `proyectos/horno_cubilote/calculos/01_demo_integral_cubilote.py` (y JSON SSOT `parametros_calculados.json`).
- **Helpers compartidos:** `_herramientas/mc_helpers.py` (Familia Océano, croquis SVG con junta de arena, QR + GitHub Pages, detección automática de `wiki-Cubilote/`, tarjeta de preview 3D), `_herramientas/fc_helpers.py` (`_aplicar_parametros_marimo()`, `ocultar_juntas()`), `_herramientas/actualizar_cad_rapido.py` (refresca piezas + ensamblaje desde botón en Marimo vía MCP Bridge o fallback CLI `freecadcmd` sin IA y guarda `calculos/compartir_html/preview_ensamblaje.png`).
- **Lanzadores locales (Linux/Windows):** `abrir_calculos.sh`, `proyectos/horno_cubilote/abrir_calculos.sh`, `proyectos/horno_cubilote/abrir_calculos.bat` (usan `python -m marimo edit`, limpian `PYTHONPATH`/`PYTHONHOME`; los 33 shebangs de `.venv_calculos/bin/*` y `pyvenv.cfg` ya fueron reparados para la nueva ruta).
- **Piezas paramétricas activas (`14` en `proyectos/horno_cubilote/piezas/`):** `01..05`, `06A_Hoja_Fija`, `06B_Hoja_Movil`, `06C_Perno`, `06D_Arandela_Bronce`, `07..11` (todas con plano TechDraw IRAM embebido). *Legado conservado sin borrar:* `Bisagra_Fondo_06.FCStd` / `generar_bisagra_fondo_06.py`.
- **Ensamblajes (`proyectos/horno_cubilote/ensamblajes/`):**
  - `Subensamblaje_Bisagra_Comercial_06.FCStd` (`generar_subensamblaje_bisagra_06.py`, `7` instancias, `Revolute -180°..0°`, joints ocultos).
  - `Ensamblaje_Horno_Cubilote.FCStd` (`generar_ensamblaje_cubilote.py`, `43` instancias, puertas de fondo abatibles con hojas `06B` arrastrando en vivo y tapa de carga con `Slider`, joints ocultos).

---

## 4. Notas Técnicas y Trampas Ya Resueltas (No Repetir)

- **Snap FreeCAD vs `.venv_calculos`:** al ejecutar `.venv_calculos/bin/python` desde dentro del proceso Snap de FreeCAD, pasar un `env` limpio sin `PYTHONPATH`/`PYTHONHOME` para evitar `ImportError: numpy source directory`.
- **Subprocess dentro de FreeCAD Snap:** no permite invocar `/snap/bin/freecad.cmd` por confinamiento (`PermissionError`); dentro de MCP ejecutar scripts con `runpy.run_path(...)`, y desde terminal externa usar `freecadcmd` normalmente.
- **`auditar_planos.py` en modo GUI:** llamar a `QtWidgets.QApplication.processEvents()` tras recomputar TechDraw HLR para evitar falsos positivos de aristas ocultas.
- **HTML GitHub Pages (`gh-pages`):** tras fusionar la rama a `horno_cubilote`, conviene republicar los HTML actualizado (`_estado.html` y `_interactivo_wasm.html`) desde Slide 6 de Marimo.

---

## 5. Lista Priorizada de Pendientes

*(Nota: se listan con viñetas en vez de casillas para no duplicar las tareas vivas en el panel Dataview de [[MOC_Horno_Cubilote]], que ya las toma desde [[pendientes-memoria-calculo-marimo]] y [[dudas-abiertas-diseno-mecanico-y-proceso]].)*

### Bloque 1 — Git inmediato (aprobado, ejecutar al iniciar nueva sesión)
- Commitear `.gitignore` (verificando `git check-ignore -v` sobre `wiki-Cubilote/Bibliografía` y `Bandeja de entrada`).
- Commitear el renombre `wiki/` → `wiki-Cubilote/` y las notas de pendientes (0 PDFs en staging).
- Separar y commitear las funciones del cubilote en `_herramientas/fc_helpers.py` sin arrastrar `bomba_flujo_cardiaco`.
- Fusionar `prueba/aro-cuadrado-diametro-ext-800` → `horno_cubilote` (y opcionalmente `git push` + republicar HTML en `gh-pages`).

### Bloque 2 — Memoria de Cálculo en Marimo ([[pendientes-memoria-calculo-marimo]])
- Permitir cambiar el **variador de velocidad** por otro de mayor potencia (no fijo en `2 HP`).
- Agregar **caños comerciales más grandes** en el catálogo de toberas.
- Ampliar el deslizador de **`D_int` hasta `1600 mm`** (rango completo Capello Tabla XIX).
- Incorporar comprobación de **Capello p. 206**: sección total de toberas ≥ **2× salida del ventilador** + parámetro de **inclinación de toberas**.
- Añadir **selector de bisagra comercial** (de catálogo) y **verificación por esfuerzos de bisagras y seguro/traba** de puertas de fondo.
- Revisar visualmente los **4 temas Familia Océano** (edición, Slides, HTML/PDF, B/N) y probar **HTML WASM** en móvil/desktop.
- Agregar selección puntual **Chicago Blower** (`D53`/`D99 SW`/`D2300B`) sobre curva `(Q, ΔP)`, módulo de **balance térmico/coque/cargas** y verificación de **pandeo de patas** + espesor de aro/puertas.
- Tildar la Sección 3 ("Puente Marimo → FreeCAD") que ya quedó operativa.

### Bloque 3 — Diseño Mecánico y CAD en FreeCAD
- Buscar y guardar **catálogos de bisagras comerciales** (servicio pesado / alta temperatura) y verificar por esfuerzos **bisagras y seguro/traba**.
- Dar **inclinación descendente a las toberas** (Capello p. 206), agregar **mirillas Pyrex** y evaluar caja de viento rectangular desmontable en `Caja_Viento_Toberas_09`.
- Modelar **`Subensamblaje_Boca_Carga`** (marco plano + compuerta con solape + agarre y sistema de polea/contrapeso).
- Diseñar **traba/puntal robusto** + cubrejunta anti-fuga de arena en `Puerta_Fondo_05`, **placas base** en `Pata_Soporte_03`, y recortes **«boca de pescado»** en `Canal_Colada_07` y `Canal_Escoriadero_08`.
- Actualizar `ESTADO_PARAMETRICO_PIEZAS.md` (14 piezas con `06A..06D`) y las `FICHA_*.md` a la iteración vigente; definir con el usuario si borrar o archivar la legada `Bisagra_Fondo_06.FCStd`.

### Bloque 4 — Cátedra, Proceso y Bibliografía ([[dudas-abiertas-diseno-mecanico-y-proceso]])
- Definir escala constructiva final (`#Consulta/Cubilote`: `Ø290/Ø454,4 mm` vs `~Ø800 mm` chacarita).
- Definir aire frío vs precalentado (y módulo dual antecrisol/forja), cuba en tramos bridados desmontables, previsión Cu/Al, ferroaleaciones y procedimiento de carga por capas.
- Continuar lectura de `Procesos de Fundición Hornos.pdf` (p. 13+), relevar Capello Cap. XIII (pp. 223–231), conseguir *Hierro, aceros y fundiciones* y *Sturla / Apraiz Barreiro*, y **sincronizar PDFs pesados a Google Drive** completando `url_drive` en `00_Fuentes/`.

### Bloque 5 — Fase 2 Auditoría de Repositorio Colaborativo (esperando confirmación del usuario)
- Crear `README.md` raíz + `CONTRIBUTING.md` y reducir `AGENTS.md` a un resumen puntero.
- Fijar dependencias en `pyproject.toml`/`requirements.txt` (marimo `0.26.0`, pint `0.25.3`, numpy `2.4.6`, matplotlib `3.11.2`, sympy `1.14.0`, segno `1.6.6`) y documentar FreeCAD `27.1.0`.
- Crear `.gitattributes` (EOL `.sh`/`.bat` + binarios `.FCStd` / evaluar `git-lfs`, hoy no instalado).
- Script CLI headless de exportación TechDraw → PDF/SVG + script de verificación de reproducibilidad sin IA.
- Limpiar rutas absolutas `/home/fgutierrez/...` en 17 notas de la wiki y sumar plantilla de «nota de decisión de parámetro» + plantilla de *issue*.

---

## Enlaces
- [[MOC_Horno_Cubilote]]
- [[pendientes-memoria-calculo-marimo]]
- [[dudas-abiertas-diseno-mecanico-y-proceso]]
- [[MC_01_Demo_Integral_Cubilote]]
