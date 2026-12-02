---
id: MC_01_Demo_Integral_Cubilote
tipo: memoria-calculo-espejo
proyecto: horno_cubilote
script_marimo: "calculos/01_demo_integral_cubilote.py"
actualizado: "2026-12-02T00:23:02"
estado: calculado
---

# MC-01: Predimensionamiento Geométrico y Toberas del Cubilote Didáctico

> [!NOTE] Nota generada automáticamente desde Marimo
> Fuente ejecutable: `proyectos/horno_cubilote/calculos/01_demo_integral_cubilote.py`.
> Fundamentos vinculados: [[esbeltez-altura-util-cubilote]], [[relacion-area-toberas]]

## Parámetros Exportados hacia FreeCAD

| Alias CAD | Descripción | Valor Teórico | Valor Adoptado | Criterio / Estándar Comercial | Fundamento Atómico |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `d_int_crisol` | Diámetro interno libre del revestimiento refractario | — | **260.00 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `esp_refractario` | Espesor radial de pared refractaria | — | **64.00 mm** | Ladrillo refractario de canto / 1/4 (64 mm) | [[esbeltez-altura-util-cubilote]] |
| `esp_chapa_virola` | Espesor de chapa de acero de la carcasa exterior | — | **3.20 mm** | Chapa LAC 1/8" (3.20 mm) | [[esbeltez-altura-util-cubilote]] |
| `d_ext_virola` | Diámetro exterior nominal de la virola metálica | — | **394.40 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `h_crisol` | Altura desde solera hasta eje de toberas | — | **280.00 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `h_util_cuba` | Altura útil desde eje de toberas hasta boca de carga | — | **1092.00 mm** | Directo de cálculo | [[esbeltez-altura-util-cubilote]] |
| `n_toberas` | Cantidad de toberas radiales equiespaciadas | — | **4.00 ** | Directo de cálculo | [[relacion-area-toberas]] |
| `d_int_tobera` | Diámetro interno efectivo de cada tobera | 58.14 mm | **62.70 mm** | Caño 2 1/2" Sch 40 (IRAM 2502) | [[relacion-area-toberas]] |
| `d_ext_tobera` | Diámetro exterior del caño de tobera (alojamiento en virola) | — | **73.00 mm** | Caño 2 1/2" Sch 40 (IRAM 2502) | [[relacion-area-toberas]] |

## Croquis Técnico Paramétrico
![[MC_01_Demo_Integral_Cubilote_croquis.svg]]

## Flujo y Verificación
```mermaid
flowchart LR
S["Soplador<br/>Q = 5.04 m³/min"] --> C["Caño 2 1/2″ Sch 40 (IRAM 2502)<br/>4 × Øint 62.7 mm"]
C --> Z["Zona de Fusión<br/>v = 6.8 m/s"]
style Z fill:#fef3c7,stroke:#d97706,stroke-width:2px
```
