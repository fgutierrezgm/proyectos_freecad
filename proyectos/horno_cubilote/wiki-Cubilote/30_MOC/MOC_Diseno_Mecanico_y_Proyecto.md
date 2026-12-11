---
id: 20261202-moc-diseno-mecanico-y-proyecto
tipo: moc
temas: [cubilote, diseno-mecanico, toberas, cad, proyecto]
estado: verificado
fuentes:
  - referencia: "Apunte central Horno de cubilote.md ([[fuente-apunte-horno-de-cubilote]])"
    archivo: "/home/fgutierrez/obsidian/F/Ms1/Horno de cubilote.md"
    pagina: "líneas 1–12, 43–59, 62, 81–83"
  - referencia: "Memoria de cálculo demo MC_01_Demo_Integral_Cubilote"
    archivo: "proyectos/horno_cubilote/wiki/25_Memorias_Calculo/MC_01_Demo_Integral_Cubilote.md"
    pagina: "líneas 1–42"
---

# Sub-MOC: Diseño Mecánico, Dimensionamiento y Gestión del Proyecto

Mapa temático orientado a **Proyecto / Diseño Mecánico, Marimo y FreeCAD** (regreso al índice maestro: [[MOC_Horno_Cubilote]]; contraparte metalúrgica: [[MOC_Metalurgia_y_Termoquimica]]).

## 1. Requisitos, Proveedores, Decisiones y Escala del Proyecto
- [[requisitos-prof-bayona]] — Ladrillos refractarios de cuña silicosos, $\varnothing \pm 800\text{ mm}$ y `10–12 mm` pared, mortero, ventilador radial, variador `2 HP`, analizador `CO2/CO/NOX`, consumibles y presupuesto.
- [[proveedores-y-presupuesto]] — Proveedores locales (`Chacarita guillén calle Salas`, `Chicago lower tienda`, `insumos de calderas`) y estructura presupuestaria obligatoria en **ARS, USD y litros de diésel**.
- [[dec-orificio-sangrado-20-40mm]] — Decisión cerrada: boca de colada en `20–40 mm`.
- [[dec-tapa-carga-guillotina]] — Decisión cerrada: tapa de puerta de carga tipo guillotina.
- [[dudas-abiertas-diseno-mecanico-y-proceso]] — Escala (`±800 mm` vs `243 mm`), ventilador radial, aire frío vs caliente, antecrisol/forja dual, secciones desmontables, bisagra/cierre de solera, ventanas Pyrex, previsión Cu/Al y verificación frente a Capello.
- [[comparativa-tipos-hornos]] — Criterios constructivos y de alcance de aleaciones frente a otros hornos.

## 2. Arquitectura Funcional, Geometría y Refractarios
- [[partes-funcionales-cubilote]] — Zonas constructivas según *Hilly & Chaussin* (pp. 130–131): crisol, obra, toberas, cuba (cilíndrica) y tragante con chimenea (`FIG. XI, 2` y `FIG. XI, 3`).
- [[ladrillos-refractarios-cuna-silicosos]] — Revestimiento ácido silicoso con ladrillos de cuña (número = ángulo) y mortero refractario.
- [[geometria-solera-cama-arena]] — Solera inclinada `10°`, puerta abisagrada inferior y cama de arena de `~15 cm`.
- [[escoriadero-nivel-y-operacion]] — Escoriadero ubicado `15 cm` bajo las toberas en operación continua abierta.
- [[altura-puerta-carga-cubilote]] — Altura de puerta de carga (`3,6 m` provisorios) y su compromiso con la esbeltez útil.
- [[chimenea-y-arrestallamas]] — Sombrero y tela metálica en la punta de la chimenea (para evitar que escapen chispas e ingrese agua).

## 3. Aerodinámica, Toberas y Puente de Cálculo Marimo → FreeCAD
- **Memoria de cálculo espejada:** [[MC_01_Demo_Integral_Cubilote]] — Escala demo actual (`d_int_crisol = 243.00 mm`, `d_ext_virola = 377.40 mm`, `4` toberas caño 2" Sch 40 IRAM 2502, `Q = 6.72 m³/min`, `v = 12.9 m/s`).
- **Notas semilla vinculadas desde `calculos/01_demo_integral_cubilote.py`:**
  - [[relacion-area-toberas]] — Fracción $A_{tob,total}/A_{horno} \in [0.15, 0.25]$.
  - [[velocidad-aire-toberas]] — Velocidad de chorro en tobera $v_{tobera} \in [12, 28]\text{ m/s}$.
  - [[esbeltez-altura-util-cubilote]] — Esbeltez útil $H_{util}/D_{int} \in [3.5, 6.0]$.
- **Reglas provisorias y soplado:**
  - [[altura-y-distribucion-toberas]] — Elevación `~90 cm` desde el fondo y regla `1 tobera cada 15 cm` de $\varnothing_{int}$.
  - [[ritmo-fusion-seccion-crisol]] — Tasa de fusión específica `0,75 kg/(h·cm²)` y referencia Hilly & Chaussin.
  - [[presion-soplado-ventiladores]] — Sobrepresión de referencia (`50 cm` de agua en Hilly & Chaussin, p. 130) y criterios para seleccionar el ventilador radial + variador de velocidad `2 HP`.

## 4. Fuentes Constructivas y Normativas Relacionadas
- **Transcritas:** [[fuente-apunte-horno-de-cubilote]], [[fuente-hilly-chaussin-cubilote]].
- **Fuentes transcritas de diseño:** [[fuente-tecnologia-fundicion-capello]] *(reemplaza cita errónea DIN 6920)*, [[fuente-hilly-chaussin-cubilote]].
- **Pendientes:** [[fuente-siderurgia-pezzano]], [[fuente-tp-integrador-horno-cubilote]], [[fuente-cubilote-ingenieria-mecanica]].
