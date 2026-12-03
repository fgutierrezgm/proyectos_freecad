---
id: 20261201-velocidad-aire-toberas
tipo: nota-atomica
temas: [cubilote, soplador, toberas]
estado: borrador
fuentes:
  - referencia: "Criterio orientativo de penetración de chorro en cubilotes piloto / didácticos"
    archivo: "pendiente_vincular_pdf_en_entradas"
    pagina: "verificar con investigación del grupo"
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI, § XI, 6.1 y 6.3"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "pp. 130 y 132"
---

# Velocidad del aire en boca de toberas

## Fundamento
Para lograr penetración adecuada del aire comburente en el lecho de coque sin enfriar ni apagar la corona periférica (fenómeno de *bridging* o bóveda fría en cubilotes de diámetro reducido), la velocidad media del aire en las toberas suele mantenerse en el rango:

$$v_{tobera} = \frac{Q_{aire}}{A_{tob,total}} \in [12,\ 28]\ \text{m/s}$$

*(En cubilotes didácticos de $\varnothing < 300\text{ mm}$ suele preferirse la franja moderada de $12$ a $25\text{ m/s}$).*

## Trazabilidad en fuentes locales autorizadas
- **Respaldo cualitativo en bibliografía transcrita:** *Hilly & Chaussin* ([[fuente-hilly-chaussin-cubilote]], p. 130 y p. 132) establece que el aire se insufla con ventiladores bajo una sobrepresión de $50\text{ cm}$ de agua y que debe inyectarse en exceso **"a baja presión, pero a gran velocidad"** para impedir la reducción secundaria $\mathrm{CO}_2 + \mathrm{C} \rightarrow 2\,\mathrm{CO}$ dentro de la cuba.
- *Nota de verificación:* Los límites numéricos $12\text{–}28\text{ m/s}$ permanecen en `estado: borrador` hasta contrastarlos con la bibliografía local pendiente de lectura ([[fuente-procesos-fundicion-hornos]], [[fuente-siderurgia-pezzano]]).

## Impacto en el Horno de Cubilote Didáctico
- Parámetros vinculados en [[MC_01_Demo_Integral_Cubilote]]: caudal de soplado $Q_{aire}$, `n_toberas`, `d_int_tobera` (verificación de velocidad $v$).
- Notas relacionadas: [[relacion-area-toberas]], [[presion-soplado-ventiladores]], [[reacciones-combustion-cubilote]], [[altura-y-distribucion-toberas]], [[MOC_Horno_Cubilote]]

