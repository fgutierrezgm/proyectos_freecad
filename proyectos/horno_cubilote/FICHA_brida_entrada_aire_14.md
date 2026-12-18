# FICHA DE DISEÑO - Brida Entrada Tangencial de Aire (Soldada) — Pieza 14
Proyecto: `horno_cubilote` | Rama: `horno_cubilote` | SSOT: `calculos/parametros_calculados.json` (`MC_01_Demo_Integral_Cubilote`)

## 1. Función y contexto
Brida plana deslizante (*slip-on*) **soldada perimetralmente** al extremo `+Y` del conducto tangencial de entrada de aire de `Caja_Viento_Toberas_09` (`Ø140,88 mm` exterior, `L = 460 mm`), permitiendo acoplar y desacoplar el ventilador radial Chicago Blower o intercalar un futuro módulo precalentador de aire (ver `[[precalentamiento-aire-y-cuba-desmontable-didactico]]`).

## 2. Datos generales
- **Material:** Acero Estructural F-24 (Chapa LAC `1/4"`, `e = 6,35 mm`, `ρ = 7,85 g/cm³`).
- **Cantidad:** `1` unidad soldada a `Caja_Viento_Toberas_09` (+ `1` contra-brida idéntica en el conducto del ventilador).
- **Masa unitaria:** `1,10 kg`.
- **Tolerancias generales:** ISO 2768-mK.

## 3. Especificación de Soldadura (IRAM 4536 / ISO 2553)
- **Unión a `Caja_Viento_Toberas_09`:** Calce deslizante (*slip-on*, `Ø_int = 141,38 mm` sobre conducto `Ø140,88 mm`), enrasada en `LCS_Entrada_Aire` (`Y = 460 mm`).
- **Cordón principal (cara posterior hacia toroide):** **Filete perimetral continuo `z = 4 mm`** (`a = 2,83 mm`) + cordón de sello enrasado en cara frontal `+Y`.
- **Despeje verificado al toroide de la caja de viento:** `+33,3 mm` libres detrás de la brida para soldadura, inserción de bulones y apriete con llave.
- **Proceso y consumible:** SMAW **AWS E7018** o GMAW **ER70S-6**.

## 4. Cotas y parámetros (100 % SSOT Marimo)
| Parámetro (alias) | Descripción | Valor adoptado | Origen | Nota |
|---|---|---:|---|---|
| `d_ext_brida_aire` | Diámetro exterior | `220,88 mm` | `calculado` | Ancho radial `40 mm` |
| `d_int_brida_aire` | Diámetro interior de calce *slip-on* | `141,38 mm` | `calculado` | `d_conducto_aire + 2*e_caja_viento + 0,50 mm` |
| `dbc_brida_aire` | Diámetro círculo de bulones (DBC) | `180,88 mm` | `calculado` | Centrado en corona |
| `e_brida_aire` | Espesor axial de chapa | `6,35 mm` | `calculado` | Chapa LAC `1/4"` |
| `n_bulones_brida_aire` | Cantidad de bulones | `8` | `calculado` | Paso `45°`, desfase `22,5°` |
| `d_bulon_brida_aire` / `d_agujero_brida_aire` | Bulonería y taladro | `M8` / `Ø9,00 mm` | `calculado` | `8× M8×25` cl. 8.8 + arandela + tuerca |
| `cateto_soldadura_brida_sec` | Cateto de soldadura `z` | `4,00 mm` | `calculado` | Símbolo IRAM 4536 en `Plano_14_Brida_Entrada_Aire` |

## 5. Subensamblaje Modular
- Integrada y soldada en `ensamblajes/Subensamblaje_Caja_Viento_Soldada_09.FCStd` junto a `Caja_Viento_Toberas_09`, con cordón 3D perimetral `z = 4 mm`, vista explotada viva (`Parametros_Generales.explosion = 0..1`) y plano TechDraw IRAM A3 `Plano_Sub09_Caja_Viento_Soldada` (`HC-SUB-09`) con simbología IRAM 4536.
