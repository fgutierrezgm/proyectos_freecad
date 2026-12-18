---
id: MC_01_Demo_Integral_Cubilote
tipo: memoria-calculo-espejo
proyecto: horno_cubilote
script_marimo: "calculos/01_demo_integral_cubilote.py"
actualizado: "2026-12-17T22:24:38"
estado: calculado
---

# MC-01: Predimensionamiento Geométrico, Toberas, Soplador y Constructivo del Cubilote Didáctico

> [!NOTE] Nota generada automáticamente desde Marimo
> Fuente ejecutable: `proyectos/horno_cubilote/calculos/01_demo_integral_cubilote.py`.
> Fundamentos vinculados: [[altura-puerta-carga-cubilote]], [[altura-y-distribucion-toberas]], [[chimenea-y-arrestallamas]], [[comparativa-cubilotes-didacticos-construidos]], [[dec-orificio-sangrado-20-40mm]], [[dec-tapa-carga-guillotina]], [[dudas-abiertas-diseno-mecanico-y-proceso]], [[esbeltez-altura-util-cubilote]], [[escoriadero-nivel-y-operacion]], [[fuente-catalogo-chicago-blower]], [[fuente-cubilote-ingenieria-mecanica]], [[fuente-cubilote-ingenieria-quimica]], [[fuente-tecnologia-fundicion-capello]], [[geometria-solera-cama-arena]], [[ladrillos-refractarios-cuna-silicosos]], [[lecciones-arranque-operacion-cubilotes-pequenos]], [[partes-funcionales-cubilote]], [[precalentamiento-aire-y-cuba-desmontable-didactico]], [[presion-soplado-ventiladores]], [[relacion-area-toberas]], [[requisitos-prof-bayona]], [[velocidad-aire-toberas]]

## Parámetros Exportados hacia FreeCAD

