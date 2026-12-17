# FICHA DE DISEÑO - Cuerpo del Cubilote (Virola Principal) — Pieza 01
Proyecto: `horno_cubilote` | Rama: `prueba/aro-cuadrado-diametro-ext-800` (virola exterior `Ø800 mm`)

> **Rama de prueba `prueba/aro-cuadrado-diametro-ext-800`:** Se redefinió `d_ext_virola = 800 mm` como diámetro **exterior** del cilindro metálico disponible en chacarita (Bayona), con `e_chapa = 10 mm` radial real (`Ø_int virola = 780 mm`), `e_arena = 20 mm` de holgura de dilatación térmica y `e_recubrimiento = 75 mm` de refractario → **diámetro interno libre de crisol resultante `Ø590 mm`** (`2734 cm²`, `-45,6 %` respecto a `Ø800 mm`). Masa resultante de la virola: **`472,7 kg`** (12 cotas IRAM validadas).

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body`, `Cut`, `Cut001`, `Cut002`, `Cut003`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/wiki/00_Fuentes/fuente-tecnologia-fundicion-capello.md` (Capello, Cap. XII y Tabla XIX).
- `proyectos/horno_cubilote/wiki/00_Fuentes/fuente-youtube-bayona-cubilote.md` (Bayona, criterio constructivo didáctico).

## 2. Función y contexto
Virola metálica cilíndrica exterior del horno de cubilote. Contiene el revestimiento refractario interior, soporta estructuralmente la campana/chimenea superior, aloja las aberturas funcionales (boca de carga, boca de colada, escoriadero y corona de toberas) y descarga el peso total sobre el aro de fondo y las 4 patas inclinadas.
En el prototipo original (`Cut003`) la campana superior (`Body008`) estaba fusionada directamente a la virola; en la arquitectura modular se separa la campana como **Pieza 02 (`Campana_Chimenea_02`)** acoplada en `LCS_Brida_Superior` (`Z = l_cubilote`) sin alterar la geometría resultante del conjunto.

## 3. Datos generales
- **Material:** Acero Estructural F-24 (IRAM-IAS U 500-42 / SAE 1010, chapa laminada en caliente, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Rolado de chapa + soldadura longitudinal + corte por plasma/oxicorte de aberturas (Modo 2 = CNC/Planos).
- **Cantidad:** 1 unidad.
- **Tolerancias generales:** ISO 2768-cK (calderería / chapa rolada).
- **Acabado:** Chapa negra decapada con pintura alta temperatura exterior (mín. 400 °C).

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `l_cubilote` | Altura total de la virola (desde solera Z=0) | `2500 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B3` |
| `d_interno` | Diámetro interno libre (con refractario) | `800 mm` | `usuario` | Alta | Prototipo `B4` (requiere revisión por soplador 2 HP) |
| `e_recubrimiento` | Espesor radial de ladrillo refractario | `75 mm` | `usuario` | Alta | Prototipo `B6` (`=150/2`) |
| `e_acero` | Parámetro "Espesor acero" del prototipo | `20 mm` | `usuario` | Alta | **VER DEFECTO #1:** en el prototipo produce pared radial de `10 mm` (`Ø970 - Ø950`) |
| `d_ext_virola` (calc.) | Diámetro exterior de la virola | `970 mm` | `calculado` | Alta | `d_interno + 2*e_recubrimiento + e_acero` (fiel al prototipo `G3`) |
| `d_int_virola` (calc.) | Diámetro interior de la virola metálica | `950 mm` | `calculado` | Alta | `d_ext_virola - e_acero` (fiel a `Sketch` `Constraints[2]`) |
| `a_boca_carga` | Cota Z inferior de la boca de carga | `1600 mm` | `usuario` | Alta | Prototipo `B15` (`=2000-400`), ubicada en `+Y` |
| `l_boca_carga` | Lado de la boca de carga cuadrada | `400 mm` | `usuario` | Alta | Prototipo `B16`, `X ∈ [-200, 200]`, `Z ∈ [1600, 2000]` |
| `d_colada` | Diámetro de la boca de colada | `40 mm` | `usuario` | Alta | Prototipo `B19`, ubicada en `-Y` |
| `l_canal_colada` | Largo del canal de colada (define `a_colada`) | `150 mm` | `usuario` | Alta | Prototipo `B20` |
| `angulo_colada` | Inclinación del canal de colada | `10 °` | `usuario` | Alta | Prototipo `B21`; `a_colada = sin(10°)*150 = 26,05 mm` (borde inferior) |
| `a_escoriadero` | Cota Z inferior del escoriadero | `750 mm` | `usuario` | Alta | Prototipo `B24` (`=a_toberas - 150`), ubicado en `+X` |
| `d_escoriadero` | Diámetro de la abertura del escoriadero | `100 mm` | `usuario` | Alta | Prototipo `B25` (`Z ∈ [750, 850]`) |
| `a_toberas` | Cota Z inferior de las toberas | `900 mm` | `usuario` | Alta | Prototipo `B36` (`Z ∈ [900, 920]`, eje en `Z = 910 mm`) |
| `d_toberas` | Diámetro interior de cada tobera | `20 mm` | `usuario` | Alta | Prototipo `B38` |
| `c_toberas` | Cantidad de toberas en corona circular | `20` | `calculado` | Alta | Prototipo `G8` (`round(π*970/150) = 20`), paso angular `18°` desde `-Y` |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO CRÍTICO — FÓRMULA DE ESPESOR DE CHAPA]:** En `Tabla dimensiones` (`G3`) se escribió `d_externo = d_interno + 2*e_recubrimiento + e_acero` (`970 mm`) y en `Sketch` se acotó el diámetro interior de la chapa como `d_externo - e_acero` (`950 mm`). Esto hace que el espesor radial real de la pared sea `e_acero / 2 = 10 mm` en lugar de `20 mm`. Se mantuvo fiel al sólido actual (`Ø970 / Ø950`, espesor real `10 mm`) y se documenta como tarea pendiente aclarar si el diseño definitivo es chapa `6 mm` / `8 mm` / `10 mm` (Bayona sugiere `10–12 mm` para cubilotes medianos y `4–6 mm` para didácticos chicos).
2. **[DEFECTO DE INGENIERÍA — SECCIÓN TOTAL DE TOBERAS]:** `20 × Ø20 mm` suman apenas `62,8 cm²` (`1,25 %` del área de crisol de `Ø800 mm = 5027 cm²`), frente al `20–25 %` recomendado por Capello (Tabla XIX). Además, `20` toberas tan pequeñas complican la fabricación y aumentan pérdidas de carga; en cubilotes didácticos se usan `4` a `6` toberas de mayor diámetro.
3. **[DEFECTO DE INGENIERÍA — DIÁMETRO INTERNO vs SOPLADOR]:** Con `d_interno = 800 mm` el cubilote produciría ~`4 t/h` y exigiría un ventilador de ~`12–15 CV`, incompatible con el variador disponible de `2 HP` (que limita el diseño didáctico a `Ø250–350 mm` según la memoria Marimo).
4. **[DEFECTO DE INGENIERÍA — ESCORIADERO SOBREDIMENSIONADO]:** `d_escoriadero = 100 mm` resulta excesivo frente a `d_colada = 40 mm` y debilita innecesariamente la virola a `150 mm` debajo de las toberas.
5. **[DEFECTO DE INGENIERÍA — SIN HOLGURA DE DILATACIÓN REFRACTARIA]:** El diámetro interior de virola (`950 mm`) coincide exactamente con `d_interno + 2*e_recubrimiento` sin dejar el intersticio de `~15–20 mm` de arena seca recomendado por Capello para absorber la dilatación térmica del ladrillo.
6. **[DEFECTO CAD RESUELTO EN ESTA PARAMETRIZACIÓN]:** En `ensamblaje3/Horno Cubilote.FCStd` existían dependencias cruzadas fuera de ámbito (`out of scope links`) y el corte booleano encadenado incluía la campana. En `Cuerpo_Cubilote_01.FCStd` el sólido es 100% paramétrico CSG sin ciclos DAG, con 7 conectores `LCS_*` para ensamblaje limpio.

