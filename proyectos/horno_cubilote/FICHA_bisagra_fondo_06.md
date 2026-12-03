# FICHA DE DISEÑO - Bisagra Reforzada de Puerta de Fondo — Pieza 06
Proyecto: `horno_cubilote` | Estado: borrador (incorporación fiel al prototipo original)

## 1. Entradas utilizadas
- `proyectos/horno_cubilote/Bandeja de entrada/Cubilote_FreeCAD/Versiones/Ensamblaje de 0/bisagra.FCStd` (`VarSet`, `Part`, `Part003`, `Body`, `Assembly`).
- `proyectos/horno_cubilote/FICHA_aro_fondo_04.md` y `FICHA_puerta_fondo_05.md` (puertas de `39,5 kg` c/u).

## 2. Función y contexto
Bisagra de perno/vástago con dos planchuelas perforadas (4 unidades por cubilote, 2 por cada media puerta de fondo). Permite el giro a 90° de las medias puertas abatibles `Puerta_Fondo_05` respecto al `Aro_Fondo_04` para el vaciado de fondo tras la colada. Se modela como conjunto cerrado parametrizado en un sólido unitario compatible con `App::Link` y BOM.

## 3. Datos generales
- **Material:** Acero Estructural F-24 / SAE 1010–1020 (planchuelas y buje/perno torneado, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte y perforado de planchuelas `50×50×10 mm` + torneado de buje/perno `Ø20` + soldadura (Modo 2 = CNC/Planos).
- **Cantidad:** 4 unidades por cubilote (2 por hoja de puerta).
- **Tolerancias generales:** ISO 2768-mK (ajuste holgado H11/c11 en perno-buje para operar con polvo y calor).
- **Acabado:** Acero negro; lubricación seca con grafito en perno.

## 4. Cotas y elementos (fieles a `bisagra.FCStd`)
| Parámetro (alias) | Elemento | Valor | Origen | Confianza | Nota |
|---|---|---:|---|---|---|
| `R_vastago` | Radio exterior del vástago / buje | `10 mm` | `usuario` | Alta | `bisagra.FCStd` `VarSet.R_vastago` (`Ø20 mm`) |
| `e_vastago` | Parámetro "espesor vástago" del prototipo | `2 mm` | `usuario` | Alta | **VER DEFECTO #1:** en `bisagra.FCStd` produce pared radial `e/2 = 1 mm` |
| `l_vastago` | Longitud total del eje/buje de bisagra | `100 mm` | `usuario` | Alta | `bisagra.FCStd` `VarSet.l_vastago` (`50 mm` macho + `50 mm` hembra) |
| `l_planchuelas` | Ancho / largo de cada planchuela | `50 mm` | `usuario` | Alta | `bisagra.FCStd` `VarSet.l_planchuelas` (`50 × 50 mm`) |
| `e_planchuelas` | Espesor de cada planchuela | `10 mm` | `usuario` | Alta | `bisagra.FCStd` `VarSet.e_planchuelas` |
| `r_rosca` | Radio de agujero pasante para bulón M8 | `4 mm` | `usuario` | Alta | `bisagra.FCStd` `VarSet.r_rosca` (`Ø8 mm`, ×2 por planchuela) |
| `r_asiento_tornillo` | Radio de asiento/avellanado de cabeza | `6 mm` | `usuario` | Alta | `bisagra.FCStd` `VarSet.r_asiento_tornillo` (`Ø12 mm`) |

## 5. Verificación de coherencia y defectos detectados (prototipo actual)
1. **[DEFECTO CRÍTICO — PARED DEL BUJE DE APENAS `1 mm`]:** En `bisagra.FCStd`, el radio interior del buje se definió como `R_vastago - e_vastago / 2 = 10 - 1 = 9 mm`, dejando una pared de caño de solo **`1 mm`** para soportar puertas de `39,5 kg` + impactos al vaciar el horno. Para un buje soldado de `Ø20 mm` exterior corresponde perno de `Ø12 mm` (`pared = 4 mm`), o bien caño comercial `Ø25 × 5 mm` con perno `Ø14–16 mm`.
2. **[DEFECTO DE AJUSTE — HOLGURA CERO ENTRE PERNO Y BUJE]:** En `bisagra.FCStd` el perno y el buje compartían el mismo radio `9 mm` (`0 mm` de juego). En ambiente de fundición (arena, óxido y calor) requiere al menos `0,5–1,0 mm` de holgura diametral.
3. **[DEFECTO DE MONTAJE — PLANCHUELAS DESPLAZADAS EN Z]:** En `bisagra.FCStd`, `Box` estaba en `Z = +5..+15` y `Box001` en `Z = -15..-5` (desfase de `20 mm` en Z), lo cual exige suplementos al montarlas sobre el plano inferior de `Aro_Fondo_04` y `Puerta_Fondo_05`.
4. **[DEFECTO DE BULONERÍA — ASIENTO ESFÉRICO EN PROTOTIPO]:** El prototipo usó esferas (`Sphere`) para avellanar la cabeza de tornillos `M8`. En taller se usa avellanado cónico 90° (DIN 7991) o agujero pasante plano `Ø9 mm` para bulón hexagonal M8 (DIN 933) o cabeza cilíndrica Allen (DIN 912), más económico y fácil de desmontar si se engrana con calor.

## 6. Supuestos y dudas (priorizadas)
1. **Bisagra comercial vs fabricada:** ¿Adoptar bisagras comerciales de hierro torneado tipo munición/portón pesado (`Ø25–30 mm`, soldables) que se consiguen en cualquier ferretería industrial argentina a bajo costo?
2. **Fijación:** ¿Soldadas directamente a aro y puerta, o abulonadas con M8/M10 para recambio?

## 7. Detalles pendientes de modelar / tareas pendientes
- [ ] Corregir pared de buje a `≥4 mm` (perno `Ø12 mm` en buje `Ø20 mm` con holgura `0,5 mm`).
- [ ] Alinear ambas planchuelas al mismo plano de montaje (`Z = 0`) si las puertas cierran por debajo del aro.
- [ ] Si se desea animación de apertura en `EnsamblajeNativo`, separar en dos subpiezas (`Bisagra_Macho_06a` y `Bisagra_Hembra_06b`) vinculadas por junta `Revolute`.

## 8. Propuestas de mejora
| # | Problema | Propuesta | Impacto | Esfuerzo | Estado |
|---|---|---|---|---|---|
| 1 | Pared de buje de `1 mm` falla por aplastamiento/soldadura | Usar perno `Ø12 mm` en buje `Ø20 mm` (pared `4 mm`, holgura `0,5 mm`) o bisagra comercial soldable `Ø25 mm` | Crítico (resistencia) | Bajo | propuesta |
| 2 | Asientos esféricos difíciles de mecanizar | Reemplazar por agujeros pasantes `Ø9 mm` (M8) con lamado cilíndrico o bulón hexagonal | Medio (fabricabilidad) | Bajo | propuesta |
| 3 | Desfase de `20 mm` en Z entre planchuelas | Coplanarizar ambas alas en `Z = 0` para montaje directo bajo aro y puerta | Medio (montaje) | Bajo | propuesta |
