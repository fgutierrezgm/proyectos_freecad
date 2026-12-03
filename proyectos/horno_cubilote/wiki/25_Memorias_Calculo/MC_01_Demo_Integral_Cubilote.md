---
id: MC_01_Demo_Integral_Cubilote
tipo: memoria-calculo-espejo
proyecto: horno_cubilote
script_marimo: "calculos/01_demo_integral_cubilote.py"
actualizado: "2026-12-02T12:15:57"
estado: calculado
---

# MC-01: Predimensionamiento Geométrico y Toberas del Cubilote Didáctico

> [!NOTE] Nota generada automáticamente desde Marimo
> Fuente ejecutable: `proyectos/horno_cubilote/calculos/01_demo_integral_cubilote.py`.
> Fundamentos vinculados: [[esbeltez-altura-util-cubilote]], [[relacion-area-toberas]]

## Parámetros Exportados hacia FreeCAD

| Alias CAD | Descripción | Valor Teórico | Valor Adoptado | Criterio / Estándar Comercial | Fundamento Atómico |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `d_int_crisol` | Diámetro interno libre del revestimiento refractario | — | **243.00 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `esp_refractario` | Espesor radial de pared refractaria | — | **64.00 mm** | Ladrillo refractario de canto / 1/4 (64 mm) | [[esbeltez-altura-util-cubilote]] |
| `esp_chapa_virola` | Espesor de chapa de acero de la carcasa exterior | — | **3.20 mm** | Chapa LAC 1/8" (3.20 mm) | [[esbeltez-altura-util-cubilote]] |
| `d_ext_virola` | Diámetro exterior nominal de la virola metálica | — | **377.40 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `h_crisol` | Altura desde solera hasta eje de toberas | — | **280.00 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `h_util_cuba` | Altura útil desde eje de toberas hasta boca de carga | — | **886.95 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `n_toberas` | Cantidad de toberas radiales equiespaciadas | — | **4.00 ** | Directo de cálculo | [[relacion-area-toberas]] |
| `d_int_tobera` | Diámetro interno efectivo de cada tobera | 52.26 mm | **52.50 mm** | Caño 2" Sch 40 (IRAM 2502) | [[relacion-area-toberas]] |
| `d_ext_tobera` | Diámetro exterior del caño de tobera (alojamiento en virola) | — | **60.30 mm** | Caño 2" Sch 40 (IRAM 2502) | [[relacion-area-toberas]] |

## Croquis Técnico Paramétrico
![[MC_01_Demo_Integral_Cubilote_croquis.svg]]

## Flujo y Verificación
```mermaid
flowchart LR
S["Soplador<br/>Q = 6.72 m³/min"] --> C["Caño 2″ Sch 40 (IRAM 2502)<br/>4 × Øint 52.5 mm"]
C --> Z["Zona de Fusión<br/>v = 12.9 m/s"]
style S fill:#262a32,stroke:#61afef,color:#abb2bf,stroke-width:1.5px
style C fill:#262a32,stroke:#56b6c2,color:#abb2bf,stroke-width:1.5px
style Z fill:#26362b,stroke:#98c379,color:#d7dce5,stroke-width:2px
```
