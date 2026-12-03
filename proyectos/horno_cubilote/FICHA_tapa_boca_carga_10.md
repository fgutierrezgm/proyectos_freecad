# FICHA DE DISEÑO - Tapa de Boca de Carga (Compuerta + Agarre) — Pieza 10
Proyecto: `horno_cubilote` | Estado: borrador (incorporación fiel al prototipo original)

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Slice_child1 (Tapa boca de carga)`, `Body011 (Agarre puerta)`, `Sketch024..030`, `AdditiveLoft003`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_cuerpo_cubilote_01.md` (interfaz `LCS_Boca_Carga` en `+Y`, `400 × 400 mm`, `Ø970 / Ø950`).

## 2. Función y contexto
Compuerta metálica curva deslizante verticalmente (guillotina) que cierra la boca de carga (`400 × 400 mm`) de `Cuerpo_Cubilote_01` para contener radiación térmica, chispas y llamas durante la operación del horno, guiada lateralmente por `Guia_Puerta_Carga_11`. Incorpora el pomo/agarre de accionamiento (`Agarre puerta`).

## 3. Datos generales
- **Material:** Acero Estructural F-24 (chapa rolada `e = 10 mm` + pomo torneado SAE 1010, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte y rolado de chapa `e = 10 mm` (o aprovechamiento del recorte de la boca de carga de `Cuerpo_Cubilote_01`) + torneado y soldadura de pomo (Modo 2 = CNC/Planos).
- **Cantidad:** 1 unidad.
- **Tolerancias generales:** ISO 2768-cK (calderería).
- **Acabado:** Chapa negra con pintura alta temperatura exterior.

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `d_ext_virola` | Diámetro exterior de curvatura de la tapa | `970 mm` | `usuario` | Alta | Prototipo `Slice_child1` (`R_ext = 485 mm`) |
| `e_tapa` | Espesor radial de la chapa de tapa | `10 mm` | `usuario` | Alta | Prototipo `Slice_child1` (`R_int = 475 mm`, `vol = 1650,3 cm³`) |
| `l_boca_carga` | Ancho proyectado (X) y altura (Z) de la tapa | `400 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B16` (`400 × 400 mm`) |
| `l_agarre` | Longitud radial total del pomo de agarre | `55 mm` | `usuario` | Alta | Prototipo `Sketch024..028` (`0 → 55 mm`) |
| `d_agarre_ext` | Diámetro de base y cabeza del pomo | `50 mm` | `usuario` | Alta | Prototipo `Sketch024/026/027/028` (`Ø50 mm`) |
| `d_agarre_cint` | Diámetro de cintura del pomo | `30 mm` | `usuario` | Alta | Prototipo `Sketch025` (`Ø30 mm` a `35 mm`) |
| `x_agarre` | Desplazamiento X del pomo respecto al centro | `-140 mm` | `usuario` | Media | Prototipo `Body011` (`Pos X ≈ -154 mm` en pared inclinada) |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO DE MONTAJE — CERO SOLAPE Y CERO HOLGURA]:** En el prototipo, `Tapa boca de carga` es el recorte exacto (`Slice_child1`) del mismo cilindro que la virola (`R = 475..485 mm`, `400 × 400 mm`), por lo que no puede deslizar verticalmente por delante de la virola sin chocar ni sellar. Para trabajar como guillotina con `Guia_Puerta_Carga_11`, la tapa debe ser **exterior a la virola** (`R_int_tapa = R_ext_virola + 2..3 mm`) y tener solape lateral de `25–30 mm` en cada lado para encajar en las guías.
2. **[DEFECTO ERGONÓMICO Y TÉRMICO — POMO DESCENTRADO Y SIN AISLACIÓN]:** Levantar `13,5 kg` de chapa caliente desde un pomo macizo de acero ubicado en un extremo (`x_agarre = -140 mm`) provoca acuñamiento (efecto cajón) en las guías laterales y riesgo de quemadura. Conviene centrar la manija (estribo en U con agarre largo/aislado) o agregar contrapeso con polea superior.
3. **[DEFECTO DE PESO]:** `e_tapa = 10 mm` (`13,5 kg`) es excesivo para una compuerta de carga; en chapa `4,75 mm (3/16")` o `3,2 mm` con marco perimetral rígido pesa la mitad.
4. **[DEFECTO CAD RESUELTO]:** En `ensamblaje3`, `Slice_child1` dependía de una operación `Part::Slice` frágil y `Body011` tenía una orientación arbitraria (`Yaw=-165.5, Pitch=19.4, Roll=177.4`). Aquí todo se reconstruyó en CSG 100% paramétrico.

## 6. Supuestos y dudas (priorizadas)
1. **Tipo de apertura:** ¿Mantener guillotina vertical (con contrapeso o manija centrada) o pasar a puerta abisagrada lateralmente (más simple y libre de acuñamiento)?
2. **Compuerta plana vs curva:** En el rediseño con marco soldado en la boca de carga, una compuerta **plana** deslizante o abisagrada sobre marco plano es muchísimo más fácil de fabricar y sella mejor que una chapa curva rolada.

## 7. Detalles pendientes de modelar / tareas pendientes
- [ ] Agregar solape lateral y desplazamiento radial exterior (`+e_tapa + holgura`) cuando se integre con el marco de boca de carga.
- [ ] Reemplazar pomo descentrado por manija centrada tipo estribo o sistema de contrapeso.

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Tapa curva embutida sin solape ni holgura no desliza en las guías | Soldar marco plano en la boca de carga y usar compuerta plana `e=4,75 mm` con solape `25 mm` | Alto (fabricabilidad y sellado) | Medio | propuesta |
| 2 | Pomo descentrado traba la guillotina y quema al operador | Centrar manija tipo estribo (o pasar a puerta abisagrada lateral con cerrojo) | Alto (ergonomía y seguridad) | Bajo | propuesta |
| 3 | Masa `13,5 kg` difícil de accionar a `1,6 m` de altura | Reducir espesor a `4,75 mm` (`~6,5 kg`) o agregar polea y contrapeso | Medio (ergonomía) | Medio | propuesta |
