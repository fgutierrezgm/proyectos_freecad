# FICHA DE DISEÑO - Caja de Viento Toroidal y Corona de Toberas — Pieza 09
Proyecto: `horno_cubilote` | Estado: borrador (incorporación fiel al prototipo original)

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body010 (Caños toberas)`, `Sketch023`, `Pad006`, `PolarPattern002`, `Torus`, `Connect`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_cuerpo_cubilote_01.md` (interfaz `LCS_Corona_Toberas` en `Z = 910 mm`, `Ø970` ext., 20 toberas `Ø20 mm`).
- `proyectos/horno_cubilote/wiki/00_Fuentes/fuente-tecnologia-fundicion-capello.md` (Capello, Cap. XII y Tabla XIX).

## 2. Función y contexto
Colector anular de aire (caja de viento toroidal) vinculado mediante 20 caños radiales de tobera a la corona de inyección de `Cuerpo_Cubilote_01`. Distribuye el caudal de aire proveniente del ventilador centrífugo de manera uniforme alrededor del perímetro de la zona de fusión.

## 3. Datos generales
- **Material:** Acero Estructural F-24 / SAE 1010 (caños y chapa de calderería liviana, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Conformado/soldadura de colector + corte y soldadura de caños de tobera (Modo 2 = CNC/Planos).
- **Cantidad:** 1 conjunto soldado.
- **Tolerancias generales:** ISO 2768-cK (calderería / conductos de aire).
- **Acabado:** Chapa negra con soldaduras estancas al aire y pintura alta temperatura.

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `d_ext_virola` | Diámetro exterior de la virola (asiento toberas) | `970 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!G3` (`R = 485 mm`) |
| `l_tobera` | Longitud libre de cada caño de tobera | `200 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B34` (`R = 485 → 685 mm`) |
| `d_toberas` | Diámetro interior de cada tobera | `20 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B38` |
| `e_toberas` | Espesor de pared del caño de tobera | `1 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B35` (`Ø_ext = 22 mm`) |
| `c_toberas` | Cantidad de toberas en corona circular | `20` | `calculado` | Alta | Prototipo `Tabla dimensiones!G8` |
| `rel_areas` | Relación área transversal caja viento / suma toberas | `1,0` | `usuario` | Alta | Prototipo `Tabla dimensiones!B39` → `R2 = 44,72 mm` (`Ø89,4 mm`) |
| `e_caja_viento` | Espesor de pared de la caja de viento | `3 mm` | `supuesto` | Media | **VER DEFECTO #1:** en el prototipo el toroide era macizo (`224 kg`) |
| `r1_toroide` (calc.) | Radio mayor del toroide | `723,72 mm` | `calculado` | Alta | Prototipo `G11`: `d_ext_virola/2 + l_tobera + r2_toroide - 6` |
| `r2_toroide` (calc.) | Radio transversal exterior del toroide | `44,72 mm` | `calculado` | Alta | Prototipo `G10`: `sqrt(rel_areas * c_toberas * d_toberas² / 4)` |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO CAD CRÍTICO CORREGIDO — TOROIDE MACIZO EN PROTOTIPO]:** En `ensamblaje3/Horno Cubilote.FCStd`, `Torus` era un sólido macizo (`28570 cm³` = `224 kg` de acero sólido, sin cavidad de aire) y tenía `Radius2 = 44.72` hardcodeado sin vincular a `r2_toroide`. En `Caja_Viento_Toberas_09.FCStd` se modeló **hueco** (`e_caja_viento = 3 mm`, masa `~31 kg`) y 100% paramétrico con cavidad continua hacia las 20 toberas.
2. **[DEFECTO DE FABRICABILIDAD — CAJA TOROIDAL vs ANULAR RECTANGULAR]:** Curvar un caño de `Ø89,4 mm` en un anillo de `Ø1447 mm` y soldar 20 caños radiales de `1 mm` de espesor es muy difícil y costoso en taller. En cubilotes didácticos y comerciales (Capello, Cap. XII; Bayona), la caja de viento es un **cajón anular de sección rectangular** en chapa de `2–3,2 mm` soldado directamente alrededor de la virola (sin caños de `200 mm`), más compacto, rígido y fácil de fabricar.
3. **[DEFECTO DE INGENIERÍA — SIN BOCA DE ENTRADA DE AIRE NI MIRILLAS]:** Falta la brida tangencial de acople al conducto del ventilador centrífugo (Chicago Blower) y faltan mirillas con tapa abatible/mica alineadas con las toberas para inspeccionar el fuego y desobstruir escoria.
4. **[DEFECTO DE PROCESO — `20 × Ø20 mm` Y `e_toberas = 1 mm`]:** Además de ser solo `1,25 %` del área de crisol (Capello: `20–25 %`), caños de `1 mm` de pared se queman rápidamente cerca de la zona de fusión y son difíciles de soldar sin perforar (usar caño IRAM 2502 Sch 40, pared `≥3,2 mm`).
5. **[DEFECTO DE DESALINEACIÓN EN PROTOTIPO]:** En el prototipo el toroide estaba en `Z = 900 mm` y los caños centrados en `Z = 910 mm` (`10 mm` de excentricidad). Aquí quedaron coaxiales en `Z = 0` local (`LCS_Centro_Toberas` → `Z = 910 mm` global).

## 6. Supuestos y dudas (priorizadas)
1. **Geometría definitiva de la caja de viento:** ¿Reemplazar el toroide + 20 caños por una caja de viento anular rectangular soldada directo a la virola con `4–6` toberas amplias y mirillas (criterio Capello/Bayona)?
2. **Entrada de aire:** Confirmar posición angular y diámetro de brida para el conducto del ventilador Chicago Blower (ver memoria Marimo).
3. **Válvula reguladora (mariposa / registro):** Prever alojamiento en el conducto de entrada para regular el caudal de aire junto con el variador de `2 HP`.

## 7. Detalles pendientes de modelar / tareas pendientes
- [x] Agregar boca tangencial de entrada de aire (`L = 460 mm`) con brida desmontable (`Brida_Entrada_Aire_14`, **soldada perimetralmente**, filete `z = 4 mm` IRAM 4536, `8× M8`, despeje `+33,3 mm` al toroide; símbolo IRAM 4536 en `Plano_09_Caja_Viento_Toberas` y `FICHA_brida_entrada_aire_14.md`).
- [ ] Incorporar mirillas de inspección/limpieza (vidrio Pyrex) enfrentadas a las toberas y tapa de limpieza inferior de la caja de viento.
- [ ] Evaluar migración del toroide a caja de viento anular rectangular (~`265 cm²`, avalada con Ravalle) e inclinación 3D de toberas (`angulo_toberas = 5°↓`).

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Toroide curvo + 20 caños `e=1 mm` muy costosos y frágiles | Caja de viento anular rectangular en chapa `3,2 mm` soldada a la virola con `4–6` toberas Sch 40 | Alto (costo y proceso) | Medio | propuesta |
| 2 | Sin entrada de aire ni mirillas de inspección | Agregar boca tangencial bridada para ventilador + mirillas con mica/tapa frente a cada tobera | Alto (operación) | Medio | propuesta |
| 3 | Sobresale hasta `R = 832 mm` interfiriendo visual/operativamente con colada y escoria | Caja anular pegada a la virola (`R_ext ≈ R_virola + 120 mm`) despeja totalmente el entorno | Alto (ergonomía) | Bajo | propuesta |