| Alias CAD | Descripción | Valor Teórico | Valor Adoptado | Criterio / Estándar Comercial | Fundamento Atómico |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `d_int_crisol` | Diámetro interno libre del revestimiento refractario (Capello T. XIX: hasta 1600 mm) | — | **290.00 mm** | Directo de cálculo | [[comparativa-cubilotes-didacticos-construidos]] |
| `esbeltez_cuba` | Relación de esbeltez útil H_util / D_int (Capello T. XIX: 5,0–7,0) | — | **5.00 ** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `r_tob_objetivo` | Relación teórica objetivo A_tob / A_horno (rango clásico 0,15–0,25) | — | **0.20 ** | Directo de cálculo | [[relacion-area-toberas]] |
| `q_esp_aire` | Caudal específico de aire comburente por m² de sección de crisol | — | **146.00 m³/(min·m²)** | Directo de cálculo | [[velocidad-aire-toberas]] |
| `p_variador_hp` | Potencia nominal del variador de velocidad configurado | — | **2.00 HP** | 2 HP (1,5 kW — disponible cátedra) | [[fuente-catalogo-chicago-blower]] |
| `dp_soplado_mmca` | Presión estática de soplado adoptada (Capello T. XIX: 200–1100 mmCA) | — | **400.00 mmCA** | Directo de cálculo | [[presion-soplado-ventiladores]] |
| `d_salida_ventilador` | Diámetro equivalente de boca expelente del ventilador (Capello p. 206: A_tob ≥ 2×A_sal) | — | **80.00 mm** | Directo de cálculo | [[fuente-tecnologia-fundicion-capello]] |
| `angulo_toberas` | Inclinación descendente de toberas hacia el interior [deg] (Capello p. 206, anti-reflujo) | — | **5.00 ** | Directo de cálculo | [[fuente-tecnologia-fundicion-capello]] |
| `esp_refractario` | Espesor radial de pared refractaria | — | **64.00 mm** | Ladrillo refractario de canto / 1/4 (64 mm) | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `esp_arena_dilatacion` | Holgura radial de arena seca para dilatación térmica del refractario | — | **15.00 mm** | Directo de cálculo | [[ladrillos-refractarios-cuna-silicosos]] |
| `esp_chapa_virola` | Espesor radial de chapa de acero de la carcasa exterior | — | **3.20 mm** | Chapa LAC 1/8" (3.20 mm) | [[comparativa-cubilotes-didacticos-construidos]] |
| `d_int_virola` | Diámetro interior de la virola metálica (D_int + 2*(refractario + arena)) | — | **448.00 mm** | Directo de cálculo | [[comparativa-cubilotes-didacticos-construidos]] |
| `d_ext_virola` | Diámetro exterior nominal de la virola metálica (incluye junta de arena) | — | **454.40 mm** | Directo de cálculo | [[comparativa-cubilotes-didacticos-construidos]] |
| `h_crisol` | Altura desde solera Z=0 hasta eje de toberas (<= 1.5*D_int) | — | **280.00 mm** | Directo de cálculo | [[lecciones-arranque-operacion-cubilotes-pequenos]] |
| `h_util_cuba` | Altura útil desde eje de toberas hasta borde inferior de boca de carga | — | **1450.00 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `a_boca_carga` | Cota Z inferior de la boca de carga (h_crisol + h_util_cuba) | — | **1730.00 mm** | Directo de cálculo | [[altura-puerta-carga-cubilote]] |
| `l_boca_carga` | Lado de la abertura cuadrada de carga y compuerta (~0.75*D_int) | — | **220.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `l_cubilote` | Altura total de la virola (a_boca_carga + l_boca_carga + 250 mm; TP Cátedra: 2000–3000 mm) | — | **2250.00 mm** | Directo de cálculo | [[requisitos-prof-bayona]] |
| `h_total_estructura` | Altura total ensamblada desde piso hasta tope de campana (h_patas + l_cubilote + l_campana) | — | **3185.00 mm** | Directo de cálculo | [[requisitos-prof-bayona]] |
| `n_toberas` | Cantidad de toberas radiales equiespaciadas (4–12 según diámetro, orientadas a 180°/n) | — | **4.00 ** | Directo de cálculo | [[relacion-area-toberas]] |
| `d_int_tobera` | Diámetro interno efectivo de cada tobera | 64.85 mm | **62.70 mm** | Caño 2 1/2" Sch 40 (IRAM 2502) | [[relacion-area-toberas]] |
| `d_ext_tobera` | Diámetro exterior del caño de tobera (alojamiento en virola) | — | **73.00 mm** | Caño 2 1/2" Sch 40 (IRAM 2502) | [[relacion-area-toberas]] |
| `l_tobera` | Longitud libre radial de cada caño de tobera entre virola y caja de viento | — | **120.00 mm** | Directo de cálculo | [[altura-y-distribucion-toberas]] |
| `a_caja_viento` | Sección transversal mínima caja de viento (2.15 * A_tob) | — | **265.54 cm^2** | Directo de cálculo | [[fuente-cubilote-ingenieria-quimica]] |
| `d_conducto_aire` | Diámetro mínimo conducto tangencial de entrada de aire (1.15 * A_tob) | — | **134.48 mm** | Directo de cálculo | [[fuente-cubilote-ingenieria-mecanica]] |
| `e_caja_viento` | Espesor de pared del colector/caja de viento | — | **3.20 mm** | Chapa LAC 1/8" (3.20 mm) | [[fuente-cubilote-ingenieria-quimica]] |
| `p_soplador_hp` | Potencia estimada en eje del ventilador (400 mmCA, η=60%, variador 2 HP) | — | **1.41 HP** | Directo de cálculo | [[fuente-catalogo-chicago-blower]] |
| `d_colada` | Diámetro interior de la piquera / boca de colada (-Y) | — | **30.00 mm** | Directo de cálculo | [[dec-orificio-sangrado-20-40mm]] |
| `l_canal_colada` | Longitud inclinada del canal de colada | — | **150.00 mm** | Directo de cálculo | [[dec-orificio-sangrado-20-40mm]] |
| `angulo_colada` | Inclinación descendente del canal de colada (grados) | — | **10.00 ** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `e_canal` | Espesor radial de pared de los canales de colada y escoriadero | — | **4.00 mm** | Directo de cálculo | [[dec-orificio-sangrado-20-40mm]] |
| `a_escoriadero` | Cota Z inferior del escoriadero (+X, ~135 mm debajo del eje de toberas) | — | **120.00 mm** | Directo de cálculo | [[escoriadero-nivel-y-operacion]] |
| `d_escoriadero` | Diámetro interior del orificio y canal de escoriadero (+X) | — | **45.00 mm** | Directo de cálculo | [[escoriadero-nivel-y-operacion]] |
| `l_canal_escoriadero` | Longitud inclinada del canal de escoriadero | — | **150.00 mm** | Directo de cálculo | [[escoriadero-nivel-y-operacion]] |
| `angulo_escoriadero` | Inclinación descendente del canal de escoriadero (grados) | — | **10.00 ** | Directo de cálculo | [[escoriadero-nivel-y-operacion]] |
| `lado_abertura_fondo` | Lado de la abertura cuadrada inferior (inscrita en D_int; recorte aprovechado para las 2 puertas) | — | **200.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `e_tapa_fondo` | Espesor del chapón compartido por aro de fondo y ambas puertas rectangulares | — | **12.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `d_oreja_fondo` | Distancia X desde borde de encuentro central hasta la horquilla de traba | — | **30.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `l_bisagra_fondo` | Largo comercial bisagra munición soldable (75×75×3 mm AR, 2 por hoja) | — | **75.00 mm** | Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR) | [[geometria-solera-cama-arena]] |
| `l_planchuela_bisagra` | Semiancho de ala comercial desde eje del perno (75/2 = 37.5 mm) | — | **37.50 mm** | Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR) | [[geometria-solera-cama-arena]] |
| `e_planchuela_bisagra` | Espesor comercial de chapa de ala reforzada (3.0 mm) | — | **3.00 mm** | Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR) | [[geometria-solera-cama-arena]] |
| `r_vastago_bisagra` | Radio exterior del nudo/barril comercial (Ø14 mm) | — | **7.00 mm** | Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR) | [[geometria-solera-cama-arena]] |
| `d_perno_bisagra` | Diámetro nominal del perno pasante de acero SAE 1045 (Ø8 mm) | — | **8.00 mm** | Bisagra Munición Ala Soldable 75×75×3 mm (Herrero AR) | [[geometria-solera-cama-arena]] |
| `e_arandela_bisagra` | Espesor de cada arandela/munición antifricción de bronce SAE 841 (×4) | — | **1.00 mm** | Arandela Bronce SAE 841 Ø14/Ø8.2×1 mm | [[geometria-solera-cama-arena]] |
| `h_patas` | Altura libre vertical bajo el aro de fondo para abatir puertas y operar | — | **500.00 mm** | Directo de cálculo | [[partes-funcionales-cubilote]] |
| `d_patas` | Diámetro exterior de cada pata inclinada (Caño 1 1/2" Sch 40 IRAM 2502) | — | **48.30 mm** | Caño 1 1/2" Sch 40 (IRAM 2502) | [[partes-funcionales-cubilote]] |
| `d_base_patas` | Diámetro de circunferencia de apoyo superior de las 4 patas bajo aro (d_ext_virola - d_patas) | — | **406.10 mm** | Directo de cálculo | [[partes-funcionales-cubilote]] |
| `d_piso_patas` | Diámetro de circunferencia de apoyo de las 4 patas en piso (inclinación 11,31°) | — | **606.10 mm** | Directo de cálculo | [[partes-funcionales-cubilote]] |
| `d_chimenea` | Diámetro interior de salida superior de la campana hacia chimenea (~0.55*D_int) | — | **160.00 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `l_campana` | Altura axial de la campana cónica de transición | — | **350.00 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `e_campana` | Espesor de chapa de la campana cónica | — | **3.20 mm** | Chapa LAC 1/8" (3.20 mm) | [[chimenea-y-arrestallamas]] |
| `h_pollera_campana` | Pollera cilíndrica inferior de campana para soldadura perimetral de Brida_Virola_12 | — | **25.00 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `h_cuello_chimenea` | Cuello cilíndrico superior de campana para soldadura perimetral de Brida_Chimenea_13 | — | **60.00 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `h_total_campana` | Altura total de Campana_Chimenea_02 (pollera + cono + cuello superior) | — | **435.00 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `holgura_calce_brida` | Holgura radial de calce deslizante (slip-on) entre virola/conducto y brida para soldadura perimetral | — | **0.25 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `e_brida_virola` | Espesor de chapa mecanizada de Brida_Virola_12 (Chapa LAC 3/8" / 1/2" — soldada a virola y campana) | — | **9.53 mm** | Chapa LAC 3/8" (9.53 mm) | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `ancho_brida_virola` | Ancho radial de la corona de Brida_Virola_12 (desde Øext virola hasta Øext brida) | — | **50.00 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `d_int_brida_virola` | Diámetro interior de calce slip-on de Brida_Virola_12 (soldada perimetralmente a virola/campana) | — | **454.90 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `d_ext_brida_virola` | Diámetro exterior de Brida_Virola_12 (par desmontable virola ↔ campana) | — | **554.40 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `dbc_brida_virola` | Diámetro del círculo de centros de bulones (DBC) de Brida_Virola_12 | — | **504.40 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `n_bulones_brida_virola` | Cantidad de bulones pasantes en la unión desmontable Brida_Virola_12 | — | **12.00 ** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `d_bulon_brida_virola` | Diámetro nominal de bulonería paso grueso cl. 8.8 en Brida_Virola_12 (M10 / M12) | — | **10.00 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `d_agujero_brida_virola` | Diámetro de taladros pasantes ISO 273 serie media en Brida_Virola_12 | — | **11.00 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `ang_desfase_bulones_virola` | Desfase angular inicial de bulones en Brida_Virola_12 [deg] (despeja ejes y puerta de carga) | — | **15.00 ** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `cateto_soldadura_brida` | Cateto z de soldadura de filete perimetral continua en Brida_Virola_12 (IRAM 4536 / E7018) | — | **5.00 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `paso_bulon_virola` | Paso de rosca métrica gruesa ISO 68-1 / IRAM 5030 del bulón de Brida_Virola_12 | — | **1.50 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `l_bulon_brida_virola` | Longitud normalizada de bulón hexagonal ISO 4017 / IRAM 5094 (2*e_brida + 2*arandela + tuerca + >=2P) | — | **35.00 mm** | Tornillo Hex M10×35 cl. 8.8 (IRAM 5094 / ISO 4017) | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `s_hex_bulon_virola` | Entrecaras s normalizado de cabeza y tuerca hexagonal (IRAM 5094/5095 — ISO 4017/4032) | — | **16.00 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `k_cabeza_bulon_virola` | Altura de cabeza hexagonal k según IRAM 5094 / ISO 4017 | — | **6.40 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `m_tuerca_virola` | Altura de tuerca hexagonal m según IRAM 5095 / ISO 4032 (clase 8) | — | **8.40 mm** | Tuerca Hex M10 cl. 8 (IRAM 5095 / ISO 4032) | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `d_nucleo_tuerca_virola` | Diámetro menor (núcleo) de rosca interior tuerca según ISO 724 / IRAM 5030 | — | **8.38 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `d_ext_arandela_virola` | Diámetro exterior d2 de arandela plana serie normal IRAM 5106 / ISO 7089 | — | **20.00 mm** | Arandela Plana M10 200 HV (IRAM 5106 / ISO 7089) | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `d_int_arandela_virola` | Diámetro interior d1 de arandela plana serie normal IRAM 5106 / ISO 7089 | — | **10.50 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `h_arandela_virola` | Espesor h de arandela plana serie normal IRAM 5106 / ISO 7089 | — | **2.00 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `r_dbc_brida_virola` | Radio del círculo de centros de bulones (dbc_brida_virola / 2) | — | **252.20 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `z_arandela_sup_virola` | Cota Z de apoyo arandela superior ISO 7089 respecto a LCS_Plano_Junta (+e_brida) | — | **9.53 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `z_asiento_cabeza_bulon` | Cota Z de apoyo bajo cabeza tornillo ISO 4017 respecto a LCS_Plano_Junta (+e_brida + h_arandela) | — | **11.53 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `z_arandela_inf_virola` | Cota Z base arandela inferior ISO 7089 respecto a LCS_Plano_Junta (-(e_brida + h_arandela)) | — | **-11.53 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `z_asiento_tuerca_virola` | Cota Z base tuerca ISO 4032 respecto a LCS_Plano_Junta (-(e_brida + h_arandela + m_tuerca)) | — | **-19.93 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `e_brida_chimenea` | Espesor de chapa de Brida_Chimenea_13 (Chapa LAC 1/4" — soldada al cuello superior) | — | **6.35 mm** | Chapa LAC 1/4" (6.35 mm) | [[chimenea-y-arrestallamas]] |
| `ancho_brida_chimenea` | Ancho radial de la corona de Brida_Chimenea_13 | — | **40.00 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `d_int_brida_chimenea` | Diámetro interior de calce slip-on de Brida_Chimenea_13 (soldada al cuello de Campana_02) | — | **166.90 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `d_ext_brida_chimenea` | Diámetro exterior de Brida_Chimenea_13 (acople desmontable chimenea / arrestallamas) | — | **246.40 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `dbc_brida_chimenea` | Diámetro del círculo de centros de bulones (DBC) de Brida_Chimenea_13 | — | **206.40 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `n_bulones_brida_chimenea` | Cantidad de bulones pasantes en Brida_Chimenea_13 | — | **8.00 ** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `d_bulon_brida_chimenea` | Diámetro nominal de bulonería M8 cl. 8.8 en Brida_Chimenea_13 | — | **8.00 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `d_agujero_brida_chimenea` | Diámetro de taladros pasantes ISO 273 serie media en Brida_Chimenea_13 | — | **9.00 mm** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `ang_desfase_bulones_chimenea` | Desfase angular inicial de bulones en Brida_Chimenea_13 [deg] | — | **22.50 ** | Directo de cálculo | [[chimenea-y-arrestallamas]] |
| `e_brida_aire` | Espesor de chapa de Brida_Entrada_Aire_14 (Chapa LAC 1/4" — soldada al conducto tangencial) | — | **6.35 mm** | Chapa LAC 1/4" (6.35 mm) | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `ancho_brida_aire` | Ancho radial de la corona de Brida_Entrada_Aire_14 | — | **40.00 mm** | Directo de cálculo | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `d_int_brida_aire` | Diámetro interior de calce slip-on de Brida_Entrada_Aire_14 (soldada a Caja_Viento_09) | — | **141.38 mm** | Directo de cálculo | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `d_ext_brida_aire` | Diámetro exterior de Brida_Entrada_Aire_14 (acople desmontable a soplador / precalentador) | — | **220.88 mm** | Directo de cálculo | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `dbc_brida_aire` | Diámetro del círculo de centros de bulones (DBC) de Brida_Entrada_Aire_14 | — | **180.88 mm** | Directo de cálculo | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `n_bulones_brida_aire` | Cantidad de bulones pasantes en Brida_Entrada_Aire_14 | — | **8.00 ** | Directo de cálculo | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `d_bulon_brida_aire` | Diámetro nominal de bulonería M8 cl. 8.8 en Brida_Entrada_Aire_14 | — | **8.00 mm** | Directo de cálculo | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `d_agujero_brida_aire` | Diámetro de taladros pasantes ISO 273 serie media en Brida_Entrada_Aire_14 | — | **9.00 mm** | Directo de cálculo | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `ang_desfase_bulones_aire` | Desfase angular inicial de bulones en Brida_Entrada_Aire_14 [deg] | — | **22.50 ** | Directo de cálculo | [[precalentamiento-aire-y-cuba-desmontable-didactico]] |
| `cateto_soldadura_brida_sec` | Cateto z de soldadura de filete perimetral en bridas secundarias 13 y 14 (IRAM 4536 / E7018) | — | **4.00 mm** | Directo de cálculo | [[dudas-abiertas-diseno-mecanico-y-proceso]] |
| `e_tapa_carga` | Espesor de chapa de la compuerta de carga (Chapa LAC 1/4" anti-alabeo) | — | **6.35 mm** | Chapa LAC 1/4" (6.35 mm) | [[dec-tapa-carga-guillotina]] |
| `dx_agarre_carga` | Desplazamiento lateral (-X) del pomo de agarre en la compuerta de carga | — | **65.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `luz_guia_carga` | Luz interior del canal U de guía vertical (e_tapa_carga + holgura térmica) | — | **10.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `l_guia_carga` | Longitud total de cada guía vertical de puerta de carga (2 * l_boca_carga) | — | **440.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `holgura_axial` | Holgura axial por lado entre nudillo y arandela de bronce | — | **0.25 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `holgura_perno` | Holgura radial entre perno y alojamiento de nudillo (anti-engrane) | — | **0.20 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `d_taladro_ala` | Diámetro taladro fijación M6 o soldadura tapón en alas de bisagra (×2) | — | **6.50 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `d_cabeza_perno` | Diámetro exterior cabezas tope del perno comercial de bisagra | — | **12.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `h_cabeza_perno` | Altura axial de cada cabeza terminal del perno de bisagra | — | **3.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `holgura_cabeza` | Holgura axial entre cabeza del perno y nudillo extremo | — | **0.20 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `holgura_arandela` | Holgura radial interior de arandela de bronce respecto al perno | — | **0.15 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `ancho_traba` | Ancho exterior (Y) de la horquilla de traba inferior de puerta | — | **32.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `alto_traba` | Altura exterior (Z) de la horquilla de traba bajo la puerta | — | **14.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `e_traba` | Espesor de pared de la horquilla de traba inferior reforzada | — | **4.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `prof_traba` | Ancho axial (X) de la horquilla de traba inferior | — | **12.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `l_boca_aire` | Longitud del tramo tangencial de entrada de aire desde soplador (despeja Brida_Entrada_Aire_14) | — | **460.00 mm** | Directo de cálculo | [[fuente-catalogo-chicago-blower]] |
| `l_agarre` | Longitud radial total del pomo de agarre de compuerta de carga | — | **50.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `d_agarre_ext` | Diámetro exterior de base y cabeza del pomo de agarre | — | **36.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `d_agarre_cint` | Diámetro de cintura del pomo de agarre | — | **22.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `ala_guia` | Profundidad libre interior de las alas del perfil U guía | — | **15.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `e_guia` | Espesor de pared del perfil U plegado de guía vertical | — | **3.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `e_tope` | Espesor del tope inferior soldado en cada guía vertical | — | **5.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `r2_toro_caja_viento` | Radio transversal de sección del colector toroidal (sqrt(A_cv/pi)) | — | **91.94 mm** | Directo de cálculo | [[fuente-cubilote-ingenieria-quimica]] |
| `r1_toro_caja_viento` | Radio mayor al eje del colector toroidal (R_ext+l_tob+r2-10) | — | **429.14 mm** | Directo de cálculo | [[fuente-cubilote-ingenieria-quimica]] |
| `ang_desfase_toberas` | Desfase angular de la corona de toberas [deg] (despeja piquera y escoria) | — | **45.00 ** | Directo de cálculo | [[altura-y-distribucion-toberas]] |
| `r_base_patas` | Radio de apoyo superior de las 4 patas bajo Aro_Fondo_04 | — | **203.05 mm** | Directo de cálculo | [[partes-funcionales-cubilote]] |
| `xy_pata_diag` | Coordenada X/Y de apoyo de las 4 patas a 45°/135°/225°/315° | — | **143.58 mm** | Directo de cálculo | [[partes-funcionales-cubilote]] |
| `gap_arandela_bisagra` | Intersticio axial entre nudillos de bisagra comercial (arandela + 2*holgura) | — | **1.50 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `l_nudillo_bisagra` | Longitud axial de cada uno de los 5 nudillos de la bisagra comercial | — | **13.80 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `dy_arandela_1` | Posición Y relativa arandela bronce #1 respecto a LCS_Eje_Giro | — | **-22.95 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `dy_arandela_2` | Posición Y relativa arandela bronce #2 respecto a LCS_Eje_Giro | — | **-7.65 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `dy_arandela_3` | Posición Y relativa arandela bronce #3 respecto a LCS_Eje_Giro | — | **7.65 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `dy_arandela_4` | Posición Y relativa arandela bronce #4 respecto a LCS_Eje_Giro | — | **22.95 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `x_eje_bisagra_fondo` | Posición ±X del eje de bisagra y borde de abertura cuadrada | — | **100.00 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `y_montaje_bisagra_fondo` | Posición ±Y de montaje de cada par de bisagras en borde de puerta | — | **55.50 mm** | Directo de cálculo | [[geometria-solera-cama-arena]] |
| `ang_borde_boca_carga` | Ángulo tangente del borde de la compuerta curva sobre virola [deg] | — | **28.96 ** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `dy_tapa_carga` | Despeje radial exterior de compuerta de carga respecto a virola | — | **21.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `pen_canal_guia` | Penetración del borde de la compuerta dentro del canal U de guía | — | **5.00 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `gx_guia_carga` | Coordenada ±X de montaje de guías verticales respecto a LCS_Boca_Carga | — | **105.62 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |
| `gy_guia_carga` | Coordenada Y de montaje de guías verticales respecto a LCS_Boca_Carga | — | **-8.63 mm** | Directo de cálculo | [[dec-tapa-carga-guillotina]] |

## Croquis Técnico Paramétrico
![[MC_01_Demo_Integral_Cubilote_croquis.svg]]

## Flujo y Verificación
```mermaid
flowchart LR
S["Soplador (1.41 / 2 HP)<br/>Q = 9.64 m³/min"] --> C["Caño 2 1/2″ Sch 40 (IRAM 2502)<br/>4 × Ø62.7 mm (5.0°↓) · k=2.46×"]
C --> Z["Zona de Fusión<br/>v = 13.0 m/s"]
style S fill:#222e27,stroke:#98c379,color:#d7dce5,stroke-width:2px
style C fill:#262a32,stroke:#56b6c2,color:#d7dce5,stroke-width:1.5px
style Z fill:#222e27,stroke:#98c379,color:#d7dce5,stroke-width:2px
```
