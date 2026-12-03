---
id: 20261202-balance-termico-consumo-coque
tipo: nota-atomica
temas: [cubilote, termodinamica, coque, balance-termico]
estado: verificado
fuentes:
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI, § XI, 6.4"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "pp. 132-133 (IMG_20260806_175223.jpg y IMG_20260806_175232.jpg)"
---

# Balance térmico y consumo teórico vs. práctico de coque

## Enunciado / Fundamento físico
Según [[fuente-hilly-chaussin-cubilote]] (pp. 132–133), el consumo de coque por tonelada de fundición resulta del calor necesario para calentar la fundición sólida hasta su temperatura de fusión, fundirla y sobrecalentarla hasta la temperatura de colada, más las pérdidas de calor por las paredes del cubilote y por los gases que salen del tragante.

## Cálculo teórico literal ([[fuente-hilly-chaussin-cubilote]], pp. 132–133)
Para calentar $1\text{ kg}$ de fundición gris ordinaria hasta $1\,400^\circ\text{C}$ (temperatura de colada):

| Etapa térmica | Expresión en la fuente | Calor requerido |
|---|---|---:|
| Calentamiento de la fundición sólida hasta $1\,200^\circ\text{C}$ | $0{,}17 \times 1\,200$ | $204\text{ kcal/kg}$ |
| Fusión de la fundición a $1\,200^\circ\text{C}$ | — | $46\text{ kcal/kg}$ |
| Sobrecalentamiento de la fundición de $1\,200^\circ\text{C}$ a $1\,400^\circ\text{C}$ | $0{,}21 \times 200$ | $42\text{ kcal/kg}$ |
| **Calor total requerido por kg de fundición** | $204 + 46 + 42$ | **$292\text{ kcal/kg}$** |

- **Poder calorífico del coque a $0^\circ\text{C}$:** $7\,200\text{ kcal/kg}$ (p. 133).
- **Consumo teórico reportado en el texto:** del orden de **$40\text{ a }50\text{ kg}$ de coque por tonelada de fundición** (p. 132).
- **Cálculo impreso en p. 133:**
  $$\frac{292 \times 1\,000}{7\,200} \rightarrow 40\text{ kg}$$
  *(Nota de fidelidad bibliográfica: el libro impreso redondea el resultado a `40 kg`; la división aritmética exacta es $40{,}56\text{ kg/t}$.)*

## Pérdidas y consumo práctico ([[fuente-hilly-chaussin-cubilote]], p. 133)
- El cálculo teórico es solamente aproximado porque **no tiene en cuenta**:
  1. Las **pérdidas de calor por cambios térmicos a través de la pared** del cubilote.
  2. El **calor arrastrado por los gases que salen del tragante** a una temperatura del orden de **$400\text{ a }450^\circ\text{C}$** (ver [[composicion-gases-salida-cubilote]]).
- **Consumo práctico admitido:** **$10\%$ del peso de la fundición** ($100\text{ kg}$ de coque por tonelada de fundición).

## Impacto en el Horno de Cubilote Didáctico
- Permite estimar el consumo real de coque en campañas de ensayo ($10\%$ en peso frente a la masa de carga metálica) y cuantificar las pérdidas por pared refractaria y gases de chimenea.
- Notas relacionadas: [[especificacion-coque-metalurgico]], [[carga-por-capas-y-fundente]], [[reacciones-combustion-cubilote]], [[composicion-gases-salida-cubilote]], [[fundicion-gris-metalurgia]], [[MOC_Horno_Cubilote]]
