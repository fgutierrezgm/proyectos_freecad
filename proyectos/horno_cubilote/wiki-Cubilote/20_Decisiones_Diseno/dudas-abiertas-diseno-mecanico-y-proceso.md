---
id: 20261202-dudas-abiertas-diseno-mecanico-y-proceso
tipo: decision-diseno
estado: abierta
fuentes:
  - referencia: "Apunte de cátedra Horno de cubilote.md ([[fuente-apunte-horno-de-cubilote]])"
    archivo: "/home/fgutierrez/obsidian/F/Ms1/Horno de cubilote.md"
    pagina: "líneas 6, 8, 11, 15–18, 20, 37, 39, 43–59, 62, 68–69, 71"
  - referencia: "Memoria de cálculo demo MC_01_Demo_Integral_Cubilote"
    archivo: "proyectos/horno_cubilote/wiki/25_Memorias_Calculo/MC_01_Demo_Integral_Cubilote.md"
    pagina: "líneas 18–40"
---

# Dudas Abiertas de Diseño Mecánico, Proceso y Gestión Bibliográfica

Consolidación exhaustiva de todas las incógnitas técnicas, decisiones abiertas, cotas provisorias a verificar, tareas pendientes y fuentes sin adquirir registradas en `Horno de cubilote.md` (ver [[fuente-apunte-horno-de-cubilote]]).

## 1. Divergencia de escala y selección del ventilador radial

