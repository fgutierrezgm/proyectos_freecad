# FICHA DE DISEÑO - Brida Superior de Chimenea (Soldada) — Pieza 13
Proyecto: `horno_cubilote` | Rama: `horno_cubilote` | SSOT: `calculos/parametros_calculados.json` (`MC_01_Demo_Integral_Cubilote`)

## 1. Función y contexto
Brida plana deslizante (*slip-on*) **soldada perimetralmente** al extremo del cuello cilíndrico superior de `Campana_Chimenea_02` (`Ø166,4 mm`), destinada al acople abulonado desmontable del conducto de chimenea (`Ø160 mm`) y/o cámara arrestallamas superior.

## 2. Datos generales
- **Material:** Acero Estructural F-24 (Chapa LAC `1/4"`, `e = 6,35 mm`, `ρ = 7,85 g/cm³`).
- **Cantidad:** `1` unidad soldada a `Campana_Chimenea_02` (+ `1` contra-brida idéntica en el conducto de chimenea).
- **Masa unitaria:** `1,26 kg`.
- **Tolerancias generales:** ISO 2768-mK.

## 3. Especificación de Soldadura (IRAM 4536 / ISO 2553)
- **Unión a `Campana_Chimenea_02`:** Calce deslizante (*slip-on*, `Ø_int = 166,9 mm` sobre cuello `Ø166,4 mm`), enrasada en el tope superior `LCS_Salida_Chimenea`.
- **Cordón principal (cara inferior):** **Filete perimetral continuo `z = 4 mm`** (`a = 2,83 mm`) + cordón de sello enrasado en cara superior de junta.
- **Proceso y consumible:** SMAW **AWS E7018** o GMAW **ER70S-6**.

## 4. Cotas y parámetros (100 % SSOT Marimo)
| Parámetro (alias) | Descripción | Valor adoptado | Origen | Nota |
|---|---|---:|---|---|
| `d_ext_brida_chimenea` | Diámetro exterior | `246,40 mm` | `calculado` | Ancho radial `40 mm` |
| `d_int_brida_chimenea` | Diámetro interior de calce *slip-on* | `166,90 mm` | `calculado` | `d_chimenea + 2*e_campana + 0,50 mm` |
| `dbc_brida_chimenea` | Diámetro círculo de bulones (DBC) | `206,40 mm` | `calculado` | Centrado en corona |
| `e_brida_chimenea` | Espesor axial de chapa | `6,35 mm` | `calculado` | Chapa LAC `1/4"` |
| `n_bulones_brida_chimenea` | Cantidad de bulones | `8` | `calculado` | Paso `45°`, desfase `22,5°` |
| `d_bulon_brida_chimenea` / `d_agujero_brida_chimenea` | Bulonería y taladro | `M8` / `Ø9,00 mm` | `calculado` | `8× M8×25` cl. 8.8 + arandela + tuerca |
| `cateto_soldadura_brida_sec` | Cateto de soldadura `z` | `4,00 mm` | `calculado` | Símbolo IRAM 4536 en `Plano_13_Brida_Chimenea` |

## 5. Subensamblaje Modular
- Integrada y soldada en `ensamblajes/Subensamblaje_Campana_Soldada_02.FCStd` junto a `Campana_Chimenea_02` y `Brida_Virola_12`, con vista explotada viva (`Parametros_Generales.explosion = 0..1`) y plano TechDraw IRAM A3 `Plano_Sub02_Campana_Soldada` (`HC-SUB-02`) con simbología IRAM 4536.
