# FICHA DE DISEÑO - Pata de Soporte Inclinada — Pieza 03
Proyecto: `horno_cubilote` | Estado: borrador (incorporación fiel al prototipo original)

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body001 (Patas)`, `Sketch003`, `Sketch004`, `Sketch006`, `Sketch007`, `Pad001`, `PolarPattern`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_cuerpo_cubilote_01.md` (base de virola `Ø970 / Ø950` en `Z = 0`).

## 2. Función y contexto
Columna inclinada de soporte estructural del horno de cubilote (4 unidades en el ensamblaje). Transmite el peso total del horno cargado (virola + refractario + carga metálica + coque + campana + caja de viento) desde el aro inferior (`Z = 0`, circunferencia `Ø920 mm`) hasta el piso (`Z = -500 mm`, circunferencia `Ø1120 mm`), dando espacio libre inferior para la apertura de las puertas de fondo.

## 3. Datos generales
- **Material:** Acero Estructural F-24 (IRAM-IAS U 500-42 / barra redonda maciza o caño estructural, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte a sierra en ángulo (`11,31°`) en ambos extremos paralelos + soldadura al aro de fondo (Modo 2 = CNC/Planos).
- **Cantidad:** 4 unidades por cubilote.
- **Tolerancias generales:** ISO 2768-cK (herrería / calderería estructural).
- **Acabado:** Acero negro con antióxido y esmalte industrial.

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `h_patas` | Altura vertical libre bajo la solera | `500 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B9` (`l_columnas_sosten`) |
| `d_patas` | Diámetro exterior de la pata | `50 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B11` (barra maciza actual) |
| `d_base_patas` | Diámetro de circunferencia de apoyo superior | `920 mm` | `calculado` | Alta | Prototipo `B12` (`d_externo - d_patas = 970 - 50`) |
| `d_piso_patas` | Diámetro de circunferencia de apoyo en piso | `1120 mm` | `calculado` | Alta | Prototipo `B13` (`d_d_patas + 200`) |
| `desplazamiento` (calc.) | Desplazamiento radial entre piso y apoyo | `100 mm` | `calculado` | Alta | `(d_piso_patas - d_base_patas) / 2` → inclinación `11,31°` |
| `l_barra` (calc.) | Longitud nominal entre centros de extremos | `509,9 mm` | `calculado` | Alta | `sqrt(h_patas² + desplazamiento²)` |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO DE CONSTRUCTIBILIDAD — PAD OBLICUO EN PROTOTIPO]:** En `ensamblaje3`, `Pad001` extruyó un círculo horizontal a lo largo de una dirección inclinada `11,31°`, produciendo una sección perpendicular elíptica (`49,03 × 50 mm`, volumen `981,75 cm³`). En `Pata_Soporte_03.FCStd` se modeló como barra cilíndrica real `Ø50 mm` cortada horizontalmente en ambos extremos (`1001,19 cm³`, `+1,98 %`), manteniendo exactos `h_patas = 500 mm`, `desplazamiento = 100 mm` y apoyos planos horizontales.
2. **[DEFECTO DE DISEÑO — INTERFERENCIA DE POSICIÓN ANGULAR EN ENSAMBLAJE]:** En el prototipo las 4 patas están en `-Y, +X, +Y, -X`, ubicando una pata justo debajo de la boca/canal de colada (`-Y`) y otra debajo del escoriadero (`+X`), estorbando la cuchara de colada y el cajón de escoria. Conviene rotarlas `45°` en el ensamblaje.
3. **[DEFECTO DE DISEÑO — SIN PLACAS BASE NI CARTELAS]:** Las patas apoyan directamente por su sección `Ø50 mm` sobre el piso (sin placa base con agujeros de anclaje) y se unen a tope al aro inferior sin cartelas de refuerzo ni anillos arriostradores.
4. **[DEFECTO DE INGENIERÍA — BARRA MACIZA vs CAÑO ESTRUCTURAL]:** Una barra maciza de `Ø50 mm` pesa `7,86 kg` por pata (`31,4 kg` las 4) y ofrece menor rigidez al pandeo por kilo que un caño estructural comercial (p. ej. Caño 2" Sch 40 IRAM 2502 `Ø60,3 × 3,91 mm`, que pesa menos de la mitad y tiene mayor momento de inercia).
5. **[DEFECTO DE PROCESO — ALTURA LIBRE PARA PUERTAS DE FONDO]:** Con `h_patas = 500 mm` y puertas semicirculares de radio `400 mm`, al abrir `90°` queda apenas `~100 mm` de despeje sobre el piso para descargar la cama de coque y escoria incandescente (muy justo para operación segura).

## 6. Supuestos y dudas (priorizadas)
1. **Perfil comercial definitivo:** ¿Reemplazar barra maciza `Ø50` por caño IRAM 2502 (`2"` o `2 1/2"` Sch 40) o perfil UPN/IPN?
2. **Altura libre bajo solera:** ¿Aumentar `h_patas` (o reducir `R_puerta` al escalar el cubilote didáctico) para garantizar despeje cómodo al volcar el fondo?
3. **Anclaje al piso:** ¿Agregar placa base cuadrada (p. ej. `120 × 120 × 10 mm`) con perforaciones para brocas/anclajes y cartelas superiores?

## 7. Detalles pendientes de modelar / tareas pendientes
- [ ] Verificar pandeo y estabilidad al vuelco en la memoria Marimo una vez definido el diámetro definitivo del cubilote.
- [ ] Agregar placa base de apoyo en piso y cartela superior de vinculación al aro de fondo.
- [ ] En el ensamblaje, evaluar rotación a `45°` para despejar colada (`-Y`) y escoriadero (`+X`).

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Barra maciza `Ø50` pesada y cara | Usar caño comercial IRAM 2502 `2"` Sch 40 (`Ø60,3 × 3,91 mm`): -55 % masa y +40 % rigidez a pandeo | Alto (peso y costo) | Bajo | propuesta |
| 2 | Apoyo directo sin placa base ni cartelas | Soldar placa base `120×120×8 mm` con 4 agujeros `Ø12` y cartela superior | Alto (seguridad estructural) | Bajo | propuesta |
| 3 | Patas en `-Y` y `+X` estorban cuchara de colada y escoria | Rotar montaje de patas `45°` en el ensamblaje | Alto (ergonomía y seguridad) | Bajo | propuesta |
