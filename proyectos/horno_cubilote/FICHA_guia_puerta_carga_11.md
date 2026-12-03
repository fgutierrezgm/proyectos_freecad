# FICHA DE DISEÑO - Guía Vertical de Puerta de Carga — Pieza 11
Proyecto: `horno_cubilote` | Estado: borrador (incorporación fiel al prototipo original)

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body014 (Guia puerta carga)`, `Sketch032`, `Pad011`, `Sketch033`, `Pad012`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_tapa_boca_carga_10.md` (decisión acordada de rediseñar la boca de carga como `Subensamblaje_Boca_Carga.FCStd` con polea y contrapeso).

## 2. Función y contexto
Riel guía vertical con sección en perfil U y tope inferior cerrado (2 unidades enfrentadas en el ensamblaje, izquierda y derecha de la boca de carga). Encauza el deslizamiento vertical de `Tapa_Boca_Carga_10` al abrir y cerrar la boca de carga del cubilote.

## 3. Datos generales
- **Material:** Acero Estructural F-24 (perfil U comercial plegado en frío `e = 3 mm`, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte a medida de perfil U plegado (`800 mm`) + soldadura de tapa/tope inferior (`e = 5 mm`) (Modo 2 = CNC/Planos).
- **Cantidad:** 2 unidades por cubilote (izquierda y derecha).
- **Tolerancias generales:** ISO 2768-cK (herrería / calderería).
- **Acabado:** Acero negro; interior liso sin rebabas de soldadura para evitar trabamiento.

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `l_guia` | Longitud vertical total de la guía | `800 mm` | `calculado` | Alta | Prototipo `Pad011` (`= l_boca_carga * 2`) |
| `luz_guia` | Ancho interior del canal U (alojamiento compuerta) | `21 mm` | `calculado` | Alta | Prototipo `Sketch032` `C[8]` (`= e_acero + 1`) |
| `ala_guia` | Profundidad libre interior de las alas | `15 mm` | `usuario` | Alta | Prototipo `Sketch032` `C[0] = 15 mm` |
| `e_guia` | Espesor de pared del perfil U | `3 mm` | `usuario` | Alta | Prototipo `Sketch032` (`2 × 1,5 mm = 3 mm`) |
| `e_tope` | Espesor del tope/tapa inferior soldada | `5 mm` | `usuario` | Alta | Prototipo `Pad012` (`Length = 5 mm`) |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO CRÍTICO DE POSICIONAMIENTO EN PROTOTIPO — `Z = 2000..2800 mm`]:** En `ensamblaje3`, `Body014` arrancaba en `Z = 2000 mm` (borde *superior* de la boca de carga, que está en `1600..2000 mm`) y subía hasta `Z = 2800 mm`, sobresaliendo `300 mm` en el aire por encima de la virola (`l_cubilote = 2500 mm`) e interfiriendo con la campana cónica, sin guiar la compuerta cerrada. Debe ubicarse en `Z = 1600..2400 mm` (justo debajo de `l_cubilote = 2500 mm`).
2. **[DEFECTO HEREDADO DE `e_acero` — LUZ EXCESIVA (`21 mm` vs `10 mm`)]:** Como el prototipo usó `e_acero + 1 = 21 mm` cuando la tapa real mide `10 mm`, quedan `11 mm` de holgura excesiva que permiten cabeceo y fuga de gases.
3. **[DEFECTO DE INTEGRACIÓN]:** En el prototipo solo estaba modelada una guía (lado `-X`) inclinada `30°` en planta sin soporte rígido hacia la virola ni travesaño superior para la polea.

## 6. Supuestos y dudas (priorizadas)
1. **Integración en `Subensamblaje_Boca_Carga.FCStd`:** Confirmado con el usuario que en la fase de mejoras se rediseñará todo el conjunto (marco plano + compuerta plana `e=4,75 mm` + 2 guías comerciales perfil U/L + manija/cáncamo + polea superior + contrapeso).

## 7. Detalles pendientes de modelar / tareas pendientes
- [ ] En el ensamblaje base, montar las 2 guías simétricas en `Z = a_boca_carga = 1600 mm` (corrigiendo el `Z = 2000..2800` del prototipo, o documentándolo en el informe del ensamblaje).
- [ ] En la fase de mejoras, crear `ensamblajes/Subensamblaje_Boca_Carga.FCStd` con travesaño superior porta-polea y holgura controlada (`e_compuerta + 2..3 mm`).

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Guía arrancaba en `Z=2000` (sobresaliendo `300 mm` sobre la virola) | Ubicar en `Z = 1600..2400 mm` uniendo ambas guías arriba con travesaño porta-polea | Crítico (funcional) | Bajo | aceptada (fase mejoras) |
| 2 | Luz `21 mm` excesiva para chapa `10 mm` (o `4,75 mm` futura) | Ajustar `luz_guia = e_compuerta + 3 mm` usando perfil comercial UPN/plegado estándar | Medio (guiado sin trabas) | Bajo | propuesta |
| 3 | Accionamiento manual de compuerta pesada a `1,6 m` de altura | Subensamblaje completo `Subensamblaje_Boca_Carga.FCStd` con polea y contrapeso | Alto (ergonomía y seguridad) | Medio | aceptada (fase mejoras) |
