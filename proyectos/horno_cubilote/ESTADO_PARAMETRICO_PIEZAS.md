# Estado de Conversión 100% Paramétrica de Piezas (`horno_cubilote`)

> **Regla de campaña:** En cada corrida se parametriza **exactamente una (1) pieza** (sólido CSG sin `BaseSTEP` + plano TechDraw IRAM embebido en el mismo `.FCStd` + conmutador `ver_alias_cota` + vistas de detalle), se actualiza esta tabla con `PROYECTO=horno_cubilote _herramientas/auditar_parametricidad.py` y se muestra el resultado en vivo en la sesión abierta de FreeCAD. Cuando todas las piezas estén `[x]`, se ejecuta el cierre de versión (`cierre-release-proyecto`) antes de fusionar a `main`.

## Resumen de Avance
- **Piezas 100% Completas (Sólido CSG + Plano Embebido + `ver_alias_cota`):** `11 / 11`
- **Piezas con Sólido CSG Paramétrico (sin `BaseSTEP`):** `11 / 11`
- **Piezas con `BaseSTEP` estático o sin expresiones CSG:** `0 / 11`
- **Siguiente pieza en cola (1 por corrida):** `NINGUNA (100% COMPLETADO)`

## Tabla Checklist de Piezas

| # | Checklist | Pieza (`.FCStd`) | Grupo | Sin `BaseSTEP` | Sólido CSG (`expr`) | Plano Embebido | Toggle `ver_alias_cota` | Script Generador |
| :-: | :-: | :--- | :---: | :-: | :-: | :-: | :-: | :--- |
| 1 | [x] | `Aro_Fondo_04.FCStd` | Nominal 1:1 | [x] | [x] (2) | [x] (1 hoja) | [x] (4/4 cotas) | `generar_aro_fondo_04.py` |
| 2 | [x] | `Bisagra_Fondo_06.FCStd` | Nominal 1:1 | [x] | [x] (11) | [x] (1 hoja) | [x] (7/7 cotas) | `generar_bisagra_fondo_06.py` |
| 3 | [x] | `Caja_Viento_Toberas_09.FCStd` | Nominal 1:1 | [x] | [x] (6) | [x] (1 hoja) | [x] (3/3 cotas) | `generar_caja_viento_toberas_09.py` |
| 4 | [x] | `Campana_Chimenea_02.FCStd` | Nominal 1:1 | [x] | [x] (2) | [x] (1 hoja) | [x] (8/8 cotas) | `generar_campana_chimenea_02.py` |
| 5 | [x] | `Canal_Colada_07.FCStd` | Nominal 1:1 | [x] | [x] (3) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_canal_colada_07.py` |
| 6 | [x] | `Canal_Escoriadero_08.FCStd` | Nominal 1:1 | [x] | [x] (3) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_canal_escoriadero_08.py` |
| 7 | [x] | `Cuerpo_Cubilote_01.FCStd` | Nominal 1:1 | [x] | [x] (7) | [x] (1 hoja) | [x] (11/11 cotas) | `generar_cuerpo_cubilote_01.py` |
| 8 | [x] | `Guia_Puerta_Carga_11.FCStd` | Nominal 1:1 | [x] | [x] (2) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_guia_puerta_carga_11.py` |
| 9 | [x] | `Pata_Soporte_03.FCStd` | Nominal 1:1 | [x] | [x] (3) | [x] (1 hoja) | [x] (5/5 cotas) | `generar_pata_soporte_03.py` |
| 10 | [x] | `Puerta_Fondo_05.FCStd` | Nominal 1:1 | [x] | [x] (4) | [x] (1 hoja) | [x] (6/6 cotas) | `generar_puerta_fondo_05.py` |
| 11 | [x] | `Tapa_Boca_Carga_10.FCStd` | Nominal 1:1 | [x] | [x] (7) | [x] (1 hoja) | [x] (3/3 cotas) | `generar_tapa_boca_carga_10.py` |
