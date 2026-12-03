---
id: 20261202-reacciones-combustion-cubilote
tipo: nota-atomica
temas: [cubilote, termodinamica, quimica, combustion]
estado: verificado
fuentes:
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI, § XI, 6.3"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "p. 132 (IMG_20260806_175223.jpg)"
  - referencia: "E. R. Abril, Metalurgia técnica y fundición (recorte digital p. 118)"
    archivo: "wiki/00_Fuentes/transcripcion-abril-pag-118-gases-salida.md"
    pagina: "p. 118 (Abril pdf page 118.png)"
---

# Reacciones de combustión y aire secundario en el cubilote

## Enunciado / Fundamento físico
Según [[fuente-hilly-chaussin-cubilote]] (p. 132), el cubilote es eminentemente un aparato **térmico** cuyo objeto es producir la cantidad de calor necesaria para la fusión de la fundición. En marcha ideal, el carbono debe quemarse totalmente en forma de gas carbónico ($\mathrm{CO}_2$), siendo nulo el contenido en óxido de carbono ($\mathrm{CO}$) de los gases de la chimenea.

## Ecuaciones químicas documentadas ([[fuente-hilly-chaussin-cubilote]], p. 132)
1. **A nivel de las toberas (combustión completa):**
   $$\mathrm{C} + \mathrm{O}_2 \rightarrow \mathrm{CO}_2$$
2. **En presencia de carbono al rojo (reducción):**
   $$\mathrm{CO}_2 + \mathrm{C} \rightarrow 2\,\mathrm{CO}$$
3. **Combustión secundaria con «aire secundario» en un segundo piso de toberas:**
   $$\mathrm{CO} + \frac{1}{2}\,\mathrm{O}_2 \rightarrow \mathrm{CO}_2$$

## Control operativo y contraste entre fuentes
- **Medidas para evitar la reducción secundaria (*Hilly & Chaussin*, p. 132):** inyectar el aire en exceso a baja presión pero a gran velocidad (ver [[velocidad-aire-toberas]], [[presion-soplado-ventiladores]]), emplear coque compacto ([[especificacion-coque-metalurgico]]) y utilizar aire frío.
- **Criterio práctico de gases en puerta de carga ([[transcripcion-abril-pag-118-gases-salida]], `Abril pdf page 118.png`):** aunque idealmente se minimiza el $\mathrm{CO}$ dentro del coke de relleno para alcanzar máxima temperatura, en los gases de salida a la altura de la puerta de carga se considera correcto un **$14\%$ de $\mathrm{CO}_2$**, **$12\%$ de $\mathrm{CO}$** (rango **$7\text{–}20\%$**) y **$74\%$ de $\mathrm{N}_2$**, pues un contenido demasiado bajo de $\mathrm{CO}$ vuelve excesivamente oxidantes los gases en la zona superior y oxida el hierro (ver [[composicion-gases-salida-cubilote]]).

## Impacto en el Horno de Cubilote Didáctico
- Fundamenta la disposición de toberas ([[altura-y-distribucion-toberas]]), la altura de cama de coque ([[cama-coque-relleno-altura]]), la evaluación aire frío vs. caliente ([[dudas-abiertas-diseno-mecanico-y-proceso]]) y el análisis de gases con analizador de $\mathrm{CO}_2$, $\mathrm{CO}$ y $\mathrm{NO}_X$ ([[requisitos-prof-bayona]]).
- Notas relacionadas: [[composicion-gases-salida-cubilote]], [[cama-coque-relleno-altura]], [[oxidacion-silicio-manganeso-ferroaleaciones]], [[balance-termico-consumo-coque]], [[velocidad-aire-toberas]], [[presion-soplado-ventiladores]], [[MOC_Horno_Cubilote]]
