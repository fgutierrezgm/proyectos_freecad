# FICHA DE DISEÑO - Canal de Escoriadero — Pieza 08
Proyecto: `horno_cubilote` | Estado: borrador (incorporación fiel al prototipo original)

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body007 (Canal escoriadero)`, `Sketch015`, `Sketch018`, `Sketch019`, `AdditiveLoft001`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_cuerpo_cubilote_01.md` (interfaz `LCS_Escoriadero` en `+X`, `Ø100 mm`, centro en `Z = 800 mm`).

## 2. Función y contexto
Canaleta semicircular (media caña) inclinada `10°` hacia abajo, montada en el escoriadero (`+X`) de `Cuerpo_Cubilote_01` a `150 mm` por debajo de las toberas. Conduce la escoria líquida hacia el exterior del horno para su descarga en un cajón/olla de escoria.

## 3. Datos generales
- **Material:** Acero Estructural F-24 (caño comercial cortado al medio o chapa rolada `e = 5 mm`, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte longitudinal de caño comercial `Ø114,3 mm (4" Sch 40)` o chapa `e = 5 mm` rolada + soldadura a la virola (Modo 2 = CNC/Planos).
- **Cantidad:** 1 unidad.
- **Tolerancias generales:** ISO 2768-cK (calderería).
- **Acabado:** Chapa negra; interior revestible con barro refractario.

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `d_escoriadero` | Diámetro interior de la media caña | `100 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B25` y `Sketch015` (`R = 50 mm`) |
| `e_canal` | Espesor radial de pared del canal | `5 mm` | `usuario` | Alta | Prototipo `Sketch015` `C[17] = 5 mm` (`R_ext = 55 mm`) |
| `l_canal_escoriadero` | Longitud inclinada del canal de escoria | `150 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B26` (`200 mm` en CSV anterior) |
| `angulo_escoriadero` | Ángulo de inclinación descendente | `10 °` | `usuario` | Alta | Prototipo `Tabla dimensiones!B27` (descenso `26,05 mm`) |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO DE INGENIERÍA — DIÁMETRO SOBREDIMENSIONADO (`Ø100 mm`)]:** Como abertura metálica pelada de escoria, `Ø100 mm` es excesivo frente a `d_colada = 40 mm`; sin embargo, **como carcasa metálica para revestir interiormente con `25–30 mm` de barro refractario**, un medio caño de `4"` (`Ø102 mm`) resulta ideal porque deja un canal refractario útil de `Ø40–50 mm` (coherente con la mejora propuesta en `Canal_Colada_07`).
2. **[DEFECTO DE OPERACIÓN — CANAL CORTO Y CONFLICTO CON CAJA DE VIENTO]:** `l_canal_escoriadero = 150 mm` proyecta hasta `R = 632,7 mm`, justo debajo de la caja de viento toroidal (que ocupa `R = 685..832 mm` a `Z = 855..945 mm`, apenas `55 mm` por encima del borde superior del escoriadero!). La escoria líquida caería debajo de la caja de viento y cerca de las patas (`R = 585 mm`). Conviene alargar el canal a `350–400 mm` y/o ubicarlo a `180°` de la colada con despeje limpio.
3. **[DEFECTO CAD MENOR CORREGIDO]:** En el prototipo, `Sketch015` tenía centro en `+50 mm` y `Sketch019` en `+55 mm`, distorsionando `5 mm` la pendiente real. En `Canal_Escoriadero_08.FCStd` la pendiente es exactamente `angulo_escoriadero = 10°` en toda su longitud.
4. **[DEFECTO DE MONTAJE]:** Falta recorte curvo ("boca de pescado") al diámetro exterior de la virola y ménsula/cartela inferior de soporte.

## 6. Supuestos y dudas (priorizadas)
1. **Unificación con `Canal_Colada_07`:** ¿Usar el mismo medio caño comercial `4"` Sch 40 (`Ø114,3 × 6,02 mm`) para ambos canales (colada y escoriadero), revestidos con barro refractario, simplificando compras y stock?
2. **Longitud operativa:** ¿Extender `l_canal_escoriadero` a `350–400 mm` para superar el radio exterior de la caja de viento y facilitar la recolección de escoria?

## 7. Detalles pendientes de modelar / tareas pendientes
- [ ] Agregar boca de pescado al diámetro exterior definitivo de la virola y ménsula de soporte inferior.
- [ ] Verificar interferencia vertical con la caja de viento (`Caja_Viento_Toberas_09`) al armar el ensamblaje.

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Largo `150 mm` descarga debajo de la caja de viento y cerca de patas | Extender `l_canal_escoriadero` a `350–400 mm` con ménsula inferior | Alto (seguridad y limpieza) | Bajo | propuesta |
| 2 | Dos diámetros distintos de media caña (`Ø40` y `Ø100`) | Unificar ambos canales con medio caño comercial `4"` Sch 40 revestido con barro refractario | Medio (estandarización) | Bajo | propuesta |
| 3 | Soldadura fija dificulta limpieza/mantenimiento | Brida abulonada desmontable para retirar y rehacer el barro | Medio (mantenimiento) | Medio | propuesta |