- **Selección del soplador** (`Horno de cubilote.md:8`): `Ventilador radial (determinar) (Chicago lower tienda)`, acoplado a `Variador de velocidad (2HP)` (`Horno de cubilote.md:9`).
- **Divergencia de escala detectada en el repositorio:**
  - En los requisitos del Prof. Bayona (`Horno de cubilote.md:6`; ver [[requisitos-prof-bayona]]), figura **`Diámetro +-800mm y 10-12mm pared`**.
  - En la memoria demostrativa preexistente [[MC_01_Demo_Integral_Cubilote]] (`calculos/01_demo_integral_cubilote.py`), se modeló una escala didáctica compacta con **`d_int_crisol = 243.00 mm`**, `esp_refractario = 64.00 mm`, `esp_chapa_virola = 3.20 mm` (Chapa LAC 1/8"), `d_ext_virola = 377.40 mm`, `h_crisol = 280.00 mm`, `h_util_cuba = 886.95 mm`, `4` toberas de caño 2" Sch 40 (`d_int_tobera = 52.50 mm`), caudal de soplado `Q = 6.72 m³/min` y velocidad en tobera `v = 12.9 m/s`.
- **Qué debe definirse:**
  1. Confirmar con la cátedra si el proyecto constructivo seguirá el orden de magnitud `+-800mm` (y si corresponde a diámetro interno o externo de virola) o una escala piloto menor tipo `MC_01`.
  2. Recalcular el caudal de aire, la caída de presión del lecho y la curva requerida del ventilador radial antes de solicitar cotización en `Chicago lower tienda` (ver [[presion-soplado-ventiladores]], [[velocidad-aire-toberas]], [[relacion-area-toberas]]).

## 2. Decisiones constructivas y mecánicas abiertas

| Ítem abierto                               | Texto / cita en `Horno de cubilote.md`                                                                                         | Línea     | Qué falta definir                                                                                                                                              | Notas relacionadas                                                         |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------ | --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| **Aire frío vs. aire precalentado**        | `El aire ingresa precalentado o sin precalentamiento (comparar opciones)` / `**¿Va a ser de aire frío o caliente?**`           | l. 20, 57 | Comparar complejidad y costo de un recuperador/intercambiador de calor frente a soplado con aire frío en un equipo didáctico                                   | [[presion-soplado-ventiladores]], [[balance-termico-consumo-coque]]        |
| **Secciones desmontables**                 | `**¿Secciones desmontables?**`                                                                                                 | l. 58     | Definir si la cuba se fabricará en tramos bridados/desmontables para facilitar montaje, transporte y reparación del refractario                                | [[ladrillos-refractarios-cuna-silicosos]], [[partes-funcionales-cubilote]] |
| **Bisagra y cierre del fondo abierto**     | `Fondo (Solera) abierto, una puerta con bisagra en la placa de la base (ver opciones de diseños para el cierre y la bisagra)`  | l. 46     | Evaluar diseños de bisagra comercial reforzada y traba/cerrojo seguro; buscar catálogos y verificar por esfuerzos bisagras y seguro (ver tareas abajo) | [[geometria-solera-cama-arena]], [[pendientes-memoria-calculo-marimo]] |
| **Ventanas/mirillas de vidrio Pyrex**      | `vidrio pyrex (insumos de calderas)` / `Ventanas para ver el interior **Averiguar, Pyrex**`                                    | l. 11, 47 | Definir ubicación (por ejemplo, a nivel de toberas u obra), diámetro comercial de visor/vidrio Pyrex de calderas, sellado térmico y protección                 | [[requisitos-prof-bayona]], [[proveedores-y-presupuesto]]                  |
| **Previsión para fundir cobre y aluminio** | `Sirve solo para fundiciones (también se la puede aprovechar para fundir otros metales como cobre o aluminio, dejar previsto)` | l. 16     | Especificar qué modificaciones/accesorios requiere *"dejar previsto"* el uso con Cu/Al (p. ej. crisol removible o control de contaminación por S/Fe del coque) | [[comparativa-tipos-hornos]], [[ventajas-desventajas-cubilote]]            |

### Pendientes de verificación mecánica — Bisagras y seguro de puertas de fondo
- [ ] Buscar y guardar **catálogos de bisagras comerciales** (soldables/atornillables para servicio pesado y alta temperatura) como fuente técnica del proyecto.
- [ ] Realizar la **verificación de bisagras** (compatibilidad geométrica con el aro inferior, cantidad, holgura térmica y facilidad de montaje/reemplazo).
- [ ] Verificar **por esfuerzos las bisagras y el seguro/traba** de las puertas de fondo (corte y aplastamiento en perno, flexión en hojas, soldadura/bulones de fijación y solicitaciones sobre el seguro/puntal bajo carga de cama de arena + crisol).
- [ ] Añadir la **elección de la bisagra comercial** (de catálogo) y su verificación dentro de la memoria de cálculo en Marimo ([[pendientes-memoria-calculo-marimo]]).

## 3. Dudas abiertas de proceso metalúrgico y operación

1. **Ferroaleaciones (`Horno de cubilote.md:15`):** *"ferroaleaciones (averiguar cuales, donde conseguirlas y como) para eliminar azufre y desoxidar"*. Se vincula con la provisión de `silicio` solicitada por Bayona (línea 11) y con la compensación de pérdidas de Si/Mn y absorción de S (línea 67). Ver [[oxidacion-silicio-manganeso-ferroaleaciones]].
2. **Procedimiento de carga por capas (`Horno de cubilote.md:15,18,69`):** *"Se carga por capas (averiguar procedimiento)"*. Falta documentar la secuencia operativa completa: encendido con `leña` (línea 11), formación y estabilización de la cama de coque, orden y dosificación de cada capa de coque, chatarra y fundente (ver [[carga-por-capas-y-fundente]], [[cama-coque-relleno-altura]]).
3. **Comparativa de tipos de hornos (`Horno de cubilote.md:17`):** *"Comparar opciones"* entre cubilote, rotativos (gas natural o aceite quemado), inducción y arco eléctrico. Ver [[comparativa-tipos-hornos]].
4. **Uso de antecrisol + precalentador de aire + uso dual como forja (`[[fuente-tecnologia-fundicion-capello]]`, Cap. XII pp. 202, 207–209 / p. 201 PDF):**
   > *"¿Podría utilizarse algo así para precalentar el aire que ingresa al cubilote y poder usarlo de antecrisol de ser necesario (y eventualmente de forja, en el taller, aprovechando al máximo la inversión hecha)?"*
   -  **Respaldo en Capello:** El antecrisol (Figs. 277–278) permite acumular metal líquido fuera del contacto con el coque, reducir la altura de crisol $h$, evitar carburación excesiva y realizar adiciones/mezclas; además existen antecrisoles móviles calentados por gas o fuel-oil (Fig. 278) y cubilotes con precalentamiento de aire en hogar separado (Fig. 283, p. 209).
     -  **Análisis preliminar de viabilidad (a evaluar en diseño):**
	     - **Ventaja:** un módulo auxiliar externo con quemador de gas/fuel-oil o lecho refractario podría cumplir una función modular en taller (precalentar/mantener caldo como antecrisol móvil, o servir de cámara de forja en otras prácticas).
	     - **Precauciones térmicas/constructivas:** en cubilotes pequeños de operación corta (<2 h didácticas), el precalentamiento de aire por recuperador de gases (Fig. 282) es complejo y Capello solo lo recomienda para hornos grandes de 6–8 h; en cambio, un **hogar separado / antecrisol móvil con quemador** es mucho más simple de desacoplar y reutilizar como forja sin comprometer la aerodinámica del cubilote. 
5- Darle una inclinación a las toberas para que no ingrese escoria y metal líquido [[Tecnologia de La Fundicion Capello.pdf#page=206]] *(parámetro `angulo_toberas` + semáforo y croquis SVG ya incorporados en Marimo; pendiente llevar la inclinación a la geometría 3D en `Caja_Viento_Toberas_09` y `Cuerpo_Cubilote_01`)*
6- ~~Añadir comprobación de que la sección de las toberas es al menos el doble que la salida del ventilador [[Tecnologia de La Fundicion Capello.pdf#page=206]]~~ ✅ *(implementado en `01_demo_integral_cubilote.py`: ecuación `k_Capello = A_tob,real / A_sal,vent ≥ 2,0`, semáforo automático y Ø máximo admisible de boca expelente)*
## 4. Verificación de dimensiones provisorias de práctica facultad (Fuente real: [[fuente-tecnologia-fundicion-capello]])

La sección `# Práctica facultad (dimensiones provisorias, verificar)` (`Horno de cubilote.md:43-59,62,68-69`) atribuyó por error sus cotas a `D.I.N. 6920`; su fuente real es ***Tecnología de la Fundición*** (**Edoardo Capello**, [[fuente-tecnologia-fundicion-capello]]). Comparativa frente a los valores reales del libro:

- Solera con **$10^\circ$ de inclinación** y cama de arena de **$\approx 15\text{ cm}$** (líneas 45, 62) → [[geometria-solera-cama-arena]] *(Capello p. 202: canal de colada a $\approx 10^\circ$ y solera de arena inclinada hacia la piquera)*.
- Toberas a **$\approx 90\text{ cm}$ del fondo** (línea 49) y regla de **1 tobera de aire cada $15\text{ cm}$ de diámetro interno** (línea 50) → [[altura-y-distribucion-toberas]] *(Capello p. 207: $h_{\text{crisol}} = (0{,}6\ldots 0{,}8)\,d_i\ [\text{dm}]$, y 2, 4, 6, 8 o 12 toberas con sección total $s_1 = S_1/(4\ldots 5)$ en hornos pequeños)*.
- Escoriadero **$15\text{ cm}$ abajo de las toberas**, siempre abierto (línea 52) → [[escoriadero-nivel-y-operacion]] *(Capello p. 202: evacuador de escoria a $15\text{–}20\text{ cm}$ por debajo del plano de toberas)*.
- Puerta de carga **$3{,}6\text{ m}$ arriba de las toberas** (línea 54) → [[altura-puerta-carga-cubilote]] *(Capello Tabla XIX, p. 206: $H = 2{,}8\text{–}3{,}8\text{ m}$ para $d_i = 400\text{–}550\text{ mm}$, $H = (7\ldots 5)\,d_i$)*.
- Ritmo de fusión **$0{,}75\text{ kg}$ de hierro por hora por $\text{cm}^2$** (línea 59) → [[ritmo-fusion-seccion-crisol]] *(Capello p. 202: $75\text{ kg}/(\text{h}\cdot\text{dm}^2) = 0{,}75\text{ kg}/(\text{h}\cdot\text{cm}^2)$, aclarando **15–20 % menos** en cubilotes pequeños)*.
- Cama de coque hasta **$90\text{ cm}$ encima de la tobera** (línea 68) → [[cama-coque-relleno-altura]] *(Capello p. 210: coque de encendido de $0{,}60$ a $1\text{ m}$ sobre toberas)*.
- Carga metálica igual a **una décima parte ($1/10$) del ritmo de fusión** (línea 69) → [[carga-por-capas-y-fundente]] *(Capello p. 212 y Cap. XVII p. 310–311: cargas por estratos con $P_c \approx 72\text{ kg/m}^2$ de coque)*.

## 5. Tareas pendientes de lectura y fuentes por conseguir

### Lectura pendiente (`#Tarea/Tec_materiales`)
- [ ] Continuar leyendo `Procesos de Fundición Hornos.pdf` desde la página 13 (`23-04-2025`, `#Tarea/Tec_materiales`, `Horno de cubilote.md:39`) — ver ficha [[fuente-procesos-fundicion-hornos]].
- [ ] Extraer curvas y criterios de selección de ventiladores de Capello Cap. XIII (pp. 223–231) para cotizar el soplador radial — [[fuente-tecnologia-fundicion-capello]].

### Fuentes citadas en el apunte aún no localizadas localmente
- [x] ~~Conseguir  **[[fuente-tecnologia-fundicion-capello]]**
- [ ] Conseguir en biblioteca el libro ***Hierro, aceros y fundiciones*** (para la parte de coque, `Horno de cubilote.md:37`) — [[fuente-hierro-aceros-fundiciones]].
- [ ] Conseguir la obra ***Sturla / Apraiz Barreiro*** (`Sturla. Praice Barreiro` en `Horno de cubilote.md:71`) — [[fuente-sturla-apraiz-barreiro]].

## 6. Vínculos

- Requisitos originales: [[requisitos-prof-bayona]]
- Proveedores y presupuesto: [[proveedores-y-presupuesto]]
- Decisiones ya cerradas: [[dec-orificio-sangrado-20-40mm]], [[dec-tapa-carga-guillotina]]
- Evaluación de alternativas: [[comparativa-tipos-hornos]]
- Índice principal: [[MOC_Horno_Cubilote]]
