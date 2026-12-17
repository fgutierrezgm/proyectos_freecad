---
id: 20261202-requisitos-prof-bayona
tipo: decision-diseno
temas: [cubilote, requisitos, bayona, ravalle, tp-experimental]
estado: requisito
fuentes:
  - referencia: "TP Experimental Oficial — Laboratorio de Tecnología de los Materiales (16/04/2025, Prof. A. R. Ravalle / JTP J. Bayona) ([[fuente-tp-integrador-horno-cubilote]])"
    archivo: "proyectos/horno_cubilote/wiki-Cubilote/00_Fuentes/fuente-tp-integrador-horno-cubilote.md"
    pagina: "pp. 1–2 (documento completo)"
  - referencia: "Apunte de cátedra Horno de cubilote.md ([[fuente-apunte-horno-de-cubilote]])"
    archivo: "/home/fgutierrez/obsidian/F/Ms1/Horno de cubilote.md"
    pagina: "líneas 3, 5–12"
  - referencia: "Memoria de cálculo MC_01_Demo_Integral_Cubilote"
    archivo: "proyectos/horno_cubilote/wiki-Cubilote/25_Memorias_Calculo/MC_01_Demo_Integral_Cubilote.md"
    pagina: "verificaciones Marimo"
---

# Requisitos de Cátedra (Prof. Ravalle y JTP Bayona) — Horno de Cubilote Didáctico

Registro unificado de **todos los criterios y entregables exigidos por la cátedra** (*Laboratorio de Tecnología de los Materiales*, Ing. Mecánica, FCAI-UNCUYO — Prof. **Antonio Roque Ravalle** y JTP **Jorge Bayona**), consolidando:
1. La **consigna escrita oficial del TP Experimental** (`16/04/2025`, [[fuente-tp-integrador-horno-cubilote]]).
2. Las **indicaciones particulares del Prof. Bayona** anotadas en `Horno de cubilote.md` (líneas 3 y 5–12; [[fuente-apunte-horno-de-cubilote]]).

---

## 1. Parámetros que Debe Cumplir el Horno (Verificados en Marimo)

| Parámetro / Criterio | Requisito Cátedra (TP Oficial / Bayona) | Fuente exacta | Estado en iteración actual (`Ø290/Ø454,4 mm`) | Nota vinculada |
|---|---|---|---|---|
| **Diámetro interno ($D_{\text{int}}$)** | **`0,5 a 1,0 m` (`500–1000 mm`)** | TP Oficial §4.2 (p. 1) | ⚠️ `290 mm` *(escala compacta para cumplir variador `2 HP`)* | [[comparativa-cubilotes-didacticos-construidos]] |
| **Altura del horno (modelo educativo)** | **`2 a 3 m` (`2000–3000 mm`)** | TP Oficial §4.2 (p. 1) | ✅ Virola `2200 mm` (`2,20 m`); total c/patas y campana `3,05 m` | [[esbeltez-altura-util-cubilote]] |
| **Espesor revestimiento refractario** | **`10 a 15 cm` (`100–150 mm`)** en ladrillos refractarios (de cuña silicosos + mortero) | TP Oficial §4.1–4.2 (pp. 1–2) + Apunte l. 5, 7 | ⚠️ `64 mm` (+ `15 mm` arena) *(ladrillo de canto; subir a `100–150 mm` si crece `D_int`)* | [[ladrillos-refractarios-cuna-silicosos]] |
| **Estructura externa (virola)** | **Acero resistente** para soportar peso y calor *(apunte verbal Bayona: `±800 mm` y pared `10–12 mm`)* | TP Oficial §4.1 (p. 1) + Apunte l. 6 | ✅ Chapa acero LAC `3,20 mm` (`1/8"`; catálogo hasta `12,7 mm` en Marimo) | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| **Combustible** | **Coque, carbón o gas** | TP Oficial §4.1 (p. 1) + Apunte l. 11 | ✅ Coque metalúrgico (+ leña de encendido) | [[especificacion-coque-metalurgico]] |
| **Componentes principales obligatorios** | **Toberas**, **puerta de carga superior**, **salida de metal fundido (piquera)** y **salida de escoria (escoriadero)** | TP Oficial §4.3 (p. 2) | ✅ Todos modelados en CAD (`01`, `07`, `08`, `09`, `10`, `11`) | [[partes-funcionales-cubilote]] |
| **Ventanas de observación (diseño didáctico)** | **Mirillas/ventanas de observación** para que los estudiantes vean el proceso (**vidrio Pyrex**, insumos de calderas) | TP Oficial §4.5 (p. 2) + Apunte l. 11 | 🟡 Pendiente incorporar en CAD (`Caja_Viento_Toberas_09`) | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| **Arquitectura desmontable (diseño didáctico)** | **Horno pequeño en secciones desmontables** para facilitar mantenimiento y estudio de componentes | TP Oficial §2 y §4.5 (pp. 1–2) | 🟢 Parcial avanzado: **bridas abulonadas soldadas** incorporadas en Virola↔Campana (`12`, ×2, `12× M10`), Chimenea (`13`, `8× M8`) y Entrada Aire (`14`, `8× M8`); resta definir con cátedra si dividir además la cuba en 2 tramos | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| **Soplado y variador** | **Ventilador radial** (Chicago Blower) + **variador de velocidad (`2 HP` disponible)** | Apunte l. 8–9 | ✅ `1,41 HP ≤ 2,0 HP` en `Ø290 mm` *(variador configurable `1–150 HP` en Marimo)* | [[fuente-catalogo-chicago-blower]] |

