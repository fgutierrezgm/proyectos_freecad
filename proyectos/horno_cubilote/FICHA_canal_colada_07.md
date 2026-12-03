# FICHA DE DISEÑO - Canal de Colada (Piquera) — Pieza 07
Proyecto: `horno_cubilote` | Estado: borrador (incorporación fiel al prototipo original)

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body005 (Canal de colada)`, `Sketch010`, `Sketch011`, `Sketch012`, `Sketch013`, `AdditiveLoft`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_cuerpo_cubilote_01.md` (interfaz `LCS_Boca_Colada` en `-Y`, `Ø40 mm`, centro en `Z = 46,05 mm`).

## 2. Función y contexto
Canaleta semicircular (media caña) inclinada `10°` hacia abajo, montada en la boca de colada (`-Y`) de `Cuerpo_Cubilote_01`. Conduce el hierro fundido líquido desde la piquera del crisol hasta la cuchara de colada exterior.

## 3. Datos generales
- **Material:** Acero Estructural F-24 (caño comercial cortado al medio o chapa plegada/rolada `e = 5 mm`, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte longitudinal de caño comercial `Ø50 × 5 mm` (o chapa `e = 5 mm` rolada) + soldadura a la virola (Modo 2 = CNC/Planos).
- **Cantidad:** 1 unidad.
- **Tolerancias generales:** ISO 2768-cK (calderería).
- **Acabado:** Chapa negra; interior revestible con barro refractario antes de cada colada.

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `d_colada` | Diámetro interior de la media caña | `40 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B19` y `Sketch011` (`R = 20 mm`) |
| `e_canal` | Espesor radial de la chapa del canal | `5 mm` | `usuario` | Alta | Prototipo `Sketch011` `C[23] = 5 mm` (`R_ext = 25 mm`) |
| `l_canal_colada` | Longitud inclinada del canal de colada | `150 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B20` (`300 mm` en CSV anterior) |
| `angulo_colada` | Ángulo de inclinación descendente | `10 °` | `usuario` | Alta | Prototipo `Tabla dimensiones!B21` (descenso `26,05 mm`) |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO DE OPERACIÓN — CANAL MUY CORTO (`150 mm`)]:** Proyecta apenas `147,7 mm` fuera de la virola (`R = 485 → 632,7 mm`), mientras que las patas en el piso llegan a `R = 585 mm` y la caja de viento arriba sobresale hasta `R = 832 mm`. Queda muy poco espacio libre para acercar con seguridad la cuchara de colada. Se recomienda alargar a `300–450 mm` (como figuraba en el CSV inicial `300 mm`).
2. **[DEFECTO METALÚRGICO — SIN MARGEN PARA REVESTIMIENTO REFRACTARIO]:** Con `Ø40 mm` interior sin barro refractario, el hierro fundido a `~1400 °C` contacta directo el acero, provocando enfriamiento rápido del chorro (solidificación en piquera) y erosión acelerada de la chapa. Según Capello (Cap. XII), la carcasa metálica del canal debe ser más ancha (`80–120 mm` interior) para revestirse con `20–30 mm` de arena/barro refractario apisonado antes de cada campaña.
3. **[DEFECTO DE MONTAJE — SIN CARTELA NI CURVA DE ASIENTO]:** Falta boca de pescado (recorte cilíndrico de `R = 485 mm`) en el extremo superior y una ménsula/cartela inferior soldada a la virola para soportar el peso del barro y el metal líquido.

## 6. Supuestos y dudas (priorizadas)
1. **Longitud operativa:** ¿Volver a `l_canal_colada = 300–400 mm` para operar la cuchara lejos de las patas y la caja de viento?
2. **Canal revestido con barro refractario:** ¿Aumentar `d_colada_carcasa` a `90–100 mm` (p. ej. medio caño `4"` Sch 40) para revestir interiormente con barro refractario dejando canal útil de `40 mm`?

## 7. Detalles pendientes de modelar / tareas pendientes
- [ ] Agregar recorte de encuentro curvo ("boca de pescado") al diámetro exterior definitivo de la virola.
- [ ] Incorporar cartela/ménsula de apoyo inferior o brida abulonada para recambio rápido del canal.

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Largo `150 mm` deja la cuchara demasiado pegada a patas y virola | Extender `l_canal_colada` a `350–400 mm` con ménsula de apoyo inferior | Alto (seguridad operativa) | Bajo | propuesta |
| 2 | Hierro líquido en contacto directo con chapa `Ø40` se enfría y perfora el canal | Usar medio caño comercial `4"` Sch 40 (`Ø102 mm` int.) revestido con `25–30 mm` de barro refractario | Alto (proceso y vida útil) | Bajo | propuesta |
| 3 | Canal soldado fijo es difícil de reparar | Montar canal con brida abulonada desmontable para rehacer el barro cómodamente | Medio (mantenimiento) | Medio | propuesta |
