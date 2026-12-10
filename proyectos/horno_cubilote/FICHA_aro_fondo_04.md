# FICHA DE DISEÑO - Aro de Fondo (Anillo de Solera con Abertura Cuadrada) — Pieza 04
Proyecto: `horno_cubilote` | Rama: `prueba/aro-cuadrado-diametro-ext-800`

> **Rama de prueba `prueba/aro-cuadrado-diametro-ext-800`:** `d_ext_aro = 800 mm` (coincidente con `Ø_ext` de la virola, montado **debajo** de `Cuerpo_Cubilote_01` en `Z = -20..0 mm` de modo que soporta chapa + arena + ladrillos + las 4 patas en `Ø750 mm`) y **abertura interior cuadrada `lado_abertura = 400 × 400 mm`** (diagonal `565,7 mm < 590 mm`, asegurando 100 % de apoyo del refractario en las 4 esquinas y aprovechamiento directo del recorte central para fabricar las 2 puertas de fondo). Masa resultante: **`53,8 kg`**.

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body012 (Aro fondo)`, `Sketch029`, `Pad009`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_cuerpo_cubilote_01.md` (base de virola `Ø970/Ø950` en `Z = 0`) y `FICHA_pata_soporte_03.md` (apoyo patas en `Ø920`, `Ø50`).

## 2. Función y contexto
Anillo plano inferior ubicado en `Z = 0..20 mm` dentro de la base de la virola (`Ø950 mm`). Sirve de soporte inferior para la columna de ladrillos refractarios (`e_recubrimiento = 75 mm`), enmarca la abertura inferior de descarga (`Ø800 mm`) donde cierran las dos medias puertas abatibles (`Puerta_Fondo_05`) y vincula la parte baja del horno con las 4 patas de soporte (`Pata_Soporte_03`).

## 3. Datos generales
- **Material:** Acero Estructural F-24 (IRAM-IAS U 500-42 / chapa gruesa LAC, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte por plasma / oxicorte CNC de corona circular + soldadura a la virola (Modo 2 = CNC/Planos).
- **Cantidad:** 1 unidad.
- **Tolerancias generales:** ISO 2768-cK (calderería).
- **Acabado:** Chapa negra decapada; aristas interiores desbarbadas.

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `d_interno` | Diámetro interior libre (paso descarga fondo) | `800 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B4` y `Sketch029` |
| `e_recubrimiento` | Ancho radial de la corona (apoyo refractario) | `75 mm` | `usuario` | Alta | Prototipo `B6` → `Ø_ext = d_interno + 2*e_recubrimiento = 950 mm` |
| `e_tapa_fondo` | Espesor axial del aro | `20 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B41` (`Z = 0..20 mm`) |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO ESTRUCTURAL — SIN ALA EXTERIOR DE APOYO]:** El diámetro exterior del aro (`Ø950 mm`) coincide con el diámetro *interior* de la virola (`Ø950 / Ø970`). En consecuencia, la virola solo puede soldarse a tope/esquina por fuera y las 4 patas (`Ø50 mm` en circunferencia `Ø920 mm`, cubriendo `R = 435..485 mm`) sobresalen `10 mm` radialmente por fuera del aro (`R = 475 mm`). En cubilotes reales (Capello, Cap. XII) la placa de fondo sobresale `25–40 mm` por fuera de la virola para soportar virola, patas y bisagras.
2. **[DEFECTO DE AJUSTE — HOLGURA CERO CON PUERTAS DE FONDO]:** `Puerta_Fondo_05` tiene `R = 400 mm` (`Ø800`) en el mismo plano `Z = 0..20 mm`, con `0 mm` de holgura radial. En servicio real (dilatación térmica, arena de solera y salpicaduras) las puertas se trabarían. Conviene que las puertas apoyen **por debajo** de la placa de fondo con solape radial de `20–30 mm`.
3. **[DEFECTO DE FABRICABILIDAD — ESPESOR Y DESPERDICIO DE CHAPA]:** Cortar un aro de `Ø950` en chapa de `20 mm` pesa `32,4 kg` útiles y genera un disco central sobrante de `Ø800 × 20 mm` (`78,9 kg`), que podría aprovecharse precisamente para cortar las dos medias puertas de fondo (¡ahorro importante de material!).
4. **[DEFECTO DE DETALLE — SIN FIJACIONES DE BISAGRAS NI TRABA]:** Faltan los alojamientos/orejas o perforaciones en la cara inferior del aro para abulonar/soldar las bisagras (`Bisagra_Fondo_06`) y el seguro de cierre de las puertas.

## 6. Supuestos y dudas (priorizadas)
1. **Placa de fondo sobresaliente:** ¿Extender `d_ext_aro` por fuera de la virola (`d_ext_virola + 40..60 mm`) en la fase de rediseño para que virola, patas y bisagras apoyen de lleno?
2. **Cierre de puertas por debajo vs embutidas:** ¿Pasar las puertas abatibles debajo del aro con solape radial (criterio Capello) para eliminar el riesgo de trabado?
3. **Aprovechamiento del recorte central:** Confirmar si las medias puertas se cortarán del disco central remanente de la misma chapa.

## 7. Detalles pendientes de modelar / tareas pendientes
- [ ] Agregar ala exterior de apoyo para virola, patas y bisagras en la etapa de rediseño.
- [ ] Definir anclajes inferiores para `Bisagra_Fondo_06` y puntal/traba de cierre de fondo.
- [ ] Revisar espesor `e_tapa_fondo` (`10–12 mm` suficiente para cubilote didáctico escalado).

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Virola y patas sobresalen `10 mm` fuera del aro (`Ø950` vs `Ø970`) | Extender diámetro exterior a `d_ext_virola + 50 mm` (anillo de asiento integral) | Alto (estructural y soldadura) | Bajo | propuesta |
| 2 | Puertas embutidas con `0 mm` de holgura se traban con calor/arena | Montar puertas por debajo del aro con solape radial `25 mm` | Alto (operación segura) | Bajo | propuesta |
| 3 | Desperdicio del disco central `Ø800` al cortar por plasma | Anidar el corte de las 2 medias puertas dentro del disco central del aro | Medio (costo de material) | Bajo | propuesta |