> [!WARNING] Tensión de ingeniería a resolver con la cátedra (`#Consulta/Cubilote`)
> La consigna escrita del TP establece **`D_int = 500–1000 mm`** y **`revestimiento = 100–150 mm`**, pero el apunte del Prof. Bayona fija un **variador disponible de `2 HP`**. Según [[fuente-tecnologia-fundicion-capello]] (Tabla XIX), ya un cubilote de `D_int = 500 mm` exige `~20 m³/min` y `≥ 5 CV` (con `D_int = 800 mm` exige `~15 CV`). En cambio, la iteración didáctica vigente (`D_int = 290 mm`, `D_ext = 454,4 mm`, altura virola `2,20 m`) sí cumple con el variador de `2 HP` (`1,41 HP`) y se alinea con los cubilotes universitarios probados en caliente (EPN `Ø230 mm`, UNAM `Ø254 mm`). Los 4 semáforos de verificación de estos lineamientos ya están integrados en `calculos/01_demo_integral_cubilote.py`.

---

## 2. Equipamiento, Instrumentación e Insumos Solicitados

| Categoría | Especificación literal / anotada | Fuente | Estado y observaciones | Nota vinculada |
|---|---|---|---|---|
| **Soplador** | **Ventilador radial (determinar)** — Chicago Blower Argentina S.A. | Apunte l. 8 | Catálogos `D53` / `D99 SW` / `D2300B` descargados; falta selección puntual | [[fuente-catalogo-chicago-blower]], [[proveedores-y-presupuesto]] |
| **Accionamiento** | **Variador de velocidad (`2 HP`)** | Apunte l. 9 | Verificado en Marimo (configurable si se adquiere otro mayor) | [[proveedores-y-presupuesto]] |
| **Instrumentación** | **Analizador de gases (`CO2, CO y NOX`)** | Apunte l. 10 | Medición de gases de salida en prácticas de laboratorio | [[composicion-gases-salida-cubilote]], [[transcripcion-abril-pag-118-gases-salida]] |
| **Seguridad laboratorio** | **Sistema de ventilación** contra acumulación de gases + **EPP** para prácticas | TP Oficial §4.4 (p. 2) | Pendiente especificar extracción/ventilación y protocolo de EPP | Ver tareas abajo |
| **Insumos de operación** | **Fundente**, **coque**, **leña**, **fundición gris**, **silicio** (ferroaleaciones), **mortero refractario**, **vidrio Pyrex** | Apunte l. 5, 7, 11 | Relevar proveedores y dosificación por colada | [[carga-por-capas-y-fundente]], [[oxidacion-silicio-manganeso-ferroaleaciones]] |

---

## 3. Requisito de Costos, Rentabilidad Didáctica y Formato Presupuestario

Combinando el **TP Oficial (§2 y §4.6)** y `Horno de cubilote.md` (l. 12):
- **Rubros obligatorios de costo:** materiales + **mano de obra** + **costos indirectos** de construcción + **costo estimado de mantenimiento**.
- **Enfoque de evaluación:** justificar que, aunque no tenga rentabilidad económica comercial, presenta **alta rentabilidad desde una perspectiva didáctica**.
- **Tres expresiones monetarias/físicas obligatorias:** **Pesos argentinos (`ARS`)**, **Dólares estadounidenses (`USD`)** y **equivalencia en litros de diésel (`litros de diesel`)** (ver [[proveedores-y-presupuesto]]).

