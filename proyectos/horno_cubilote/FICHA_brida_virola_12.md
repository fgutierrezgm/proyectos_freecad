# FICHA DE DISEÑO - Brida Plana Deslizante Virola ↔ Campana (Soldada) — Pieza 12
Proyecto: `horno_cubilote` | Rama: `horno_cubilote` | SSOT: `calculos/parametros_calculados.json` (`MC_01_Demo_Integral_Cubilote`)

## 1. Función y contexto
Anillo plano mecanizado tipo **deslizante (*slip-on*, EN 1092-1 Tipo 01 / ASME B16.5)** que se **suelda perimetralmente** en el borde superior de `Cuerpo_Cubilote_01` y en la pollera cilíndrica inferior de `Campana_Chimenea_02`, permitiendo montar y desmontar la campana (y opcionalmente dividir la cuba en dos tramos usando 4 unidades idénticas) mediante bulonería pasante para inspección y reparación del revestimiento refractario.

## 2. Datos generales
- **Material:** Acero Estructural F-24 (IRAM-IAS U 500-42 / Chapa LAC `3/8"`, `e = 9,53 mm`, `ρ = 7,85 g/cm³`).
- **Proceso previsto:** Corte CNC (plasma/láser) + taladrado sobre DBC + refrentado plano de cara de junta (`Z = 0`) + **soldadura perimetral a virola/campana**.
- **Cantidad:** **2 unidades idénticas** por unión desmontable (`Brida_Virola_12_Soldada_Cuerpo` + `Brida_Virola_12_Soldada_Campana`; `4` si se divide la cuba en 2 tramos).
- **Masa unitaria:** `5,82 kg` (`11,64 kg` el par).
- **Tolerancias generales:** ISO 2768-mK (brida mecanizada).

## 3. Especificación de Soldadura (IRAM 4536 / ISO 2553)
- **Tipo de unión:** Calce deslizante (*slip-on*) sobre `Ø_ext virola = 454,4 mm` (`Ø_int brida = 454,9 mm`, holgura radial `0,25 mm`).
- **Cordón principal (cara posterior `Z = e_brida`):** **Soldadura de filete perimetral continua**, cateto **`z = 5 mm`** (garganta efectiva `a = 3,54 mm`, longitud `L_w = 1427,5 mm`).
- **Cordón de sello (cara de junta `Z = 0`):** Cordón continuo perimetral de sello **enrasado a piedra** para garantizar estanqueidad de gases y asiento plano contra la contra-brida.
- **Proceso y consumible:** SMAW electrodo **AWS E7018** (`F_EXX = 480 MPa`) o GMAW alambre **ER70S-6**. Soldar en secuencia diametral alternada para controlar alabeo térmico.
- **Capacidad de diseño verificada en Marimo (CIRSOC 301 / AWS D1.1):** $R_{d,\text{sold}} = 1090{,}2\text{ kN}$ ($\approx 111\text{ t}$) frente a carga propia de campana + chimenea ($\sim 1{,}5\text{ kN}$).

## 4. Cotas y parámetros (100 % SSOT Marimo)
| Parámetro (alias) | Descripción | Valor adoptado | Origen | Nota |
|---|---|---:|---|---|
| `d_ext_brida_virola` | Diámetro exterior | `554,40 mm` | `calculado` | `d_ext_virola + 2 * ancho_brida_virola` |
| `d_int_brida_virola` | Diámetro interior de calce *slip-on* | `454,90 mm` | `calculado` | `d_ext_virola + 2 * 0,25 mm` |
| `dbc_brida_virola` | Diámetro círculo de bulones (DBC) | `504,40 mm` | `calculado` | Distancia al borde `25 mm ≥ 1,5·d₀`; despeje llave `10,5 mm` |
| `e_brida_virola` | Espesor axial de chapa | `9,53 mm` | `calculado` | Chapa LAC `3/8"` comercial AR |
| `n_bulones_brida_virola` | Cantidad de bulones pasantes | `12` | `calculado` | Paso `30°`, desfasados `15°` (despejan ejes y puerta de carga) |
| `d_bulon_brida_virola` | Bulonería comercial | `M10` | `calculado` | `12× M10×35` cl. 8.8 paso grueso + arandela + tuerca + junta cerámica |
| `d_agujero_brida_virola` | Diámetro taladros pasantes | `11,00 mm` | `calculado` | ISO 273 serie media |
| `cateto_soldadura_brida` | Cateto de soldadura de filete `z` | `5,00 mm` | `calculado` | Símbolo IRAM 4536 embebido en `Plano_12_Brida_Virola` |

## 5. Verificación CAD y ensamblaje
- **Coaxialidad verificada (`verificar_interfaces.py`):** `12/12` ejes coincidentes (`desv. máx = 0,0000 mm`) entre `Brida_Virola_12_Soldada_Cuerpo` y `Brida_Virola_12_Soldada_Campana`.
- **Despeje sobre guías y compuerta de carga abierta (`+220 mm`):** `+70,5 mm` sobre guías / `+65,5 mm` sobre compuerta abierta (`0` colisiones).
- **Plano embebido (`Plano_12_Brida_Virola`):** IRAM A3 con círculo DBC Tipo G, Corte A-A, **símbolo nativo IRAM 4536 de soldadura perimetral**, `5/5` cotas con toggle `ver_alias_cota`, `0` problemas AABB.
