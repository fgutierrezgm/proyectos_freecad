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

## 5. Bulonería Normalizada IRAM-ISO (`Subensamblaje_Buloneria_Brida_Virola_12.FCStd`)
| Elemento | Norma IRAM-ISO | Designación | Dimensiones normalizadas (SSOT Marimo) | Cant. | Masa tot. |
|---|---|---|---|---:|---:|
| Tornillo hexagonal rosca total | **IRAM 5094 / ISO 4017** (rosca IRAM 5030 / ISO 68-1) | `M10×35` cl. 8.8 (`P = 1,50 mm`) | Entrecaras `s = 16,0 mm`, cabeza `k = 6,4 mm`, largo `L = 35,0 mm` | `12` | `0,388 kg` |
| Arandela plana serie normal | **IRAM 5106 / ISO 7089** | `M10` (200 HV) | `Ø_ext = 20,0 mm`, `Ø_int = 10,5 mm`, `h = 2,0 mm` (1 sup. + 1 inf.) | `24` | `0,086 kg` |
| Tuerca hexagonal estilo 1 | **IRAM 5095 / ISO 4032** (núcleo ISO 724) | `M10` cl. 8 (`P = 1,50 mm`) | Entrecaras `s = 16,0 mm`, altura `m = 8,4 mm`, `d_1 = 8,38 mm` | `12` | `0,122 kg` |
- **Orientación de montaje:** Cabeza del tornillo hacia arriba (`+Z`, lado campana, asiento `Z = +11,53 mm` respecto al plano de junta), arandela superior (`+9,53..+11,53 mm`), ambas bridas (`-9,53..+9,53 mm`), arandela inferior (`-11,53..-9,53 mm`) y tuerca abajo (`-19,93..-11,53 mm`), sobresaliendo `+3,54 mm` (`≥ 2·P = 3,0 mm`).
- **Despejes geométricos verificados en Marimo y CAD:** despeje radial arandela ↔ pie de soldadura (`z = 5 mm`) = **`+10,0 mm`**; despeje vertical punta tornillo `M10×35` (`Z = 2226,53 mm`) sobre guías de carga = **`+56,5 mm`** y sobre compuerta de carga totalmente abierta (`+220 mm`, `Z = 2175,00 mm`) = **`+51,53 mm`**.

## 6. Subensamblajes Modulares y Verificación CAD
- **Subensamblajes independientes (cada uno con explotada viva `explosion = 0..1` y plano TechDraw IRAM A3 embebido):**
  - `ensamblajes/Subensamblaje_Cuerpo_Soldado_01.FCStd` (`Plano_Sub01_Cuerpo_Soldado`, `HC-SUB-01`, 4 símbolos IRAM 4536).
  - `ensamblajes/Subensamblaje_Campana_Soldada_02.FCStd` (`Plano_Sub02_Campana_Soldada`, `HC-SUB-02`, 2 símbolos IRAM 4536).
  - `ensamblajes/Subensamblaje_Buloneria_Brida_Virola_12.FCStd` (`Plano_Sub12_Buloneria_Brida_Virola`, `HC-SUB-12`, 48 piezas IRAM-ISO).
- **Coaxialidad recursiva verificada (`verificar_interfaces.py` en `Ensamblaje_Horno_Cubilote.FCStd`):**
  - `12/12` taladros `Brida_Virola_12` (`Sub_01_Cuerpo ↔ Sub_02_Campana`): `desv. máx = 0,0000 mm`.
  - `12/12` tornillos `ISO 4017` ↔ taladros `Brida_Virola_12`: `desv. máx = 0,0000 mm`.
  - `12/12` tuercas `ISO 4032` ↔ tornillos `ISO 4017`: `desv. máx = 0,0000 mm`.
  - **0 colisiones inesperadas** entre las `95` instancias sólidas del ensamblaje general (`8` ítems de primer nivel).
- **Plano de pieza embebido (`Plano_12_Brida_Virola`):** IRAM A3 con círculo DBC Tipo G, Corte A-A, **símbolo nativo IRAM 4536 de soldadura perimetral**, `5/5` cotas con toggle `ver_alias_cota`, `0` problemas AABB.
