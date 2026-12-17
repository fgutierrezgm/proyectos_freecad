# Estado de Conversión 100% Paramétrica de Piezas (`horno_cubilote`)

> **Regla de campaña:** En cada corrida se parametriza **exactamente una (1) pieza** (sólido CSG sin `BaseSTEP` + plano TechDraw IRAM embebido en el mismo `.FCStd` + conmutador `ver_alias_cota` + vistas de detalle), se actualiza esta tabla con `PROYECTO=horno_cubilote _herramientas/auditar_parametricidad.py` y se muestra el resultado en vivo en la sesión abierta de FreeCAD. Cuando todas las piezas estén `[x]`, se ejecuta el cierre de versión (`cierre-release-proyecto`) antes de fusionar a `main`.

## Resumen de Avance
- **Piezas 100% Completas (Sólido CSG + Plano Embebido + `ver_alias_cota`):** `18 / 18`
- **Piezas con Sólido CSG Paramétrico (sin `BaseSTEP`):** `18 / 18`
- **Piezas con `BaseSTEP` estático o sin expresiones CSG:** `0 / 18`
- **Siguiente pieza en cola (1 por corrida):** `NINGUNA (100% COMPLETADO)`

## Tabla Checklist de Piezas

| # | Checklist | Pieza (`.FCStd`) | Grupo | Sin `BaseSTEP` | Sólido CSG (`expr`) | Plano Embebido | Toggle `ver_alias_cota` | Script Generador |
| :-: | :-: | :--- | :---: | :-: | :-: | :-: | :-: | :--- |
| 1 | [x] | `Aro_Fondo_04.FCStd` | Nominal 1:1 | [x] | [x] (2) | [x] (1 hoja) | [x] (4/4 cotas) | `generar_aro_fondo_04.py` |
| 2 | [x] | `Bisagra_06A_Hoja_Fija.FCStd` | Nominal 1:1 | [x] | [x] (10) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_bisagra_06a_hoja_fija.py` |
| 3 | [x] | `Bisagra_06B_Hoja_Movil.FCStd` | Nominal 1:1 | [x] | [x] (8) | [x] (1 hoja) | [x] (4/4 cotas) | `generar_bisagra_06b_hoja_movil.py` |
| 4 | [x] | `Bisagra_06C_Perno.FCStd` | Nominal 1:1 | [x] | [x] (3) | [x] (1 hoja) | [x] (4/4 cotas) | `generar_bisagra_06c_perno.py` |
| 5 | [x] | `Bisagra_06D_Arandela_Bronce.FCStd` | Nominal 1:1 | [x] | [x] (2) | [x] (1 hoja) | [x] (3/3 cotas) | `generar_bisagra_06d_arandela_bronce.py` |
| 6 | [x] | `Bisagra_Fondo_06.FCStd` | Nominal 1:1 | [x] | [x] (11) | [x] (1 hoja) | [x] (7/7 cotas) | `generar_bisagra_fondo_06.py` |
| 7 | [x] | `Brida_Chimenea_13.FCStd` | Nominal 1:1 | [x] | [x] (10) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_brida_chimenea_13.py` |
| 8 | [x] | `Brida_Entrada_Aire_14.FCStd` | Nominal 1:1 | [x] | [x] (10) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_brida_entrada_aire_14.py` |
| 9 | [x] | `Brida_Virola_12.FCStd` | Nominal 1:1 | [x] | [x] (14) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_brida_virola_12.py` |
| 10 | [x] | `Caja_Viento_Toberas_09.FCStd` | Nominal 1:1 | [x] | [x] (8) | [x] (1 hoja) | [x] (4/4 cotas) | `generar_caja_viento_toberas_09.py` |
| 11 | [x] | `Campana_Chimenea_02.FCStd` | Nominal 1:1 | [x] | [x] (6) | [x] (1 hoja) | [x] (8/8 cotas) | `generar_campana_chimenea_02.py` |
| 12 | [x] | `Canal_Colada_07.FCStd` | Nominal 1:1 | [x] | [x] (3) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_canal_colada_07.py` |
| 13 | [x] | `Canal_Escoriadero_08.FCStd` | Nominal 1:1 | [x] | [x] (3) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_canal_escoriadero_08.py` |
| 14 | [x] | `Cuerpo_Cubilote_01.FCStd` | Nominal 1:1 | [x] | [x] (7) | [x] (1 hoja) | [x] (12/12 cotas) | `generar_cuerpo_cubilote_01.py` |
| 15 | [x] | `Guia_Puerta_Carga_11.FCStd` | Nominal 1:1 | [x] | [x] (2) | [x] (1 hoja) | [x] (6/6 cotas) | `generar_guia_puerta_carga_11.py` |
| 16 | [x] | `Pata_Soporte_03.FCStd` | Nominal 1:1 | [x] | [x] (3) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_pata_soporte_03.py` |
| 17 | [x] | `Puerta_Fondo_05.FCStd` | Nominal 1:1 | [x] | [x] (3) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_puerta_fondo_05.py` |
| 18 | [x] | `Tapa_Boca_Carga_10.FCStd` | Nominal 1:1 | [x] | [x] (7) | [x] (1 hoja) | [x] (4/4 cotas) | `generar_tapa_boca_carga_10.py` |
