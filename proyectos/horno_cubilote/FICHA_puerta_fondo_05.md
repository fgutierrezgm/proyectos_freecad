# FICHA DE DISEÑO - Media Puerta Rectangular Abatible de Fondo — Pieza 05
Proyecto: `horno_cubilote` | Rama: `prueba/aro-cuadrado-diametro-ext-800`

> **Rama de prueba `prueba/aro-cuadrado-diametro-ext-800`:** Rediseñada como **media hoja rectangular `200 × 400 × 20 mm`** (`lado_abertura = 400 mm`) obtenida dividiendo al medio el mismo recorte cuadrado `400 × 400 mm` extraído de `Aro_Fondo_04`. Masa resultante por hoja: **`12,6 kg`** (`-68 %` frente a los `39,5 kg` de la hoja semicircular de `Ø800 mm`). Abatimiento verificado en ensamblaje (`Revolute -90°..0°`, coaxial con los pernos de las 4 `Bisagra_Fondo_06` en `X = ±200, Z = -30`): **`0 mm³` de colisión** con `Aro_Fondo_04` y **`290 mm` de luz libre al piso** a `-90°`.

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/ensamblaje3/Horno Cubilote.FCStd` (`Body013 (Puerta fondo)`, `Sketch031`, `Pad010`, `DatumPlane010`, `Sketch034`, `Pad013`, `Sketch035`, `Spreadsheet "Tabla dimensiones"`).
- `proyectos/horno_cubilote/FICHA_aro_fondo_04.md` (hueco interior `Ø800 mm`, `e_tapa_fondo = 20 mm`).

## 2. Función y contexto
Media compuerta semicircular abatible inferior (2 unidades simétricas en el ensamblaje). Cerrada y trabada, sostiene la cama de arena de solera, el lecho de coque y la carga del cubilote durante la fusión; al finalizar la colada se destraba y abate hacia abajo para vaciar rápidamente los restos incandescentes. Incluye en la cara inferior la horquilla/oreja en U (`Pad013`) prevista para pasar el cerrojo o barra de traba.

## 3. Datos generales
- **Material:** Acero Estructural F-24 (IRAM-IAS U 500-42 / chapa gruesa LAC, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte por plasma / oxicorte CNC de semicírculo (aprovechable del recorte central de `Aro_Fondo_04`) + plegado/soldadura de horquilla inferior (Modo 2 = CNC/Planos).
- **Cantidad:** 2 unidades por cubilote.
- **Tolerancias generales:** ISO 2768-cK (calderería).
- **Acabado:** Chapa negra decapada; arista diametral de encuentro entre hojas escuadrada.

## 4. Cotas y elementos (fieles al prototipo actual)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `d_interno` | Diámetro del disco (semicírculo `R = d_interno/2`) | `800 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B4` y `Sketch031` (`R = 400 mm`) |
| `e_tapa_fondo` | Espesor de la chapa de puerta | `20 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B41` (`Z = 0..20 mm`) |
| `d_oreja_fondo` | Distancia X desde línea de encuentro a la traba | `50 mm` | `usuario` | Alta | Prototipo `Tabla dimensiones!B42` (`DatumPlane010` en `X = 50 mm`) |
| `ancho_traba` | Ancho exterior (Y) de la horquilla de traba | `32 mm` | `usuario` | Alta | Prototipo `Sketch034` (`Y ∈ [-16, +16]`) |
| `alto_traba` | Altura libre exterior (Z) de la horquilla bajo `Z=0` | `11 mm` | `usuario` | Alta | Prototipo `Sketch034` (`Z ∈ [-11, 0]`, luz interior `9 mm`) |
| `e_traba` | Espesor de pared de la horquilla de traba | `2 mm` | `usuario` | Alta | Prototipo `Sketch034` (pared `2 mm`, luz interior `28 × 9 mm`) |
| `prof_traba` | Largo axial (X) de la horquilla de traba | `10 mm` | `usuario` | Alta | Prototipo `Pad013` (`Length = 10 mm`, `X ∈ [50, 60]`) |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO CRÍTICO DE SEGURIDAD — HORQUILLA DE TRABA SUBDIMENSIONADA]:** La traba inferior (`Pad013`) tiene apenas `2 mm` de espesor y `10 mm` de ancho (`sección útil = 2 × 20 mm² = 40 mm²`) para sostener una hoja de `39,5 kg` más la carga del cubilote (`>300–500 kg`) en ambiente a alta temperatura. Es completamente insuficiente y cedería en servicio. Debe rediseñarse con orejas de planchuela `≥10 mm` de espesor y barra/puntal de cierre robusto (Capello, Cap. XII).
2. **[DEFECTO DE AJUSTE — HOLGURA CERO CON `Aro_Fondo_04` Y ENTRE HOJAS]:** El semicírculo tiene `R = 400 mm` exacto dentro de `Ø800 mm` (`0 mm` de holgura radial) y `X = 0` exacto entre ambas medias puertas (`0 mm` de luz central). Con dilatación térmica y arena de solera se trabaría. En cubilotes reales las puertas cierran **por debajo** del aro con solape radial (`20–30 mm`) y leve solape central para que no fugue la arena de solera.
3. **[DEFECTO ERGONÓMICO — MASA ELEVADA POR HOJA]:** Cada media puerta pesa **`39,5 kg`** (`79 kg` el par), lo cual dificulta cerrarla manualmente desde abajo en un cubilote didáctico de `h_patas = 500 mm`.
4. **[DEFECTO CAD RESUELTO]:** En `ensamblaje3`, `Sketch035` tenía geometría auxiliar sin consumir y referencias rotas; en `Puerta_Fondo_05.FCStd` el sólido es 100% paramétrico CSG con conectores `LCS_*` para bisagras y cierre.

## 6. Supuestos y dudas (priorizadas)
1. **Sistema de cierre seguro:** ¿Adoptar puntal inclinado / barra pasante de hierro redondo (`Ø25–30 mm`) apoyada en orejas robustas de `10–12 mm`, según Capello?
2. **Montaje debajo del aro:** Confirmar paso a puerta apoyada por debajo de `Aro_Fondo_04` con solape radial (`25 mm`) y pestaña de traslape central anti-fuga de arena.
3. **Espesor definitivo:** Al reducir el diámetro del cubilote didáctico en la fase de rediseño, `e_tapa_fondo = 8–10 mm` reduciría la masa a `<10 kg` por hoja.

## 7. Detalles pendientes de modelar / tareas pendientes
- [ ] Redimensionar horquilla/orejas de traba (mín. `e = 10 mm`) y modelar la barra/puntal de bloqueo.
- [ ] Agregar solape central (planchuela cubrejunta en una de las hojas) para evitar pérdida de arena de solera.
- [ ] Vincular anclaje de `Bisagra_Fondo_06` en el borde exterior (`X = R`).

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Horquilla de traba `2 × 10 mm` insegura ante carga térmica y peso | Reemplazar por doble oreja de planchuela `50×10 mm` con perno/barrote `Ø20–25 mm` o puntal central | Crítico (seguridad) | Bajo | propuesta |
| 2 | Cierre embutido sin holgura se traba; luz central pierde arena | Montar puertas debajo del aro con solape radial `25 mm` y planchuela cubrejunta en una hoja | Alto (operación) | Bajo | propuesta |
| 3 | Peso de `39,5 kg` por hoja dificulta cierre manual | Reducir espesor a `8–10 mm` (con nervio rigidizador inferior si hace falta) al escalar el horno | Alto (ergonomía) | Bajo | propuesta |
