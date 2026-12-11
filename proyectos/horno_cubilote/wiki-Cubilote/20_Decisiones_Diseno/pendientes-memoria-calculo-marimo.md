---
id: 20261204-pendientes-memoria-calculo-marimo
tipo: decision
temas: [marimo, memoria-calculo, familia-oceano, pendientes]
estado: abierta
fuentes:
  - referencia: "Memoria de cálculo 01_demo_integral_cubilote.py"
    archivo: "proyectos/horno_cubilote/calculos/01_demo_integral_cubilote.py"
  - referencia: "Kit mc_helpers.py (Familia Océano)"
    archivo: "_herramientas/mc_helpers.py"
---

# Pendientes — Memoria de Cálculo en Marimo (`horno_cubilote`)

Lista de verificación y mejoras pendientes sobre la memoria de cálculo reactiva (`calculos/01_demo_integral_cubilote.py`) y su ecosistema de exportación/sincronización.

## 1. Interfaz, Temas y Exportación (Familia Océano)
- [ ] **Revisar comportamiento con cada esquema de color** (`oceano_oscuro`, `oceano_proyector`, `oceano_proyector_oscuro`, `oceano_impresion`):
  - Verificar contraste de textos, callouts, tablas, ecuaciones KaTeX, bloques de código y gráficos Matplotlib (series B/N con marcadores) en modo edición, modo Slides (`Ctrl + .`) y exportación HTML/PDF.
  - Confirmar que los popovers, dropdowns y botones (`run_button`) se vean nítidos en los temas claros (`oceano_proyector`, `oceano_impresion`).
- [ ] Probar en navegador móvil/desktop la versión **HTML Interactiva (WASM)** tras la corrección de dependencias Pyodide y verificar tiempos de carga y fidelidad visual.
- [x] Añadir posibilidad de cambiar el variador por otro de mayor potencia *(implementado en Slide 1 y tabla editable final: catálogo `1–150 HP` + valor personalizado y presión estática `ΔP` configurable)*.
- [x] Agrega medidas de caños comerciales más grandes para las toberas *(catálogo Sch 40 ampliado de `3/4"` hasta `16"`, refractarios hasta `300 mm` y chapas hasta `1/2"` en `_herramientas/mc_helpers.py`)*.
- [x] El deslizador del diámetro interno que abarque hasta 1600mm de diámetro interno (Como en tabla [[fuente-tecnologia-fundicion-capello#Tabla XIX — Dimensiones, producciones, cargas de coque y cantidad de aire en los cubilotes (p. 206 libro / p. 205 PDF)]]) *(rango `160–1600 mm` en Slides 1 y 4, gráfico adaptable y columna dinámica Capello Tabla XIX en Slide 5B)*.
- [x] Incorporar comprobación **Capello p. 206** (`A_tob,real ≥ 2× A_salida_ventilador` con Ø máx. admisible de boca expelente + parámetro de inclinación descendente de toberas `angulo_toberas` en semáforos y croquis SVG).
- [x] Hacer editable cada parámetro del **resumen final** (Slide 6) con su cuadro de texto correspondiente (90 parámetros SSOT agrupados, sincronización bidireccional con sliders maestros, overrides en cascada y botón para restaurar valores calculados).
## 2. Ingeniería y Cálculos del Cubilote
- [ ] Definir la **escala constructiva definitiva** (`Ø230–300 mm` didáctico compatible con variador `2 HP` vs `Ø800 mm` prototipo/Bayona) con la cátedra `#Consulta/Cubilote`.
- [ ] Incorporar selección explícita de modelo **Chicago Blower** (`D53` / `D99 SW` / `D2300B`) verificando punto de operación `(Q_aire, dP_soplado)` sobre la curva del catálogo.
- [ ] Agregar módulo de **balance térmico, consumo de coque y cálculo de cargas** (Capello Cap. XII y XVII + contraste con tesis EPN 2009 / UNAM 1992).
- [ ] Agregar verificación estructural de **patas de soporte** (pandeo en caño `2"` Sch 40) y espesores comerciales de **tapa/aro de fondo**.
- [ ] Añadir selector de **bisagra comercial** en Marimo (desde catálogo: largo, ancho de ala, espesor, diámetro de perno y material) vinculado al subensamblaje de FreeCAD.
- [ ] Incorporar **verificación por esfuerzos de las bisagras y del seguro/traba** de las puertas de fondo (corte y aplastamiento en perno, flexión/tracción en alas, fijación y carga sobre el seguro con cama de arena + crisol + impacto de cierre/apertura).

## 3. Puente Marimo → FreeCAD (Sincronización en 2 Pasos)
- [x] Ejecutar `sincronizar_calculos.py` (Paso 1) y validar que los alias de `parametros_calculados.json` coincidan con las hojas `Parametros` de las 14 piezas activas en `piezas/` *(operativo mediante `Pieza._aplicar_parametros_marimo()` y `parametros_calculados.json` como SSOT 100 % Marimo)*.
- [x] Conectar actualización rápida 1-clic desde Slide 6 de Marimo (`_herramientas/actualizar_cad_rapido.py`) regenerando piezas y ensamblaje completo con `VALIDACION: OK` y joints ocultos *(quedarán nuevas regeneraciones solo cuando la cátedra cambie la escala definitiva)*.

## Enlaces
- [[MOC_Horno_Cubilote]]
- [[MC_01_Demo_Integral_Cubilote]]
- [[comparativa-cubilotes-didacticos-construidos]]
- [[dudas-abiertas-diseno-mecanico-y-proceso]]
