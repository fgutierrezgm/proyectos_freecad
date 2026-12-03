---
id: 20261202-ritmo-fusion-seccion-crisol
tipo: nota-atomica
temas: [cubilote, dimensionamiento, ritmo-fusion]
estado: borrador
fuentes:
  - referencia: "G. Hilly y C. Chaussin, Curso básico de metalurgia y siderurgia (1960), Cap. XI, § XI, 6.1"
    archivo: "wiki/00_Fuentes/fuente-hilly-chaussin-cubilote.md"
    pagina: "p. 130 (IMG_20260806_175201.jpg)"
  - referencia: "Apunte Horno de cubilote (Obsidian F/Ms1) — Práctica facultad (cita corregida a Capello)"
    archivo: "wiki/00_Fuentes/fuente-apunte-horno-de-cubilote.md"
    pagina: "líneas 43-44, 59, 69"
  - referencia: "Edoardo Capello, Tecnología de la Fundición, Cap. XII, § 2.a y Tabla XIX"
    archivo: "wiki/00_Fuentes/fuente-tecnologia-fundicion-capello.md"
    pagina: "pp. 202–206 libro (pp. 201–205 PDF)"
---

# Ritmo de fusión y sección transversal del crisol

## Enunciado / Fundamento físico
La capacidad horaria de fusión de un cubilote guarda relación directa con el área transversal interna en la zona de fusión (altura de las toberas). Existen dos criterios registrados en las fuentes locales autorizadas, con una diferencia numérica marcada que exige verificación antes de cerrar el dimensionamiento:

## Ecuaciones y criterios documentados
1. **Criterio verificado en [[fuente-hilly-chaussin-cubilote]] (p. 130):**
   > *"La sección de la zona de fusión se calcula para $0{,}70\text{ m}^2/\text{t}$ de fundición por hora."*
   $$\dot{m}_{\text{H\&C}} = \frac{A_{\text{zona fusión}}\ [\text{m}^2]}{0{,}70\ [\text{m}^2/(\text{t/h})]}$$

2. **Criterio de Capello ([[fuente-tecnologia-fundicion-capello]], Cap. XII § 2.a, pp. 202–204 — origen real de la cifra del apunte [[fuente-apunte-horno-de-cubilote]], l. 59):**
   > *"La producción de los cubilotes medianos y grandes es de $75\text{ kg}$ por hora y por decímetro cuadrado de sección ($= 0{,}75\text{ kg}/(\text{h}\cdot\text{cm}^2)$)... La producción de los cubilotes pequeños es algo inferior (de 15 a 20% menos)."*
   $$\dot{m}_{\text{Capello}} = 75\ \frac{\text{kg}}{\text{h}\cdot\text{dm}^2}\cdot S\ [\text{dm}^2] \approx 60 \cdot d_i^2\ [\text{kg/h}]$$

> **Nota de contraste entre fuentes:**
> Convirtiendo el criterio de *Hilly & Chaussin* ($1\text{ t} = 1\,000\text{ kg}$ y $1\text{ m}^2 = 10\,000\text{ cm}^2$) resulta $\approx 0{,}143\text{ kg}/(\text{h}\cdot\text{cm}^2)$, valor $\approx 5{,}25$ veces menor que el de Capello ($0{,}75\text{ kg}/(\text{h}\cdot\text{cm}^2)$). En Capello Tabla XIX (p. 206), p. ej., un cubilote de $d_i = 400\text{ mm}$ ($S = 12{,}57\text{ dm}^2$) produce $\approx 700\text{ kg/h}$ ($\approx 0{,}56\text{ kg}/(\text{h}\cdot\text{cm}^2)$). Contrastar con [[fuente-siderurgia-pezzano]] y [[fuente-abril-metalurgia]].

## Impacto en el Horno de Cubilote Didáctico
- Determina la tasa horaria de producción de hierro líquido, el tamaño de cada carga metálica ($1/10$ del ritmo de fusión según el apunte; ver [[carga-por-capas-y-fundente]]) y el diámetro de sangrado ([[dec-orificio-sangrado-20-40mm]]).
- Parámetros vinculados en [[MC_01_Demo_Integral_Cubilote]]: `d_int_crisol`, `h_crisol`.
- Notas relacionadas: [[relacion-area-toberas]], [[esbeltez-altura-util-cubilote]], [[carga-por-capas-y-fundente]], [[dudas-abiertas-diseno-mecanico-y-proceso]], [[MOC_Horno_Cubilote]]
