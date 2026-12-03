---
id: 20261203-comparativa-cubilotes-didacticos-construidos
tipo: nota_atomica
temas: [cubilote, diseno-mecanico, escalado, benchmark]
estado: verificado
fuentes:
  - referencia: "Tesis EPN Quito (2009) — [[fuente-cubilote-ingenieria-mecanica]]"
    pagina: "pp. 47–86, 178–179"
  - referencia: "Tesis UNAM México (1992) — [[fuente-cubilote-ingenieria-quimica]]"
    pagina: "pp. 58–73, 87–90"
  - referencia: "Capello — [[fuente-tecnologia-fundicion-capello]]"
    pagina: "Cap. XII, Tabla XIX"
  - referencia: "Requisitos Prof. Bayona — [[requisitos-prof-bayona]]"
    pagina: "apunte de cátedra"
---

# Comparativa de Cubilotes Didácticos Construidos vs. Diseño Objetivo

Contraste directo entre dos hornos de cubilote didácticos **construidos y probados en caliente** (`EPN 2009` y `UNAM 1992`), el prototipo CAD actual (`ensamblaje3`) y la memoria preliminar en Marimo ([[MC_01_Demo_Integral_Cubilote]]).

| Parámetro | EPN Quito (2009) | UNAM México (1992) | Prototipo CAD actual | Demo Marimo (`2 HP`) |
|---|---|---|---|---|
| **Diámetro interno ($D_i$)** | `230 mm` | `254 mm` | `800 mm` *(excede 2 HP)* | `243 mm` |
| **Diámetro exterior ($D_e$)** | `480 mm` | `508 mm` (caño `20"`) | `970 mm` | `377 mm` |
| **Espesor chapa carcasa** | `3 mm` (`3–5 mm` rec.) | `12,7 mm` (tubo comercial) | `10 mm` *(bug `e_acero/2`)* | `3,2 mm` |
| **Revestimiento refractario** | `97 mm` mortero + `25 mm` diatomita | `114 mm` ladrillo + cemento | `75 mm` (sin dilatación) | `64 mm` |
| **Altura total a boca carga** | `1380 mm` (`6·Di`) | `2040 mm` (`4,5·Di + 900`) | `1600 mm` (`2·Di`) | `~1100–1300 mm` |
| **Altura crisol (piquera→toberas)** | `180 mm` (`0,8·Di`) | `305–380 mm` (`1,2–1,5·Di`) | `874 mm` *(muy alto)* | `200–300 mm` |
| **Cantidad y área de toberas** | `4` toberas (`20 %·F`) | `6` toberas (`16,7 %·F`) | `20×Ø20` (`1,25 %·F` ⚠️) | `4` toberas (`~20 %·F`) |
| **Caja de viento** | Anular c/entrada tangencial | Rectangular (`85×213 mm`, `2,14·Att`) | Toroide `Ø89` (`R=724 mm`) | Anular rectangular |
| **Aire de soplado** | Precalentado `300 °C` (GLP) | Aire frío (falló `1 HP`, subieron potencia) | Sin definir (VFD `2 HP`) | Aire frío (Chicago Blower `≤2 HP`) |
| **Capacidad estimada** | Didáctico intermitente | `~100 kg/h` (`37 kg`/picada) | `~4 t/h` *(industrial)* | `~100–250 kg/h` |

## Conclusiones para nuestro proyecto
1. **Validación de escala:** Tanto EPN (`Ø230 mm`) como UNAM (`Ø254 mm`) demuestran experimentalmente que un cubilote didáctico de **`Ø230–300 mm`** funde hierro gris real y es operable en laboratorio universitario, a diferencia del `Ø800 mm` industrial (que exige ~`12–15 CV` y toneladas de carga).
2. **Toberas y caja de viento:** La convergencia es total entre Capello, EPN y UNAM: **`4` a `6` toberas** sumando **`16–25 %`** del área de crisol, alimentadas por una **caja de viento anular rectangular** (`A_cv ≈ 2·A_tt`) con entrada **tangencial**.
3. **Espesor de carcasa:** Para hornos chicos basta chapa rolada de **`3,2–4,75 mm`** (EPN usó `3 mm`), salvo que se aproveche un caño comercial existente como hizo la UNAM (`20"` Sch).

## Enlaces
- [[fuente-cubilote-ingenieria-mecanica]]
- [[fuente-cubilote-ingenieria-quimica]]
- [[MC_01_Demo_Integral_Cubilote]]
- [[dudas-abiertas-diseno-mecanico-y-proceso]]
- [[MOC_Diseno_Mecanico_y_Proyecto]]