---

## 4. Tareas Pendientes del TP Experimental (Ravalle & Bayona)

### Escala, diseño didáctico y CAD
- [ ] Confirmar con Prof. Ravalle y JTP Bayona la **escala constructiva definitiva**: mantener `D_int ≈ 290 mm` compatible con el variador de `2 HP` (y tesis EPN/UNAM) o subir al rango orientativo del TP (`D_int = 500–1000 mm`, revestimiento `100–150 mm`) adquiriendo un variador/soplador de mayor potencia `#Consulta/Cubilote`.
- [ ] Diseñar el horno en **secciones desmontables** (cuba modular en tramos bridados/abulonados) para facilitar el mantenimiento y el estudio didáctico de sus componentes *(TP §2 y §4.5)*.
- [ ] Incorporar **ventanas/mirillas de observación** (vidrio Pyrex de calderas) en el diseño CAD (`Caja_Viento_Toberas_09`) para que los estudiantes observen la combustión y toberas *(TP §4.5)*.
- [ ] Justificar formalmente la **elección del combustible** (coque metalúrgico frente a carbón o gas admitidos en el TP §4.1) en el informe técnico.
- [ ] Elaborar y exportar el **legajo completo de planos IRAM** exigido por el TP: planos de **conjunto**, **subconjuntos** (bisagra comercial, boca de carga, tramos desmontables, caja de viento) y **detalles** de fabricación y ensamblaje *(TP §2)*.

### Seguridad en laboratorio (TP §4.4)
- [ ] Diseñar y especificar el **sistema de ventilación / extracción de gases** del espacio de práctica para evitar acumulación de `CO`, `CO₂`, `NOₓ` y humos *(TP §4.4)*.
- [ ] Redactar el **listado y protocolo obligatorio de Equipos de Protección Personal (EPP)** para docentes y estudiantes durante encendido, operación, colada y vaciado *(indumentaria aluminizada/cuero, careta facial, guantes ignífugos, calzado de seguridad, protección visual — TP §4.4)*.

### Costos y rentabilidad didáctica (TP §2 y §4.6)
- [ ] Determinar el **presupuesto desglosado completo**: costos de **materiales**, **mano de obra** y **costos indirectos** de construcción expresados en **ARS, USD y litros de diésel** (`[[proveedores-y-presupuesto]]` — *TP §2 y §4.6*).
- [ ] Estimar los **costos de mantenimiento y operación por colada** (reparación refractaria, coque, fundente, leña, chatarra, silicio) y redactar la **evaluación de rentabilidad didáctica** frente a la rentabilidad económica *(TP §2)*.

### Funcionamiento, mantenimiento, informe y fabricación (TP §1, §2, §4.7, §5 y §6)
- [ ] Redactar el **manual de funcionamiento y operación paso a paso** del cubilote didáctico (preparación de solera, secado, encendido con leña, carga por capas, régimen de soplado, escoriado, sangría y vaciado — *TP §4.7*).
- [ ] Redactar el **plan de mantenimiento preventivo y correctivo** (desmontaje de secciones, inspección y reparación de refractario con 24 h de reposo, limpieza de toberas, verificación de bisagras y traba — *TP §4.7*).
- [ ] Compilar el **apartado «5. Cálculos y resultados»** del informe final del TP integrando la memoria Marimo, verificaciones y conclusiones técnicas *(TP §5)*.
- [ ] Compilar el **apartado «6. Bibliografía»** del informe final describiendo partes constitutivas, funcionamiento y parámetros característicos de cubilotes didácticos a partir de las fuentes relevadas *(Capello, Hilly & Chaussin, Abril, EPN 2009, UNAM 1992, Chicago Blower — TP §6)*.
- [ ] Completar la **información general / carátula del informe** (integrantes del grupo y fecha actualizada de entrega — *TP §1*).
- [ ] Planificar y ejecutar la **fabricación y montaje del horno** tras la aprobación de planos y presupuesto *(TP §2)*.

---

## 5. Vínculos

- Fuente oficial del TP: [[fuente-tp-integrador-horno-cubilote]]
- Fuente apunte de cátedra: [[fuente-apunte-horno-de-cubilote]]
- Gestión y costos: [[proveedores-y-presupuesto]], [[dudas-abiertas-diseno-mecanico-y-proceso]]
- Memoria de cálculo: [[MC_01_Demo_Integral_Cubilote]]
- Índice principal: [[MOC_Horno_Cubilote]]
