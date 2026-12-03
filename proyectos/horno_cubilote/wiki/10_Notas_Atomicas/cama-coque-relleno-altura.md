---
id: 20261202-cama-coque-relleno-altura
tipo: nota-atomica
temas: [cubilote, coque, combustion, operacion]
estado: borrador
fuentes:
  - referencia: "E. R. Abril, Metalurgia técnica y fundición (recorte digital p. 118)"
    archivo: "wiki/00_Fuentes/transcripcion-abril-pag-118-gases-salida.md"
    pagina: "p. 118 (Abril pdf page 118.png)"
  - referencia: "Apunte Horno de cubilote (Obsidian F/Ms1) — Práctica facultad (provisorio, verificar)"
    archivo: "wiki/00_Fuentes/fuente-apunte-horno-de-cubilote.md"
    pagina: "líneas 43, 67-68"
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI, § XI, 6.2"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "p. 132 (IMG_20260806_175223.jpg)"
---

# Cama de coque de relleno y su altura sobre las toberas

## Enunciado / Fundamento físico
Antes de introducir las cargas metálicas alternadas, se forma sobre la solera y por encima de las toberas un lecho continuo denominado **cama de coque** o **coke de relleno**. Su altura determina tanto la posición del plano de máxima temperatura como la protección química de la fundición contra la oxidación.

## Mecanismo físico-químico documentado (`estado: verificado`)
- **Consumo de oxígeno y máxima temperatura ([[transcripcion-abril-pag-118-gases-salida]], `Abril pdf page 118.png`):**
  - El coke de relleno debe tener una altura sobre las toberas tal que permita que la **combustión completa del oxígeno termine justamente al atravesar la zona del horno ocupada por dicho coke**, de modo que **no se produzca $\mathrm{CO}$ dentro del coke de relleno**.
  - De este modo se logra la **máxima temperatura en la carga metálica** que llega inmediatamente sobre el coke de relleno, originando su fusión y sobrecalentamiento adecuado.
- **Consecuencias de una cama insuficiente ([[fuente-apunte-horno-de-cubilote]], línea 67):**
  - Si la altura de la cama de coque no es suficiente para que el aire que entra por las toberas reaccione con el coque produciendo $\mathrm{CO}$ y $\mathrm{CO}_2$, se favorece la **oxidación del silicio y manganeso** y la **absorción de azufre**, obteniéndose un **hierro más blanco** (ver [[oxidacion-silicio-manganeso-ferroaleaciones]], [[fundicion-gris-metalurgia]]).

## Criterios de altura en las fuentes
- **Cota provisoria de la guía práctica (`estado: borrador`, verificar — [[fuente-apunte-horno-de-cubilote]], línea 68):**
  - La capa de coque ocupa hasta **$90\text{ cm}$ encima de la tobera** en el fondo del cubilote.
- **Procedimiento de encendido en [[fuente-hilly-chaussin-cubilote]] (`estado: verificado`, p. 132):**
  - Tras encender un fuego de madera encima de la solera, se llena **la mitad del cubilote** con coque y castina (antes de adicionar capas alternadas de coque y fundición).

## Impacto en el Horno de Cubilote Didáctico
- La cota provisoria de $90\text{ cm}$ sobre toberas excede la altura útil total de un cubilote didáctico pequeño (`h_util_cuba = 886.95 mm` en [[MC_01_Demo_Integral_Cubilote]]), por lo que debe ajustarse proporcionalmente en el procedimiento de carga ([[dudas-abiertas-diseno-mecanico-y-proceso]]).
- Notas relacionadas: [[especificacion-coque-metalurgico]], [[carga-por-capas-y-fundente]], [[reacciones-combustion-cubilote]], [[composicion-gases-salida-cubilote]], [[oxidacion-silicio-manganeso-ferroaleaciones]], [[altura-y-distribucion-toberas]], [[MOC_Horno_Cubilote]]