## 6. Supuestos y dudas (priorizadas)
1. **Escala definitiva del cubilote didáctico:** ¿Se adoptará el dimensionamiento de la memoria Marimo (`Ø250–350 mm` compatible con variador `2 HP`) en la fase de rediseño posterior?
2. **Espesor comercial de chapa LAC F-24:** Confirmar si se corregirá la fórmula para usar `2 * e_chapa` con chapa comercial de `6,35 mm (1/4")` o `8 mm` / `10 mm`.
3. **Ubicación angular de las toberas:** En el prototipo las 20 toberas arrancan en `-Y` (`0°`), por lo que una tobera cae exactamente sobre la vertical de la boca de colada (`-Y`) y otra sobre el escoriadero (`+X`). Conviene rotar la corona medio paso (`9°`) para evitar toberas directamente sobre colada/escoriadero.
4. **Bridas de unión:** El prototipo no tiene brida superior para abulonar la campana ni anillo de refuerzo en la boca de carga.

## 7. Detalles pendientes de modelar / tareas pendientes
- [x] Corregir fórmula `d_ext_virola = d_int_virola + 2 * e_chapa` (100 % SSOT Marimo: `Ø454,4 / Ø448,0 mm`, `e = 3,20 mm`, `l_cubilote = 2250 mm`).
- [x] Incorporar brida superior desmontable (`Brida_Virola_12`, **soldada perimetralmente** en `Z = l_cubilote`, filete continuo `z = 5 mm` IRAM 4536 + sello enrasado, `12× M10`) para vincular `Campana_Chimenea_02` (símbolo IRAM 4536 en `Plano_01_Cuerpo_Cubilote` + cordón 3D en ensamblaje; ver `FICHA_brida_virola_12.md`).
- [ ] Agregar refuerzo perimetral (marco de planchuela) en la boca de carga `220×220 mm`.
- [x] Vincular parámetros finales a `proyectos/horno_cubilote/calculos/parametros_calculados.json` (100 % SSOT Marimo → FreeCAD).

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Error `e_acero` en fórmula de diámetro exterior (pared `10 mm` en vez de `20 mm`) | Reemplazar por `e_chapa` radial (`d_ext = d_int + 2*e_chapa`) y chapa comercial IRAM LAC F-24 (`6,35` u `8 mm`) | Alto (masa y costo) | Bajo | propuesta |
| 2 | Corona de 20 toberas Ø20 mm (1,25% área crisol) y alineadas con colada/escoria | Rediseñar a 4–6 toberas según Capello (20–25% área) y desfasar medio paso angular (`180°/N`) | Alto (proceso metalúrgico) | Bajo | propuesta |
| 3 | Campana soldada de una pieza dificulta mantenimiento del refractario | Agregar brida superior abulonada con bulonería M10/M12 paso grueso | Medio (mantenimiento) | Medio | propuesta |
| 4 | Dilatación térmica del refractario puede fisurar o ovalizar la virola | Agregar parámetro `e_arena_dilatacion = 15..20 mm` entre ladrillo y chapa | Alto (vida útil) | Bajo | propuesta |
